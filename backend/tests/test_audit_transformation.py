from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def test_research_stats_endpoint_returns_live_verifiable_counts():
    client = TestClient(app)
    res = client.get("/api/v1/sources/research-stats")
    assert res.status_code == 200
    body = res.json()
    assert body["discovery"]["unique_urls_catalogued"] >= 400
    assert body["discovery"]["unique_domains_catalogued"] >= 80
    sources_dir = Path(__file__).resolve().parents[2] / "data" / "sources"
    actual_pdf_files = sum(1 for path in sources_dir.rglob("*.pdf") if path.is_file())
    assert body["downloaded_and_collected"]["pdfs_downloaded"] == actual_pdf_files
    assert body["processed_and_reviewed"]["ocr_scanned_pdfs_processed"] == 0
    assert body["database_records"]["states_and_uts"] == 36
    assert body["database_records"]["districts"] == 758
    assert body["database_records"]["facilities_total"] >= 17000


def test_metro_3d_network_endpoint_returns_osm_evidence_and_disclaimer():
    client = TestClient(app)
    res = client.get("/api/v1/metro/3d-network?operator_code=GTFS-DELHI")
    assert res.status_code == 200
    body = res.json()
    assert body["operator_code"] == "GTFS-DELHI"
    assert "NOT fabricated" in body["elevation_disclaimer"]
    assert body["stats"]["total_stations"] > 100
    assert body["stats"]["interchange_count"] > 0
    assert body["lines_geojson"]["type"] == "FeatureCollection"
    assert body["pillars_geojson"]["type"] == "FeatureCollection"
    assert len(body["pillars_geojson"]["features"]) == body["stats"]["total_stations"]


def test_metro_3d_network_404_for_unknown_operator():
    client = TestClient(app)
    res = client.get("/api/v1/metro/3d-network?operator_code=DOES-NOT-EXIST")
    assert res.status_code == 404
