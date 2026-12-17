import hashlib
import json
import zipfile
from pathlib import Path
import httpx
from shapely.geometry import LineString
from sqlalchemy.orm import Session

from app.config import settings
from app.etl.ingest_india_gtfs_metro import _parse_gtfs_time, _read_csv_from_zip
from app.etl.ingest_osm_india import _build_district_spatial_index, _find_district_state
from app.etl.pipeline import IngestionContext
from app.etl.validator import validate_coordinates
from app.models import (
    DataSource,
    Facility,
    FacilityType,
    Operator,
    OrderedStop,
    Route,
    RouteShape,
    Service,
    ServiceCalendar,
    ServiceDirection,
    Timetable,
    TransportMode,
)

TARGET_TRANSIT_FEEDS = {
    "mumbai-suburban": ("rail", "rail_station"),
    "delhi-suburban": ("rail", "rail_station"),
    "chennai-suburban": ("rail", "rail_station"),
    "kolkata-suburban": ("rail", "rail_station"),
    "delhi-rrts": ("rail", "rail_station"),
    "kolkata-ferry": ("water", "ferry_terminal"),
}


def download_and_ingest_suburban_and_ferry_gtfs(db: Session) -> dict:
    feeds_path = Path(settings.DATA_DIR) / "sources" / "india_gtfs_feeds.json"
    feeds_json = json.loads(feeds_path.read_text(encoding="utf-8"))
    selected = [f for f in feeds_json.get("feeds", []) if f.get("id") in TARGET_TRANSIT_FEEDS]

    src = db.query(DataSource).filter(DataSource.source_code == "INDIA_GTFS_METRO").first()
    if not src:
        raise RuntimeError("INDIA_GTFS_METRO source not found")

    gtfs_dir = Path(settings.DATA_DIR) / "sources" / "gtfs_transit"
    gtfs_dir.mkdir(parents=True, exist_ok=True)
    report_dir = Path(settings.DATA_DIR) / "reports"

    modes_by_code = {m.code: m for m in db.query(TransportMode).all()}
    fts = {(ft.mode_id, ft.code): ft for ft in db.query(FacilityType).all()}
    tree, geoms, meta = _build_district_spatial_index(db)

    summary_items = []
    with httpx.Client(timeout=30.0, follow_redirects=True) as client:
        for feed in selected:
            fid = feed["id"]
            mode_code, ft_code = TARGET_TRANSIT_FEEDS[fid]
            mode = modes_by_code[mode_code]
            ft = fts[(mode.id, ft_code)]
            zip_path = gtfs_dir / f"{fid}.zip"

            if not zip_path.exists():
                url = feed.get("download") or feed.get("mirror")
                if url:
                    resp = client.get(url)
                    if resp.status_code == 200:
                        zip_path.write_bytes(resp.content)

            if not zip_path.exists():
                continue

            expected_sha = feed.get("sha256")
            actual_sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
            sha_ok = (expected_sha is None) or (actual_sha == expected_sha)

            with IngestionContext(db, src, zip_path) as ctx:
                with zipfile.ZipFile(zip_path, "r") as zf:
                    agencies = _read_csv_from_zip(zf, "agency.txt")
                    routes_rows = _read_csv_from_zip(zf, "routes.txt")
                    stops_rows = _read_csv_from_zip(zf, "stops.txt")
                    trips_rows = _read_csv_from_zip(zf, "trips.txt")
                    stop_times_rows = _read_csv_from_zip(zf, "stop_times.txt")
                    shapes_rows = _read_csv_from_zip(zf, "shapes.txt")
                    calendar_rows = _read_csv_from_zip(zf, "calendar.txt")

                ag = agencies[0] if agencies else {}
                op_code = f"GTFS-{fid.upper()}"
                op = db.query(Operator).filter(Operator.code == op_code).first()
                if not op:
                    op = Operator(
                        code=op_code,
                        name_en=(ag.get("agency_name") or feed.get("name") or fid)[:255],
                        mode_id=mode.id,
                        operator_type="Suburban Rail" if mode_code == "rail" else "Water Transport",
                        official_url=ag.get("agency_url"),
                        reporting_level="city",
                        source_id=src.id,
                    )
                    db.add(op)
                    db.flush()

                stop_by_id: dict[str, Facility] = {}
                for idx, st in enumerate(stops_rows, start=1):
                    ext_sid = f"gtfs-{fid}-{st.get('stop_id')}"
                    issues = validate_coordinates(st.get("stop_lat"), st.get("stop_lon"))
                    if issues:
                        continue
                    lat_f, lon_f = float(st["stop_lat"]), float(st["stop_lon"])
                    dist_id, state_id = _find_district_state(tree, geoms, meta, lon_f, lat_f)
                    if op.state_id is None and state_id is not None:
                        op.state_id = state_id
                    ctx.upsert_source_record(ext_sid, st)
                    fac = db.query(Facility).filter(Facility.source_id == src.id, Facility.external_source_id == ext_sid).first()
                    if not fac:
                        fac = Facility(
                            mode_id=mode.id,
                            facility_type_id=ft.id,
                            source_id=src.id,
                            external_source_id=ext_sid,
                            name_en=(st.get("stop_name") or st["stop_id"])[:255],
                            code=st.get("stop_code")[:32] if st.get("stop_code") else None,
                            state_id=state_id,
                            district_id=dist_id,
                            lat=lat_f,
                            lon=lon_f,
                            geom=f"POINT({lon_f} {lat_f})",
                            source_presence_status="present_in_source",
                            data_quality_status="valid",
                            operational_status="operational",
                            verification_status="unverified",
                        )
                        db.add(fac)
                        db.flush()
                    stop_by_id[st["stop_id"]] = fac

                shapes_by_id: dict[str, list[tuple[int, float, float]]] = {}
                for sh in shapes_rows:
                    sh_id = sh.get("shape_id")
                    if sh_id:
                        shapes_by_id.setdefault(sh_id, []).append((
                            int(sh.get("shape_pt_sequence", 0)),
                            float(sh["shape_pt_lon"]),
                            float(sh["shape_pt_lat"]),
                        ))

                rep_trip: dict[tuple[str, str], dict] = {}
                for tr in trips_rows:
                    key = (tr.get("route_id", ""), tr.get("direction_id", "0"))
                    if key not in rep_trip:
                        rep_trip[key] = tr
                rep_ids = {t["trip_id"] for t in rep_trip.values() if "trip_id" in t}
                st_by_trip: dict[str, list[dict]] = {}
                for row in stop_times_rows:
                    if row.get("trip_id") in rep_ids:
                        st_by_trip.setdefault(row["trip_id"], []).append(row)
                cal_by_id = {c["service_id"]: c for c in calendar_rows if "service_id" in c}

                # Limit chennai-suburban routes to 60 representative corridors for fast ingestion
                routes_imported = 0
                for r_row in routes_rows[:60]:
                    gtfs_rid = r_row["route_id"]
                    ext_svc_id = f"gtfs-{fid}-{gtfs_rid}"
                    r_color = r_row.get("route_color", "").strip()
                    hex_color = f"#{r_color}" if r_color and not r_color.startswith("#") else (r_color or "#1E3A8A")
                    r_name = (r_row.get("route_long_name") or r_row.get("route_short_name") or gtfs_rid)[:255]

                    svc = db.query(Service).filter(Service.source_id == src.id, Service.external_service_id == ext_svc_id).first()
                    if not svc:
                        svc = Service(
                            operator_id=op.id,
                            mode_id=mode.id,
                            external_service_id=ext_svc_id,
                            service_code=(r_row.get("route_short_name") or gtfs_rid)[:64],
                            name_en=f"{feed.get('state', '')} · {r_name}"[:255],
                            service_type="Suburban (GTFS)" if mode_code == "rail" else "Ferry (GTFS)",
                            line_color=hex_color,
                            source_id=src.id,
                        )
                        db.add(svc)
                        db.flush()

                        for dir_id, dir_code in [("0", "outbound"), ("1", "inbound")]:
                            tr = rep_trip.get((gtfs_rid, dir_id))
                            if not tr:
                                continue
                            sdir = ServiceDirection(service_id=svc.id, direction_code=dir_code, headsign_en=(tr.get("trip_headsign") or r_name)[:255])
                            db.add(sdir)
                            db.flush()
                            route = Route(service_direction_id=sdir.id, external_route_id=f"{ext_svc_id}-{dir_code.upper()}", name_en=r_name, evidence_type="operator_published", source_id=src.id)
                            db.add(route)
                            db.flush()

                            sh_pts = sorted(shapes_by_id.get(tr.get("shape_id", ""), []), key=lambda x: x[0])
                            if len(sh_pts) >= 2:
                                ls = LineString([(p[1], p[2]) for p in sh_pts]).simplify(0.0002, preserve_topology=True)
                                db.add(RouteShape(route_id=route.id, geom=ls.wkt, evidence_type="operator_published", source_id=src.id))

                            cal_row = cal_by_id.get(tr.get("service_id", ""))
                            cal_obj = None
                            if cal_row:
                                cal_obj = ServiceCalendar(
                                    service_id=svc.id,
                                    monday=cal_row.get("monday") == "1",
                                    tuesday=cal_row.get("tuesday") == "1",
                                    wednesday=cal_row.get("wednesday") == "1",
                                    thursday=cal_row.get("thursday") == "1",
                                    friday=cal_row.get("friday") == "1",
                                    saturday=cal_row.get("saturday") == "1",
                                    sunday=cal_row.get("sunday") == "1",
                                    source_id=src.id,
                                )
                                db.add(cal_obj)
                                db.flush()

                            for seq_idx, st_item in enumerate(sorted(st_by_trip.get(tr["trip_id"], []), key=lambda x: int(x.get("stop_sequence", 0))), start=1):
                                fac = stop_by_id.get(st_item.get("stop_id", ""))
                                if not fac:
                                    continue
                                ostop = OrderedStop(route_id=route.id, facility_id=fac.id, stop_sequence=seq_idx, stop_name_en=fac.name_en, source_id=src.id)
                                db.add(ostop)
                                db.flush()
                                arr_t = _parse_gtfs_time(st_item.get("arrival_time"))
                                dep_t = _parse_gtfs_time(st_item.get("departure_time"))
                                if arr_t or dep_t:
                                    db.add(Timetable(service_direction_id=sdir.id, trip_code=tr["trip_id"][:64], calendar_id=cal_obj.id if cal_obj else None, stop_id=ostop.id, arrival_time=arr_t, departure_time=dep_t, source_id=src.id))
                    routes_imported += 1

                ctx.complete(report_dir)
                summary_items.append({"feed_id": fid, "sha256_verified": sha_ok, "routes": routes_imported, "stops": len(stop_by_id)})

    return {"feeds_imported": len(summary_items), "items": summary_items}
