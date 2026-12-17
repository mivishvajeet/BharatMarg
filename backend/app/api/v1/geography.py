import json
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import or_, text
from geoalchemy2.shape import to_shape
from shapely.geometry import mapping
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import (
    AdministrativeBoundary,
    District,
    Facility,
    GeographicAlias,
    Operator,
    Service,
    State,
    Subdistrict,
    TransportMode,
    Village,
)

router = APIRouter(prefix="/geography", tags=["Geography & Search"])
limiter = Limiter(key_func=get_remote_address)

_BASEMAP_CACHE: dict | None = None


def _geometry_to_geojson(geometry_value):
    """Serialize geometry values from both SQLite text and PostGIS WKBElement."""
    if geometry_value is None:
        return None
    if isinstance(geometry_value, str):
        return json.loads(geometry_value)
    return mapping(to_shape(geometry_value))


@router.get("/map-config")
def get_map_config(db: Session = Depends(get_db)):
    """Advertise the best boundary delivery mode supported by this database."""
    vector_tiles_enabled = db.get_bind().dialect.name == "postgresql"
    return {
        "vector_tiles_enabled": vector_tiles_enabled,
        "tile_url": "/api/v1/geography/tiles/{z}/{x}/{y}.pbf",
        "tile_max_zoom": 14,
        "available_layers": ["states", "districts", "subdistricts", "villages", "cities"],
    }


@router.get("/tiles/{z}/{x}/{y}.pbf")
def get_geography_vector_tile(
    z: int,
    x: int,
    y: int,
    db: Session = Depends(get_db),
):
    """
    Build Mapbox Vector Tiles from PostGIS on demand.
    State polygons are dissolved from district boundaries; finer layers are served
    only when their corresponding administrative boundary records exist.
    """
    if z < 0 or z > 14:
        raise HTTPException(status_code=400, detail="Tile zoom must be between 0 and 14")
    tile_count = 1 << z
    if x < 0 or y < 0 or x >= tile_count or y >= tile_count:
        raise HTTPException(status_code=400, detail="Tile coordinates are outside the zoom range")
    if db.get_bind().dialect.name != "postgresql":
        raise HTTPException(status_code=501, detail="Vector tiles require PostgreSQL with PostGIS")

    statement = text("""
        WITH tile AS (
            SELECT ST_TileEnvelope(:z, :x, :y) AS envelope
        ),
        district_geometries AS (
            SELECT
                d.id AS district_id,
                d.state_id,
                d.name_en AS district_name,
                d.lgd_code,
                ST_Transform(COALESCE(ab.simplified_geom, ab.geom), 3857) AS geom
            FROM administrative_boundaries ab
            JOIN districts d ON d.id = ab.entity_id
            CROSS JOIN tile t
            WHERE ab.entity_type = 'district'
              AND ab.geom && ST_Transform(t.envelope, 4326)
              AND d.is_active = TRUE
        ),
        state_features AS (
            SELECT
                s.id AS id,
                s.id AS state_id,
                s.name_en AS name_en,
                ST_AsMVTGeom(ST_Union(dg.geom), t.envelope, 4096, 64, TRUE) AS geom
            FROM district_geometries dg
            JOIN states s ON s.id = dg.state_id
            CROSS JOIN tile t
            GROUP BY s.id, s.name_en, t.envelope
        ),
        district_features AS (
            SELECT
                dg.district_id AS id,
                dg.district_id AS district_id,
                dg.state_id,
                dg.district_name AS name_en,
                dg.lgd_code,
                ST_AsMVTGeom(dg.geom, t.envelope, 4096, 64, TRUE) AS geom
            FROM district_geometries dg
            CROSS JOIN tile t
        ),
        subdistrict_features AS (
            SELECT
                sd.id AS id,
                sd.id AS subdistrict_id,
                sd.district_id,
                sd.state_id,
                sd.name_en AS name_en,
                ST_AsMVTGeom(
                    ST_Transform(COALESCE(ab.simplified_geom, ab.geom), 3857),
                    t.envelope, 4096, 64, TRUE
                ) AS geom
            FROM administrative_boundaries ab
            JOIN subdistricts sd ON sd.id = ab.entity_id
            CROSS JOIN tile t
            WHERE ab.entity_type = 'subdistrict'
              AND ab.geom && ST_Transform(t.envelope, 4326)
              AND sd.is_active = TRUE
        ),
        village_features AS (
            SELECT
                v.id AS id,
                v.id AS village_id,
                v.subdistrict_id,
                v.district_id,
                v.state_id,
                v.name_en AS name_en,
                v.lgd_code,
                ST_AsMVTGeom(
                    ST_Transform(COALESCE(ab.simplified_geom, ab.geom), 3857),
                    t.envelope, 4096, 64, TRUE
                ) AS geom
            FROM administrative_boundaries ab
            JOIN villages v ON v.id = ab.entity_id
            CROSS JOIN tile t
            WHERE ab.entity_type = 'village'
              AND ab.geom && ST_Transform(t.envelope, 4326)
              AND v.is_active = TRUE
        ),
        city_features AS (
            SELECT
                c.id AS id,
                c.id AS city_id,
                c.state_id,
                c.district_id,
                c.name_en AS name_en,
                c.city_type,
                ST_AsMVTGeom(
                    ST_Transform(
                        COALESCE(c.geom, ST_SetSRID(ST_MakePoint(c.centroid_lon, c.centroid_lat), 4326)),
                        3857
                    ),
                    t.envelope, 4096, 64, TRUE
                ) AS geom
            FROM cities c
            CROSS JOIN tile t
            WHERE c.is_active = TRUE
              AND COALESCE(
                    c.geom,
                    ST_SetSRID(ST_MakePoint(c.centroid_lon, c.centroid_lat), 4326)
                  ) && ST_Transform(t.envelope, 4326)
        )
        SELECT
            COALESCE((SELECT ST_AsMVT(sf, 'states', 4096, 'geom') FROM state_features sf WHERE sf.geom IS NOT NULL), ''::bytea)
            ||
            COALESCE((SELECT ST_AsMVT(df, 'districts', 4096, 'geom') FROM district_features df WHERE df.geom IS NOT NULL), ''::bytea)
            ||
            COALESCE((SELECT ST_AsMVT(sdf, 'subdistricts', 4096, 'geom') FROM subdistrict_features sdf WHERE sdf.geom IS NOT NULL), ''::bytea)
            ||
            COALESCE((SELECT ST_AsMVT(vf, 'villages', 4096, 'geom') FROM village_features vf WHERE vf.geom IS NOT NULL), ''::bytea)
            ||
            COALESCE((SELECT ST_AsMVT(cf, 'cities', 4096, 'geom') FROM city_features cf WHERE cf.geom IS NOT NULL), ''::bytea)
    """)
    tile_data = db.execute(statement, {"z": z, "x": x, "y": y}).scalar()
    return Response(
        content=tile_data or b"",
        media_type="application/vnd.mapbox-vector-tile",
        headers={"Cache-Control": "public, max-age=43200"},
    )


@router.get("/basemap")
def get_india_vector_basemap(db: Session = Depends(get_db)):
    """
    Self-hosted India vector basemap built from local district & state boundaries.
    Eliminates external tile server dependencies and copyright overlays.
    """
    global _BASEMAP_CACHE
    if _BASEMAP_CACHE is not None:
        return _BASEMAP_CACHE

    states = {s.id: s for s in db.query(State).all()}
    districts = {d.id: d for d in db.query(District).all()}
    boundaries = (
        db.query(AdministrativeBoundary)
        .filter(AdministrativeBoundary.entity_type == "district")
        .all()
    )

    features = []
    for b in boundaries:
        d = districts.get(b.entity_id)
        if not d:
            continue
        st = states.get(d.state_id)
        geom_str = b.simplified_geom or b.geom
        if not geom_str:
            continue
        features.append({
            "type": "Feature",
            "geometry": _geometry_to_geojson(geom_str),
            "properties": {
                "district_id": d.id,
                "district_name": d.name_en,
                "state_id": d.state_id,
                "state_name": st.name_en if st else "",
                "lgd_code": d.lgd_code,
            },
        })

    _BASEMAP_CACHE = {"type": "FeatureCollection", "features": features}
    return _BASEMAP_CACHE


@router.get("/bhuvan-wms")
def proxy_bhuvan_wms_tile(
    bbox: str = Query(..., description="EPSG:3857 bounding box: minx,miny,maxx,maxy"),
):
    """
    Proxies official ISRO NRSC Bhuvan NGMaps WMS layers (State boundaries, District boundaries,
    and State labels) in EPSG:3857 for MapLibre GL JS without CORS issues.
    """
    parts = bbox.split(",")
    if len(parts) != 4:
        raise HTTPException(status_code=400, detail="Invalid bbox")
    try:
        [float(p) for p in parts]
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid numeric bbox")

    bhuvan_url = (
        "https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms"
        "?LAYERS=basemap:STATE_BDY_UPD,basemap:INDIA_DIST,basemap:india_state_labels"
        "&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES="
        "&FORMAT=image/png&TRANSPARENT=true&SRS=EPSG:3857"
        f"&BBOX={bbox}&WIDTH=256&HEIGHT=256"
    )
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(bhuvan_url)
        if resp.status_code == 200 and "image/png" in resp.headers.get("content-type", ""):
            return Response(
                content=resp.content,
                media_type="image/png",
                headers={"Cache-Control": "public, max-age=86400"},
            )
    except httpx.HTTPError:
        pass
    # Graceful 204 if Bhuvan upstream is temporarily unreachable (local vector basemap remains visible)
    return Response(status_code=204)


@router.get("/states")
def list_states(db: Session = Depends(get_db)):
    states = db.query(State).filter(State.is_active == True).order_by(State.name_en.asc()).all()  # noqa: E712
    return {
        "count": len(states),
        "items": [
            {
                "id": s.id,
                "lgd_code": s.lgd_code,
                "name_en": s.name_en,
                "name_local": s.name_local,
                "state_type": s.state_type,
                "iso_code": s.iso_code,
                "local_terminology_subdistrict": s.local_terminology_subdistrict,
                "centroid_lat": s.centroid_lat,
                "centroid_lon": s.centroid_lon,
            }
            for s in states
        ],
    }


@router.get("/districts")
def list_districts(
    state_id: int | None = Query(default=None),
    include_boundary: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    q = db.query(District).filter(District.is_active == True)  # noqa: E712
    if state_id is not None:
        q = q.filter(District.state_id == state_id)
    districts = q.order_by(District.name_en.asc()).all()

    boundaries_map = {}
    if include_boundary and districts:
        ids = [d.id for d in districts]
        bnds = (
            db.query(AdministrativeBoundary)
            .filter(AdministrativeBoundary.entity_type == "district", AdministrativeBoundary.entity_id.in_(ids))
            .all()
        )
        for b in bnds:
            boundaries_map[b.entity_id] = _geometry_to_geojson(b.simplified_geom or b.geom)

    items = []
    for d in districts:
        item = {
            "id": d.id,
            "state_id": d.state_id,
            "lgd_code": d.lgd_code,
            "name_en": d.name_en,
            "name_local": d.name_local,
            "census_code": d.census_code,
            "centroid_lat": d.centroid_lat,
            "centroid_lon": d.centroid_lon,
        }
        if include_boundary:
            item["boundary_geojson"] = boundaries_map.get(d.id)
        items.append(item)
    return {"count": len(items), "items": items}


@router.get("/subdistricts")
def list_subdistricts(
    district_id: int | None = Query(default=None),
    state_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Subdistrict).filter(Subdistrict.is_active == True)  # noqa: E712
    if district_id is not None:
        q = q.filter(Subdistrict.district_id == district_id)
    if state_id is not None:
        q = q.filter(Subdistrict.state_id == state_id)
    rows = q.order_by(Subdistrict.name_en.asc()).all()
    return {
        "count": len(rows),
        "items": [
            {
                "id": sd.id,
                "district_id": sd.district_id,
                "state_id": sd.state_id,
                "lgd_code": sd.lgd_code,
                "name_en": sd.name_en,
                "name_local": sd.name_local,
                "unit_type": sd.unit_type,
                "centroid_lat": sd.centroid_lat,
                "centroid_lon": sd.centroid_lon,
            }
            for sd in rows
        ],
    }


@router.get("/villages")
def list_villages(
    subdistrict_id: int | None = Query(default=None),
    district_id: int | None = Query(default=None),
    state_id: int | None = Query(default=None),
    access_status: str | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    q = db.query(Village).filter(Village.is_active == True)  # noqa: E712
    if subdistrict_id is not None:
        q = q.filter(Village.subdistrict_id == subdistrict_id)
    if district_id is not None:
        q = q.filter(Village.district_id == district_id)
    if state_id is not None:
        q = q.filter(Village.state_id == state_id)
    if access_status is not None:
        q = q.filter(Village.access_status == access_status)

    total = q.count()
    rows = q.order_by(Village.name_en.asc()).offset(offset).limit(limit).all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": v.id,
                "subdistrict_id": v.subdistrict_id,
                "district_id": v.district_id,
                "state_id": v.state_id,
                "lgd_code": v.lgd_code,
                "name_en": v.name_en,
                "name_local": v.name_local,
                "population": v.population,
                "census_year": v.census_year,
                "centroid_lat": v.centroid_lat,
                "centroid_lon": v.centroid_lon,
                "access_status": v.access_status,
            }
            for v in rows
        ],
    }


@router.get("/search")
@limiter.limit(settings.RATE_LIMIT_SEARCH)
def search_places_and_transport(
    request: Request,
    q: str = Query(min_length=2, max_length=100),
    limit: int = Query(default=20, le=50),
    db: Session = Depends(get_db),
):
    """
    Fast, disambiguated search across States, Districts, Subdistricts, Villages,
    Transport Facilities, Operators, and Services (English, local names & aliases).
    """
    pattern = f"%{q.strip()}%"
    results: list[dict] = []

    states_map = {s.id: s for s in db.query(State).all()}
    districts_map = {d.id: d for d in db.query(District).all()}
    subdistricts_map = {sd.id: sd for sd in db.query(Subdistrict).all()}
    modes_map = {m.id: m for m in db.query(TransportMode).all()}

    # 1. States
    for s in db.query(State).filter(or_(State.name_en.ilike(pattern), State.name_local.ilike(pattern))).limit(5):
        results.append({
            "entity_type": "state",
            "id": s.id,
            "name_en": s.name_en,
            "name_local": s.name_local,
            "lgd_code": s.lgd_code,
            "subtitle": s.state_type,
            "lat": s.centroid_lat,
            "lon": s.centroid_lon,
            "url": f"/explore/state/{s.id}",
        })

    # 2. Districts (including aliases like Chhatrapati Sambhajinagar)
    alias_dist_ids = [
        a.entity_id
        for a in db.query(GeographicAlias)
        .filter(GeographicAlias.entity_type == "district", GeographicAlias.alias_name.ilike(pattern))
        .limit(5)
    ]
    dist_query = db.query(District).filter(
        or_(District.name_en.ilike(pattern), District.name_local.ilike(pattern), District.id.in_(alias_dist_ids))
    ).limit(8)
    for d in dist_query:
        st = states_map.get(d.state_id)
        results.append({
            "entity_type": "district",
            "id": d.id,
            "name_en": d.name_en,
            "name_local": d.name_local,
            "lgd_code": d.lgd_code,
            "subtitle": f"District | {st.name_en if st else ''}",
            "state_id": d.state_id,
            "lat": d.centroid_lat,
            "lon": d.centroid_lon,
            "url": f"/district/{d.id}",
        })

    # 3. Subdistricts (Talukas / Tehsils)
    for sd in db.query(Subdistrict).filter(or_(Subdistrict.name_en.ilike(pattern), Subdistrict.name_local.ilike(pattern))).limit(6):
        d = districts_map.get(sd.district_id)
        st = states_map.get(sd.state_id)
        results.append({
            "entity_type": "subdistrict",
            "id": sd.id,
            "name_en": sd.name_en,
            "name_local": sd.name_local,
            "lgd_code": sd.lgd_code,
            "subtitle": f"{sd.unit_type} | {d.name_en if d else ''} | {st.name_en if st else ''}",
            "district_id": sd.district_id,
            "state_id": sd.state_id,
            "lat": sd.centroid_lat,
            "lon": sd.centroid_lon,
            "url": f"/explore/subdistrict/{sd.id}",
        })

    # 4. Villages (always show Place | Taluka | District | State for disambiguation)
    for v in db.query(Village).filter(or_(Village.name_en.ilike(pattern), Village.name_local.ilike(pattern))).limit(8):
        sd = subdistricts_map.get(v.subdistrict_id)
        d = districts_map.get(v.district_id)
        st = states_map.get(v.state_id)
        results.append({
            "entity_type": "village",
            "id": v.id,
            "name_en": v.name_en,
            "name_local": v.name_local,
            "lgd_code": v.lgd_code,
            "subtitle": f"{v.name_en} | {sd.name_en if sd else ''} | {d.name_en if d else ''} | {st.name_en if st else ''}",
            "subdistrict_id": v.subdistrict_id,
            "district_id": v.district_id,
            "state_id": v.state_id,
            "lat": v.centroid_lat,
            "lon": v.centroid_lon,
            "url": f"/village/{v.id}",
        })

    # 5. Transport Facilities
    facs = (
        db.query(Facility)
        .filter(
            or_(
                Facility.name_en.ilike(pattern),
                Facility.name_local.ilike(pattern),
                Facility.code.ilike(pattern),
            )
        )
        .limit(10)
        .all()
    )
    for f in facs:
        m = modes_map.get(f.mode_id)
        st = states_map.get(f.state_id)
        d = districts_map.get(f.district_id)
        loc_parts = [p for p in [d.name_en if d else None, st.name_en if st else None] if p]
        results.append({
            "entity_type": "facility",
            "id": f.id,
            "mode": m.code if m else None,
            "code": f.code,
            "name_en": f.name_en,
            "name_local": f.name_local,
            "subtitle": f"{m.name_en if m else 'Facility'} ({f.code or 'N/A'})" + (f" | {', '.join(loc_parts)}" if loc_parts else ""),
            "lat": f.lat,
            "lon": f.lon,
            "url": f"/facility/{f.id}",
        })

    # 6. Operators & Services
    for op in db.query(Operator).filter(or_(Operator.name_en.ilike(pattern), Operator.code.ilike(pattern))).limit(4):
        m = modes_map.get(op.mode_id)
        results.append({
            "entity_type": "operator",
            "id": op.id,
            "name_en": op.name_en,
            "name_local": op.name_local,
            "subtitle": f"Operator ({m.name_en if m else ''})",
            "url": f"/operators/{op.id}",
        })

    for svc in db.query(Service).filter(or_(Service.name_en.ilike(pattern), Service.service_code.ilike(pattern))).limit(5):
        m = modes_map.get(svc.mode_id)
        results.append({
            "entity_type": "service",
            "id": svc.id,
            "name_en": svc.name_en,
            "name_local": svc.name_local,
            "subtitle": f"{m.name_en if m else ''} Service ({svc.service_code or ''})",
            "url": f"/service/{svc.id}",
        })

    return {"query": q, "count": len(results[:limit]), "items": results[:limit]}


@router.get("/{entity_type}/{entity_id}")
def get_geography_entity(entity_type: str, entity_id: int, db: Session = Depends(get_db)):
    if entity_type == "state":
        s = db.query(State).filter(State.id == entity_id).first()
        if not s:
            raise HTTPException(status_code=404, detail="State not found")
        districts = db.query(District).filter(District.state_id == s.id).order_by(District.name_en.asc()).all()
        return {
            "entity_type": "state",
            "id": s.id,
            "lgd_code": s.lgd_code,
            "name_en": s.name_en,
            "name_local": s.name_local,
            "state_type": s.state_type,
            "local_terminology_subdistrict": s.local_terminology_subdistrict,
            "centroid_lat": s.centroid_lat,
            "centroid_lon": s.centroid_lon,
            "district_count": len(districts),
            "districts": [{"id": d.id, "name_en": d.name_en, "name_local": d.name_local, "lgd_code": d.lgd_code} for d in districts],
        }
    if entity_type == "district":
        d = db.query(District).filter(District.id == entity_id).first()
        if not d:
            raise HTTPException(status_code=404, detail="District not found")
        st = db.query(State).filter(State.id == d.state_id).first()
        bnd = (
            db.query(AdministrativeBoundary)
            .filter(AdministrativeBoundary.entity_type == "district", AdministrativeBoundary.entity_id == d.id)
            .first()
        )
        subdistricts = db.query(Subdistrict).filter(Subdistrict.district_id == d.id).order_by(Subdistrict.name_en.asc()).all()
        return {
            "entity_type": "district",
            "id": d.id,
            "lgd_code": d.lgd_code,
            "name_en": d.name_en,
            "name_local": d.name_local,
            "state": {"id": st.id, "name_en": st.name_en, "name_local": st.name_local} if st else None,
            "centroid_lat": d.centroid_lat,
            "centroid_lon": d.centroid_lon,
            "boundary_geojson": _geometry_to_geojson(bnd.simplified_geom or bnd.geom) if bnd else None,
            "boundary_provenance": {
                "publisher": bnd.publisher,
                "resolution": bnd.resolution,
                "license_terms": bnd.license_terms,
            } if bnd else None,
            "subdistricts": [{"id": sd.id, "name_en": sd.name_en, "name_local": sd.name_local, "unit_type": sd.unit_type} for sd in subdistricts],
        }
    if entity_type == "subdistrict":
        sd = db.query(Subdistrict).filter(Subdistrict.id == entity_id).first()
        if not sd:
            raise HTTPException(status_code=404, detail="Subdistrict not found")
        d = db.query(District).filter(District.id == sd.district_id).first()
        st = db.query(State).filter(State.id == sd.state_id).first()
        villages = db.query(Village).filter(Village.subdistrict_id == sd.id).order_by(Village.name_en.asc()).all()
        return {
            "entity_type": "subdistrict",
            "id": sd.id,
            "lgd_code": sd.lgd_code,
            "name_en": sd.name_en,
            "name_local": sd.name_local,
            "unit_type": sd.unit_type,
            "centroid_lat": sd.centroid_lat,
            "centroid_lon": sd.centroid_lon,
            "district": {"id": d.id, "name_en": d.name_en} if d else None,
            "state": {"id": st.id, "name_en": st.name_en} if st else None,
            "villages": [{"id": v.id, "name_en": v.name_en, "name_local": v.name_local, "lgd_code": v.lgd_code, "access_status": v.access_status} for v in villages],
        }
    raise HTTPException(status_code=400, detail="Unsupported entity_type. Use state, district, or subdistrict.")
