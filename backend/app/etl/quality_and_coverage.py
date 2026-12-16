import json
from datetime import date, datetime, timezone
from pathlib import Path
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    CoverageAssessment,
    DataSource,
    District,
    Facility,
    ImportError,
    ImportJob,
    PlaceReconciliation,
    SourceFile,
    SourceRecord,
    State,
    TransportMode,
    Village,
)


STALE_THRESHOLDS_DAYS = {
    "Continuous / Monthly": 45,
    "Monthly / Annual": 60,
    "Periodic": 180,
    "Annual": 400,
    "Community Maintained": 180,
}


def detect_stale_sources(db: Session, reference_date: date | None = None) -> list[dict]:
    ref = reference_date or date.today()
    sources = db.query(DataSource).order_by(DataSource.id.asc()).all()
    results = []
    for s in sources:
        threshold = STALE_THRESHOLDS_DAYS.get(s.refresh_frequency or "Periodic", 180)
        days_since = (ref - s.last_retrieval_date).days if s.last_retrieval_date else None
        is_stale = (
            s.last_retrieval_date is None
            or days_since > threshold
            or s.import_status in {"pending", "catalogued_only", "blocked"}
        )
        results.append({
            "source_code": s.source_code,
            "import_status": s.import_status,
            "refresh_frequency": s.refresh_frequency,
            "last_retrieval_date": s.last_retrieval_date.isoformat() if s.last_retrieval_date else None,
            "days_since_retrieval": days_since,
            "threshold_days": threshold,
            "is_stale": is_stale,
        })
    return results


def generate_data_quality_report(db: Session) -> dict:
    """Computes Bronze -> Silver -> Gold data quality metrics from actual DB records."""
    bronze = {
        "source_files": db.query(func.count(SourceFile.id)).scalar() or 0,
        "source_records": db.query(func.count(SourceRecord.id)).scalar() or 0,
    }
    silver = {
        "states": db.query(func.count(State.id)).scalar() or 0,
        "districts": db.query(func.count(District.id)).scalar() or 0,
        "villages": db.query(func.count(Village.id)).scalar() or 0,
        "active_facilities": db.query(func.count(Facility.id)).filter(Facility.is_active == True).scalar() or 0,  # noqa: E712
        "removed_facilities": db.query(func.count(Facility.id)).filter(Facility.is_active == False).scalar() or 0,  # noqa: E712
        "verified_facilities": db.query(func.count(Facility.id)).filter(Facility.verification_status == "verified").scalar() or 0,
        "unverified_facilities": db.query(func.count(Facility.id)).filter(Facility.verification_status != "verified").scalar() or 0,
        "import_errors": db.query(func.count(ImportError.id)).scalar() or 0,
        "pending_reconciliation": db.query(func.count(PlaceReconciliation.id)).filter(PlaceReconciliation.match_status == "unmatched").scalar() or 0,
    }

    modes = db.query(TransportMode).order_by(TransportMode.display_order.asc()).all()
    by_mode = {}
    for m in modes:
        cnt = db.query(func.count(Facility.id)).filter(Facility.mode_id == m.id, Facility.is_active == True).scalar() or 0  # noqa: E712
        by_mode[m.code] = cnt

    gold = {
        "coverage_assessments": db.query(func.count(CoverageAssessment.id)).scalar() or 0,
        "facilities_by_mode": by_mode,
    }

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "layers": {
            "bronze": bronze,
            "silver": silver,
            "gold": gold,
        },
        "stale_sources": detect_stale_sources(db),
        "recent_jobs": [
            {
                "id": j.id,
                "source_id": j.source_id,
                "pipeline_version": j.pipeline_version,
                "status": j.status,
                "records_processed": j.records_processed,
                "records_rejected": j.records_rejected,
            }
            for j in db.query(ImportJob).order_by(ImportJob.id.desc()).limit(10).all()
        ],
    }

    out_path = Path(settings.DATA_DIR) / "reports" / "data_quality_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def write_live_coverage_markdown(db: Session, doc_path: Path | None = None) -> str:
    """Regenerates docs/COVERAGE_REPORT.md directly from database records."""
    report = generate_data_quality_report(db)
    silver = report["layers"]["silver"]
    by_mode = report["layers"]["gold"]["facilities_by_mode"]
    stale_count = sum(1 for s in report["stale_sources"] if s["is_stale"])

    lines = [
        "# Nationwide Data Coverage Report",
        "",
        f"Generated directly from database records at `{report['generated_at']}`.",
        "",
        "## Database Totals (Silver Layer)",
        f"- **States & Union Territories:** {silver['states']}",
        f"- **Districts:** {silver['districts']}",
        f"- **Villages Imported:** {silver['villages']}",
        f"- **Active Facilities:** {silver['active_facilities']} (Verified: {silver['verified_facilities']}, Unverified/Source-Imported: {silver['unverified_facilities']})",
        f"- **Pending Place Reconciliation:** {silver['pending_reconciliation']}",
        f"- **Import Validation Errors:** {silver['import_errors']}",
        f"- **Stale / Pending Sources:** {stale_count} of {len(report['stale_sources'])}",
        "",
        "## Facilities by Transport Mode (Gold Layer)",
    ]
    for mode_code, cnt in by_mode.items():
        lines.append(f"- **{mode_code.upper()}:** {cnt}")

    content = "\n".join(lines) + "\n"
    target = doc_path or (Path(settings.DATA_DIR).parent / "docs" / "COVERAGE_REPORT.md")
    target.write_text(content, encoding="utf-8")
    return content
