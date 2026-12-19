import json
from pathlib import Path
from shapely.geometry import Point, shape
from geoalchemy2.shape import to_shape
from shapely.strtree import STRtree
from sqlalchemy.orm import Session

from app.config import settings
from app.etl.pipeline import IngestionContext
from app.etl.validator import validate_coordinates
from app.models import (
    AdministrativeBoundary,
    DataSource,
    District,
    Facility,
    FacilityType,
    TransportMode,
)


def _build_district_spatial_index(db: Session):
    """Builds a Shapely STRtree of all district boundaries for spatial assignment."""
    districts = {d.id: d for d in db.query(District).all()}
    boundaries = (
        db.query(AdministrativeBoundary)
        .filter(AdministrativeBoundary.entity_type == "district")
        .all()
    )
    geoms = []
    meta = []
    for b in boundaries:
        d = districts.get(b.entity_id)
        if not d:
            continue
        geom_value = b.simplified_geom or b.geom
        if geom_value is None:
            continue
        # PostGIS returns GeoAlchemy WKBElement objects; SQLite stores GeoJSON text.
        # Handle both representations so the same ETL works in CI and local development.
        if isinstance(geom_value, str):
            shp = shape(json.loads(geom_value))
        else:
            shp = to_shape(geom_value)
        geoms.append(shp)
        meta.append((d.id, d.state_id))

    tree = STRtree(geoms) if geoms else None
    return tree, geoms, meta


def _find_district_state(tree, geoms, meta, lon: float, lat: float) -> tuple[int | None, int | None]:
    if tree is None:
        return None, None
    pt = Point(lon, lat)
    for idx in tree.query(pt):
        if geoms[idx].contains(pt):
            return meta[idx]
    return None, None


def _ingest_osm_file(
    db: Session,
    src: DataSource,
    file_path: Path,
    mode_code: str,
    default_ft_code: str,
    tree,
    geoms,
    meta,
) -> dict:
    mode = db.query(TransportMode).filter(TransportMode.code == mode_code).first()
    ft = db.query(FacilityType).filter(FacilityType.mode_id == mode.id, FacilityType.code == default_ft_code).first()
    report_dir = Path(settings.DATA_DIR) / "reports"

    with IngestionContext(db, src, file_path) as ctx:
        if not file_path.exists():
            return ctx.fail(f"Missing source file: {file_path}", report_dir)

        data = json.loads(file_path.read_text(encoding="utf-8"))
        seen_ids: set[str] = set()

        for idx, el in enumerate(data.get("elements", []), start=1):
            tags = el.get("tags") or {}
            op_tag = str(tags.get("operator") or "").lower()
            if "zupeshawar" in op_tag or "peshawar" in op_tag:
                continue
            name = (tags.get("name:en") or tags.get("name") or "").strip()
            if not name:
                continue

            lat = el.get("lat") or (el.get("center") or {}).get("lat")
            lon = el.get("lon") or (el.get("center") or {}).get("lon")
            ext_id = f"osm-{mode_code}-{el.get('type', 'n')}-{el.get('id')}"

            issues = validate_coordinates(lat, lon)
            if issues:
                for issue in issues:
                    ctx.log_error(issue.error_code, issue.error_message, idx, ext_id, tags)
                continue

            lat_f, lon_f = float(lat), float(lon)
            dist_id, state_id = _find_district_state(tree, geoms, meta, lon_f, lat_f)
            if state_id is None:
                continue

            seen_ids.add(ext_id)
            src_rec, status = ctx.upsert_source_record(ext_id, {"name": name, "lat": lat_f, "lon": lon_f, "tags": tags})
            if status == "unchanged":
                fac = db.query(Facility).filter(Facility.source_id == src.id, Facility.external_source_id == ext_id).first()
                if fac:
                    if not fac.is_active:
                        fac.is_active = True
                        fac.source_presence_status = "present_in_source"
                        fac.removed_at = None
                    continue

            local_name = (
                tags.get("name:mr") or tags.get("name:hi") or tags.get("name:ta")
                or tags.get("name:te") or tags.get("name:kn") or tags.get("name:ml")
                or tags.get("name:bn") or tags.get("name:gu")
            )

            fac = db.query(Facility).filter(Facility.source_id == src.id, Facility.external_source_id == ext_id).first()
            if not fac:
                db.add(
                    Facility(
                        mode_id=mode.id,
                        facility_type_id=ft.id,
                        source_id=src.id,
                        source_record_id=src_rec.id,
                        external_source_id=ext_id,
                        name_en=name[:255],
                        name_local=local_name[:255] if local_name else None,
                        code=tags.get("ref")[:32] if tags.get("ref") else None,
                        state_id=state_id,
                        district_id=dist_id,
                        lat=lat_f,
                        lon=lon_f,
                        geom=f"POINT({lon_f} {lat_f})",
                        address=tags.get("addr:full") or tags.get("addr:city"),
                        is_interchange=(mode_code == "metro" and ("interchange" in name.lower() or "," in (tags.get("line") or ""))),
                        source_presence_status="present_in_source",
                        data_quality_status="valid",
                        operational_status="unknown",
                        verification_status="unverified",
                        last_verified_at=None,
                    )
                )
                if idx % 500 == 0:
                    db.flush()

        return ctx.complete(report_dir)


def ingest_all_india_osm(db: Session) -> dict:
    src = db.query(DataSource).filter(DataSource.source_code == "OSM_INDIA_TRANSIT").first()
    if not src:
        src = DataSource(
            source_code="OSM_INDIA_TRANSIT",
            dataset_name="OpenStreetMap India — Bus Stations, Metro Stations & Ferry Terminals",
            publisher="OpenStreetMap Contributors (via Overpass API)",
            official_url="https://www.openstreetmap.org/",
            geographic_coverage="All India (36 States & Union Territories)",
            reporting_period="2026",
            data_format="OSM JSON",
            reuse_terms="Open Database License (ODbL 1.0)",
            attribution_text="Source: OpenStreetMap contributors (ODbL)",
            refresh_frequency="Periodic",
            known_limitations="Community-mapped facilities; bus/ferry timetables are not included and are marked unavailable.",
            original_source_id="OSM-IN-OVERPASS",
            import_status="imported",
        )
        db.add(src)
        db.flush()

    tree, geoms, meta = _build_district_spatial_index(db)
    base = Path(settings.DATA_DIR) / "sources"

    bus_res = _ingest_osm_file(db, src, base / "osm_india_bus.json", "bus", "bus_stand", tree, geoms, meta)
    metro_res = _ingest_osm_file(db, src, base / "osm_india_metro.json", "metro", "metro_station", tree, geoms, meta)
    ferry_res = _ingest_osm_file(db, src, base / "osm_india_ferry.json", "water", "ferry_terminal", tree, geoms, meta)
    return {"bus": bus_res, "metro": metro_res, "water": ferry_res}
