from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_metro_expansion_records_are_evidence_not_map_geometry():
    response = client.get("/api/v1/metro/expansion")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] >= 10
    assert payload["geometry_ready_count"] == 0
    approved = [item for item in payload["items"] if item["status"] == "approved"]
    assert approved
    assert all(item["source_url"].startswith("https://") for item in approved)
    assert all(item["geometry_status"] != "verified" for item in payload["items"])
    line2b = next(item for item in payload["items"] if item["project_id"] == "MUM-L2B-01")
    line4 = next(item for item in payload["items"] if item["project_id"] == "MUM-L4-01")
    assert line2b["status"] == "partially_operational_under_construction"
    assert line2b["stations_count"] == 20
    assert line4["status"] == "under_construction"
    assert line4["length_km"] == 32.32
    line12_tender = next(item for item in payload["items"] if item["project_id"] == "MUM-L12-TENDER-2026")
    assert line12_tender["length_km"] == 20.756
    assert line12_tender["stations_count"] == 17


def test_future_metro_geometry_is_not_fabricated_when_not_promoted():
    response = client.get("/api/v1/metro/expansion/geometry")
    assert response.status_code == 200
    payload = response.json()
    assert payload["type"] == "FeatureCollection"
    assert payload["features"] == []
    assert payload["geometry_ready"] is False


def test_rolling_stock_tracks_verified_manufacturing_locations():
    response = client.get("/api/v1/metro/rolling-stock")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] >= 6
    hyderabad = next(item for item in payload["items"] if item["record_id"] == "HYD-P1-HR")
    assert hyderabad["manufacturer"] == "Hyundai Rotem"
    assert hyderabad["manufacturing_location"] == "Changwon, Gyeongsangnam-do"
    assert hyderabad["manufacturing_country"] == "South Korea"
    assert hyderabad["trainsets"] == 57
    assert hyderabad["coaches"] == 171


def test_manufacturing_and_technology_partnership_registers():
    facilities = client.get("/api/v1/metro/manufacturing-facilities")
    partnerships = client.get("/api/v1/metro/technology-partnerships")
    assert facilities.status_code == 200
    assert partnerships.status_code == 200
    assert facilities.json()["count"] >= 6
    assert partnerships.json()["count"] >= 2
    assert any(item["foreign_partner"] == "ABB" for item in partnerships.json()["items"])


def test_engineering_centres_are_separate_from_manufacturing_facilities():
    response = client.get("/api/v1/metro/engineering-centres")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] >= 1
    centre = next(item for item in payload["items"] if item["centre_id"] == "ALSTOM-BLR-ENG")
    assert centre["city"] == "Bengaluru"
    assert "not physical train manufacturing" in centre["functions"]


def test_official_station_evidence_preserves_map_count_discrepancy():
    response = client.get("/api/v1/metro/station-evidence")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] == 126
    red = [item for item in payload["items"] if item["corridor_id"] == "AHM-P2-MOTERA-MAHATMA"]
    green = [item for item in payload["items"] if item["corridor_id"] == "AHM-P2-GNLU-GIFT"]
    assert len(red) == 19
    assert len(green) == 3  # includes GNLU shared interchange reference
    mumbai = [item for item in payload["items"] if item["corridor_id"] == "MMR-L2B-DN-MANDALE"]
    assert len(mumbai) == 20
    assert mumbai[0]["station_name"] == "ESIC Nagar"
    assert mumbai[-1]["station_name"] == "Mandale Metro"
    line4 = [item for item in payload["items"] if item["corridor_id"] == "MMR-L4-WADALA-KASARVADAVALI"]
    assert len(line4) == 30
    assert line4[0]["station_name"] == "Bhakti Park Metro"
    assert line4[-1]["station_name"] == "Kasarvadavali"
    line4a = [item for item in payload["items"] if item["corridor_id"] == "MMR-L4A-KASARVADAVALI-GAIMUKH"]
    line5p1 = [item for item in payload["items"] if item["corridor_id"] == "MMR-L5-P1-THANE-DHAMANKAR"]
    line5p2 = [item for item in payload["items"] if item["corridor_id"] == "MMR-L5-P2-DHAMANKAR-DURGADI"]
    line5a = [item for item in payload["items"] if item["corridor_id"] == "MMR-L5A-DURGADI-ULHASNAGAR"]
    line6 = [item for item in payload["items"] if item["corridor_id"] == "MMR-L6-SWAMI-VIKHROLI"]
    line10 = [item for item in payload["items"] if item["corridor_id"] == "MMR-L10-GAIMUKH-MIRA"]
    line5_overview = [item for item in payload["items"] if item["corridor_id"] == "MMR-L5-OVERVIEW-2026"]
    assert [len(line4a), len(line5p1), len(line5p2), len(line5a), len(line6), len(line10), len(line5_overview)] == [2, 6, 6, 7, 13, 5, 15]
    assert line5_overview[0]["station_name"] == "Balkum Naka"
    assert line5_overview[-1]["station_name"] == "Kalyan APMC"
    assert all(item["coordinate_status"] == "not_geocoded" for item in payload["items"])
