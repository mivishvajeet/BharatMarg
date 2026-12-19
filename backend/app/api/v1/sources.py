import csv
import json
import re
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import (
    DataSource, District, Facility, ImportJob, Operator,
    OrderedStop, Route, Service, State, Subdistrict, Village,
)

router = APIRouter(prefix="/sources", tags=["Sources & Governance"])


@router.get("/research-stats")
def get_research_stats(db: Session = Depends(get_db)):
    """Computes live, verifiable research & ingestion counts from actual files, registries, and DB records.

    Distinguishes discovered, downloaded, processed, reviewed, and verified artifacts. Never fabricates counts.
    """
    data_dir = Path(settings.DATA_DIR)
    sources_dir = data_dir / "sources"
    reports_dir = data_dir / "reports"

    by_ext: dict[str, int] = {}
    if sources_dir.exists():
        for p in sources_dir.rglob("*"):
            if p.is_file():
                ext = p.suffix.lower() or "(none)"
                by_ext[ext] = by_ext.get(ext, 0) + 1

    urls: set[str] = set()
    url_re = re.compile(r'https?://[^\s"\'<>),]+')
    for jf in [
        "source_inventory.json",
        "metro_evidence_sources.json",
        "rail_evidence_sources.json",
        "bus_evidence_sources.json",
        "highways_source_inventory.json",
        "soi_village_boundary_packages.json",
        "research_updates_2026_12.json",
    ]:
        p = sources_dir / jf
        if p.exists():
            urls.update(url_re.findall(p.read_text(encoding="utf-8", errors="ignore")))

    for cf in sources_dir.glob("*.csv"):
        urls.update(url_re.findall(cf.read_text(encoding="utf-8", errors="ignore")))

    domains = sorted({urlparse(u).netloc.lower() for u in urls if urlparse(u).netloc})

    def _load_json(path: Path):
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    metro_ev = _load_json(sources_dir / "metro_evidence_sources.json")
    metro_sources_list = metro_ev.get("sources", []) if isinstance(metro_ev, dict) else []
    rail_ev = _load_json(sources_dir / "rail_evidence_sources.json")
    rail_docs = rail_ev.get("documents", []) if isinstance(rail_ev, dict) else []
    updates = _load_json(sources_dir / "research_updates_2026_12.json")
    update_items = updates.get("items", []) if isinstance(updates, dict) else []

    metro_findings_rows = []
    mdf_path = reports_dir / "metro_document_findings.csv"
    if mdf_path.exists():
        with mdf_path.open(encoding="utf-8") as f:
            metro_findings_rows = list(csv.DictReader(f))

    # Count physical PDFs, DOCX, spreadsheets, HTML, GeoJSON, GTFS zips
    pdfs_downloaded = by_ext.get(".pdf", 0)
    docx_downloaded = by_ext.get(".docx", 0)
    csvs_collected = by_ext.get(".csv", 0)
    geojsons_collected = by_ext.get(".geojson", 0)
    gtfs_zips = by_ext.get(".zip", 0)
    html_pages = by_ext.get(".html", 0)

    # Actual DB verification counts
    total_facilities = db.query(Facility).count()
    verified_facilities = db.query(Facility).filter(Facility.verification_status == "verified").count()
    awaiting_verification = total_facilities - verified_facilities
    import_jobs_total = db.query(ImportJob).count()
    import_jobs_completed = db.query(ImportJob).filter(ImportJob.status == "completed").count()

    # Honest list of unavailable / unmeasured metrics (never fabricate!)
    return {
        "methodology": "Every figure is computed live from local registries, files on disk, and database rows.",
        "discovery": {
            "unique_urls_catalogued": len(urls),
            "unique_domains_catalogued": len(domains),
            "metro_evidence_sources_registered": len(metro_sources_list),
            "rail_evidence_documents_catalogued": len(rail_docs),
            "sample_domains": domains[:24],
        },
        "downloaded_and_collected": {
            "total_source_files": sum(by_ext.values()),
            "pdfs_downloaded": pdfs_downloaded,
            "docx_downloaded": docx_downloaded,
            "csv_datasets": csvs_collected,
            "geojson_datasets": geojsons_collected,
            "gtfs_zip_feeds": gtfs_zips,
            "html_press_releases": html_pages,
            "by_extension": dict(sorted(by_ext.items())),
        },
        "processed_and_reviewed": {
            "metro_pdf_page_findings": len(metro_findings_rows),
            "rail_documents_sha256_verified": sum(1 for d in rail_docs if d.get("exists") and d.get("sha256")),
            "web_research_updates_recorded": len(update_items),
            "ocr_scanned_pdfs_processed": 0,
            "ocr_note": "No OCR pipeline run in this repo snapshot; text-layer PDFs and DOCX parsed directly via pdfplumber/stdlib.",
            "images_catalogued": 0,
            "images_note": "Historical infrastructure photo cataloguing not yet ingested.",
        },
        "database_records": {
            "states_and_uts": db.query(State).count(),
            "districts": db.query(District).count(),
            "subdistricts": db.query(Subdistrict).count(),
            "villages": db.query(Village).count(),
            "facilities_total": total_facilities,
            "facilities_verified": verified_facilities,
            "facilities_awaiting_verification": awaiting_verification,
            "operators": db.query(Operator).count(),
            "services": db.query(Service).count(),
            "routes": db.query(Route).count(),
            "ordered_stops": db.query(OrderedStop).count(),
            "data_sources_registered": db.query(DataSource).count(),
            "import_jobs_total": import_jobs_total,
            "import_jobs_completed": import_jobs_completed,
        },
        "recent_verified_updates": update_items,
        "rail_documents": rail_docs,
        "metro_document_findings_sample": metro_findings_rows[:20],
        "metro_evidence_sources": metro_sources_list,
    }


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
