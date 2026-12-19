from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    DataSource,
    District,
    Facility,
    FacilityAccessPath,
    FacilityType,
    OrderedStop,
    Route,
    Service,
    ServiceDirection,
    State,
    TransportMode,
)
from app.services.geo_utils import haversine_km

router = APIRouter(prefix="/facilities", tags=["Facilities"])


@router.get("")
def list_facilities(
    mode: str | None = Query(default=None, description="bus | rail | metro | air | water"),
    state_id: int | None = Query(default=None),
    district_id: int | None = Query(default=None),
    subdistrict_id: int | None = Query(default=None),
    bbox: str | None = Query(default=None, description="minLon,minLat,maxLon,maxLat"),
    zoom: float = Query(default=5.0, ge=1.0, le=20.0),
    limit: int = Query(default=300, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Viewport-filtered facility endpoint.
    Progressive detail rendering: at national zoom (< 6.5) without a mode/state filter,
    prioritizes major hubs/junctions/airports/terminals rather than sending all 8,900+ stations.
    """
    q = db.query(Facility).filter(Facility.is_active == True)  # noqa: E712
    modes_map = {m.code: m for m in db.query(TransportMode).all()}
    mode_by_id = {m.id: m for m in modes_map.values()}
    ft_by_id = {ft.id: ft for ft in db.query(FacilityType).all()}

    if mode and mode != "all":
        m = modes_map.get(mode.lower())
        if not m:
            raise HTTPException(status_code=400, detail=f"Unknown transport mode '{mode}'")
        q = q.filter(Facility.mode_id == m.id)
        # Prefer deduplicated GTFS Metro stations when INDIA_GTFS_METRO is present
        if mode.lower() == "metro":
            gtfs_src = db.query(DataSource).filter(DataSource.source_code == "INDIA_GTFS_METRO").first()
            if gtfs_src:
                q = q.filter(Facility.source_id == gtfs_src.id)

    if state_id is not None:
        q = q.filter(Facility.state_id == state_id)
    if district_id is not None:
        q = q.filter(Facility.district_id == district_id)
    if subdistrict_id is not None:
        q = q.filter(Facility.subdistrict_id == subdistrict_id)

    if bbox:
        try:
            min_lon, min_lat, max_lon, max_lat = [float(x) for x in bbox.split(",")]
            q = q.filter(
                Facility.lon >= min_lon,
                Facility.lon <= max_lon,
                Facility.lat >= min_lat,
                Facility.lat <= max_lat,
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid bbox format. Expected minLon,minLat,maxLon,maxLat")

    # Progressive zoom filtering: at low zoom, surface hubs/terminals/airports/interchanges first
    if zoom < 6.5 and not district_id and not subdistrict_id and (not mode or mode == "all"):
        major_ft_ids = [
            ft.id for ft in ft_by_id.values()
            if ft.category in {"hub", "terminal", "airport", "jetty"}
        ]
        if major_ft_ids:
            q = q.filter(Facility.facility_type_id.in_(major_ft_ids))

    total = q.count()
    # Prioritize terminals/depots/hubs before smaller stands when viewport is truncated
    if mode and mode.lower() == "bus" and zoom < 9.0:
        hub_ft_ids = [
            ft.id for ft in ft_by_id.values()
            if ft.code in {"bus_terminal", "bus_depot"}
        ]
        if hub_ft_ids:
            from sqlalchemy import case
            priority = case((Facility.facility_type_id.in_(hub_ft_ids), 0), else_=1)
            rows = q.order_by(priority.asc(), Facility.is_interchange.desc(), Facility.id.asc()).offset(offset).limit(limit).all()
        else:
            rows = q.order_by(Facility.is_interchange.desc(), Facility.id.asc()).offset(offset).limit(limit).all()
    else:
        rows = q.order_by(Facility.is_interchange.desc(), Facility.id.asc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "returned": len(rows),
        "truncated": total > len(rows),
        "zoom": zoom,
        "items": [
            {
                "id": f.id,
                "mode": mode_by_id[f.mode_id].code,
                "facility_type": ft_by_id[f.facility_type_id].code,
                "facility_type_name": ft_by_id[f.facility_type_id].name_en,
                "category": ft_by_id[f.facility_type_id].category,
                "name_en": f.name_en,
                "name_local": f.name_local,
                "code": f.code,
                "lat": f.lat,
                "lon": f.lon,
                "state_id": f.state_id,
                "district_id": f.district_id,
                "village_id": f.village_id,
                "is_interchange": f.is_interchange,
                "verification_status": f.verification_status,
                "last_verified_at": f.last_verified_at.isoformat() if f.last_verified_at else None,
            }
            for f in rows
        ],
    }


@router.get("/nearby")
def nearby_facilities(
    lat: float = Query(...),
    lon: float = Query(...),
    radius_km: float = Query(default=25.0, ge=0.5, le=200.0),
    mode: str | None = Query(default=None),
    limit: int = Query(default=15, le=50),
    db: Session = Depends(get_db),
):
    """
    Finds nearby facilities using bounding-box prefilter + Haversine straight-line distance.
    Explicitly labels distance_method='straight_line' (never represented as verified walking).
    """
    deg_lat = radius_km / 111.0
    deg_lon = radius_km / 95.0
    q = db.query(Facility).filter(
        Facility.is_active == True,  # noqa: E712
        Facility.lat.between(lat - deg_lat, lat + deg_lat),
        Facility.lon.between(lon - deg_lon, lon + deg_lon),
    )
    modes_map = {m.code: m for m in db.query(TransportMode).all()}
    mode_by_id = {m.id: m for m in modes_map.values()}
    ft_by_id = {ft.id: ft for ft in db.query(FacilityType).all()}

    if mode and mode != "all":
        m = modes_map.get(mode.lower())
        if m:
            q = q.filter(Facility.mode_id == m.id)

    candidates = q.all()
    scored = []
    for f in candidates:
        dist = haversine_km(lat, lon, f.lat, f.lon)
        if dist <= radius_km:
            scored.append((dist, f))

    scored.sort(key=lambda x: x[0])
    return {
        "origin": {"lat": lat, "lon": lon},
        "radius_km": radius_km,
        "distance_method_note": "Distances below are straight-line (Haversine) unless explicitly noted as verified walking or road distance.",
        "items": [
            {
                "id": f.id,
                "mode": mode_by_id[f.mode_id].code,
                "facility_type": ft_by_id[f.facility_type_id].name_en,
                "name_en": f.name_en,
                "name_local": f.name_local,
                "code": f.code,
                "lat": f.lat,
                "lon": f.lon,
                "district_id": f.district_id,
                "state_id": f.state_id,
                "distance_km": dist,
                "distance_method": "straight_line",
                "verification_status": f.verification_status,
            }
            for dist, f in scored[:limit]
        ],
    }


@router.get("/{facility_id}")
def get_facility_detail(facility_id: int, db: Session = Depends(get_db)):
    f = db.query(Facility).filter(Facility.id == facility_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Facility not found")

    mode = db.query(TransportMode).filter(TransportMode.id == f.mode_id).first()
    ft = db.query(FacilityType).filter(FacilityType.id == f.facility_type_id).first()
    src = db.query(DataSource).filter(DataSource.id == f.source_id).first()
    st = db.query(State).filter(State.id == f.state_id).first() if f.state_id else None
    dist = db.query(District).filter(District.id == f.district_id).first() if f.district_id else None

    # Verified interchanges (only where FacilityAccessPath has evidence)
    paths = (
        db.query(FacilityAccessPath)
        .filter((FacilityAccessPath.from_facility_id == f.id) | (FacilityAccessPath.to_facility_id == f.id))
        .all()
    )
    interchanges = []
    for p in paths:
        other_id = p.to_facility_id if p.from_facility_id == f.id else p.from_facility_id
        other = db.query(Facility).filter(Facility.id == other_id).first()
        if other:
            other_mode = db.query(TransportMode).filter(TransportMode.id == other.mode_id).first()
            interchanges.append({
                "facility_id": other.id,
                "facility_name": other.name_en,
                "mode": other_mode.code if other_mode else None,
                "access_type": p.access_type,
                "distance_meters": p.distance_meters,
                "distance_method": p.distance_method,
                "is_verified_interchange": p.is_verified_interchange,
                "evidence_notes": p.evidence_notes,
            })

    # Services stopping here
    ostops = db.query(OrderedStop).filter(OrderedStop.facility_id == f.id).all()
    services_list = []
    seen_svc_ids = set()
    for os in ostops:
        route = db.query(Route).filter(Route.id == os.route_id).first()
        sdir = db.query(ServiceDirection).filter(ServiceDirection.id == route.service_direction_id).first() if route else None
        svc = db.query(Service).filter(Service.id == sdir.service_id).first() if sdir else None
        if svc and svc.id not in seen_svc_ids:
            seen_svc_ids.add(svc.id)
            services_list.append({
                "service_id": svc.id,
                "service_code": svc.service_code,
                "name_en": svc.name_en,
                "name_local": svc.name_local,
                "service_type": svc.service_type,
            })

    return {
        "id": f.id,
        "mode": mode.code if mode else None,
        "facility_type": ft.code if ft else None,
        "facility_type_name": ft.name_en if ft else None,
        "name_en": f.name_en,
        "name_local": f.name_local,
        "code": f.code,
        "lat": f.lat,
        "lon": f.lon,
        "state": {"id": st.id, "name_en": st.name_en} if st else None,
        "district": {"id": dist.id, "name_en": dist.name_en} if dist else None,
        "station_category": f.station_category,
        "railway_zone": f.railway_zone,
        "railway_division": f.railway_division,
        "address": f.address,
        "is_interchange": f.is_interchange,
        "verification_status": f.verification_status,
        "last_verified_at": f.last_verified_at.isoformat() if f.last_verified_at else None,
        "provenance": {
            "source_code": src.source_code,
            "dataset_name": src.dataset_name,
            "publisher": src.publisher,
            "official_url": src.official_url,
            "reporting_period": src.reporting_period,
            "external_source_id": f.external_source_id,
        } if src else None,
        "verified_interchanges": interchanges,
        "services": services_list,
    }
