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


def test_metro_route_explorer_and_railway_corridors():
    corridors = client.get("/api/v1/metro/railway-corridors")
    assert corridors.status_code == 200
    assert corridors.json()["type"] == "FeatureCollection"
    assert len(corridors.json()["features"]) >= 100

    # Find two GTFS Delhi Metro stations and test route explorer
    rajiv = client.get("/api/v1/geography/search", params={"q": "Rajiv Chowk"}).json()["items"]
    kash = client.get("/api/v1/geography/search", params={"q": "Kashmere Gate"}).json()["items"]
    f1 = next((i for i in rajiv if i["entity_type"] == "facility" and i["mode"] == "metro"), None)
    f2 = next((i for i in kash if i["entity_type"] == "facility" and i["mode"] == "metro"), None)
    if f1 and f2:
        r = client.get("/api/v1/metro/route-explorer", params={"from_station_id": f1["id"], "to_station_id": f2["id"]})
        assert r.status_code == 200
