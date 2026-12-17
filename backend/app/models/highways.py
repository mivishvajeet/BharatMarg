from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base, GeometryColumn


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class HighwaySegment(Base):
    """A state-scoped line segment; cross-state highways are partitioned by state."""
    __tablename__ = "highway_segments"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_highway_segment_source_external"),
        Index("ix_highway_segments_code_state", "highway_code", "state_id"),
        Index("ix_highway_segments_type_status", "highway_type", "status"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(160), nullable=False)
    highway_type: Mapped[str] = mapped_column(String(24), nullable=False)  # NH / SH / EXPRESSWAY
    highway_code: Mapped[str | None] = mapped_column(String(32), index=True)
    old_highway_code: Mapped[str | None] = mapped_column(String(32))
    name: Mapped[str | None] = mapped_column(String(255))
    state_id: Mapped[int | None] = mapped_column(ForeignKey("states.id"), index=True)
    state_name: Mapped[str | None] = mapped_column(String(128), index=True)
    length_km: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")
    agency: Mapped[str | None] = mapped_column(String(128))
    geometry: Mapped[str | None] = mapped_column(GeometryColumn("MULTILINESTRING", 4326))
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    source_record_id: Mapped[int | None] = mapped_column(ForeignKey("source_records.id"))
    as_of_date: Mapped[date | None] = mapped_column(Date)
    last_verified_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class HighwayStatusRecord(Base):
    __tablename__ = "highway_status_records"
    __table_args__ = (
        Index("ix_highway_status_code_state", "highway_code", "state_name"),
        Index("ix_highway_status_state_status", "state_name", "status"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    highway_code: Mapped[str | None] = mapped_column(String(32), index=True)
    state_name: Mapped[str] = mapped_column(String(128), nullable=False)
    project_name: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    length_km: Mapped[float | None] = mapped_column(Float)
    agency: Mapped[str | None] = mapped_column(String(128))
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    source_record_id: Mapped[int | None] = mapped_column(ForeignKey("source_records.id"))
    as_of_date: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)


class TollPlaza(Base):
    __tablename__ = "toll_plazas"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_toll_plaza_source_external"),
        Index("ix_toll_plazas_highway_state", "highway_code", "state_name"),
        Index("ix_toll_plazas_coords", "lat", "lon"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(160), nullable=False)
    plaza_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    highway_code: Mapped[str | None] = mapped_column(String(32), index=True)
    state_name: Mapped[str | None] = mapped_column(String(128), index=True)
    stretch_name: Mapped[str | None] = mapped_column(String(255))
    lat: Mapped[float | None] = mapped_column(Float)
    lon: Mapped[float | None] = mapped_column(Float)
    geom: Mapped[str | None] = mapped_column(GeometryColumn("POINT", 4326))
    is_etc_live: Mapped[bool | None] = mapped_column(Boolean)
    fee_rates_json: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    source_record_id: Mapped[int | None] = mapped_column(ForeignKey("source_records.id"))
    as_of_date: Mapped[date | None] = mapped_column(Date)
    last_verified_at: Mapped[date | None] = mapped_column(Date)
    match_method: Mapped[str | None] = mapped_column(String(32))
    match_confidence: Mapped[float | None] = mapped_column(Float)