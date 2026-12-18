import csv
import json
from pathlib import Path
from fastapi import APIRouter

from app.config import settings

router = APIRouter(prefix="/rail", tags=["Rail"])

_RAIL_TRUNK_CACHE: dict | None = None


@router.get("/tracks")
def get_rail_tracks_trunk():
    """Returns simplified named Indian Railways, DFC, and HSR track corridors from HDX/OSM."""
    global _RAIL_TRUNK_CACHE
    if _RAIL_TRUNK_CACHE is not None:
        return _RAIL_TRUNK_CACHE

    trunk_path = Path(settings.DATA_DIR) / "processed" / "rail" / "rail_tracks_trunk.geojson"
    if trunk_path.exists():
        _RAIL_TRUNK_CACHE = json.loads(trunk_path.read_text(encoding="utf-8"))
        return _RAIL_TRUNK_CACHE
    return {"type": "FeatureCollection", "features": []}


@router.get("/evidence")
def get_rail_evidence():
    """Returns verified Indian Railways track, electrification, Kavach, DFCCIL, and HSR evidence."""
    sources_dir = Path(settings.DATA_DIR) / "sources"

    metrics_path = sources_dir / "rail_track_signalling_2026.csv"
    metrics = []
    if metrics_path.exists():
        with metrics_path.open(encoding="utf-8") as f:
            metrics = list(csv.DictReader(f))

    elec_path = sources_dir / "rail_electrification_2026.csv"
    zones = []
    if elec_path.exists():
        with elec_path.open(encoding="utf-8") as f:
            zones = list(csv.DictReader(f))

    manifest_path = sources_dir / "rail_evidence_sources.json"
    manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {"documents_count": 0, "documents": []}
    )

    return {
        "metrics": metrics,
        "zone_electrification": zones,
        "documents": manifest.get("documents", []),
        "documents_count": manifest.get("documents_count", 0),
    }
