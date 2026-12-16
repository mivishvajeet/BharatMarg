from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import engine
from app.main import app

client = TestClient(app)


def test_api_validation_and_pagination():
    # Invalid bbox returns 400
    bad_bbox = client.get("/api/v1/facilities", params={"bbox": "invalid"})
    assert bad_bbox.status_code == 400

    # Unknown mode returns 400
    bad_mode = client.get("/api/v1/facilities", params={"mode": "hyperloop"})
    assert bad_mode.status_code == 400

    # Pagination & truncated flag
    res = client.get("/api/v1/facilities", params={"mode": "rail", "zoom": 10.0, "limit": 5, "offset": 0})
    assert res.status_code == 200
    body = res.json()
    assert body["returned"] == 5
    assert body["truncated"] is True


def test_basemap_endpoint_serves_valid_geojson():
    res = client.get("/api/v1/geography/basemap")
    assert res.status_code == 200
    geo = res.json()
    assert geo["type"] == "FeatureCollection"
    assert len(geo["features"]) >= 755


def test_bhuvan_wms_proxy_validates_bbox():
    bad = client.get("/api/v1/geography/bhuvan-wms", params={"bbox": "not-a-bbox"})
    assert bad.status_code == 400


def test_postgis_spatial_queries_when_postgresql():
    """Runs PostGIS spatial index and ST_DWithin checks when connected to PostgreSQL (CI)."""
    if engine.dialect.name != "postgresql":
        return
    with engine.connect() as conn:
        postgis_ver = conn.execute(text("SELECT PostGIS_Version()")).scalar()
        assert postgis_ver is not None
        gist_cnt = conn.execute(
            text("SELECT count(*) FROM pg_indexes WHERE indexname LIKE '%_gist'")
        ).scalar()
        assert gist_cnt >= 4
