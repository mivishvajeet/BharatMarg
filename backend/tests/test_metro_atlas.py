from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_metro_networks_and_lines_geojson():
    nets = client.get("/api/v1/metro/networks")
    assert nets.status_code == 200
    items = nets.json()["items"]
    assert len(items) >= 15

    lines = client.get("/api/v1/metro/lines")
    assert lines.status_code == 200
    geojson = lines.json()
    assert geojson["type"] == "FeatureCollection"
    assert len(geojson["features"]) >= 50
    for feat in geojson["features"][:10]:
        assert feat["properties"]["color"].startswith("#")
        assert feat["geometry"]["type"] == "LineString"


def test_metro_coverage_report_covers_all_18_gtfs_systems():
    res = client.get("/api/v1/metro/coverage")
    assert res.status_code == 200
    body = res.json()
    assert body["official_national_benchmark"]["operational_network_km"] == 1095
    gtfs = body["gtfs_coverage"]
    assert gtfs["systems_discovered"] == 18
    assert gtfs["systems_imported"] == 18
    assert all(s["sha256_verified"] is True for s in gtfs["systems"])
