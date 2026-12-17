from datetime import date, datetime, timezone
from sqlalchemy import (
    Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ReportingPeriod(Base):
    __tablename__ = "reporting_periods"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    label: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    fiscal_year: Mapped[str | None] = mapped_column(String(16))


class DataSource(Base):
    __tablename__ = "data_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    dataset_name: Mapped[str] = mapped_column(String(255), nullable=False)
    publisher: Mapped[str] = mapped_column(String(255), nullable=False)
    official_url: Mapped[str] = mapped_column(String(512), nullable=False)
    geographic_coverage: Mapped[str] = mapped_column(String(255), nullable=False)
    reporting_period: Mapped[str | None] = mapped_column(String(128))
    data_format: Mapped[str] = mapped_column(String(64), nullable=False)
    reuse_terms: Mapped[str] = mapped_column(Text, nullable=False)
    attribution_text: Mapped[str] = mapped_column(Text, nullable=False)
    refresh_frequency: Mapped[str | None] = mapped_column(String(128))
    last_retrieval_date: Mapped[date | None] = mapped_column(Date)
    last_verification_date: Mapped[date | None] = mapped_column(Date)
    known_limitations: Mapped[str | None] = mapped_column(Text)
    original_source_id: Mapped[str | None] = mapped_column(String(128))
    import_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    source_files: Mapped[list["SourceFile"]] = relationship(back_populates="source")
    import_jobs: Mapped[list["ImportJob"]] = relationship(back_populates="source")


class SourceFile(Base):
    __tablename__ = "source_files"
    __table_args__ = (
        UniqueConstraint("source_id", "file_hash_sha256", name="uq_source_file_hash"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_hash_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)

    source: Mapped["DataSource"] = relationship(back_populates="source_files")


class SourceRecord(Base):
    __tablename__ = "source_records"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_source_record_ext_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    source_file_id: Mapped[int | None] = mapped_column(ForeignKey("source_files.id"))
    external_id: Mapped[str] = mapped_column(String(128), nullable=False)
    raw_payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    record_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ImportJob(Base):
    __tablename__ = "import_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    source_file_id: Mapped[int | None] = mapped_column(ForeignKey("source_files.id"))
    pipeline_version: Mapped[str] = mapped_column(String(32), nullable=False, default="1.0.0")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="running")
    records_processed: Mapped[int] = mapped_column(Integer, default=0)
    records_new: Mapped[int] = mapped_column(Integer, default=0)
    records_updated: Mapped[int] = mapped_column(Integer, default=0)
    records_unchanged: Mapped[int] = mapped_column(Integer, default=0)
    records_rejected: Mapped[int] = mapped_column(Integer, default=0)
    records_unmatched: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)
    summary_json: Mapped[str | None] = mapped_column(Text)

    source: Mapped["DataSource"] = relationship(back_populates="import_jobs")
    errors: Mapped[list["ImportError"]] = relationship(back_populates="import_job")


class ImportError(Base):
    __tablename__ = "import_errors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    import_job_id: Mapped[int] = mapped_column(ForeignKey("import_jobs.id"), nullable=False, index=True)
    row_number: Mapped[int | None] = mapped_column(Integer)
    external_id: Mapped[str | None] = mapped_column(String(128))
    error_code: Mapped[str] = mapped_column(String(64), nullable=False)
    error_message: Mapped[str] = mapped_column(Text, nullable=False)
    raw_data_json: Mapped[str | None] = mapped_column(Text)

    import_job: Mapped["ImportJob"] = relationship(back_populates="errors")


class PlaceReconciliation(Base):
    __tablename__ = "place_reconciliation"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    import_job_id: Mapped[int | None] = mapped_column(ForeignKey("import_jobs.id"), index=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    external_id: Mapped[str] = mapped_column(String(128), nullable=False)
    raw_place_name: Mapped[str] = mapped_column(String(255), nullable=False)
    raw_parent_name: Mapped[str | None] = mapped_column(String(255))
    raw_state_name: Mapped[str | None] = mapped_column(String(128))
    candidate_entity_type: Mapped[str | None] = mapped_column(String(32))
    candidate_entity_id: Mapped[int | None] = mapped_column(Integer)
    match_status: Mapped[str] = mapped_column(String(32), nullable=False, default="unmatched")
    confidence_score: Mapped[float | None] = mapped_column(Float)
    resolution_notes: Mapped[str | None] = mapped_column(Text)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class VerificationRecord(Base):
    __tablename__ = "verification_records"
    __table_args__ = (
        Index("ix_verification_entity", "entity_type", "entity_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[int] = mapped_column(Integer, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), nullable=False)
    verified_by: Mapped[str | None] = mapped_column(String(128))
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    evidence_url: Mapped[str | None] = mapped_column(String(512))
    notes: Mapped[str | None] = mapped_column(Text)


class CoverageAssessment(Base):
    __tablename__ = "coverage_assessments"
    __table_args__ = (
        UniqueConstraint(
            "geographic_level", "geographic_entity_id", "mode_id",
            name="uq_coverage_geo_mode"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    geographic_level: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    geographic_entity_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    mode_id: Mapped[int | None] = mapped_column(ForeignKey("transport_modes.id"), index=True)
    facility_locations_status: Mapped[str] = mapped_column(String(32), nullable=False, default="data_unavailable")
    route_paths_status: Mapped[str] = mapped_column(String(32), nullable=False, default="data_unavailable")
    timetables_status: Mapped[str] = mapped_column(String(32), nullable=False, default="data_unavailable")
    operational_stats_status: Mapped[str] = mapped_column(String(32), nullable=False, default="data_unavailable")
    reporting_period_id: Mapped[int | None] = mapped_column(ForeignKey("reporting_periods.id"))
    last_verified_at: Mapped[date | None] = mapped_column(Date)
    total_villages: Mapped[int] = mapped_column(Integer, default=0)
    confirmed_service_villages: Mapped[int] = mapped_column(Integer, default=0)
    confirmed_gap_villages: Mapped[int] = mapped_column(Integer, default=0)
    awaiting_verification_villages: Mapped[int] = mapped_column(Integer, default=0)
    data_unavailable_villages: Mapped[int] = mapped_column(Integer, default=0)
    service_definition_text: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
