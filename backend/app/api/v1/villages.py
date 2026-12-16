from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    DataSource,
    District,
    Facility,
    FacilityAccessPath,
    FacilityType,
    Operator,
    OrderedStop,
    Route,
    Service,
    ServiceCalendar,
    ServiceDirection,
    State,
    Subdistrict,
    Timetable,
    TransportMode,
    Village,
)
from app.services.geo_utils import haversine_km
from app.services.same_day_return import evaluate_same_day_return

router = APIRouter(prefix="/villages", tags=["Village Profiles"])


@router.get("/{village_id}/transport")
def get_village_transport_profile(village_id: int, db: Session = Depends(get_db)):
    v = db.query(Village).filter(Village.id == village_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Village not found")

    sd = db.query(Subdistrict).filter(Subdistrict.id == v.subdistrict_id).first()
    d = db.query(District).filter(District.id == v.district_id).first()
    st = db.query(State).filter(State.id == v.state_id).first()
    v_src = db.query(DataSource).filter(DataSource.id == v.source_id).first() if v.source_id else None

    modes_map = {m.id: m for m in db.query(TransportMode).all()}
    ft_map = {ft.id: ft for ft in db.query(FacilityType).all()}

    # 1. Board Here: facilities physically located in this village
    local_facs = db.query(Facility).filter(Facility.village_id == v.id).all()
    board_here = []
    local_fac_ids = [f.id for f in local_facs]

    for f in local_facs:
        src = db.query(DataSource).filter(DataSource.id == f.source_id).first()
        ostops = db.query(OrderedStop).filter(OrderedStop.facility_id == f.id).all()
        services_at_stop = []

        for os in ostops:
            route = db.query(Route).filter(Route.id == os.route_id).first()
            sdir = db.query(ServiceDirection).filter(ServiceDirection.id == route.service_direction_id).first() if route else None
            svc = db.query(Service).filter(Service.id == sdir.service_id).first() if sdir else None
            if not svc:
                continue
            op = db.query(Operator).filter(Operator.id == svc.operator_id).first()
            cal = db.query(ServiceCalendar).filter(ServiceCalendar.service_id == svc.id).first()
            tt = db.query(Timetable).filter(Timetable.stop_id == os.id).first()
            svc_src = db.query(DataSource).filter(DataSource.id == svc.source_id).first()

            days = []
            if cal:
                for dn, fl in [("Mon", cal.monday), ("Tue", cal.tuesday), ("Wed", cal.wednesday), ("Thu", cal.thursday), ("Fri", cal.friday), ("Sat", cal.saturday), ("Sun", cal.sunday)]:
                    if fl:
                        days.append(dn)

            services_at_stop.append({
                "service_id": svc.id,
                "service_name": svc.name_en,
                "operator": op.name_en if op else None,
                "direction": sdir.direction_code,
                "destination": sdir.headsign_en,
                "service_days": ", ".join(days) if days else "Unavailable",
                "first_departure": tt.departure_time.strftime("%H:%M") if tt and tt.departure_time else None,
                "last_departure": tt.departure_time.strftime("%H:%M") if tt and tt.departure_time else None,
                "source": svc_src.dataset_name if svc_src else None,
                "reporting_period": svc_src.reporting_period if svc_src else None,
                "last_verified_at": svc.last_verified_at.isoformat() if svc.last_verified_at else None,
            })

        board_here.append({
            "facility_id": f.id,
            "name_en": f.name_en,
            "name_local": f.name_local,
            "mode": modes_map[f.mode_id].code,
            "facility_type": ft_map[f.facility_type_id].name_en,
            "lat": f.lat,
            "lon": f.lon,
            "verification_status": f.verification_status,
            "source": src.dataset_name if src else None,
            "last_verified_at": f.last_verified_at.isoformat() if f.last_verified_at else None,
            "services": services_at_stop,
        })

    # 2. Same-Day Return evaluation
    same_day_return = evaluate_same_day_return(db, local_fac_ids)

    # 3. Verified Interchanges
    interchanges = []
    if local_fac_ids:
        paths = (
            db.query(FacilityAccessPath)
            .filter(
                (FacilityAccessPath.from_facility_id.in_(local_fac_ids))
                | (FacilityAccessPath.to_facility_id.in_(local_fac_ids))
            )
            .filter(FacilityAccessPath.is_verified_interchange == True)  # noqa: E712
            .all()
        )
        for p in paths:
            other_id = p.to_facility_id if p.from_facility_id in local_fac_ids else p.from_facility_id
            other = db.query(Facility).filter(Facility.id == other_id).first()
            if other:
                interchanges.append({
                    "facility_id": other.id,
                    "facility_name": other.name_en,
                    "mode": modes_map[other.mode_id].code,
                    "distance_meters": p.distance_meters,
                    "distance_method": p.distance_method,
                    "evidence_notes": p.evidence_notes,
                })

    return {
        "identity": {
            "id": v.id,
            "lgd_code": v.lgd_code,
            "name_en": v.name_en,
            "name_local": v.name_local,
            "population": v.population,
            "census_year": v.census_year,
            "centroid_lat": v.centroid_lat,
            "centroid_lon": v.centroid_lon,
            "access_status": v.access_status,
            "subdistrict": {"id": sd.id, "name_en": sd.name_en, "name_local": sd.name_local, "unit_type": sd.unit_type} if sd else None,
            "district": {"id": d.id, "name_en": d.name_en, "name_local": d.name_local} if d else None,
            "state": {"id": st.id, "name_en": st.name_en, "name_local": st.name_local} if st else None,
            "source": v_src.dataset_name if v_src else None,
        },
        "board_here": board_here,
        "same_day_return": same_day_return,
        "verified_interchanges": interchanges,
        "interchange_note": (
            "No verified pedestrian interchange paths documented."
            if not interchanges
            else None
        ),
    }


@router.get("/{village_id}/connections")
def get_village_nearest_connections(
    village_id: int,
    radius_km: float = Query(default=40.0, ge=1.0, le=200.0),
    limit: int = Query(default=12, le=30),
    db: Session = Depends(get_db),
):
    """
    Shows nearby facilities across all 5 modes (including across district boundaries).
    Explicitly states distance_method='straight_line' and never presents straight-line proximity as walking.
    """
    v = db.query(Village).filter(Village.id == village_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Village not found")
    if v.centroid_lat is None or v.centroid_lon is None:
        return {"village_id": v.id, "connections": [], "note": "Village coordinates unavailable."}

    deg_lat = radius_km / 111.0
    deg_lon = radius_km / 95.0
    candidates = db.query(Facility).filter(
        Facility.lat.between(v.centroid_lat - deg_lat, v.centroid_lat + deg_lat),
        Facility.lon.between(v.centroid_lon - deg_lon, v.centroid_lon + deg_lon),
    ).all()

    modes_map = {m.id: m for m in db.query(TransportMode).all()}
    districts_map = {d.id: d for d in db.query(District).all()}

    scored = []
    for f in candidates:
        dist_km = haversine_km(v.centroid_lat, v.centroid_lon, f.lat, f.lon)
        if dist_km <= radius_km:
            scored.append((dist_km, f))
    scored.sort(key=lambda x: x[0])

    return {
        "village_id": v.id,
        "village_name": v.name_en,
        "radius_km": radius_km,
        "distance_method_note": "Straight-line (Haversine) distances shown. Do not interpret straight-line proximity as a verified walking or road path.",
        "connections": [
            {
                "facility_id": f.id,
                "facility_name": f.name_en,
                "facility_name_local": f.name_local,
                "mode": modes_map[f.mode_id].code,
                "code": f.code,
                "district_name": districts_map[f.district_id].name_en if f.district_id in districts_map else None,
                "crosses_district_boundary": bool(f.district_id and f.district_id != v.district_id),
                "distance_km": dist_km,
                "distance_method": "straight_line",
                "estimated_travel_time": None,  # Only provided when supported by verified road/schedule data
                "verification_status": f.verification_status,
            }
            for dist_km, f in scored[:limit]
        ],
    }
