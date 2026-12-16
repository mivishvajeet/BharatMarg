from datetime import date, datetime, timezone
from sqlalchemy import (
    Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base, GeometryColumn


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TransportMode(Base):
    __tablename__ = "transport_modes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False, index=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_mr: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    display_order: Mapped[int] = mapped_column(Integer, default=0)


class FacilityType(Base):
    __tablename__ = "facility_types"
    __table_args__ = (
        UniqueConstraint("mode_id", "code", name="uq_facility_type_mode_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mode_id: Mapped[int] = mapped_column(ForeignKey("transport_modes.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(48), nullable=False)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    name_mr: Mapped[str | None] = mapped_column(String(128))
    category: Mapped[str] = mapped_column(String(32), nullable=False, default="station")


class Facility(Base):
    __tablename__ = "facilities"
    __table_args__ = (
        UniqueConstraint("source_id", "external_source_id", name="uq_facility_source_ext_id"),
        Index("ix_facilities_coords", "lat", "lon"),
        Index("ix_facilities_mode_state", "mode_id", "state_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mode_id: Mapped[int] = mapped_column(ForeignKey("transport_modes.id"), nullable=False, index=True)
    facility_type_id: Mapped[int] = mapped_column(ForeignKey("facility_types.id"), nullable=False)
    external_source_id: Mapped[str] = mapped_column(String(128), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(255))
    code: Mapped[str | None] = mapped_column(String(32), index=True)
    state_id: Mapped[int | None] = mapped_column(ForeignKey("states.id"), index=True)
    district_id: Mapped[int | None] = mapped_column(ForeignKey("districts.id"), index=True)
    subdistrict_id: Mapped[int | None] = mapped_column(ForeignKey("subdistricts.id"), index=True)
    village_id: Mapped[int | None] = mapped_column(ForeignKey("villages.id"), index=True)
    city_id: Mapped[int | None] = mapped_column(ForeignKey("cities.id"), index=True)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    geom: Mapped[str | None] = mapped_column(GeometryColumn("POINT", 4326))
    station_category: Mapped[str | None] = mapped_column(String(32))
    railway_zone: Mapped[str | None] = mapped_column(String(32))
    railway_division: Mapped[str | None] = mapped_column(String(64))
    address: Mapped[str | None] = mapped_column(Text)
    is_interchange: Mapped[bool] = mapped_column(Boolean, default=False)
    source_presence_status: Mapped[str] = mapped_column(String(32), nullable=False, default="present_in_source")
    data_quality_status: Mapped[str] = mapped_column(String(32), nullable=False, default="valid")
    operational_status: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")
    verification_status: Mapped[str] = mapped_column(String(32), nullable=False, default="unverified")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    removed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False, index=True)
    source_record_id: Mapped[int | None] = mapped_column(ForeignKey("source_records.id"))
    last_verified_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    mode: Mapped["TransportMode"] = relationship()
    facility_type: Mapped["FacilityType"] = relationship()
    entrances: Mapped[list["FacilityEntrance"]] = relationship(back_populates="facility")


class FacilityEntrance(Base):
    __tablename__ = "facility_entrances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    name_local: Mapped[str | None] = mapped_column(String(128))
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    geom: Mapped[str | None] = mapped_column(GeometryColumn("POINT", 4326))
    is_accessible: Mapped[bool] = mapped_column(Boolean, default=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    last_verified_at: Mapped[date | None] = mapped_column(Date)

    facility: Mapped["Facility"] = relationship(back_populates="entrances")


class FacilityAccessPath(Base):
    __tablename__ = "facility_access_paths"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    from_facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    to_facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    from_entrance_id: Mapped[int | None] = mapped_column(ForeignKey("facility_entrances.id"))
    to_entrance_id: Mapped[int | None] = mapped_column(ForeignKey("facility_entrances.id"))
    access_type: Mapped[str] = mapped_column(String(32), nullable=False, default="pedestrian")
    distance_meters: Mapped[float | None] = mapped_column(Float)
    distance_method: Mapped[str] = mapped_column(String(32), nullable=False, default="verified_walking")
    is_verified_interchange: Mapped[bool] = mapped_column(Boolean, default=False)
    evidence_notes: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    last_verified_at: Mapped[date | None] = mapped_column(Date)
