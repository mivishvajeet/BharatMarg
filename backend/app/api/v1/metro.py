from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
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

METRO_CITY_CENTERS: dict[str, tuple[float, float, float]] = {
    "DMRC": (28.6139, 77.2090, 10.6),
    "NMRC": (28.5355, 77.3910, 11.2),
    "RMGL": (28.4595, 77.0866, 12.0),
    "BMRCL": (12.9716, 77.5946, 11.2),
    "MMRDA": (19.0760, 72.8777, 10.8),
    "CIDCO-M": (19.0330, 73.0297, 11.8),
    "CMRL": (13.0827, 80.2707, 11.2),
    "KMRCL": (22.5726, 88.3639, 11.2),
    "HMRL": (17.3850, 78.4867, 11.2),
    "MAHA-PUNE": (18.5204, 73.8567, 11.5),
    "MAHA-NGP": (21.1458, 79.0882, 11.5),
    "KMRL": (9.9816, 76.2999, 11.5),
    "GMRC-AMD": (23.0225, 72.5714, 11.3),
    "UPMRC-LKO": (26.8467, 80.9462, 11.5),
    "UPMRC-KNU": (26.4499, 80.3319, 11.8),
    "UPMRC-AGR": (27.1767, 78.0081, 12.0),
    "JMRC": (26.9124, 75.7873, 11.8),
    "NCRTC": (28.6692, 77.4538, 10.2),
}


@router.get("/networks")
def list_metro_networks(db: Session = Depends(get_db)):
    metro = db.query(TransportMode).filter(TransportMode.code == "metro").first()
    if not metro:
        return {"count": 0, "items": []}

    ops = db.query(Operator).filter(Operator.mode_id == metro.id).order_by(Operator.name_en.asc()).all()
    items = []
    for op in ops:
        svc_count = db.query(Service).filter(Service.operator_id == op.id, Service.mode_id == metro.id).count()
        if svc_count == 0:
            continue
        lat, lon, zoom = METRO_CITY_CENTERS.get(op.code, (22.5937, 78.9629, 5.0))
        items.append({
            "operator_id": op.id,
            "code": op.code,
            "name_en": op.name_en,
            "line_count": svc_count,
            "center_lat": lat,
            "center_lon": lon,
            "zoom": zoom,
        })
    return {"count": len(items), "items": items}


@router.get("/lines")
def get_metro_lines_geojson(
    operator_code: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    metro = db.query(TransportMode).filter(TransportMode.code == "metro").first()
    if not metro:
        return {"type": "FeatureCollection", "features": []}

    q = db.query(Service).filter(Service.mode_id == metro.id)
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
        features.append({
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "service_id": svc.id,
                "line_name": svc.name_en,
                "color": svc.line_color or "#0F766E",
                "operator_code": op.code if op else None,
                "operator_name": op.name_en if op else None,
                "opening_date": svc.opening_date.isoformat() if svc.opening_date else None,
                "stop_count": stop_count,
            },
        })

    return {"type": "FeatureCollection", "features": features}
