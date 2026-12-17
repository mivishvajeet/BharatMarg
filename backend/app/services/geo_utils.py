import json
import math

from geoalchemy2.shape import to_shape
from shapely.geometry import mapping


def geometry_to_geojson(geometry_value):
    """Convert SQLite GeoJSON text or a PostGIS GeoAlchemy geometry to GeoJSON."""
    if geometry_value is None:
        return None
    if isinstance(geometry_value, str):
        return json.loads(geometry_value)
    return mapping(to_shape(geometry_value))


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle straight-line distance in kilometers."""
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def wkt_linestring_to_geojson(geometry_value: str | object) -> dict | None:
    """Serialize either a SQLite WKT line or a PostGIS WKB geometry as GeoJSON."""
    if geometry_value is None:
        return None
    if not isinstance(geometry_value, str):
        geometry = to_shape(geometry_value)
        if geometry.geom_type != "LineString":
            return None
        return mapping(geometry)

    if not geometry_value.upper().startswith("LINESTRING"):
        return None
    inner = geometry_value[geometry_value.find("(") + 1 : geometry_value.rfind(")")]
    coords = []
    for pair in inner.split(","):
        parts = pair.strip().split()
        if len(parts) >= 2:
            coords.append([float(parts[0]), float(parts[1])])
    return {"type": "LineString", "coordinates": coords}
