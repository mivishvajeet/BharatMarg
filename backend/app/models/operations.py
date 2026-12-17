from datetime import date, datetime, time, timezone
from sqlalchemy import (
    Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, Time, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base, GeometryColumn


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Operator(Base):
    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    name_local: Mapped[str | None] = mapped_column(String(255))
    mode_id: Mapped[int] = mapped_column(ForeignKey("transport_modes.id"), nullable=False, index=True)
    operator_type: Mapped[str] = mapped_column(String(64), nullable=False)
    state_id: Mapped[int | None] = mapped_column(ForeignKey("states.id"), index=True)
    official_url: Mapped[str | None] = mapped_column(String(512))
    reporting_level: Mapped[str] = mapped_column(String(32), nullable=False, default="state")
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    mode: Mapped["TransportMode"] = relationship("TransportMode")


class Service(Base):
    __tablename__ = "services"
    __table_args__ = (
        UniqueConstraint("source_id", "external_service_id", name="uq_service_source_ext_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), nullable=False, index=True)
    mode_id: Mapped[int] = mapped_column(ForeignKey("transport_modes.id"), nullable=False, index=True)
    external_service_id: Mapped[str] = mapped_column(String(128), nullable=False)
    service_code: Mapped[str | None] = mapped_column(String(64), index=True)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    name_local: Mapped[str | None] = mapped_column(String(255))
    service_type: Mapped[str] = mapped_column(String(64), nullable=False, default="Regular")
    line_color: Mapped[str | None] = mapped_column(String(32))
    opening_date: Mapped[date | None] = mapped_column(Date)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    reporting_period_id: Mapped[int | None] = mapped_column(ForeignKey("reporting_periods.id"))
    last_verified_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    operator: Mapped["Operator"] = relationship()
    directions: Mapped[list["ServiceDirection"]] = relationship(back_populates="service")
    calendars: Mapped[list["ServiceCalendar"]] = relationship(back_populates="service")


class ServiceDirection(Base):
    __tablename__ = "service_directions"
    __table_args__ = (
        UniqueConstraint("service_id", "direction_code", name="uq_service_direction_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"), nullable=False, index=True)
    direction_code: Mapped[str] = mapped_column(String(32), nullable=False)
    headsign_en: Mapped[str] = mapped_column(String(255), nullable=False)
    headsign_local: Mapped[str | None] = mapped_column(String(255))
    origin_facility_id: Mapped[int | None] = mapped_column(ForeignKey("facilities.id"))
    destination_facility_id: Mapped[int | None] = mapped_column(ForeignKey("facilities.id"))

    service: Mapped["Service"] = relationship(back_populates="directions")
    routes: Mapped[list["Route"]] = relationship(back_populates="service_direction")


class Route(Base):
    __tablename__ = "routes"
    __table_args__ = (
        UniqueConstraint("source_id", "external_route_id", name="uq_route_source_ext_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_direction_id: Mapped[int] = mapped_column(ForeignKey("service_directions.id"), nullable=False, index=True)
    external_route_id: Mapped[str] = mapped_column(String(128), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    evidence_type: Mapped[str] = mapped_column(String(32), nullable=False, default="stops_only")
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    reporting_period_id: Mapped[int | None] = mapped_column(ForeignKey("reporting_periods.id"))
    last_verified_at: Mapped[date | None] = mapped_column(Date)

    service_direction: Mapped["ServiceDirection"] = relationship(back_populates="routes")
    shapes: Mapped[list["RouteShape"]] = relationship(back_populates="route")
    stops: Mapped[list["OrderedStop"]] = relationship(back_populates="route", order_by="OrderedStop.stop_sequence")


class RouteShape(Base):
    __tablename__ = "route_shapes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("routes.id"), nullable=False, index=True)
    geom: Mapped[str] = mapped_column(GeometryColumn("LINESTRING", 4326), nullable=False)
    length_meters: Mapped[float | None] = mapped_column(Float)
    evidence_type: Mapped[str] = mapped_column(String(32), nullable=False, default="estimated_road")
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)

    route: Mapped["Route"] = relationship(back_populates="shapes")


class OrderedStop(Base):
    __tablename__ = "ordered_stops"
    __table_args__ = (
        UniqueConstraint("route_id", "stop_sequence", name="uq_route_stop_seq"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("routes.id"), nullable=False, index=True)
    facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    stop_sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    stop_name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    stop_name_local: Mapped[str | None] = mapped_column(String(255))
    distance_from_start_km: Mapped[float | None] = mapped_column(Float)
    arrival_offset_min: Mapped[int | None] = mapped_column(Integer)
    departure_offset_min: Mapped[int | None] = mapped_column(Integer)
    boarding_allowed: Mapped[bool] = mapped_column(Boolean, default=True)
    alighting_allowed: Mapped[bool] = mapped_column(Boolean, default=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)

    route: Mapped["Route"] = relationship(back_populates="stops")
    facility: Mapped["Facility"] = relationship()


class ServiceCalendar(Base):
    __tablename__ = "service_calendars"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"), nullable=False, index=True)
    monday: Mapped[bool] = mapped_column(Boolean, default=True)
    tuesday: Mapped[bool] = mapped_column(Boolean, default=True)
    wednesday: Mapped[bool] = mapped_column(Boolean, default=True)
    thursday: Mapped[bool] = mapped_column(Boolean, default=True)
    friday: Mapped[bool] = mapped_column(Boolean, default=True)
    saturday: Mapped[bool] = mapped_column(Boolean, default=True)
    sunday: Mapped[bool] = mapped_column(Boolean, default=True)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    exceptions_note: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)

    service: Mapped["Service"] = relationship(back_populates="calendars")


class Timetable(Base):
    __tablename__ = "timetables"
    __table_args__ = (
        Index("ix_timetable_dir_trip", "service_direction_id", "trip_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_direction_id: Mapped[int] = mapped_column(ForeignKey("service_directions.id"), nullable=False, index=True)
    trip_code: Mapped[str] = mapped_column(String(64), nullable=False)
    calendar_id: Mapped[int | None] = mapped_column(ForeignKey("service_calendars.id"))
    stop_id: Mapped[int] = mapped_column(ForeignKey("ordered_stops.id"), nullable=False, index=True)
    arrival_time: Mapped[time | None] = mapped_column(Time)
    departure_time: Mapped[time | None] = mapped_column(Time)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    reporting_period_id: Mapped[int | None] = mapped_column(ForeignKey("reporting_periods.id"))
    last_verified_at: Mapped[date | None] = mapped_column(Date)


class Transfer(Base):
    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    from_facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    to_facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    min_transfer_minutes: Mapped[int | None] = mapped_column(Integer)
    walking_distance_meters: Mapped[float | None] = mapped_column(Float)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    evidence_description: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    last_verified_at: Mapped[date | None] = mapped_column(Date)


class OperatorStatistic(Base):
    __tablename__ = "operator_statistics"
    __table_args__ = (
        UniqueConstraint(
            "operator_id", "reporting_period_id", "geographic_level", "geographic_entity_id",
            name="uq_operator_stat_scope"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), nullable=False, index=True)
    reporting_period_id: Mapped[int] = mapped_column(ForeignKey("reporting_periods.id"), nullable=False)
    geographic_level: Mapped[str] = mapped_column(String(32), nullable=False)
    geographic_entity_id: Mapped[int | None] = mapped_column(Integer)
    fleet_size: Mapped[int | None] = mapped_column(Integer)
    daily_passengers: Mapped[int | None] = mapped_column(Integer)
    daily_schedules: Mapped[int | None] = mapped_column(Integer)
    route_count: Mapped[int | None] = mapped_column(Integer)
    revenue_crore: Mapped[float | None] = mapped_column(Float)
    staff_count: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    last_verified_at: Mapped[date | None] = mapped_column(Date)


class OperationalStatistic(Base):
    __tablename__ = "operational_statistics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mode_id: Mapped[int] = mapped_column(ForeignKey("transport_modes.id"), nullable=False)
    reporting_period_id: Mapped[int] = mapped_column(ForeignKey("reporting_periods.id"), nullable=False)
    geographic_level: Mapped[str] = mapped_column(String(32), nullable=False)
    geographic_entity_id: Mapped[int | None] = mapped_column(Integer)
    metric_name: Mapped[str] = mapped_column(String(128), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    last_verified_at: Mapped[date | None] = mapped_column(Date)


class TrafficStatistic(Base):
    __tablename__ = "traffic_statistics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    facility_id: Mapped[int] = mapped_column(ForeignKey("facilities.id"), nullable=False, index=True)
    reporting_period_id: Mapped[int] = mapped_column(ForeignKey("reporting_periods.id"), nullable=False)
    passenger_count: Mapped[int | None] = mapped_column(Integer)
    aircraft_movements: Mapped[int | None] = mapped_column(Integer)
    freight_tonnes: Mapped[float | None] = mapped_column(Float)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    last_verified_at: Mapped[date | None] = mapped_column(Date)
