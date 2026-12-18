import csv
import json
from pathlib import Path

from app.config import settings
from app.etl.rail_evidence_acquisition import build_rail_evidence_bundle


def test_rail_evidence_bundle_and_checksums():
    manifest = build_rail_evidence_bundle()
    assert manifest["documents_count"] == 11
    for doc in manifest["documents"]:
        assert doc["exists"] is True, f"Missing rail document: {doc['filename']}"
        assert doc["size_bytes"] > 0
        assert len(doc["sha256"]) == 64

    data_dir = Path(settings.DATA_DIR)
    elec_csv = data_dir / "sources" / "rail_electrification_2026.csv"
    track_csv = data_dir / "sources" / "rail_track_signalling_2026.csv"
    manifest_json = data_dir / "sources" / "rail_evidence_sources.json"
    report_md = data_dir.parent / "docs" / "RAIL_TRACKS_EVIDENCE_REPORT.md"

    assert elec_csv.exists()
    assert track_csv.exists()
    assert manifest_json.exists()
    assert report_md.exists()

    with elec_csv.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 19
    assert any(r["zone"] == "Central Railway" and r["electrified_pct"] == "100%" for r in rows)

    parsed_manifest = json.loads(manifest_json.read_text(encoding="utf-8"))
    assert parsed_manifest["documents_count"] == 11
