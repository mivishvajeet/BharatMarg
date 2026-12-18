import csv
import json
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import (
    DataSource,
    Facility,
    Operator,
    OrderedStop,
    Route,
    RouteShape,
    Service,
    ServiceDirection,
    TransportMode,
)
from app.services.geo_utils import wkt_linestring_to_geojson

router = APIRouter(prefix="/metro", tags=["Metro"])

METRO_CITY_CENTERS: dict[str, tuple[float, float, float, str, int]] = {
    # code: (lat, lon, zoom, city_name, opening_year)
    "GTFS-DELHI": (28.6139, 77.2090, 10.6, "Delhi NCR", 2002),
    "GTFS-MUMBAI": (19.0760, 72.8777, 10.8, "Mumbai & Navi Mumbai", 2014),
    "GTFS-BENGALURU": (12.9716, 77.5946, 11.2, "Bengaluru", 2011),
    "GTFS-CHENNAI": (13.0827, 80.2707, 11.2, "Chennai", 2015),
    "GTFS-KOLKATA": (22.5726, 88.3639, 11.2, "Kolkata", 1984),
    "GTFS-HYDERABAD": (17.3850, 78.4867, 11.2, "Hyderabad", 2017),
    "GTFS-PUNE": (18.5204, 73.8567, 11.5, "Pune", 2022),
    "GTFS-NAGPUR": (21.1458, 79.0882, 11.5, "Nagpur", 2019),
    "GTFS-KOCHI": (9.9816, 76.2999, 11.5, "Kochi", 2017),
    "GTFS-AHMEDABAD": (23.0225, 72.5714, 11.3, "Ahmedabad & Gandhinagar", 2019),
    "GTFS-LUCKNOW": (26.8467, 80.9462, 11.5, "Lucknow", 2017),
    "GTFS-KANPUR": (26.4499, 80.3319, 11.8, "Kanpur", 2021),
    "GTFS-AGRA": (27.1767, 78.0081, 12.0, "Agra", 2024),
    "GTFS-JAIPUR": (26.9124, 75.7873, 11.8, "Jaipur", 2015),
    "GTFS-MEERUT": (28.9845, 77.7064, 11.5, "Meerut", 2025),
    "GTFS-INDORE": (22.7196, 75.8577, 11.5, "Indore", 2025),
    "GTFS-BHOPAL": (23.2599, 77.4126, 11.5, "Bhopal", 2025),
    "GTFS-PATNA": (25.5941, 85.1376, 11.5, "Patna", 2025),
}


@router.get("/networks")
def list_metro_networks(db: Session = Depends(get_db)):
    metro = db.query(TransportMode).filter(TransportMode.code == "metro").first()
    gtfs_src = db.query(DataSource).filter(DataSource.source_code == "INDIA_GTFS_METRO").first()
    if not metro or not gtfs_src:
        return {"count": 0, "items": []}

    ops = (
        db.query(Operator)
        .filter(Operator.mode_id == metro.id, Operator.source_id == gtfs_src.id)
        .order_by(Operator.name_en.asc())
        .all()
    )
    items = []
    for op in ops:
        svc_count = db.query(Service).filter(Service.operator_id == op.id, Service.source_id == gtfs_src.id).count()
        if svc_count == 0:
            continue
        lat, lon, zoom, city_name, opening_year = METRO_CITY_CENTERS.get(
            op.code, (22.5937, 78.9629, 5.0, op.name_en, 2020)
        )
        items.append({
            "operator_id": op.id,
            "code": op.code,
            "city_name": city_name,
            "name_en": op.name_en,
            "official_url": op.official_url,
            "opening_year": opening_year,
            "line_count": svc_count,
            "center_lat": lat,
            "center_lon": lon,
            "zoom": zoom,
            "status": "operational",
        })
    items.sort(key=lambda x: x["line_count"], reverse=True)
    return {"count": len(items), "items": items}


@router.get("/lines")
def get_metro_lines_geojson(
    operator_code: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    metro = db.query(TransportMode).filter(TransportMode.code == "metro").first()
    gtfs_src = db.query(DataSource).filter(DataSource.source_code == "INDIA_GTFS_METRO").first()
    if not metro or not gtfs_src:
        return {"type": "FeatureCollection", "features": []}

    q = db.query(Service).filter(Service.mode_id == metro.id, Service.source_id == gtfs_src.id)
    if operator_code:
        op = db.query(Operator).filter(Operator.code == operator_code).first()
        if op:
            q = q.filter(Service.operator_id == op.id)

    services = q.all()
    ops_map = {o.id: o for o in db.query(Operator).filter(Operator.mode_id == metro.id).all()}

    features = []
    for svc in services:
        sdir = db.query(ServiceDirection).filter(ServiceDirection.service_id == svc.id).first()
        if not sdir:
            continue
        route = db.query(Route).filter(Route.service_direction_id == sdir.id).first()
        if not route:
            continue
        shape = db.query(RouteShape).filter(RouteShape.route_id == route.id).first()
        geom = wkt_linestring_to_geojson(shape.geom) if shape else None
        if not geom:
            continue
        stop_count = db.query(OrderedStop).filter(OrderedStop.route_id == route.id).count()
        op = ops_map.get(svc.operator_id)
        city_info = METRO_CITY_CENTERS.get(op.code if op else "", (22.5937, 78.9629, 5.0, "", 2020))
        features.append({
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "service_id": svc.id,
                "line_name": svc.name_en,
                "color": svc.line_color or "#0F766E",
                "operator_code": op.code if op else None,
                "operator_name": op.name_en if op else None,
                "city_name": city_info[3],
                "opening_date": svc.opening_date.isoformat() if svc.opening_date else str(city_info[4]),
                "stop_count": stop_count,
                "status": "operational",
            },
        })

    return {"type": "FeatureCollection", "features": features}


@router.get("/route-explorer")
def explore_metro_route(
    from_station_id: int = Query(...),
    to_station_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """Finds direct or 1-interchange metro paths between two stations using verified OrderedStop records."""
    if from_station_id == to_station_id:
        raise HTTPException(status_code=400, detail="Origin and destination stations must differ")

    gtfs_src = db.query(DataSource).filter(DataSource.source_code == "INDIA_GTFS_METRO").first()
    if not gtfs_src:
        return {"found": False, "legs": [], "message": "GTFS metro dataset not loaded"}

    # Build route -> ordered station ids map for GTFS metro routes
    routes = db.query(Route).filter(Route.source_id == gtfs_src.id).all()
    route_stops: dict[int, list[OrderedStop]] = {}
    station_routes: dict[int, list[int]] = {}
    for r in routes:
        sts = db.query(OrderedStop).filter(OrderedStop.route_id == r.id).order_by(OrderedStop.stop_sequence.asc()).all()
        if not sts:
            continue
        route_stops[r.id] = sts
        for s in sts:
            station_routes.setdefault(s.facility_id, []).append(r.id)

    def _service_info(route_id: int) -> dict:
        r = db.query(Route).filter(Route.id == route_id).first()
        sd = db.query(ServiceDirection).filter(ServiceDirection.id == r.service_direction_id).first()
        svc = db.query(Service).filter(Service.id == sd.service_id).first()
        return {"service_id": svc.id, "line_name": svc.name_en, "color": svc.line_color or "#0F766E"}

    # 1. Check direct routes
    from_rids = set(station_routes.get(from_station_id, []))
    to_rids = set(station_routes.get(to_station_id, []))
    for rid in from_rids & to_rids:
        sts = route_stops[rid]
        idx_map = {s.facility_id: i for i, s in enumerate(sts)}
        i1, i2 = idx_map[from_station_id], idx_map[to_station_id]
        if i1 < i2:
            seg = sts[i1 : i2 + 1]
            info = _service_info(rid)
            return {
                "found": True,
                "interchanges": 0,
                "legs": [{
                    **info,
                    "stops": [{"facility_id": s.facility_id, "name_en": s.stop_name_en} for s in seg],
                }],
            }

    # 2. Check 1-interchange paths (matching station name or same facility_id)
    for r1 in from_rids:
        sts1 = route_stops[r1]
        idx1 = next(i for i, s in enumerate(sts1) if s.facility_id == from_station_id)
        for j1, mid in enumerate(sts1):
            if j1 <= idx1:
                continue
            for r2 in to_rids:
                if r2 == r1:
                    continue
                sts2 = route_stops[r2]
                # Match by facility_id or exact station name (different line platforms)
                match_idx2 = next(
                    (k for k, s in enumerate(sts2) if s.facility_id == mid.facility_id or s.stop_name_en.lower() == mid.stop_name_en.lower()),
                    None,
                )
                end_idx2 = next((k for k, s in enumerate(sts2) if s.facility_id == to_station_id), None)
                if match_idx2 is not None and end_idx2 is not None and match_idx2 < end_idx2:
                    return {
                        "found": True,
                        "interchanges": 1,
                        "interchange_station": mid.stop_name_en,
                        "legs": [
                            {
                                **_service_info(r1),
                                "stops": [{"facility_id": s.facility_id, "name_en": s.stop_name_en} for s in sts1[idx1 : j1 + 1]],
                            },
                            {
                                **_service_info(r2),
                                "stops": [{"facility_id": s.facility_id, "name_en": s.stop_name_en} for s in sts2[match_idx2 : end_idx2 + 1]],
                            },
                        ],
                    }

    return {
        "found": False,
        "legs": [],
        "message": "No verified direct or 1-interchange metro path found between these stations.",
    }



def _read_metro_evidence_csv(filename: str) -> list[dict]:
    path = Path(settings.DATA_DIR) / "sources" / filename
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _optional_number(value: str | None, cast):
    if value is None or not value.strip():
        return None
    try:
        return cast(value)
    except (TypeError, ValueError):
        return None


@router.get("/expansion")
def get_metro_expansion_evidence():
    """Return sourced future corridor records; this endpoint does not imply geometry is map-ready."""
    items = _read_metro_evidence_csv("metro_future_corridors.csv")
    for item in items:
        item["length_km"] = _optional_number(item.get("length_km"), float)
        item["stations_count"] = _optional_number(item.get("stations_count"), int)
        item["source_date"] = item.get("source_date") or None
    return {
        "count": len(items),
        "geometry_ready_count": sum(1 for item in items if item.get("geometry_status") == "verified"),
        "items": items,
    }


@router.get("/rolling-stock")
def get_metro_rolling_stock_evidence():
    """Return fleet supplier and manufacturing evidence, preserving unknown values."""
    items = _read_metro_evidence_csv("metro_rolling_stock.csv")
    for item in items:
        item["trainsets"] = _optional_number(item.get("trainsets"), int)
        item["coaches"] = _optional_number(item.get("coaches"), int)
        item["source_date"] = item.get("source_date") or None
    return {"count": len(items), "items": items}


@router.get("/manufacturing-facilities")
def get_metro_manufacturing_facilities():
    items = _read_metro_evidence_csv("metro_manufacturing_facilities.csv")
    return {"count": len(items), "items": items}


@router.get("/engineering-centres")
def get_metro_engineering_centres():
    items = _read_metro_evidence_csv("metro_engineering_centres.csv")
    return {"count": len(items), "items": items}


@router.get("/station-evidence")
def get_metro_station_evidence():
    items = _read_metro_evidence_csv("metro_station_source_evidence.csv")
    for item in items:
        item["station_order"] = _optional_number(item.get("station_order"), int)
    return {"count": len(items), "items": items}


@router.get("/technology-partnerships")
def get_metro_technology_partnerships():
    items = _read_metro_evidence_csv("metro_technology_partnerships.csv")
    return {"count": len(items), "items": items}


@router.get("/expansion/geometry")
def get_metro_expansion_geometry():
    """Serve only manually promoted, validated geometry; staging KML is never exposed."""
    path = Path(settings.DATA_DIR) / "processed" / "metro" / "future_alignments.geojson"
    if not path.exists():
        return {
            "type": "FeatureCollection",
            "features": [],
            "geometry_ready": False,
            "message": "No future corridor geometry has passed the verification and promotion gate yet.",
        }
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("type") != "FeatureCollection" or not isinstance(payload.get("features"), list):
        raise HTTPException(status_code=500, detail="Published metro alignment GeoJSON is invalid")
    return {**payload, "geometry_ready": True}

_RAIL_CORRIDORS_CACHE: dict | None = None


@router.get("/railway-corridors")
def get_railway_junction_corridors(db: Session = Depends(get_db)):
    """
    Returns simplified Indian Railways trunk route geometries from DataMeet trains.json
    (cached in memory) for the optional Railway overlay layer.
    """
    global _RAIL_CORRIDORS_CACHE
    if _RAIL_CORRIDORS_CACHE is not None:
        return _RAIL_CORRIDORS_CACHE

    trunk_path = Path(settings.DATA_DIR) / "processed" / "rail" / "rail_tracks_trunk.geojson"
    if trunk_path.exists():
        _RAIL_CORRIDORS_CACHE = json.loads(trunk_path.read_text(encoding="utf-8"))
        return _RAIL_CORRIDORS_CACHE

    from shapely.geometry import shape
    trains_path = Path(settings.DATA_DIR) / "sources" / "datameet_trains.json"
    if trains_path.exists():
        raw = json.loads(trains_path.read_text(encoding="utf-8"))
        features = []
        for feat in raw.get("features", [])[:160]:
            geom = feat.get("geometry")
            props = feat.get("properties") or {}
            if not geom or geom.get("type") not in {"LineString", "MultiLineString"}:
                continue
            shp = shape(geom).simplify(0.02, preserve_topology=True)
            features.append({
                "type": "Feature",
                "geometry": shp.__geo_interface__,
                "properties": {
                    "number": props.get("number"),
                    "name": props.get("name"),
                    "zone": props.get("zone"),
                    "mode": "rail",
                },
            })
        _RAIL_CORRIDORS_CACHE = {"type": "FeatureCollection", "features": features}
        return _RAIL_CORRIDORS_CACHE

    rail = db.query(TransportMode).filter(TransportMode.code == "rail").first()
    if not rail:
        return {"type": "FeatureCollection", "features": []}

    junctions = (
        db.query(Facility)
        .filter(
            Facility.mode_id == rail.id,
            Facility.is_active == True,  # noqa: E712
            Facility.station_category == "Junction",
        )
        .limit(450)
        .all()
    )
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [j.lon, j.lat]},
                "properties": {
                    "id": j.id,
                    "name_en": j.name_en,
                    "code": j.code,
                    "zone": j.railway_zone,
                    "mode": "rail",
                },
            }
            for j in junctions
        ],
    }


@router.get("/coverage")
def get_metro_coverage_report():
    """Returns per-system Indian Metro GTFS & official PIB March 2026 coverage summary."""
    rep_path = Path(settings.DATA_DIR) / "reports" / "metro_coverage_report.json"
    gtfs_report = json.loads(rep_path.read_text(encoding="utf-8")) if rep_path.exists() else {"systems": []}
    return {
        "official_national_benchmark": {
            "source": "PIB — Metro Rail: A Catalyst for Sustainable Urban Growth and Financial Resilience (March 15, 2026)",
            "operational_network_km": 1095,
            "operational_cities": 26,
            "fy_2025_26_budget_crore": 29550,
            "sanctioned_projects_since_2014": 38,
            "sanctioned_km_since_2014": 1051,
        },
        "gtfs_coverage": gtfs_report,
    }
