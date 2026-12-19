import csv
import json
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Facility, Operator, State, TransportMode

router = APIRouter(prefix="/bus", tags=["National Government Bus Atlas"])


def _load_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@router.get("/overview")
def get_bus_overview(db: Session = Depends(get_db)):
    sources_dir = Path(settings.DATA_DIR) / "sources"
    reports_dir = Path(settings.DATA_DIR) / "reports"
    manifest_path = sources_dir / "bus_evidence_sources.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    gtfs_rep_path = reports_dir / "gtfs_bus_ingestion_report.json"
    gtfs_rep = json.loads(gtfs_rep_path.read_text(encoding="utf-8")) if gtfs_rep_path.exists() else {}

    orgs = _load_csv(sources_dir / "bus_organizations_india.csv")
    states = _load_csv(sources_dir / "bus_36_states_ut_tracker.csv")
    srtus = _load_csv(sources_dir / "bus_morth_srtu_fleet_2019_2022.csv")

    by_category = dict(Counter(o["ownership_category"] for o in orgs))
    bus_mode = db.query(TransportMode).filter(TransportMode.code == "bus").first()
    db_fac_total = db.query(Facility).filter(Facility.mode_id == bus_mode.id).count() if bus_mode else 0
    db_ops_total = db.query(Operator).filter(Operator.mode_id == bus_mode.id).count() if bus_mode else 0

    morth_3yr = [
        {
            "fy": "2019-20",
            "fleet_held": sum(int(float(r["fleet_held_2019_20"])) for r in srtus),
            "fleet_operated": sum(int(float(r["fleet_operated_2019_20"])) for r in srtus),
        },
        {
            "fy": "2020-21",
            "fleet_held": sum(int(float(r["fleet_held_2020_21"])) for r in srtus),
            "fleet_operated": sum(int(float(r["fleet_operated_2020_21"])) for r in srtus),
        },
        {
            "fy": "2021-22",
            "fleet_held": sum(int(float(r["fleet_held_2021_22"])) for r in srtus),
            "fleet_operated": sum(int(float(r["fleet_operated_2021_22"])) for r in srtus),
        },
    ]
    for row in morth_3yr:
        row["utilization_pct"] = round(row["fleet_operated"] / row["fleet_held"] * 100, 2) if row["fleet_held"] else 0.0

    # Top 10 states by official MoRTH 2021-22 fleet held
    top_states = sorted(
        [s for s in states if s["morth_fleet_held_2021_22"].isdigit()],
        key=lambda x: int(x["morth_fleet_held_2021_22"]),
        reverse=True,
    )[:10]

    return {
        "states_uts_tracked": len(states),
        "organizations_catalogued": len(orgs),
        "organizations_by_category": by_category,
        "db_bus_operators": db_ops_total,
        "db_bus_facilities": db_fac_total,
        "db_bus_depots": gtfs_rep.get("total_bus_depots_in_db", 0),
        "db_bus_terminals": gtfs_rep.get("total_bus_terminals_in_db", 0),
        "db_states_with_bus_facilities": sum(1 for s in states if int(s["db_bus_facilities"] or 0) > 0),
        "db_states_missing_bus_facilities": [s["state_ut"] for s in states if int(s["db_bus_facilities"] or 0) == 0],
        "gtfs_bus_feeds_indexed": manifest.get("gtfs_bus_feeds_indexed", 0),
        "gtfs_feeds_ingested": gtfs_rep.get("feeds_ingested", 0),
        "gtfs_total_stops_scanned": gtfs_rep.get("total_stops_scanned_in_zips", 0),
        "gtfs_total_routes": gtfs_rep.get("total_routes_in_zips", 0),
        "gtfs_total_trips": gtfs_rep.get("total_trips_in_zips", 0),
        "osm_bus_audit": manifest.get("osm_bus_audit", {}),
        "morth_3yr_totals": morth_3yr,
        "top_states_by_morth_fleet_2022": top_states,
        "source_manifest": manifest.get("files", []),
    }


@router.get("/gtfs-report")
def get_bus_gtfs_report():
    rep_path = Path(settings.DATA_DIR) / "reports" / "gtfs_bus_ingestion_report.json"
    if not rep_path.exists():
        return {"feeds_processed": 0, "feeds_ingested": 0, "feeds": []}
    return json.loads(rep_path.read_text(encoding="utf-8"))


@router.get("/hubs")
def get_bus_hubs_geojson():
    hubs_path = Path(settings.DATA_DIR) / "processed" / "bus" / "bus_hubs_india.geojson"
    if not hubs_path.exists():
        return {"type": "FeatureCollection", "features": []}
    return json.loads(hubs_path.read_text(encoding="utf-8"))


@router.get("/states")
def list_bus_states(
    q: str | None = Query(default=None),
    unit_type: str | None = Query(default=None, description="State or UT"),
):
    rows = _load_csv(Path(settings.DATA_DIR) / "sources" / "bus_36_states_ut_tracker.csv")
    if unit_type:
        rows = [r for r in rows if r["unit_type"].lower() == unit_type.lower()]
    if q:
        ql = q.strip().lower()
        rows = [r for r in rows if ql in r["state_ut"].lower() or ql in r["organization_codes"].lower()]
    return {"count": len(rows), "items": rows}


@router.get("/organizations")
def list_bus_organizations(
    state: str | None = Query(default=None),
    category: str | None = Query(default=None),
    q: str | None = Query(default=None),
):
    rows = _load_csv(Path(settings.DATA_DIR) / "sources" / "bus_organizations_india.csv")
    srtus = {
        r["code"]: r for r in _load_csv(Path(settings.DATA_DIR) / "sources" / "bus_morth_srtu_fleet_2019_2022.csv")
    }
    enriched = []
    for r in rows:
        sr = srtus.get(r["code"])
        enriched.append({
            **r,
            "fleet_held_2019_20": int(sr["fleet_held_2019_20"]) if sr else None,
            "fleet_held_2020_21": int(sr["fleet_held_2020_21"]) if sr else None,
            "fleet_held_2021_22": int(sr["fleet_held_2021_22"]) if sr else None,
            "fleet_operated_2019_20": int(sr["fleet_operated_2019_20"]) if sr else None,
            "fleet_operated_2020_21": int(sr["fleet_operated_2020_21"]) if sr else None,
            "fleet_operated_2021_22": int(sr["fleet_operated_2021_22"]) if sr else None,
            "utilization_pct_2019_20": float(sr["utilization_pct_2019_20"]) if sr else None,
            "utilization_pct_2021_22": float(sr["utilization_pct_2021_22"]) if sr else None,
        })
    if state:
        sl = state.strip().lower()
        enriched = [r for r in enriched if sl in r["state_ut"].lower()]
    if category:
        cl = category.strip().lower()
        enriched = [r for r in enriched if cl == r["ownership_category"].lower()]
    if q:
        ql = q.strip().lower()
        enriched = [
            r for r in enriched
            if ql in r["name"].lower() or ql in r["code"].lower() or ql in r["state_ut"].lower()
        ]
    return {"count": len(enriched), "items": enriched}


@router.get("/gtfs-feeds")
def list_bus_gtfs_feeds(state: str | None = Query(default=None)):
    gd_path = Path(settings.DATA_DIR) / "sources" / "india_gtfs_feeds.json"
    if not gd_path.exists():
        return {"count": 0, "items": []}
    gd = json.loads(gd_path.read_text(encoding="utf-8"))
    items = [f for f in gd.get("feeds", []) if "bus" in (f.get("modes") or [])]
    if state:
        sl = state.strip().lower()
        items = [f for f in items if sl in (f.get("state") or "").lower()]
    return {"count": len(items), "items": items}
