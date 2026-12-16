from datetime import date, datetime, timezone
from sqlalchemy import (
    Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base, GeometryColumn


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class State(Base):
    __tablename__ = "states"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lgd_code: Mapped[str | None] = mapped_column(String(16), unique=True, nullable=True, index=True)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(128))
    state_type: Mapped[str] = mapped_column(String(32), nullable=False, default="State")
    iso_code: Mapped[str | None] = mapped_column(String(16))
    census_code: Mapped[str | None] = mapped_column(String(16))
    local_terminology_subdistrict: Mapped[str] = mapped_column(String(32), default="Subdistrict")
    centroid_lat: Mapped[float | None] = mapped_column(Float)
    centroid_lon: Mapped[float | None] = mapped_column(Float)
    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    parent_history_note: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    districts: Mapped[list["District"]] = relationship(back_populates="state")


class District(Base):
    __tablename__ = "districts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    state_id: Mapped[int] = mapped_column(ForeignKey("states.id"), nullable=False, index=True)
    lgd_code: Mapped[str | None] = mapped_column(String(16), unique=True, nullable=True, index=True)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(128))
    census_code: Mapped[str | None] = mapped_column(String(16))
    centroid_lat: Mapped[float | None] = mapped_column(Float)
    centroid_lon: Mapped[float | None] = mapped_column(Float)
    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    parent_history_note: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    state: Mapped["State"] = relationship(back_populates="districts")
    subdistricts: Mapped[list["Subdistrict"]] = relationship(back_populates="district")


class Subdistrict(Base):
    __tablename__ = "subdistricts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id"), nullable=False, index=True)
    state_id: Mapped[int] = mapped_column(ForeignKey("states.id"), nullable=False, index=True)
    lgd_code: Mapped[str | None] = mapped_column(String(16), unique=True, nullable=True, index=True)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(128))
    unit_type: Mapped[str] = mapped_column(String(32), default="Taluka")
    census_code: Mapped[str | None] = mapped_column(String(16))
    centroid_lat: Mapped[float | None] = mapped_column(Float)
    centroid_lon: Mapped[float | None] = mapped_column(Float)
    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    parent_history_note: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    district: Mapped["District"] = relationship(back_populates="subdistricts")
    villages: Mapped[list["Village"]] = relationship(back_populates="subdistrict")


class Village(Base):
    __tablename__ = "villages"
    __table_args__ = (
        Index("ix_villages_coords", "centroid_lat", "centroid_lon"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subdistrict_id: Mapped[int] = mapped_column(ForeignKey("subdistricts.id"), nullable=False, index=True)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id"), nullable=False, index=True)
    state_id: Mapped[int] = mapped_column(ForeignKey("states.id"), nullable=False, index=True)
    lgd_code: Mapped[str] = mapped_column(String(24), unique=True, nullable=False, index=True)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(160))
    census_code: Mapped[str | None] = mapped_column(String(24))
    population: Mapped[int | None] = mapped_column(Integer)
    census_year: Mapped[int | None] = mapped_column(Integer)
    centroid_lat: Mapped[float | None] = mapped_column(Float)
    centroid_lon: Mapped[float | None] = mapped_column(Float)
    geom: Mapped[str | None] = mapped_column(GeometryColumn("POINT", 4326))
    access_status: Mapped[str] = mapped_column(String(32), nullable=False, default="data_unavailable")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    subdistrict: Mapped["Subdistrict"] = relationship(back_populates="villages")


class City(Base):
    __tablename__ = "cities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    state_id: Mapped[int] = mapped_column(ForeignKey("states.id"), nullable=False, index=True)
    district_id: Mapped[int | None] = mapped_column(ForeignKey("districts.id"), index=True)
    subdistrict_id: Mapped[int | None] = mapped_column(ForeignKey("subdistricts.id"))
    lgd_code: Mapped[str | None] = mapped_column(String(24), unique=True, index=True)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(160))
    city_type: Mapped[str] = mapped_column(String(64), default="City")
    population: Mapped[int | None] = mapped_column(Integer)
    census_year: Mapped[int | None] = mapped_column(Integer)
    centroid_lat: Mapped[float | None] = mapped_column(Float)
    centroid_lon: Mapped[float | None] = mapped_column(Float)
    geom: Mapped[str | None] = mapped_column(GeometryColumn("POINT", 4326))
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class AdministrativeBoundary(Base):
    __tablename__ = "administrative_boundaries"
    __table_args__ = (
        Index("ix_admin_boundary_entity", "entity_type", "entity_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    entity_id: Mapped[int] = mapped_column(Integer, nullable=False)
    geom: Mapped[str] = mapped_column(GeometryColumn("MULTIPOLYGON", 4326), nullable=False)
    simplified_geom: Mapped[str | None] = mapped_column(GeometryColumn("MULTIPOLYGON", 4326))
    publisher: Mapped[str] = mapped_column(String(255), nullable=False)
    publication_date: Mapped[date | None] = mapped_column(Date)
    resolution: Mapped[str | None] = mapped_column(String(64))
    license_terms: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class GeographicAlias(Base):
    __tablename__ = "geographic_aliases"
    __table_args__ = (
        Index("ix_geo_alias_lookup", "alias_name"),
        Index("ix_geo_alias_entity", "entity_type", "entity_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    entity_id: Mapped[int] = mapped_column(Integer, nullable=False)
    alias_name: Mapped[str] = mapped_column(String(160), nullable=False)
    language_code: Mapped[str] = mapped_column(String(16), default="en")
    alias_type: Mapped[str] = mapped_column(String(32), default="alternative_spelling")
    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)
