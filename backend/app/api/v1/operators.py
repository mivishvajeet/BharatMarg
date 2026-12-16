from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    DataSource,
    Operator,
    OperatorStatistic,
    ReportingPeriod,
    Service,
    State,
    TransportMode,
)

router = APIRouter(prefix="/operators", tags=["Operators"])


@router.get("")
def list_operators(db: Session = Depends(get_db)):
    ops = db.query(Operator).order_by(Operator.name_en.asc()).all()
    modes = {m.id: m for m in db.query(TransportMode).all()}
    states = {s.id: s for s in db.query(State).all()}
    srcs = {s.id: s for s in db.query(DataSource).all()}
    return {
        "count": len(ops),
        "items": [
            {
                "id": o.id,
                "code": o.code,
                "name_en": o.name_en,
                "name_local": o.name_local,
                "mode": modes[o.mode_id].code if o.mode_id in modes else None,
                "operator_type": o.operator_type,
                "state_name": states[o.state_id].name_en if o.state_id in states else "All India",
                "reporting_level": o.reporting_level,
                "official_url": o.official_url,
                "source": srcs[o.source_id].dataset_name if o.source_id in srcs else None,
            }
            for o in ops
        ],
    }


@router.get("/{operator_id}/statistics")
def get_operator_statistics(operator_id: int, db: Session = Depends(get_db)):
    op = db.query(Operator).filter(Operator.id == operator_id).first()
    if not op:
        raise HTTPException(status_code=404, detail="Operator not found")
    mode = db.query(TransportMode).filter(TransportMode.id == op.mode_id).first()
    st = db.query(State).filter(State.id == op.state_id).first() if op.state_id else None
    stats = db.query(OperatorStatistic).filter(OperatorStatistic.operator_id == op.id).all()
    rps = {r.id: r for r in db.query(ReportingPeriod).all()}
    srcs = {s.id: s for s in db.query(DataSource).all()}
    services = db.query(Service).filter(Service.operator_id == op.id).all()

    return {
        "operator": {
            "id": op.id,
            "code": op.code,
            "name_en": op.name_en,
            "name_local": op.name_local,
            "mode": mode.code if mode else None,
            "operator_type": op.operator_type,
            "state_name": st.name_en if st else "All India",
            "reporting_level": op.reporting_level,
            "official_url": op.official_url,
        },
        "statistics": [
            {
                "reporting_period": rps[s.reporting_period_id].label if s.reporting_period_id in rps else None,
                "geographic_level": s.geographic_level,
                "fleet_size": s.fleet_size,
                "daily_passengers": s.daily_passengers,
                "daily_schedules": s.daily_schedules,
                "route_count": s.route_count,
                "revenue_crore": s.revenue_crore,
                "staff_count": s.staff_count,
                "notes": s.notes,
                "source": srcs[s.source_id].dataset_name if s.source_id in srcs else None,
                "source_url": srcs[s.source_id].official_url if s.source_id in srcs else None,
                "last_verified_at": s.last_verified_at.isoformat() if s.last_verified_at else None,
            }
            for s in stats
        ],
        "services": [
            {
                "id": svc.id,
                "service_code": svc.service_code,
                "name_en": svc.name_en,
                "service_type": svc.service_type,
            }
            for svc in services
        ],
    }
