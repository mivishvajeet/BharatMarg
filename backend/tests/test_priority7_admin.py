from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app)


def test_public_endpoints_do_not_require_auth():
    assert client.get("/api/v1/geography/states").status_code == 200
    assert client.get("/api/v1/coverage/national").status_code == 200
    assert client.get("/api/v1/sources").status_code == 200


def test_admin_endpoints_reject_missing_or_wrong_token():
    assert client.get("/api/v1/admin/overview").status_code == 401
    assert client.get("/api/v1/admin/import-jobs", headers={"X-Admin-Token": "wrong"}).status_code == 401


def test_admin_overview_import_history_and_facility_verification():
    headers = {"X-Admin-Token": settings.ADMIN_API_TOKEN}

    ov = client.get("/api/v1/admin/overview", headers=headers)
    assert ov.status_code == 200
    assert ov.json()["quality_layers"]["silver"]["states"] == 36

    jobs = client.get("/api/v1/admin/import-jobs", headers=headers)
    assert jobs.status_code == 200
    assert jobs.json()["count"] >= 1

    errs = client.get("/api/v1/admin/import-errors", headers=headers)
    assert errs.status_code == 200
    assert errs.json()["count"] >= 1

    recon = client.get("/api/v1/admin/reconciliation", headers=headers)
    assert recon.status_code == 200
    assert recon.json()["count"] >= 1

    # Verify a facility via admin endpoint creates a VerificationRecord & sets date
    facs = client.get("/api/v1/facilities", params={"mode": "air", "limit": 1}).json()["items"]
    fac_id = facs[0]["id"]
    vres = client.post(
        f"/api/v1/admin/facilities/{fac_id}/verify",
        headers=headers,
        json={
            "verification_status": "verified",
            "verified_by": "test-reviewer",
            "notes": "Verified against AAI directory",
        },
    )
    assert vres.status_code == 200
    assert vres.json()["verification_status"] == "verified"
    assert vres.json()["last_verified_at"] is not None
