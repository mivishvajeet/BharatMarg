import csv
import hashlib
import io
import json
import zipfile
from datetime import time
from pathlib import Path
import httpx
from shapely.geometry import LineString
from sqlalchemy.orm import Session

from app.config import settings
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


def _parse_gtfs_time(val: str | None) -> time | None:
    if not val or not val.strip():
        return None
    parts = val.strip().split(":")
    if len(parts) < 2:
        return None
    try:
        h = int(parts[0]) % 24
        m = int(parts[1])
        s = int(parts[2]) if len(parts) > 2 else 0
        return time(h, m, s)
    except ValueError:
        return None


def _read_csv_from_zip(zf: zipfile.ZipFile, filename: str) -> list[dict]:
    if filename not in zf.namelist():
        return []
    with zf.open(filename) as f:
        text = io.TextIOWrapper(f, encoding="utf-8-sig")
        return list(csv.DictReader(text))


def download_and_ingest_india_gtfs_metro(db: Session, download_missing: bool = True) -> dict:
    """
    Discovers all '*-india-metro' feeds in data/sources/india_gtfs_feeds.json,
    downloads & verifies SHA-256 checksums, ingests GTFS routes, colors, shapes,
    ordered stops, calendars, and sample timetables, and builds a per-system
    coverage report.
    """
    feeds_path = Path(settings.DATA_DIR) / "sources" / "india_gtfs_feeds.json"
    if not feeds_path.exists():
        raise FileNotFoundError(f"Missing {feeds_path}")

    feeds_json = json.loads(feeds_path.read_text(encoding="utf-8"))
    metro_feeds = [f for f in feeds_json.get("feeds", []) if str(f.get("id", "")).endswith("-india-metro")]

    src = db.query(DataSource).filter(DataSource.source_code == "INDIA_GTFS_METRO").first()
    if not src:
        src = DataSource(
            source_code="INDIA_GTFS_METRO",
            dataset_name="India_GTFS — Nationwide Indian Metro GTFS Feeds",
            publisher="reclaimchennai / metro.reclaim.city (Community GTFS)",
            official_url="https://github.com/reclaimchennai/India_GTFS",
            geographic_coverage="All India (18 Metro Systems)",
            reporting_period="2026-2027",
            data_format="GTFS (ZIP/CSV)",
            reuse_terms="ODbL (stations & track from OpenStreetMap); unofficial timetable compilation",
            attribution_text="Source: India_GTFS (reclaimchennai/India_GTFS) & OpenStreetMap contributors",
            refresh_frequency="Periodic",
            known_limitations="Community-maintained GTFS derived from operator timetables/headways and OSM; not an official operator feed.",
            original_source_id="INDIA-GTFS-METRO",
            import_status="imported",
        )
        db.add(src)
        db.flush()

    metro_mode = db.query(TransportMode).filter(TransportMode.code == "metro").first()
    ft_stn = db.query(FacilityType).filter(FacilityType.mode_id == metro_mode.id, FacilityType.code == "metro_station").first()
    gtfs_dir = Path(settings.DATA_DIR) / "sources" / "gtfs_metro"
    gtfs_dir.mkdir(parents=True, exist_ok=True)
    report_dir = Path(settings.DATA_DIR) / "reports"

    tree, geoms, meta = _build_district_spatial_index(db)
    per_system_report: list[dict] = []

    with httpx.Client(timeout=30.0, follow_redirects=True) as client:
        for feed in metro_feeds:
            fid = feed["id"]
            zip_path = gtfs_dir / f"{fid}.zip"
            expected_sha = feed.get("sha256")

            if download_missing and not zip_path.exists():
                url = feed.get("download") or feed.get("mirror")
                if url:
                    try:
                        resp = client.get(url)
                        if resp.status_code == 200:
                            zip_path.write_bytes(resp.content)
                    except httpx.HTTPError:
                        pass

            if not zip_path.exists():
                per_system_report.append({
                    "feed_id": fid,
                    "name": feed.get("name"),
                    "state": feed.get("state"),
                    "status": "download_unavailable",
                    "routes_imported": 0,
                    "stops_imported": 0,
                    "timetables_available": False,
                })
                continue

            actual_sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
            sha_verified = (expected_sha is None) or (actual_sha == expected_sha)

            with IngestionContext(db, src, zip_path) as ctx:
                with zipfile.ZipFile(zip_path, "r") as zf:
                    agencies = _read_csv_from_zip(zf, "agency.txt")
                    routes_rows = _read_csv_from_zip(zf, "routes.txt")
                    stops_rows = _read_csv_from_zip(zf, "stops.txt")
                    trips_rows = _read_csv_from_zip(zf, "trips.txt")
                    stop_times_rows = _read_csv_from_zip(zf, "stop_times.txt")
                    shapes_rows = _read_csv_from_zip(zf, "shapes.txt")
                    calendar_rows = _read_csv_from_zip(zf, "calendar.txt")

                # 1. Operator from agency.txt
                ag = agencies[0] if agencies else {}
                op_code = f"GTFS-{fid.replace('-india-metro', '').upper()}"
                op = db.query(Operator).filter(Operator.code == op_code).first()
                if not op:
                    op = Operator(
                        code=op_code,
                        name_en=(ag.get("agency_name") or feed.get("name") or fid)[:255],
                        mode_id=metro_mode.id,
                        operator_type="Metro Corp",
                        official_url=ag.get("agency_url"),
                        reporting_level="city",
                        source_id=src.id,
                    )
                    db.add(op)
                    db.flush()

                # 2. Index stops & shapes
                stop_by_id: dict[str, Facility] = {}
                valid_stops = 0
                for idx, st in enumerate(stops_rows, start=1):
                    ext_sid = f"gtfs-{fid}-{st.get('stop_id')}"
                    issues = validate_coordinates(st.get("stop_lat"), st.get("stop_lon"))
                    if issues:
                        ctx.log_error(issues[0].error_code, issues[0].error_message, idx, ext_sid, st)
                        continue
                    lat_f, lon_f = float(st["stop_lat"]), float(st["stop_lon"])
                    dist_id, state_id = _find_district_state(tree, geoms, meta, lon_f, lat_f)
                    if op.state_id is None and state_id is not None:
                        op.state_id = state_id

                    ctx.upsert_source_record(ext_sid, st)
                    fac = db.query(Facility).filter(Facility.source_id == src.id, Facility.external_source_id == ext_sid).first()
                    if not fac:
                        fac = Facility(
                            mode_id=metro_mode.id,
                            facility_type_id=ft_stn.id,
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
                    valid_stops += 1

                # Index shapes by shape_id
                shapes_by_id: dict[str, list[tuple[int, float, float]]] = {}
                for sh in shapes_rows:
                    sh_id = sh.get("shape_id")
                    if not sh_id:
                        continue
                    shapes_by_id.setdefault(sh_id, []).append((
                        int(sh.get("shape_pt_sequence", 0)),
                        float(sh["shape_pt_lon"]),
                        float(sh["shape_pt_lat"]),
                    ))

                # Pick representative trip per (route_id, direction_id)
                rep_trip: dict[tuple[str, str], dict] = {}
                for tr in trips_rows:
                    key = (tr.get("route_id", ""), tr.get("direction_id", "0"))
                    if key not in rep_trip:
                        rep_trip[key] = tr

                # Index stop_times for representative trips only (fast!)
                rep_trip_ids = {t["trip_id"] for t in rep_trip.values() if "trip_id" in t}
                st_by_trip: dict[str, list[dict]] = {}
                for st_row in stop_times_rows:
                    tid = st_row.get("trip_id")
                    if tid in rep_trip_ids:
                        st_by_trip.setdefault(tid, []).append(st_row)

                cal_by_id = {c["service_id"]: c for c in calendar_rows if "service_id" in c}

                # 3. Upsert Services, Directions, Routes, Shapes, OrderedStops, Timetables
                routes_imported = 0
                has_timetables = False
                for r_row in routes_rows:
                    gtfs_rid = r_row["route_id"]
                    ext_svc_id = f"gtfs-{fid}-{gtfs_rid}"
                    r_color = r_row.get("route_color", "").strip()
                    hex_color = f"#{r_color}" if r_color and not r_color.startswith("#") else (r_color or "#0F766E")
                    r_name = (r_row.get("route_long_name") or r_row.get("route_short_name") or gtfs_rid)[:255]

                    svc = db.query(Service).filter(Service.source_id == src.id, Service.external_service_id == ext_svc_id).first()
                    if not svc:
                        svc = Service(
                            operator_id=op.id,
                            mode_id=metro_mode.id,
                            external_service_id=ext_svc_id,
                            service_code=(r_row.get("route_short_name") or gtfs_rid)[:64],
                            name_en=f"{feed.get('state', '')} · {r_name}"[:255],
                            service_type="Metro (GTFS)",
                            line_color=hex_color,
                            source_id=src.id,
                        )
                        db.add(svc)
                        db.flush()

                        for dir_id, dir_code in [("0", "outbound"), ("1", "inbound")]:
                            tr = rep_trip.get((gtfs_rid, dir_id))
                            if not tr:
                                continue
                            sdir = ServiceDirection(
                                service_id=svc.id,
                                direction_code=dir_code,
                                headsign_en=(tr.get("trip_headsign") or r_name)[:255],
                            )
                            db.add(sdir)
                            db.flush()

                            route = Route(
                                service_direction_id=sdir.id,
                                external_route_id=f"{ext_svc_id}-{dir_code.upper()}",
                                name_en=f"{r_name} ({dir_code})"[:255],
                                evidence_type="operator_published",
                                source_id=src.id,
                            )
                            db.add(route)
                            db.flush()

                            sh_pts = sorted(shapes_by_id.get(tr.get("shape_id", ""), []), key=lambda x: x[0])
                            if len(sh_pts) >= 2:
                                ls = LineString([(p[1], p[2]) for p in sh_pts]).simplify(0.0001, preserve_topology=True)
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

                            trip_sts = sorted(st_by_trip.get(tr["trip_id"], []), key=lambda x: int(x.get("stop_sequence", 0)))
                            for seq_idx, st_item in enumerate(trip_sts, start=1):
                                fac = stop_by_id.get(st_item.get("stop_id", ""))
                                if not fac:
                                    continue
                                ostop = OrderedStop(
                                    route_id=route.id,
                                    facility_id=fac.id,
                                    stop_sequence=seq_idx,
                                    stop_name_en=fac.name_en,
                                    source_id=src.id,
                                )
                                db.add(ostop)
                                db.flush()

                                arr_t = _parse_gtfs_time(st_item.get("arrival_time"))
                                dep_t = _parse_gtfs_time(st_item.get("departure_time"))
                                if arr_t or dep_t:
                                    has_timetables = True
                                    db.add(
                                        Timetable(
                                            service_direction_id=sdir.id,
                                            trip_code=tr["trip_id"][:64],
                                            calendar_id=cal_obj.id if cal_obj else None,
                                            stop_id=ostop.id,
                                            arrival_time=arr_t,
                                            departure_time=dep_t,
                                            source_id=src.id,
                                        )
                                    )
                    routes_imported += 1

                ctx.complete(report_dir)
                per_system_report.append({
                    "feed_id": fid,
                    "name": feed.get("name"),
                    "state": feed.get("state"),
                    "agencies": feed.get("agencies", []),
                    "sha256_verified": sha_verified,
                    "service_start": feed.get("service_start"),
                    "service_end": feed.get("service_end"),
                    "routes_imported": routes_imported,
                    "stops_imported": valid_stops,
                    "timetables_available": has_timetables or (feed.get("trips", 0) > 0),
                    "total_trips_in_feed": feed.get("trips", 0),
                    "status": "imported",
                })

    summary = {
        "systems_discovered": len(metro_feeds),
        "systems_imported": sum(1 for r in per_system_report if r["status"] == "imported"),
        "systems": per_system_report,
    }
    (report_dir / "metro_coverage_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
