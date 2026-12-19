import csv
from pathlib import Path
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.etl.ingest_bus_atlas import ingest_bus_atlas
from app.main import app


def test_bus_atlas_morth_exact_totals_and_36_units():
    sources_dir = Path(settings.DATA_DIR) / "sources"
    with (sources_dir / "bus_morth_srtu_fleet_2019_2022.csv").open(encoding="utf-8") as f:
        srtus = list(csv.DictReader(f))
    assert len(srtus) == 58
    assert sum(int(r["fleet_held_2021_22"]) for r in srtus) == 147032
    assert sum(int(r["fleet_operated_2021_22"]) for r in srtus) == 106293

    with (sources_dir / "bus_36_states_ut_tracker.csv").open(encoding="utf-8") as f:
        states = list(csv.DictReader(f))
    assert len(states) == 36
    assert sum(1 for s in states if s["unit_type"] == "State") == 28
    assert sum(1 for s in states if s["unit_type"] == "UT") == 8


def test_bus_atlas_etl_is_idempotent():
    db = SessionLocal()
    try:
        # The first run may create missing reference rows in a clean CI database.
        # The second run must be idempotent regardless of the initial DB state.
        ingest_bus_atlas(db)
        res = ingest_bus_atlas(db)
        assert res["operators_new"] == 0
        assert res["stats_new"] == 0
        assert res["total_bus_operators_in_db"] == 68
    finally:
        db.close()


def test_bus_atlas_api_endpoints():
    client = TestClient(app)
    ov = client.get("/api/v1/bus/overview")
    assert ov.status_code == 200
    body = ov.json()
    assert body["states_uts_tracked"] == 36
    assert body["organizations_catalogued"] == 68
    assert body["db_bus_operators"] == 68
    assert body["osm_bus_audit"]["cross_border_contaminated_zupeshawar"] == 16

    st = client.get("/api/v1/bus/states?unit_type=UT")
    assert st.status_code == 200
    assert st.json()["count"] == 8

    orgs = client.get("/api/v1/bus/organizations?state=Maharashtra")
    assert orgs.status_code == 200
    assert orgs.json()["count"] == 8

    feeds = client.get("/api/v1/bus/gtfs-feeds")
    assert feeds.status_code == 200
    assert feeds.json()["count"] >= 70


def test_gtfs_bus_ingestion_report_and_hubs_endpoint():
    client = TestClient(app)
    rep = client.get("/api/v1/bus/gtfs-report")
    assert rep.status_code == 200
    body = rep.json()
    assert body["feeds_ingested"] == 75
    assert body["total_stops_scanned_in_zips"] > 200000
    assert body["total_bus_depots_in_db"] >= 800
    assert body["total_bus_terminals_in_db"] >= 3700

    hubs = client.get("/api/v1/bus/hubs")
    assert hubs.status_code == 200
    gj = hubs.json()
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) >= 3000
