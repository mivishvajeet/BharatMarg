import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import HighwaySegment, HighwayStatusRecord, State, TollPlaza
from app.services.geo_utils import geometry_to_geojson

router = APIRouter(prefix="/highways", tags=["Highways & Toll Infrastructure"])


@router.get("/segments")
def list_highway_segments(
    highway_type: str | None = Query(default=None, pattern="^(NH|SH|EXPRESSWAY)$"),
    state_id: int | None = Query(default=None),
    state_name: str | None = Query(default=None),
    status: str | None = Query(default=None),
    bbox: str | None = Query(default=None, description="minLon,minLat,maxLon,maxLat"),
    limit: int = Query(default=500, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    q = db.query(HighwaySegment)
    if highway_type:
        q = q.filter(HighwaySegment.highway_type == highway_type)
    if state_id is not None:
        q = q.filter(HighwaySegment.state_id == state_id)
    if state_name:
        q = q.filter(HighwaySegment.state_name.ilike(f"%{state_name.strip()}%"))
    if status:
        q = q.filter(HighwaySegment.status == status)
    if bbox:
        try:
            min_lon, min_lat, max_lon, max_lat = [float(v) for v in bbox.split(",")]
            if min_lon > max_lon or min_lat > max_lat:
                raise ValueError
        except ValueError:
            raise HTTPException(status_code=400, detail="bbox must be minLon,minLat,maxLon,maxLat")
        if db.get_bind().dialect.name == "postgresql":
            from sqlalchemy import text
            q = q.filter(text("ST_Intersects(geometry, ST_MakeEnvelope(:min_lon,:min_lat,:max_lon,:max_lat,4326))")).params(
                min_lon=min_lon, min_lat=min_lat, max_lon=max_lon, max_lat=max_lat
            )
    total = q.count()
    rows = q.order_by(HighwaySegment.highway_code, HighwaySegment.id).offset(offset).limit(limit).all()
    items = []
    for row in rows:
        geometry = geometry_to_geojson(row.geometry)
        items.append({
            "id": row.id, "external_id": row.external_id,
            "highway_type": row.highway_type, "highway_code": row.highway_code,
            "old_highway_code": row.old_highway_code, "name": row.name,
            "state_id": row.state_id, "state_name": row.state_name,
            "length_km": row.length_km, "status": row.status, "agency": row.agency,
            "as_of_date": row.as_of_date.isoformat() if row.as_of_date else None,
            "geometry": geometry,
        })
    return {"total": total, "returned": len(items), "offset": offset, "limit": limit, "items": items}


@router.get("/status")
def list_highway_status(
    state_name: str | None = Query(default=None),
    highway_code: str | None = Query(default=None),
    status: str | None = Query(default=None),
    limit: int = Query(default=500, ge=1, le=2000),
    db: Session = Depends(get_db),
):
    q = db.query(HighwayStatusRecord)
    if state_name:
        q = q.filter(HighwayStatusRecord.state_name.ilike(f"%{state_name.strip()}%"))
    if highway_code:
        q = q.filter(HighwayStatusRecord.highway_code == highway_code.strip().upper())
    if status:
        q = q.filter(HighwayStatusRecord.status == status)
    rows = q.order_by(HighwayStatusRecord.state_name, HighwayStatusRecord.highway_code).limit(limit).all()
    return {"count": len(rows), "items": [{
        "id": r.id, "highway_code": r.highway_code, "state_name": r.state_name,
        "project_name": r.project_name, "status": r.status, "length_km": r.length_km,
        "agency": r.agency, "as_of_date": r.as_of_date.isoformat() if r.as_of_date else None,
        "notes": r.notes,
    } for r in rows]}


@router.get("/toll-plazas")
def list_toll_plazas(
    state_name: str | None = Query(default=None),
    highway_code: str | None = Query(default=None),
    bbox: str | None = Query(default=None, description="minLon,minLat,maxLon,maxLat"),
    limit: int = Query(default=500, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    q = db.query(TollPlaza)
    if state_name:
        q = q.filter(TollPlaza.state_name.ilike(f"%{state_name.strip()}%"))
    if highway_code:
        q = q.filter(TollPlaza.highway_code == highway_code.strip().upper())
    if bbox:
        try:
            min_lon, min_lat, max_lon, max_lat = [float(v) for v in bbox.split(",")]
            if min_lon > max_lon or min_lat > max_lat:
                raise ValueError
        except ValueError:
            raise HTTPException(status_code=400, detail="bbox must be minLon,minLat,maxLon,maxLat")
        q = q.filter(TollPlaza.lon.between(min_lon, max_lon), TollPlaza.lat.between(min_lat, max_lat))
    total = q.count()
    rows = q.order_by(TollPlaza.state_name, TollPlaza.plaza_name).offset(offset).limit(limit).all()
    return {"total": total, "returned": len(rows), "items": [{
        "id": r.id, "plaza_name": r.plaza_name, "highway_code": r.highway_code,
        "state_name": r.state_name, "stretch_name": r.stretch_name,
        "lat": r.lat, "lon": r.lon, "is_etc_live": r.is_etc_live,
        "fee_rates": json.loads(r.fee_rates_json) if r.fee_rates_json else None,
        "as_of_date": r.as_of_date.isoformat() if r.as_of_date else None,
        "match_method": r.match_method, "match_confidence": r.match_confidence,
    } for r in rows]}


@router.get("/summary")
def get_highway_summary(db: Session = Depends(get_db)):
    state_count = db.query(State).filter(State.is_active == True).count()  # noqa: E712
    return {
        "states_and_uts": state_count,
        "segments_loaded": db.query(HighwaySegment).count(),
        "status_records_loaded": db.query(HighwayStatusRecord).count(),
        "toll_plazas_loaded": db.query(TollPlaza).count(),
        "data_status": "schema_ready_no_national_ingestion",
        "note": "Counts represent records loaded into this database, not official national totals.",
    }
