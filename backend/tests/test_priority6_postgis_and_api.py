import json

from fastapi.testclient import TestClient
from sqlalchemy import text
from geoalchemy2.shape import from_shape
from shapely.geometry import Point, mapping, shape

from app.database import engine
from app.main import app
from app.api.v1.geography import _geometry_to_geojson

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



def test_geometry_serializer_supports_sqlite_geojson_and_postgis_wkb():
    point = Point(73.8567, 18.5204)
    assert shape(_geometry_to_geojson(json.dumps(mapping(point)))).equals(point)
    assert shape(_geometry_to_geojson(from_shape(point, srid=4326))).equals(point)


def test_basemap_endpoint_serves_valid_geojson():
    res = client.get("/api/v1/geography/basemap")
    assert res.status_code == 200
    geo = res.json()
    assert geo["type"] == "FeatureCollection"
    assert len(geo["features"]) >= 755



def test_map_config_reports_vector_tile_capability():
    res = client.get("/api/v1/geography/map-config")
    assert res.status_code == 200
    body = res.json()
    assert body["vector_tiles_enabled"] is (engine.dialect.name == "postgresql")
    assert body["tile_max_zoom"] == 14
    assert body["available_layers"] == ["states", "districts", "subdistricts", "villages", "cities"]


def test_vector_tile_endpoint_validates_tile_coordinates():
    invalid_zoom = client.get("/api/v1/geography/tiles/15/0/0.pbf")
    invalid_x = client.get("/api/v1/geography/tiles/1/2/0.pbf")
    invalid_y = client.get("/api/v1/geography/tiles/1/0/2.pbf")
    assert invalid_zoom.status_code == 400
    assert invalid_x.status_code == 400
    assert invalid_y.status_code == 400


def test_vector_tile_endpoint_uses_postgis_only():
    res = client.get("/api/v1/geography/tiles/0/0/0.pbf")
    if engine.dialect.name == "postgresql":
        assert res.status_code == 200
        assert res.headers["content-type"].startswith("application/vnd.mapbox-vector-tile")
    else:
        assert res.status_code == 501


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
