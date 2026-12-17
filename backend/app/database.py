from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.types import Text, TypeDecorator

from app.config import settings


class GeometryColumn(TypeDecorator):
    """
    Portable geometry column:
    - Uses PostGIS GEOMETRY(geom_type, 4326) on PostgreSQL.
    - Stores WKT/GeoJSON text on SQLite so migrations, ETL, and tests run identically without a local Postgres daemon.
    """
    impl = Text
    cache_ok = True
    # GeoAlchemy2's table DDL hooks inspect this attribute on every column.
    # Spatial indexes are created explicitly by our Alembic migrations.
    spatial_index = False

    def __init__(self, geometry_type: str = "GEOMETRY", srid: int = 4326):
        super().__init__()
        self.geometry_type = geometry_type
        self.srid = srid

    def load_dialect_impl(self, dialect):
        # GeoAlchemy2 inspects TypeDecorator instances before a dialect is
        # available. Fall back to the portable representation in that case.
        if dialect is not None and dialect.name == "postgresql":
            from geoalchemy2 import Geometry
            return dialect.type_descriptor(Geometry(geometry_type=self.geometry_type, srid=self.srid))
        return dialect.type_descriptor(Text()) if dialect is not None else Text()


def _create_engine():
    url = settings.DATABASE_URL
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    eng = create_engine(url, connect_args=connect_args, pool_pre_ping=True)

    if url.startswith("sqlite"):
        @event.listens_for(eng, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return eng


engine = _create_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
