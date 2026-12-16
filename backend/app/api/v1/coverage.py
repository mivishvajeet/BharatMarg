from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    CoverageAssessment,
    District,
    Facility,
    ReportingPeriod,
    State,
    TransportMode,
    Village,
)

router = APIRouter(prefix="/coverage", tags=["Data Coverage"])


@router.get("/national")
def get_national_coverage(db: Session = Depends(get_db)):
    modes = {m.id: m for m in db.query(TransportMode).order_by(TransportMode.display_order.asc()).all()}
    rps = {r.id: r for r in db.query(ReportingPeriod).all()}

    facility_counts = dict(
        db.query(Facility.mode_id, func.count(Facility.id)).group_by(Facility.mode_id).all()
    )
    assessments = (
        db.query(CoverageAssessment)
        .filter(CoverageAssessment.geographic_level == "national")
        .all()
    )
    assess_by_mode = {a.mode_id: a for a in assessments}

    mode_rows = []
    for m_id, m in modes.items():
        a = assess_by_mode.get(m_id)
        mode_rows.append({
            "mode": m.code,
            "mode_name_en": m.name_en,
            "mode_name_mr": m.name_mr,
            "facilities_imported": facility_counts.get(m_id, 0),
            "facility_locations_status": a.facility_locations_status if a else "data_unavailable",
            "route_paths_status": a.route_paths_status if a else "data_unavailable",
            "timetables_status": a.timetables_status if a else "data_unavailable",
            "operational_stats_status": a.operational_stats_status if a else "data_unavailable",
            "reporting_period": rps[a.reporting_period_id].label if a and a.reporting_period_id in rps else None,
            "last_verified_at": a.last_verified_at.isoformat() if a and a.last_verified_at else None,
            "notes": a.notes if a else None,
        })

    return {
        "totals": {
            "states_and_uts": db.query(func.count(State.id)).scalar(),
            "districts": db.query(func.count(District.id)).scalar(),
            "villages_imported": db.query(func.count(Village.id)).scalar(),
            "facilities_imported": db.query(func.count(Facility.id)).scalar(),
        },
        "modes": mode_rows,
    }


@router.get("/states/{state_id}")
def get_state_coverage(state_id: int, db: Session = Depends(get_db)):
    st = db.query(State).filter(State.id == state_id).first()
    if not st:
        raise HTTPException(status_code=404, detail="State not found")

    modes = {m.id: m for m in db.query(TransportMode).order_by(TransportMode.display_order.asc()).all()}
    fac_counts = dict(
        db.query(Facility.mode_id, func.count(Facility.id))
        .filter(Facility.state_id == st.id)
        .group_by(Facility.mode_id)
        .all()
    )
    district_count = db.query(func.count(District.id)).filter(District.state_id == st.id).scalar()
    village_count = db.query(func.count(Village.id)).filter(Village.state_id == st.id).scalar()

    return {
        "state": {"id": st.id, "name_en": st.name_en, "name_local": st.name_local, "lgd_code": st.lgd_code},
        "districts_count": district_count,
        "villages_imported": village_count,
        "by_mode": [
            {
                "mode": m.code,
                "mode_name_en": m.name_en,
                "facilities_count": fac_counts.get(m_id, 0),
                "facility_locations_status": "partially_available" if fac_counts.get(m_id, 0) > 0 else "data_unavailable",
            }
            for m_id, m in modes.items()
        ],
    }


@router.get("/districts/{district_id}")
def get_district_coverage_summary(district_id: int, db: Session = Depends(get_db)):
    d = db.query(District).filter(District.id == district_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="District not found")
    modes = {m.id: m for m in db.query(TransportMode).all()}
    fac_counts = dict(
        db.query(Facility.mode_id, func.count(Facility.id))
        .filter(Facility.district_id == d.id)
        .group_by(Facility.mode_id)
        .all()
    )
    return {
        "district": {"id": d.id, "name_en": d.name_en, "lgd_code": d.lgd_code},
        "by_mode": [
            {
                "mode": m.code,
                "facilities_count": fac_counts.get(m_id, 0),
                "status": "partially_available" if fac_counts.get(m_id, 0) > 0 else "data_unavailable",
            }
            for m_id, m in modes.items()
        ],
    }
