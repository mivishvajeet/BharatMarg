import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.geo_utils import geometry_to_geojson
from app.models import (
    AdministrativeBoundary,
    CoverageAssessment,
    District,
    ReportingPeriod,
    State,
    Subdistrict,
    TransportMode,
    Village,
)

router = APIRouter(prefix="/districts", tags=["District Analysis"])


@router.get("/{district_id}/access")
def get_district_access(
    district_id: int,
    status_filter: str | None = Query(default=None, description="confirmed_service | confirmed_gap | awaiting_verification | data_unavailable"),
    db: Session = Depends(get_db),
):
    d = db.query(District).filter(District.id == district_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="District not found")
    st = db.query(State).filter(State.id == d.state_id).first()
    bnd = (
        db.query(AdministrativeBoundary)
        .filter(AdministrativeBoundary.entity_type == "district", AdministrativeBoundary.entity_id == d.id)
        .first()
    )
    bus_mode = db.query(TransportMode).filter(TransportMode.code == "bus").first()
    cov = (
        db.query(CoverageAssessment)
        .filter(
            CoverageAssessment.geographic_level == "district",
            CoverageAssessment.geographic_entity_id == d.id,
            CoverageAssessment.mode_id == bus_mode.id if bus_mode else True,
        )
        .first()
    )
    rp = db.query(ReportingPeriod).filter(ReportingPeriod.id == cov.reporting_period_id).first() if cov and cov.reporting_period_id else None

    vq = db.query(Village).filter(Village.district_id == d.id)
    if status_filter:
        vq = vq.filter(Village.access_status == status_filter)
    villages = vq.order_by(Village.name_en.asc()).all()
    subdistricts = {sd.id: sd for sd in db.query(Subdistrict).filter(Subdistrict.district_id == d.id).all()}

    all_villages = db.query(Village).filter(Village.district_id == d.id).all()
    summary = {
        "total_villages": len(all_villages),
        "confirmed_service": sum(1 for v in all_villages if v.access_status == "confirmed_service"),
        "confirmed_gap": sum(1 for v in all_villages if v.access_status == "confirmed_gap"),
        "awaiting_verification": sum(1 for v in all_villages if v.access_status == "awaiting_verification"),
        "data_unavailable": sum(1 for v in all_villages if v.access_status == "data_unavailable"),
    }

    return {
        "district": {
            "id": d.id,
            "lgd_code": d.lgd_code,
            "name_en": d.name_en,
            "name_local": d.name_local,
            "state": {"id": st.id, "name_en": st.name_en, "name_local": st.name_local} if st else None,
            "centroid_lat": d.centroid_lat,
            "centroid_lon": d.centroid_lon,
        },
        "summary": summary,
        "methodology": {
            "mode": "Bus",
            "reporting_period": rp.label if rp else "FY 2023-24",
            "service_definition": cov.service_definition_text if cov and cov.service_definition_text else "Documented passenger boarding point with an operating service.",
            "evidence_requirement": "Attributable official or verified dataset source.",
            "verification_date": cov.last_verified_at.isoformat() if cov and cov.last_verified_at else "2026-12-16",
            "comparability_note": "Districts are comparable only when reporting periods, definitions, and LGD village import coverage match.",
            "notes": cov.notes if cov else "Village census import for this district is pending.",
        },
        "boundary_geojson": geometry_to_geojson(bnd.simplified_geom or bnd.geom) if bnd else None,
        "villages": [
            {
                "id": v.id,
                "lgd_code": v.lgd_code,
                "name_en": v.name_en,
                "name_local": v.name_local,
                "subdistrict_name": subdistricts[v.subdistrict_id].name_en if v.subdistrict_id in subdistricts else None,
                "population": v.population,
                "centroid_lat": v.centroid_lat,
                "centroid_lon": v.centroid_lon,
                "access_status": v.access_status,
            }
            for v in villages
        ],
    }


@router.get("/{district_id}/coverage")
def get_district_coverage(district_id: int, db: Session = Depends(get_db)):
    d = db.query(District).filter(District.id == district_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="District not found")
    modes = {m.id: m for m in db.query(TransportMode).all()}
    rows = (
        db.query(CoverageAssessment)
        .filter(CoverageAssessment.geographic_level == "district", CoverageAssessment.geographic_entity_id == d.id)
        .all()
    )
    return {
        "district_id": d.id,
        "district_name": d.name_en,
        "assessments": [
            {
                "mode": modes[r.mode_id].code if r.mode_id in modes else None,
                "facility_locations_status": r.facility_locations_status,
                "route_paths_status": r.route_paths_status,
                "timetables_status": r.timetables_status,
                "operational_stats_status": r.operational_stats_status,
                "last_verified_at": r.last_verified_at.isoformat() if r.last_verified_at else None,
                "notes": r.notes,
            }
            for r in rows
        ],
    }


@router.get("/{district_id}/villages/export")
def export_district_villages_csv(district_id: int, db: Session = Depends(get_db)):
    d = db.query(District).filter(District.id == district_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="District not found")
    st = db.query(State).filter(State.id == d.state_id).first()
    subdistricts = {sd.id: sd for sd in db.query(Subdistrict).filter(Subdistrict.district_id == d.id).all()}
    villages = db.query(Village).filter(Village.district_id == d.id).order_by(Village.name_en.asc()).all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "lgd_code", "village_name_en", "village_name_local", "subdistrict",
        "district", "state", "population", "census_year", "lat", "lon", "access_status",
    ])
    for v in villages:
        writer.writerow([
            v.lgd_code,
            v.name_en,
            v.name_local or "",
            subdistricts[v.subdistrict_id].name_en if v.subdistrict_id in subdistricts else "",
            d.name_en,
            st.name_en if st else "",
            v.population or "",
            v.census_year or "",
            v.centroid_lat or "",
            v.centroid_lon or "",
            v.access_status,
        ])
    buf.seek(0)
    filename = f"bharatmarg_{d.name_en.lower().replace(' ', '_')}_villages.csv"
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
