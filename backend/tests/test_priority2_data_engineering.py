from datetime import date, timedelta
from app.database import SessionLocal
from app.etl.quality_and_coverage import (
    detect_stale_sources,
    generate_data_quality_report,
    write_live_coverage_markdown,
)


def test_bronze_silver_gold_quality_report():
    db = SessionLocal()
    try:
        report = generate_data_quality_report(db)
        assert report["layers"]["bronze"]["source_files"] >= 3
        assert report["layers"]["bronze"]["source_records"] >= 10000
        assert report["layers"]["silver"]["states"] == 36
        assert report["layers"]["silver"]["districts"] >= 755
        assert report["layers"]["silver"]["active_facilities"] >= 15000
        assert report["layers"]["gold"]["facilities_by_mode"]["rail"] >= 8000
        assert report["layers"]["gold"]["facilities_by_mode"]["bus"] >= 5000
        assert report["layers"]["gold"]["facilities_by_mode"]["metro"] >= 1000
        assert report["layers"]["gold"]["facilities_by_mode"]["air"] >= 150
        assert report["layers"]["gold"]["facilities_by_mode"]["water"] >= 400
    finally:
        db.close()


def test_stale_source_detection():
    db = SessionLocal()
    try:
        # With a far-future reference date, all sources should be flagged stale
        future = date.today() + timedelta(days=600)
        stale = detect_stale_sources(db, reference_date=future)
        assert all(s["is_stale"] for s in stale)
    finally:
        db.close()


def test_live_coverage_markdown_generation(tmp_path):
    db = SessionLocal()
    try:
        out = tmp_path / "COVERAGE_REPORT.md"
        md = write_live_coverage_markdown(db, doc_path=out)
        assert out.exists()
        assert "States & Union Territories:** 36" in md
    finally:
        db.close()
