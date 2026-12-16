from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    DataSource,
    Facility,
    Operator,
    OrderedStop,
    ReportingPeriod,
    Route,
    RouteShape,
    Service,
    ServiceCalendar,
    ServiceDirection,
    Timetable,
    TransportMode,
)
from app.services.geo_utils import wkt_linestring_to_geojson

router = APIRouter(tags=["Services & Connections"])


@router.get("/services")
def list_services(
    mode: str | None = Query(default=None),
    operator_id: int | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Service)
    modes_map = {m.code: m for m in db.query(TransportMode).all()}
    mode_by_id = {m.id: m for m in modes_map.values()}

    if mode and mode != "all":
        m = modes_map.get(mode.lower())
        if m:
            query = query.filter(Service.mode_id == m.id)
    if operator_id is not None:
        query = query.filter(Service.operator_id == operator_id)
    if q:
        pat = f"%{q.strip()}%"
        query = query.filter(or_(Service.name_en.ilike(pat), Service.service_code.ilike(pat)))

    services = query.order_by(Service.name_en.asc()).limit(limit).all()
    ops = {o.id: o for o in db.query(Operator).all()}
    srcs = {s.id: s for s in db.query(DataSource).all()}

    return {
        "count": len(services),
        "items": [
            {
                "id": s.id,
                "service_code": s.service_code,
                "name_en": s.name_en,
                "name_local": s.name_local,
                "service_type": s.service_type,
                "mode": mode_by_id[s.mode_id].code,
                "operator": {"id": ops[s.operator_id].id, "code": ops[s.operator_id].code, "name_en": ops[s.operator_id].name_en} if s.operator_id in ops else None,
                "source": srcs[s.source_id].dataset_name if s.source_id in srcs else None,
                "last_verified_at": s.last_verified_at.isoformat() if s.last_verified_at else None,
            }
            for s in services
        ],
    }


@router.get("/services/{service_id}")
def get_service_detail(service_id: int, db: Session = Depends(get_db)):
    svc = db.query(Service).filter(Service.id == service_id).first()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")

    mode = db.query(TransportMode).filter(TransportMode.id == svc.mode_id).first()
    op = db.query(Operator).filter(Operator.id == svc.operator_id).first()
    src = db.query(DataSource).filter(DataSource.id == svc.source_id).first()
    rp = db.query(ReportingPeriod).filter(ReportingPeriod.id == svc.reporting_period_id).first() if svc.reporting_period_id else None
    cal = db.query(ServiceCalendar).filter(ServiceCalendar.service_id == svc.id).first()

    directions = []
    for d in db.query(ServiceDirection).filter(ServiceDirection.service_id == svc.id).all():
        route = db.query(Route).filter(Route.service_direction_id == d.id).first()
        stops = []
        if route:
            for st in db.query(OrderedStop).filter(OrderedStop.route_id == route.id).order_by(OrderedStop.stop_sequence.asc()).all():
                fac = db.query(Facility).filter(Facility.id == st.facility_id).first()
                tt = db.query(Timetable).filter(Timetable.stop_id == st.id).first()
                stops.append({
                    "stop_sequence": st.stop_sequence,
                    "facility_id": st.facility_id,
                    "stop_name_en": st.stop_name_en,
                    "stop_name_local": st.stop_name_local,
                    "lat": fac.lat if fac else None,
                    "lon": fac.lon if fac else None,
                    "distance_from_start_km": st.distance_from_start_km,
                    "arrival_time": tt.arrival_time.strftime("%H:%M") if tt and tt.arrival_time else None,
                    "departure_time": tt.departure_time.strftime("%H:%M") if tt and tt.departure_time else None,
                })
        directions.append({
            "direction_id": d.id,
            "direction_code": d.direction_code,
            "headsign_en": d.headsign_en,
            "route_id": route.id if route else None,
            "evidence_type": route.evidence_type if route else "stops_only",
            "stops": stops,
        })

    return {
        "id": svc.id,
        "service_code": svc.service_code,
        "name_en": svc.name_en,
        "name_local": svc.name_local,
        "service_type": svc.service_type,
        "mode": mode.code if mode else None,
        "operator": {"id": op.id, "code": op.code, "name_en": op.name_en, "name_local": op.name_local} if op else None,
        "calendar": {
            "monday": cal.monday, "tuesday": cal.tuesday, "wednesday": cal.wednesday,
            "thursday": cal.thursday, "friday": cal.friday, "saturday": cal.saturday, "sunday": cal.sunday,
        } if cal else None,
        "provenance": {
            "source_code": src.source_code,
            "dataset_name": src.dataset_name,
            "publisher": src.publisher,
            "reporting_period": rp.label if rp else src.reporting_period,
            "last_verified_at": svc.last_verified_at.isoformat() if svc.last_verified_at else None,
        } if src else None,
        "directions": directions,
    }


@router.get("/services/{service_id}/stops")
def get_service_stops(
    service_id: int,
    direction: str = Query(default="outbound"),
    db: Session = Depends(get_db),
):
    detail = get_service_detail(service_id, db)
    for d in detail["directions"]:
        if d["direction_code"] == direction:
            return d
    raise HTTPException(status_code=404, detail=f"Direction '{direction}' not found for service {service_id}")


@router.get("/services/{service_id}/route")
def get_service_route_geojson(
    service_id: int,
    direction: str = Query(default="outbound"),
    db: Session = Depends(get_db),
):
    svc = db.query(Service).filter(Service.id == service_id).first()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    sdir = (
        db.query(ServiceDirection)
        .filter(ServiceDirection.service_id == svc.id, ServiceDirection.direction_code == direction)
        .first()
    )
    if not sdir:
        raise HTTPException(status_code=404, detail=f"Direction '{direction}' not found")
    route = db.query(Route).filter(Route.service_direction_id == sdir.id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    shape = db.query(RouteShape).filter(RouteShape.route_id == route.id).first()
    src = db.query(DataSource).filter(DataSource.id == route.source_id).first()

    geojson = wkt_linestring_to_geojson(shape.geom) if shape else None
    stops = db.query(OrderedStop).filter(OrderedStop.route_id == route.id).order_by(OrderedStop.stop_sequence.asc()).all()
    stop_points = []
    for st in stops:
        fac = db.query(Facility).filter(Facility.id == st.facility_id).first()
        if fac:
            stop_points.append({
                "stop_sequence": st.stop_sequence,
                "facility_id": fac.id,
                "name_en": fac.name_en,
                "lat": fac.lat,
                "lon": fac.lon,
            })

    return {
        "service_id": svc.id,
        "direction_code": direction,
        "headsign_en": sdir.headsign_en,
        "evidence_type": route.evidence_type,
        "evidence_label": {
            "operator_published": "Operator-published route geometry",
            "estimated_road": "Estimated road path (connecting verified boarding stops)",
            "stops_only": "Boarding points verified; route path geometry unavailable",
        }.get(route.evidence_type, route.evidence_type),
        "geometry": geojson,
        "stops": stop_points,
        "source": src.dataset_name if src else None,
        "last_verified_at": route.last_verified_at.isoformat() if route.last_verified_at else None,
    }


@router.get("/connections/find")
def find_connections(
    from_query: str = Query(min_length=2),
    to_query: str = Query(min_length=2),
    db: Session = Depends(get_db),
):
    """
    Finds direct verified connections only when ordered stops AND timetables exist.
    Never fabricates or extrapolates missing timetables.
    """
    from_facs = db.query(Facility).filter(Facility.name_en.ilike(f"%{from_query.strip()}%")).limit(10).all()
    to_facs = db.query(Facility).filter(Facility.name_en.ilike(f"%{to_query.strip()}%")).limit(10).all()

    if not from_facs or not to_facs:
        return {
            "sufficient_data": False,
            "message": "No matching verified transport facilities found for the requested origin or destination.",
            "connections": [],
        }

    from_ids = {f.id for f in from_facs}
    to_ids = {f.id for f in to_facs}

    from_stops = db.query(OrderedStop).filter(OrderedStop.facility_id.in_(from_ids)).all()
    connections = []
    for fs in from_stops:
        ts = (
            db.query(OrderedStop)
            .filter(
                OrderedStop.route_id == fs.route_id,
                OrderedStop.facility_id.in_(to_ids),
                OrderedStop.stop_sequence > fs.stop_sequence,
            )
            .first()
        )
        if not ts:
            continue

        route = db.query(Route).filter(Route.id == fs.route_id).first()
        sdir = db.query(ServiceDirection).filter(ServiceDirection.id == route.service_direction_id).first() if route else None
        svc = db.query(Service).filter(Service.id == sdir.service_id).first() if sdir else None
        op = db.query(Operator).filter(Operator.id == svc.operator_id).first() if svc else None
        src = db.query(DataSource).filter(DataSource.id == svc.source_id).first() if svc else None
        mode = db.query(TransportMode).filter(TransportMode.id == svc.mode_id).first() if svc else None

        ftt = db.query(Timetable).filter(Timetable.stop_id == fs.id).first()
        ttt = db.query(Timetable).filter(Timetable.stop_id == ts.id).first()

        connections.append({
            "service_id": svc.id,
            "service_name": svc.name_en,
            "service_code": svc.service_code,
            "mode": mode.code if mode else None,
            "operator": op.name_en if op else None,
            "direction": sdir.direction_code,
            "from_facility": fs.stop_name_en,
            "to_facility": ts.stop_name_en,
            "departure_time": ftt.departure_time.strftime("%H:%M") if ftt and ftt.departure_time else None,
            "arrival_time": ttt.arrival_time.strftime("%H:%M") if ttt and ttt.arrival_time else None,
            "timetable_available": bool(ftt and ftt.departure_time and ttt and ttt.arrival_time),
            "evidence_type": route.evidence_type if route else "stops_only",
            "source": src.dataset_name if src else None,
        })

    if not connections:
        return {
            "sufficient_data": False,
            "message": "Verified route and timetable data is insufficient to construct a connection between these places.",
            "connections": [],
        }

    return {
        "sufficient_data": True,
        "count": len(connections),
        "connections": connections,
    }
