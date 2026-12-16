from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DataSource, ImportJob

router = APIRouter(prefix="/sources", tags=["Sources & Governance"])


@router.get("")
def list_sources(db: Session = Depends(get_db)):
    sources = db.query(DataSource).order_by(DataSource.id.asc()).all()
    return {
        "count": len(sources),
        "items": [
            {
                "id": s.id,
                "source_code": s.source_code,
                "dataset_name": s.dataset_name,
                "publisher": s.publisher,
                "official_url": s.official_url,
                "geographic_coverage": s.geographic_coverage,
                "reporting_period": s.reporting_period,
                "data_format": s.data_format,
                "reuse_terms": s.reuse_terms,
                "attribution_text": s.attribution_text,
                "refresh_frequency": s.refresh_frequency,
                "last_retrieval_date": s.last_retrieval_date.isoformat() if s.last_retrieval_date else None,
                "last_verification_date": s.last_verification_date.isoformat() if s.last_verification_date else None,
                "known_limitations": s.known_limitations,
                "original_source_id": s.original_source_id,
                "import_status": s.import_status,
            }
            for s in sources
        ],
    }


@router.get("/{source_id}")
def get_source_detail(source_id: int, db: Session = Depends(get_db)):
    s = db.query(DataSource).filter(DataSource.id == source_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Data source not found")
    jobs = (
        db.query(ImportJob)
        .filter(ImportJob.source_id == s.id)
        .order_by(ImportJob.started_at.desc())
        .limit(10)
        .all()
    )
    return {
        "source": {
            "id": s.id,
            "source_code": s.source_code,
            "dataset_name": s.dataset_name,
            "publisher": s.publisher,
            "official_url": s.official_url,
            "geographic_coverage": s.geographic_coverage,
            "reporting_period": s.reporting_period,
            "data_format": s.data_format,
            "reuse_terms": s.reuse_terms,
            "attribution_text": s.attribution_text,
            "known_limitations": s.known_limitations,
            "import_status": s.import_status,
            "last_retrieval_date": s.last_retrieval_date.isoformat() if s.last_retrieval_date else None,
            "last_verification_date": s.last_verification_date.isoformat() if s.last_verification_date else None,
        },
        "import_jobs": [
            {
                "id": j.id,
                "status": j.status,
                "pipeline_version": j.pipeline_version,
                "records_processed": j.records_processed,
                "records_new": j.records_new,
                "records_updated": j.records_updated,
                "records_unchanged": j.records_unchanged,
                "records_rejected": j.records_rejected,
                "records_unmatched": j.records_unmatched,
                "started_at": j.started_at.isoformat() if j.started_at else None,
                "completed_at": j.completed_at.isoformat() if j.completed_at else None,
            }
            for j in jobs
        ],
    }
