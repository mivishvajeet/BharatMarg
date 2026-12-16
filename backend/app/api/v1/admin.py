import secrets
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.etl.quality_and_coverage import detect_stale_sources, generate_data_quality_report
from app.models import (
    Facility,
    ImportError,
    ImportJob,
    PlaceReconciliation,
    VerificationRecord,
)


def require_admin_token(x_admin_token: str | None = Header(default=None)) -> None:
    if not x_admin_token or not secrets.compare_digest(x_admin_token, settings.ADMIN_API_TOKEN):
        raise HTTPException(status_code=401, detail="Valid X-Admin-Token header required for administrative operations")


router = APIRouter(
    prefix="/admin",
    tags=["Data Administration (Protected)"],
    dependencies=[Depends(require_admin_token)],
)


class VerifyFacilityRequest(BaseModel):
    verification_status: str  # verified | disputed | awaiting_verification
    verified_by: str
    evidence_url: str | None = None
    notes: str | None = None


class ResolvePlaceRequest(BaseModel):
    candidate_entity_type: str
    candidate_entity_id: int
    match_status: str = "resolved"
    resolution_notes: str | None = None


@router.get("/overview")
def admin_overview(db: Session = Depends(get_db)):
    quality = generate_data_quality_report(db)
    stale = detect_stale_sources(db)
    return {
        "quality_layers": quality["layers"],
        "stale_sources": stale,
    }


@router.get("/import-jobs")
def list_import_jobs(
    status: str | None = Query(default=None),
    limit: int = Query(default=30, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(ImportJob)
    if status:
        q = q.filter(ImportJob.status == status)
    jobs = q.order_by(ImportJob.id.desc()).limit(limit).all()
    return {
        "count": len(jobs),
        "items": [
            {
                "id": j.id,
                "source_id": j.source_id,
                "pipeline_version": j.pipeline_version,
                "status": j.status,
                "records_processed": j.records_processed,
                "records_new": j.records_new,
                "records_updated": j.records_updated,
                "records_unchanged": j.records_unchanged,
                "records_rejected": j.records_rejected,
                "records_unmatched": j.records_unmatched,
                "error_message": j.error_message,
                "started_at": j.started_at.isoformat() if j.started_at else None,
                "completed_at": j.completed_at.isoformat() if j.completed_at else None,
            }
            for j in jobs
        ],
    }


@router.get("/import-errors")
def list_import_errors(
    import_job_id: int | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(ImportError)
    if import_job_id is not None:
        q = q.filter(ImportError.import_job_id == import_job_id)
    rows = q.order_by(ImportError.id.desc()).limit(limit).all()
    return {
        "count": len(rows),
        "items": [
            {
                "id": e.id,
                "import_job_id": e.import_job_id,
                "row_number": e.row_number,
                "external_id": e.external_id,
                "error_code": e.error_code,
                "error_message": e.error_message,
            }
            for e in rows
        ],
    }


@router.get("/reconciliation")
def list_place_reconciliation(
    match_status: str = Query(default="unmatched"),
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(PlaceReconciliation)
        .filter(PlaceReconciliation.match_status == match_status)
        .order_by(PlaceReconciliation.id.desc())
        .limit(limit)
        .all()
    )
    return {
        "count": len(rows),
        "items": [
            {
                "id": r.id,
                "source_id": r.source_id,
                "external_id": r.external_id,
                "raw_place_name": r.raw_place_name,
                "raw_parent_name": r.raw_parent_name,
                "raw_state_name": r.raw_state_name,
                "match_status": r.match_status,
                "resolution_notes": r.resolution_notes,
            }
            for r in rows
        ],
    }


@router.post("/reconciliation/{rec_id}/resolve")
def resolve_place_reconciliation(
    rec_id: int,
    payload: ResolvePlaceRequest,
    db: Session = Depends(get_db),
):
    rec = db.query(PlaceReconciliation).filter(PlaceReconciliation.id == rec_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Reconciliation record not found")
    rec.candidate_entity_type = payload.candidate_entity_type
    rec.candidate_entity_id = payload.candidate_entity_id
    rec.match_status = payload.match_status
    rec.resolution_notes = payload.resolution_notes
    rec.resolved_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "resolved", "id": rec.id}


@router.post("/facilities/{facility_id}/verify")
def verify_facility(
    facility_id: int,
    payload: VerifyFacilityRequest,
    db: Session = Depends(get_db),
):
    fac = db.query(Facility).filter(Facility.id == facility_id).first()
    if not fac:
        raise HTTPException(status_code=404, detail="Facility not found")
    if payload.verification_status not in {"verified", "disputed", "awaiting_verification", "unverified"}:
        raise HTTPException(status_code=400, detail="Invalid verification_status")

    now = datetime.now(timezone.utc)
    fac.verification_status = payload.verification_status
    fac.last_verified_at = now.date() if payload.verification_status == "verified" else fac.last_verified_at

    vr = VerificationRecord(
        entity_type="facility",
        entity_id=fac.id,
        verification_status=payload.verification_status,
        verified_by=payload.verified_by,
        verified_at=now,
        evidence_url=payload.evidence_url,
        notes=payload.notes,
    )
    db.add(vr)
    db.commit()
    return {
        "facility_id": fac.id,
        "verification_status": fac.verification_status,
        "last_verified_at": fac.last_verified_at.isoformat() if fac.last_verified_at else None,
        "verification_record_id": vr.id,
    }
