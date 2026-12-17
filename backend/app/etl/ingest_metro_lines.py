import json
from datetime import date
from pathlib import Path
from shapely.geometry import LineString
from sqlalchemy.orm import Session

from app.config import settings
from app.etl.ingest_osm_india import _build_district_spatial_index, _find_district_state
from app.etl.pipeline import IngestionContext
from app.models import (
    DataSource,
    Facility,
    FacilityType,
    Operator,
    OrderedStop,
    Route,
    RouteShape,
    Service,
    ServiceDirection,
    TransportMode,
)

EXCLUDED_NETWORKS = {"lahore metro", "ঢাকা মেট্রোরেল", "dhaka metro"}

COLOR_NAME_TO_HEX = {
    "red": "#E4002B",
    "blue": "#0033A0",
    "yellow": "#EAB308",
    "green": "#009A44",
    "violet": "#553592",
    "purple": "#7E22CE",
    "pink": "#EC4899",
    "magenta": "#A21CAF",
    "orange": "#F97316",
    "aqua": "#06B6D4",
    "cyan": "#06B6D4",
    "gray": "#64748B",
    "grey": "#64748B",
    "silver": "#94A3B8",
    "gold": "#CA8A04",
}

NETWORK_TO_OPERATOR = {
    "delhi metro": ("DMRC", "Delhi Metro Rail Corporation", "https://www.delhimetrorail.com/"),
    "namma metro": ("BMRCL", "Bengaluru Metro Rail Corporation (Namma Metro)", "https://english.bmrc.co.in/"),
    "mumbai metro": ("MMRDA", "Mumbai Metro Rail (MMRDA / MMOPL)", "https://mmrda.maharashtra.gov.in/"),
    "navi mumbai metro": ("CIDCO-M", "Navi Mumbai Metro (CIDCO)", "https://cidco.maharashtra.gov.in/"),
    "chennai metro": ("CMRL", "Chennai Metro Rail Limited", "https://chennaimetrorail.org/"),
    "kolkata metro": ("KMRCL", "Kolkata Metro Railway", "https://mtp.indianrailways.gov.in/"),
    "hyderabad metro": ("HMRL", "Hyderabad Metro Rail Limited", "https://www.ltmetro.com/"),
    "pune metro": ("MAHA-PUNE", "Pune Metro (MahaMetro / PMRDA)", "https://www.punemetrorail.org/"),
    "nagpur metro": ("MAHA-NGP", "Nagpur Metro (MahaMetro)", "https://www.metrorailnagpur.com/"),
    "kochi metro": ("KMRL", "Kochi Metro Rail Limited", "https://kochimetro.org/"),
    "ahmedabad metro": ("GMRC-AMD", "Gujarat Metro Rail Corporation (Ahmedabad)", "https://www.gujaratmetrorail.com/"),
    "lucknow metro": ("UPMRC-LKO", "Uttar Pradesh Metro Rail (Lucknow)", "https://www.upmetrorail.com/"),
    "kanpur metro": ("UPMRC-KNU", "Uttar Pradesh Metro Rail (Kanpur)", "https://www.upmetrorail.com/"),
    "agra metro": ("UPMRC-AGR", "Uttar Pradesh Metro Rail (Agra)", "https://www.upmetrorail.com/"),
    "jaipur metro": ("JMRC", "Jaipur Metro Rail Corporation", "https://transport.rajasthan.gov.in/jmrc"),
    "noida metro": ("NMRC", "Noida Metro Rail Corporation (Aqua Line)", "https://www.nmrcnoida.com/"),
    "rapid metro gurgaon": ("RMGL", "Rapid Metro Gurgaon (DMRC)", "https://www.delhimetrorail.com/"),
    "rapidx": ("NCRTC", "NCRTC Namo Bharat (RRTS)", "https://ncrtc.in/"),
    "indore metro": ("MPMRCL-IDR", "Madhya Pradesh Metro (Indore)", "https://www.mpmetrorail.com/"),
    "bhoj metro": ("MPMRCL-BPL", "Madhya Pradesh Metro (Bhopal)", "https://www.mpmetrorail.com/"),
    "patna metro": ("PMRC", "Patna Metro Rail Corporation", "https://patnametrorail.com/"),
    "meerut metro": ("NCRTC-MRT", "Meerut Metro (NCRTC)", "https://ncrtc.in/"),
}


def _normalize_color(raw: str | None) -> str:
    if not raw:
        return "#0F766E"
    cleaned = raw.strip().lower()
    if cleaned.startswith("#") and len(cleaned) in {4, 7}:
        return cleaned.upper()
    return COLOR_NAME_TO_HEX.get(cleaned, "#0F766E")


def _parse_start_date(raw: str | None) -> date | None:
    if not raw:
        return None
    s = raw.strip()
    try:
        if len(s) == 4 and s.isdigit():
            return date(int(s), 1, 1)
        if len(s) == 7:
            return date.fromisoformat(f"{s}-01")
        if len(s) >= 10:
            return date.fromisoformat(s[:10])
    except ValueError:
        return None
    return None


def _build_line_coords(rel: dict, ways: dict[int, list[int]], nodes: dict[int, tuple[float, float]]) -> list[list[float]]:
    coords: list[list[float]] = []
    for m in rel.get("members", []):
        if m.get("type") != "way":
            continue
        role = (m.get("role") or "").lower()
        if role in {"platform", "stop"}:
            continue
        nd_refs = ways.get(m.get("ref"))
        if not nd_refs:
            continue
        seg = [[nodes[nid][1], nodes[nid][0]] for nid in nd_refs if nid in nodes]
        if len(seg) < 2:
            continue
        if not coords:
            coords.extend(seg)
        else:
            # Stitch if reversed or continuous
            if coords[-1] == seg[0]:
                coords.extend(seg[1:])
            elif coords[-1] == seg[-1]:
                coords.extend(list(reversed(seg[:-1])))
            elif coords[0] == seg[-1]:
                coords = seg[:-1] + coords
            else:
                coords.extend(seg)
    return coords


def ingest_metro_lines(db: Session) -> dict:
    metro_mode = db.query(TransportMode).filter(TransportMode.code == "metro").first()
    ft_stn = db.query(FacilityType).filter(FacilityType.mode_id == metro_mode.id, FacilityType.code == "metro_station").first()
    ft_int = db.query(FacilityType).filter(FacilityType.mode_id == metro_mode.id, FacilityType.code == "metro_interchange").first()

    src = db.query(DataSource).filter(DataSource.source_code == "OSM_INDIA_TRANSIT").first()
    if not src:
        raise RuntimeError("OSM_INDIA_TRANSIT source not found; run seed_reference_data first")

    routes_path = Path(settings.DATA_DIR) / "sources" / "osm_india_metro_routes.json"
    report_dir = Path(settings.DATA_DIR) / "reports"

    tree, geoms, meta = _build_district_spatial_index(db)

    with IngestionContext(db, src, routes_path) as ctx:
        if not routes_path.exists():
            return ctx.fail(f"Missing {routes_path}", report_dir)

        raw = json.loads(routes_path.read_text(encoding="utf-8"))
        nodes: dict[int, tuple[float, float, dict]] = {}
        coord_nodes: dict[int, tuple[float, float]] = {}
        ways: dict[int, list[int]] = {}
        relations: list[dict] = []

        for el in raw.get("elements", []):
            t = el.get("type")
            if t == "node":
                nodes[el["id"]] = (el["lat"], el["lon"], el.get("tags") or {})
                coord_nodes[el["id"]] = (el["lat"], el["lon"])
            elif t == "way":
                ways[el["id"]] = el.get("nodes", [])
            elif t == "relation":
                relations.append(el)

        # Deactivate old manually-seeded metro reference placeholders that duplicate OSM stations
        for old_ext in ["DMRC-RCK", "DMRC-KGT", "DMRC-HKS", "DMRC-NDL", "KMRL-ALV", "KMRL-EDM", "KMRL-MGR", "KMRL-VYT", "MAHA-PUNE-CIV", "MAHA-PUNE-SWG"]:
            old_fac = db.query(Facility).filter(Facility.external_source_id == old_ext).first()
            if old_fac:
                old_fac.is_active = False
                old_fac.source_presence_status = "superseded_by_osm_relation"

        station_line_counts: dict[int, set[int]] = {}
        lines_imported = 0

        for rel in relations:
            tags = rel.get("tags") or {}
            network_raw = (tags.get("network") or tags.get("operator") or "").strip()
            if not network_raw or network_raw.lower() in EXCLUDED_NETWORKS:
                continue

            # Check if relation is within India using first node or stop
            stop_members = [
                m for m in rel.get("members", [])
                if m.get("type") == "node" and "stop" in (m.get("role") or "stop") and m.get("ref") in nodes
            ]
            if not stop_members:
                # Fallback to any node member with name
                stop_members = [
                    m for m in rel.get("members", [])
                    if m.get("type") == "node" and m.get("ref") in nodes and (nodes[m["ref"]][2].get("name"))
                ]

            if not stop_members:
                continue

            first_lat, first_lon, _ = nodes[stop_members[0]["ref"]]
            _, state_id = _find_district_state(tree, geoms, meta, first_lon, first_lat)
            if state_id is None:
                continue

            ext_rel_id = f"osm-metro-rel-{rel['id']}"
            line_name = (tags.get("name:en") or tags.get("name") or f"{network_raw} Line").strip()
            line_color = _normalize_color(tags.get("colour"))
            opening_dt = _parse_start_date(tags.get("start_date"))

            ctx.upsert_source_record(ext_rel_id, {"name": line_name, "network": network_raw, "colour": line_color})

            # Upsert Operator
            net_key = network_raw.lower()
            op_code, op_name, op_url = NETWORK_TO_OPERATOR.get(
                net_key,
                (f"METRO-{net_key[:12].upper().replace(' ', '-')}", network_raw, None),
            )
            op = db.query(Operator).filter(Operator.code == op_code).first()
            if not op:
                op = Operator(
                    code=op_code,
                    name_en=op_name,
                    mode_id=metro_mode.id,
                    operator_type="Metro Corp",
                    state_id=state_id,
                    official_url=op_url,
                    reporting_level="city",
                    source_id=src.id,
                )
                db.add(op)
                db.flush()

            # Group outbound/inbound by base line name (strip arrow/parentheses if present) or one Service per relation
            svc = db.query(Service).filter(Service.source_id == src.id, Service.external_service_id == ext_rel_id).first()
            if not svc:
                svc = Service(
                    operator_id=op.id,
                    mode_id=metro_mode.id,
                    external_service_id=ext_rel_id,
                    service_code=tags.get("ref") or ext_rel_id,
                    name_en=line_name[:255],
                    service_type="Metro",
                    line_color=line_color,
                    opening_date=opening_dt,
                    source_id=src.id,
                    last_verified_at=None,
                )
                db.add(svc)
                db.flush()

                sdir = ServiceDirection(
                    service_id=svc.id,
                    direction_code="outbound",
                    headsign_en=(tags.get("to") or line_name)[:255],
                )
                db.add(sdir)
                db.flush()

                route = Route(
                    service_direction_id=sdir.id,
                    external_route_id=f"{ext_rel_id}-OUT",
                    name_en=line_name[:255],
                    evidence_type="operator_published",
                    source_id=src.id,
                    last_verified_at=None,
                )
                db.add(route)
                db.flush()

                coords = _build_line_coords(rel, ways, coord_nodes)
                if len(coords) >= 2:
                    shp = LineString(coords).simplify(0.0002, preserve_topology=True)
                    wkt = shp.wkt
                    db.add(
                        RouteShape(
                            route_id=route.id,
                            geom=wkt,
                            evidence_type="operator_published",
                            source_id=src.id,
                        )
                    )

                # Ordered stops
                seq = 0
                seen_fac_on_route: set[int] = set()
                for m in stop_members:
                    lat, lon, st_tags = nodes[m["ref"]]
                    st_name = (st_tags.get("name:en") or st_tags.get("name") or "").strip()
                    if not st_name:
                        continue
                    dist_id, st_state_id = _find_district_state(tree, geoms, meta, lon, lat)
                    if st_state_id is None:
                        continue

                    # Match existing OSM metro station by proximity/name or create
                    fac = (
                        db.query(Facility)
                        .filter(
                            Facility.mode_id == metro_mode.id,
                            Facility.is_active == True,  # noqa: E712
                            Facility.lat.between(lat - 0.003, lat + 0.003),
                            Facility.lon.between(lon - 0.003, lon + 0.003),
                        )
                        .first()
                    )
                    if not fac:
                        fac = Facility(
                            mode_id=metro_mode.id,
                            facility_type_id=ft_stn.id,
                            source_id=src.id,
                            external_source_id=f"osm-metro-n-{m['ref']}",
                            name_en=st_name[:255],
                            name_local=(st_tags.get("name:hi") or st_tags.get("name:mr") or st_tags.get("name:kn") or st_tags.get("name:ta") or st_tags.get("name:ml"))[:255]
                            if (st_tags.get("name:hi") or st_tags.get("name:mr") or st_tags.get("name:kn") or st_tags.get("name:ta") or st_tags.get("name:ml"))
                            else None,
                            code=st_tags.get("ref")[:32] if st_tags.get("ref") else None,
                            state_id=st_state_id,
                            district_id=dist_id,
                            lat=lat,
                            lon=lon,
                            geom=f"POINT({lon} {lat})",
                            source_presence_status="present_in_source",
                            data_quality_status="valid",
                            operational_status="operational",
                            verification_status="unverified",
                        )
                        db.add(fac)
                        db.flush()

                    if fac.id in seen_fac_on_route:
                        continue
                    seen_fac_on_route.add(fac.id)
                    seq += 1
                    db.add(
                        OrderedStop(
                            route_id=route.id,
                            facility_id=fac.id,
                            stop_sequence=seq,
                            stop_name_en=fac.name_en,
                            stop_name_local=fac.name_local,
                            source_id=src.id,
                        )
                    )
                    station_line_counts.setdefault(fac.id, set()).add(svc.id)

                lines_imported += 1

        # Mark true interchange stations (shared by 2+ metro lines)
        for fac_id, svc_ids in station_line_counts.items():
            if len(svc_ids) >= 2:
                f = db.query(Facility).filter(Facility.id == fac_id).first()
                if f:
                    f.is_interchange = True
                    f.facility_type_id = ft_int.id

        summary = ctx.complete(report_dir)
        summary["lines_imported"] = lines_imported
        return summary
