from datetime import time
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.etl.ingest_transport import ingest_airports, ingest_rail_stations, _build_state_map
from app.etl.validator import (
    validate_coordinates,
    validate_geographic_consistency,
    validate_stop_sequence,
    validate_timetable_entry,
)
from app.main import app

client = TestClient(app)


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_1_village_search_and_disambiguation():
    res = client.get("/api/v1/geography/search", params={"q": "Ranjangaon"})
    assert res.status_code == 200
    items = res.json()["items"]
    assert any(i["entity_type"] == "village" and "Pune" in i["subtitle"] and "Maharashtra" in i["subtitle"] for i in items)
    v = next(i for i in items if i["entity_type"] == "village")
    assert v["lgd_code"] == "556201"
    assert v["url"].startswith("/village/")

    # Marathi search support
    res_mr = client.get("/api/v1/geography/search", params={"q": "रांजणगाव"})
    assert res_mr.status_code == 200
    assert any(i["entity_type"] == "village" for i in res_mr.json()["items"])


def test_2_maharashtra_bus_exploration_and_state_level_stats():
    states = client.get("/api/v1/geography/states").json()["items"]
    mh = next(s for s in states if s["name_en"] == "Maharashtra")
    assert mh["lgd_code"] == "27"
    assert mh["local_terminology_subdistrict"] == "Taluka"

    # Facilities filtered by Maharashtra + bus
    facs = client.get("/api/v1/facilities", params={"state_id": mh["id"], "mode": "bus", "zoom": 9.0}).json()
    assert facs["total"] > 0
    assert any(f["mode"] == "bus" for f in facs["items"])

    # MSRTC stats must remain at state level
    ops = client.get("/api/v1/operators").json()["items"]
    msrtc = next(o for o in ops if o["code"] == "MSRTC")
    stats = client.get(f"/api/v1/operators/{msrtc['id']}/statistics").json()
    assert len(stats["statistics"]) >= 1
    assert stats["statistics"][0]["geographic_level"] == "state"
    assert stats["statistics"][0]["reporting_period"] == "FY 2023-24"


def test_3_bus_service_directions_evidence_and_stops():
    svcs = client.get("/api/v1/services", params={"mode": "bus"}).json()["items"]
    shirur_svc = next(s for s in svcs if "Shirur" in s["name_en"])
    detail = client.get(f"/api/v1/services/{shirur_svc['id']}").json()
    assert detail["provenance"]["source_code"] == "MSRTC_OFFICIAL"
    dirs = {d["direction_code"]: d for d in detail["directions"]}
    assert "outbound" in dirs and "inbound" in dirs
    assert dirs["outbound"]["evidence_type"] == "estimated_road"
    assert len(dirs["outbound"]["stops"]) == 5

    # Route GeoJSON agrees with stops
    route = client.get(f"/api/v1/services/{shirur_svc['id']}/route", params={"direction": "outbound"}).json()
    assert route["evidence_type"] == "estimated_road"
    assert route["geometry"]["type"] == "LineString"
    assert len(route["geometry"]["coordinates"]) == len(route["stops"])


def test_4_all_five_modes_present():
    for mode in ["bus", "rail", "metro", "air", "water"]:
        res = client.get("/api/v1/facilities", params={"mode": mode, "zoom": 10.0, "limit": 5})
        assert res.status_code == 200
        assert res.json()["total"] > 0, f"Expected facilities for mode {mode}"

    # Verify New Delhi Metro <-> Railway verified interchange
    res = client.get("/api/v1/geography/search", params={"q": "New Delhi Metro"})
    ndl = next(i for i in res.json()["items"] if i["entity_type"] == "facility" and i["mode"] == "metro")
    fac_detail = client.get(f"/api/v1/facilities/{ndl['id']}").json()
    assert any(ic["is_verified_interchange"] for ic in fac_detail["verified_interchanges"])


def test_5_incomplete_district_and_csv_export():
    res = client.get("/api/v1/geography/search", params={"q": "Gadchiroli"})
    gad = next(i for i in res.json()["items"] if i["entity_type"] == "district")
    access = client.get(f"/api/v1/districts/{gad['id']}/access").json()
    assert access["summary"]["confirmed_gap"] >= 1
    assert access["summary"]["data_unavailable"] >= 1
    assert access["summary"]["confirmed_gap"] != access["summary"]["data_unavailable"] or access["summary"]["total_villages"] >= 2

    csv_res = client.get(f"/api/v1/districts/{gad['id']}/villages/export")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "Kasansur" in csv_res.text


def test_6_same_day_return_honesty_and_verification():
    # Ranjangaon Ganpati has verified outbound AND inbound timetable
    v_search = client.get("/api/v1/geography/search", params={"q": "Ranjangaon Ganpati"}).json()["items"]
    ranjan = next(i for i in v_search if i["entity_type"] == "village")
    prof = client.get(f"/api/v1/villages/{ranjan['id']}/transport").json()
    assert any(s["verifiable"] is True and s["same_day_return_possible"] is True for s in prof["same_day_return"])

    # Panchgani has outbound timetable only (return missing) -> must NOT infer return
    p_search = client.get("/api/v1/geography/search", params={"q": "Panchgani"}).json()["items"]
    panch = next(i for i in p_search if i["entity_type"] == "village")
    p_prof = client.get(f"/api/v1/villages/{panch['id']}/transport").json()
    assert any(
        s["verifiable"] is False
        and "Same-day return cannot be verified because timetable information is unavailable." in s["message"]
        for s in p_prof["same_day_return"]
    )


def test_7_etl_validators_and_idempotency():
    assert validate_coordinates(19.07, 72.87) == []
    assert len(validate_coordinates(51.5, -0.1)) == 1  # Outside India
    assert len(validate_stop_sequence([{"stop_sequence": 1}, {"stop_sequence": 1}])) >= 1
    assert len(validate_timetable_entry(time(10, 0), time(9, 0))) == 1
    assert len(validate_geographic_consistency(1, 2)) == 1

    db = SessionLocal()
    try:
        smap = _build_state_map(db)
        air_rerun = ingest_airports(db, smap)
        assert air_rerun["records_new"] == 0
        assert air_rerun["records_unchanged"] == 153
        rail_rerun = ingest_rail_stations(db, smap)
        assert rail_rerun["records_new"] == 0
        assert rail_rerun["records_unchanged"] == 8697
    finally:
        db.close()
