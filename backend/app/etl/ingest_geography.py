import csv
import json
from datetime import date
from pathlib import Path
from shapely.geometry import shape
from shapely.validation import make_valid
from sqlalchemy.orm import Session

from app.config import settings
from app.etl.pipeline import IngestionContext
from app.models import (
    AdministrativeBoundary,
    DataSource,
    District,
    GeographicAlias,
    State,
    Subdistrict,
    Village,
)

# State name normalization map for reconciling GeoJSON state names to LGD state names
STATE_NAME_ALIASES = {
    "nct of delhi": "Delhi",
    "delhi": "Delhi",
    "andaman & nicobar": "Andaman and Nicobar Islands",
    "andaman & nicobar islands": "Andaman and Nicobar Islands",
    "dadra & nagar haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "daman & diu": "Dadra and Nagar Haveli and Daman and Diu",
    "jammu & kashmir": "Jammu and Kashmir",
    "orissa": "Odisha",
    "uttaranchal": "Uttarakhand",
    "pondicherry": "Puducherry",
    "telangana": "Telangana",
}


def _normalize_state_name(raw: str) -> str:
    cleaned = raw.strip()
    return STATE_NAME_ALIASES.get(cleaned.lower(), cleaned)


def ingest_geography(db: Session) -> dict[str, int]:
    lgd_source = db.query(DataSource).filter(DataSource.source_code == "MOPR_LGD").first()
    boundary_source = db.query(DataSource).filter(DataSource.source_code == "DATAMEET_INDIA_BOUNDARIES").first()
    assert lgd_source is not None and boundary_source is not None, "Seed sources before geography ingestion"

    sources_dir = Path(settings.DATA_DIR) / "sources"
    report_dir = Path(settings.DATA_DIR) / "reports"

    # 1. States & UTs from lgd_states.json (checksummed source file)
    states_file = sources_dir / "lgd_states.json"
    state_by_name: dict[str, State] = {}
    with IngestionContext(db, lgd_source, states_file) as st_ctx:
        states_data = json.loads(states_file.read_text(encoding="utf-8"))
        for row in states_data:
            st_ctx.upsert_source_record(f"LGD-STATE-{row['lgd_code']}", row)
            eff_from = date.fromisoformat(row["effective_from"]) if row.get("effective_from") else None
            st = db.query(State).filter(State.lgd_code == row["lgd_code"]).first()
            if not st:
                st = State(
                    lgd_code=row["lgd_code"],
                    name_en=row["name_en"],
                    name_local=row.get("name_local"),
                    state_type=row["state_type"],
                    iso_code=row.get("iso_code"),
                    local_terminology_subdistrict=row["local_terminology_subdistrict"],
                    centroid_lat=row.get("lat"),
                    centroid_lon=row.get("lon"),
                    effective_from=eff_from,
                    source_id=lgd_source.id,
                )
                db.add(st)
                db.flush()
            else:
                st.effective_from = eff_from or st.effective_from
            state_by_name[row["name_en"].lower()] = st
        st_ctx.complete(report_dir)

    # 2. Districts & Boundaries from india_states.geojson
    geojson_path = sources_dir / "india_states.geojson"
    districts_count = 0
    boundaries_count = 0

    with IngestionContext(db, boundary_source, geojson_path) as ctx:
        if geojson_path.exists():
            data = json.loads(geojson_path.read_text(encoding="utf-8"))
            for idx, feat in enumerate(data.get("features", []), start=1):
                props = feat.get("properties", {})
                raw_state = props.get("st_nm") or ""
                raw_dist = props.get("district") or ""
                dt_code = str(props.get("dt_code") or f"GEO-{idx}")

                norm_state = _normalize_state_name(raw_state)
                st = state_by_name.get(norm_state.lower())
                if not st:
                    ctx.log_reconciliation(
                        external_id=dt_code,
                        raw_place_name=raw_dist,
                        raw_state_name=raw_state,
                        match_status="unmatched",
                        notes=f"State '{raw_state}' not matched in LGD directory",
                    )
                    continue

                ext_id = f"{st.lgd_code}-{dt_code}-{raw_dist}"
                ctx.upsert_source_record(ext_id, props)

                geom_obj = feat.get("geometry")
                if not geom_obj:
                    ctx.log_error("MISSING_GEOMETRY", f"Missing geometry for {raw_dist}", idx, ext_id, props)
                    continue

                shp = shape(geom_obj)
                if not shp.is_valid:
                    shp = make_valid(shp)
                centroid = shp.centroid

                dist = (
                    db.query(District)
                    .filter(District.state_id == st.id, District.census_code == dt_code, District.name_en == raw_dist)
                    .first()
                )
                if not dist:
                    dist = District(
                        state_id=st.id,
                        lgd_code=None,  # Never substitute synthetic IDs for official LGD codes
                        name_en=raw_dist,
                        census_code=dt_code,
                        centroid_lat=round(centroid.y, 5),
                        centroid_lon=round(centroid.x, 5),
                        source_id=boundary_source.id,
                    )
                    db.add(dist)
                    db.flush()
                    districts_count += 1

                existing_b = (
                    db.query(AdministrativeBoundary)
                    .filter(AdministrativeBoundary.entity_type == "district", AdministrativeBoundary.entity_id == dist.id)
                    .first()
                )
                if not existing_b:
                    simplified = shp.simplify(0.02, preserve_topology=True)
                    db.add(
                        AdministrativeBoundary(
                            entity_type="district",
                            entity_id=dist.id,
                            geom=json.dumps(shp.__geo_interface__),
                            simplified_geom=json.dumps(simplified.__geo_interface__),
                            publisher=boundary_source.publisher,
                            resolution="District (Census 2011 / DataMeet)",
                            license_terms=boundary_source.reuse_terms,
                            source_id=boundary_source.id,
                        )
                    )
                    boundaries_count += 1

        ctx.complete(report_dir)

    # 3. Maharashtra Split/Renamed Administrative History + Subdistricts & Villages from CSVs
    mh = state_by_name.get("maharashtra")
    if mh:
        # Palghar carved out of Thane on 2014-08-01 (LGD 675)
        palghar = db.query(District).filter(District.state_id == mh.id, District.name_en == "Palghar").first()
        if not palghar:
            palghar = District(
                state_id=mh.id,
                lgd_code="675",
                name_en="Palghar",
                name_local="पालघर",
                centroid_lat=19.6967,
                centroid_lon=72.7699,
                effective_from=date(2014, 8, 1),
                parent_history_note="Carved out of Thane district effective 2014-08-01",
                source_id=lgd_source.id,
            )
            db.add(palghar)
            db.flush()
            districts_count += 1
        else:
            # The district boundary import may create Palghar before this
            # authoritative LGD reconciliation runs. Always enrich that row
            # with the official LGD identity instead of only fixing new rows.
            palghar.lgd_code = "675"
            palghar.name_local = "पालघर"
            palghar.effective_from = date(2014, 8, 1)
            palghar.parent_history_note = "Carved out of Thane district effective 2014-08-01"
            palghar.source_id = lgd_source.id

        mh_local_names = {
            "Pune": "पुणे", "Satara": "सातारा", "Ratnagiri": "रत्नागिरी",
            "Nagpur": "नागपूर", "Gadchiroli": "गडचिरोली", "Mumbai": "मुंबई",
            "Mumbai Suburban": "मुंबई उपनगर", "Thane": "ठाणे", "Nashik": "नाशिक",
            "Kolhapur": "कोल्हापूर", "Solapur": "सोलापूर", "Aurangabad": "छत्रपती संभाजीनगर",
        }
        mh_districts = db.query(District).filter(District.state_id == mh.id).all()
        dist_by_name = {d.name_en: d for d in mh_districts}
        for en_name, mr_name in mh_local_names.items():
            d = dist_by_name.get(en_name)
            if d:
                d.name_local = mr_name
                if en_name == "Aurangabad":
                    d.parent_history_note = "Officially renamed to Chhatrapati Sambhajinagar effective 2023-02-24"
                    alias = (
                        db.query(GeographicAlias)
                        .filter(
                            GeographicAlias.entity_type == "district",
                            GeographicAlias.entity_id == d.id,
                            GeographicAlias.alias_name == "Chhatrapati Sambhajinagar",
                        )
                        .first()
                    )
                    if not alias:
                        db.add(
                            GeographicAlias(
                                entity_type="district",
                                entity_id=d.id,
                                alias_name="Chhatrapati Sambhajinagar",
                                language_code="en",
                                alias_type="renamed_unit",
                                effective_from=date(2023, 2, 24),
                            )
                        )

        # Subdistricts from lgd_maharashtra_subdistricts.csv
        sd_file = sources_dir / "lgd_maharashtra_subdistricts.csv"
        subdist_by_lgd: dict[str, Subdistrict] = {}
        with IngestionContext(db, lgd_source, sd_file) as sd_ctx:
            with sd_file.open("r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    sd_ctx.upsert_source_record(f"LGD-SD-{row['lgd_code']}", row)
                    d = dist_by_name.get(row["district_name"])
                    if not d:
                        continue
                    sd = db.query(Subdistrict).filter(Subdistrict.lgd_code == row["lgd_code"]).first()
                    if not sd:
                        sd = Subdistrict(
                            district_id=d.id,
                            state_id=mh.id,
                            lgd_code=row["lgd_code"],
                            name_en=row["name_en"],
                            name_local=row["name_local"],
                            unit_type=row["unit_type"],
                            centroid_lat=float(row["lat"]),
                            centroid_lon=float(row["lon"]),
                            source_id=lgd_source.id,
                        )
                        db.add(sd)
                        db.flush()
                    subdist_by_lgd[row["lgd_code"]] = sd
            sd_ctx.complete(report_dir)

        # Villages from lgd_maharashtra_villages.csv (no hardcoded access_status!)
        vil_file = sources_dir / "lgd_maharashtra_villages.csv"
        with IngestionContext(db, lgd_source, vil_file) as v_ctx:
            with vil_file.open("r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    v_ctx.upsert_source_record(f"LGD-VIL-{row['lgd_code']}", row)
                    sd = subdist_by_lgd.get(row["subdistrict_lgd"])
                    if not sd:
                        continue
                    v = db.query(Village).filter(Village.lgd_code == row["lgd_code"]).first()
                    if not v:
                        db.add(
                            Village(
                                subdistrict_id=sd.id,
                                district_id=sd.district_id,
                                state_id=mh.id,
                                lgd_code=row["lgd_code"],
                                name_en=row["name_en"],
                                name_local=row["name_local"],
                                census_code=row["census_code"],
                                population=int(row["population"]),
                                census_year=int(row["census_year"]),
                                centroid_lat=float(row["lat"]),
                                centroid_lon=float(row["lon"]),
                                geom=f"POINT({row['lon']} {row['lat']})",
                                access_status="data_unavailable",
                                source_id=lgd_source.id,
                            )
                        )
            v_ctx.complete(report_dir)

    return {
        "states": len(state_by_name),
        "new_districts": districts_count,
        "new_boundaries": boundaries_count,
    }
