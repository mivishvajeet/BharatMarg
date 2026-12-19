import csv
import json
from pathlib import Path

from app.config import settings
from app.etl.rail_evidence_acquisition import build_rail_evidence_bundle


def test_rail_evidence_bundle_and_checksums():
    manifest = build_rail_evidence_bundle()
    assert manifest["documents_count"] == 11
    assert manifest["documents_downloaded"] == sum(doc["exists"] for doc in manifest["documents"])
    assert manifest["documents_missing"] == sum(not doc["exists"] for doc in manifest["documents"])
    for doc in manifest["documents"]:
        if doc["exists"]:
            assert doc["size_bytes"] > 0
            assert len(doc["sha256"]) == 64
        else:
            # Catalogue entries are not claimed as downloaded until their bytes are present.
            assert doc["size_bytes"] == 0
            assert doc["sha256"] is None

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


def test_rail_api_endpoints():
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    ev = client.get("/api/v1/rail/evidence")
    assert ev.status_code == 200
    body = ev.json()
    assert body["documents_count"] == 11
    assert len(body["zone_electrification"]) == 19
    assert len(body["metrics"]) >= 10

    tr = client.get("/api/v1/rail/tracks")
    assert tr.status_code == 200
    gj = tr.json()
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) == 660
