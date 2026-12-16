from datetime import date
import pytest

from app.database import SessionLocal
from app.etl.pipeline import IngestionContext
from app.models import DataSource, District, Facility, GeographicAlias, ImportJob, Village


def test_no_hardcoded_verification_dates_on_imported_facilities():
    db = SessionLocal()
    try:
        rail_src = db.query(DataSource).filter(DataSource.source_code == "DATAMEET_RAILWAYS").first()
        fac = db.query(Facility).filter(Facility.source_id == rail_src.id).first()
        assert fac is not None
        assert fac.verification_status == "unverified"
        assert fac.last_verified_at is None
        assert fac.source_presence_status == "present_in_source"
        assert fac.data_quality_status == "valid"
        assert fac.operational_status == "operational"
        assert fac.is_active is True
    finally:
        db.close()


def test_effective_dates_on_split_and_renamed_admin_units():
    db = SessionLocal()
    try:
        palghar = db.query(District).filter(District.name_en == "Palghar").first()
        assert palghar is not None
        assert palghar.effective_from == date(2014, 8, 1)
        assert "Thane" in (palghar.parent_history_note or "")

        alias = (
            db.query(GeographicAlias)
            .filter(GeographicAlias.alias_name == "Chhatrapati Sambhajinagar")
            .first()
        )
        assert alias is not None
        assert alias.effective_from == date(2023, 2, 24)
    finally:
        db.close()


def test_village_access_derived_not_hardcoded():
    db = SessionLocal()
    try:
        # Ranjangaon Ganpati has a facility + ordered stop -> confirmed_service
        ranjan = db.query(Village).filter(Village.lgd_code == "556201").first()
        assert ranjan is not None
        assert ranjan.access_status == "confirmed_service"

        # Gatta has no boarding facility -> data_unavailable
        gatta = db.query(Village).filter(Village.lgd_code == "540102").first()
        assert gatta is not None
        assert gatta.access_status == "data_unavailable"
    finally:
        db.close()


def test_failed_import_cannot_be_marked_completed_and_rolls_back():
    db = SessionLocal()
    try:
        src = db.query(DataSource).first()
        assert src is not None
        job_id = None
        with pytest.raises(RuntimeError, match="Simulated pipeline crash"):
            with IngestionContext(db, src) as ctx:
                job_id = ctx.job_id
                ctx.upsert_source_record("TEST-FAIL-REC-1", {"test": True})
                raise RuntimeError("Simulated pipeline crash")

        job = db.query(ImportJob).filter(ImportJob.id == job_id).first()
        assert job is not None
        assert job.status == "failed"
        assert "Simulated pipeline crash" in (job.error_message or "")
    finally:
        db.close()


def test_removed_source_record_is_soft_deactivated():
    db = SessionLocal()
    try:
        src = db.query(DataSource).filter(DataSource.source_code == "AAI_AIRPORTS").first()
        existing_facs = db.query(Facility).filter(Facility.source_id == src.id, Facility.is_active == True).all()  # noqa: E712
        assert len(existing_facs) > 1
        seen_all_except_one = {f.external_source_id for f in existing_facs[1:]}
        removed_target = existing_facs[0]

        with IngestionContext(db, src) as ctx:
            removed_cnt = ctx.mark_removed_facilities(seen_all_except_one)
            assert removed_cnt >= 1
            ctx.complete(removed_count=removed_cnt)

        db.refresh(removed_target)
        assert removed_target.source_presence_status == "removed_from_source"
        assert removed_target.is_active is False
        assert removed_target.removed_at is not None

        # Restore it so test DB stays clean
        removed_target.source_presence_status = "present_in_source"
        removed_target.is_active = True
        removed_target.removed_at = None
        db.commit()
    finally:
        db.close()
