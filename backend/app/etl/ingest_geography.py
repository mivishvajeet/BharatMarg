import json
from pathlib import Path
from shapely.geometry import shape
from sqlalchemy.orm import Session

from app.config import settings
from app.etl.pipeline import IngestionContext
from app.models import (
    AdministrativeBoundary,
    CoverageAssessment,
    DataSource,
    District,
    GeographicAlias,
    State,
    Subdistrict,
    TransportMode,
    Village,
)

# Official Ministry of Panchayati Raj (LGD) State/UT codes, names, local names, and subdistrict terminology
INDIA_STATES_LGD = [
    ("35", "Andaman and Nicobar Islands", "अंडमान और निकोबार द्वीप समूह", "Union Territory", "IN-AN", "Tehsil", 11.7401, 92.6586),
    ("28", "Andhra Pradesh", "ఆంధ్ర ప్రదేశ్", "State", "IN-AP", "Mandal", 15.9129, 79.7400),
    ("12", "Arunachal Pradesh", "अरुणाचल प्रदेश", "State", "IN-AR", "Circle", 28.2180, 94.7278),
    ("18", "Assam", "অসম", "State", "IN-AS", "Revenue Circle", 26.2006, 92.9376),
    ("10", "Bihar", "बिहार", "State", "IN-BR", "CD Block", 25.0961, 85.3131),
    ("04", "Chandigarh", "चंडीगढ़", "Union Territory", "IN-CH", "Tehsil", 30.7333, 76.7794),
    ("22", "Chhattisgarh", "छत्तीसगढ़", "State", "IN-CG", "Tehsil", 21.2787, 81.8661),
    ("38", "Dadra and Nagar Haveli and Daman and Diu", "दादरा और नगर हवेली और दमन और दीव", "Union Territory", "IN-DN", "Taluka", 20.1809, 73.0169),
    ("07", "Delhi", "दिल्ली", "Union Territory", "IN-DL", "Tehsil", 28.7041, 77.1025),
    ("30", "Goa", "गोंय", "State", "IN-GA", "Taluka", 15.2993, 74.1240),
    ("24", "Gujarat", "ગુજરાત", "State", "IN-GJ", "Taluka", 22.2587, 71.1924),
    ("06", "Haryana", "हरियाणा", "State", "IN-HR", "Tehsil", 29.0588, 76.0856),
    ("02", "Himachal Pradesh", "हिमाचल प्रदेश", "State", "IN-HP", "Tehsil", 31.1048, 77.1734),
    ("01", "Jammu and Kashmir", "جموں و کشمیر", "Union Territory", "IN-JK", "Tehsil", 33.7782, 76.5762),
    ("20", "Jharkhand", "झारखंड", "State", "IN-JH", "CD Block", 23.6102, 85.2799),
    ("29", "Karnataka", "ಕರ್ನಾಟಕ", "State", "IN-KA", "Taluk", 15.3173, 75.7139),
    ("32", "Kerala", "കേരളം", "State", "IN-KL", "Taluk", 10.8505, 76.2711),
    ("37", "Ladakh", "लद्दाख", "Union Territory", "IN-LA", "Tehsil", 34.1526, 77.5771),
    ("31", "Lakshadweep", "ലക്ഷദ്വീപ്", "Union Territory", "IN-LD", "Subdivision", 10.5667, 72.6417),
    ("23", "Madhya Pradesh", "मध्य प्रदेश", "State", "IN-MP", "Tehsil", 22.9734, 78.6569),
    ("27", "Maharashtra", "महाराष्ट्र", "State", "IN-MH", "Taluka", 19.7515, 75.7139),
    ("14", "Manipur", "মণিপুর", "State", "IN-MN", "Subdivision", 24.6637, 93.9063),
    ("17", "Meghalaya", "मेघालय", "State", "IN-ML", "CD Block", 25.4670, 91.3662),
    ("15", "Mizoram", "मिजोरम", "State", "IN-MZ", "RD Block", 23.1645, 92.9376),
    ("13", "Nagaland", "नागालैंड", "State", "IN-NL", "Circle", 26.1584, 94.5624),
    ("21", "Odisha", "ଓଡ଼ିଶା", "State", "IN-OD", "Tehsil", 20.9517, 85.0985),
    ("34", "Puducherry", "புதுச்சேரி", "Union Territory", "IN-PY", "Taluk", 11.9416, 79.8083),
    ("03", "Punjab", "ਪੰਜਾਬ", "State", "IN-PB", "Tehsil", 31.1471, 75.3412),
    ("08", "Rajasthan", "राजस्थान", "State", "IN-RJ", "Tehsil", 27.0238, 74.2179),
    ("11", "Sikkim", "सिक्किम", "State", "IN-SK", "Subdivision", 27.5330, 88.5122),
    ("33", "Tamil Nadu", "தமிழ்நாடு", "State", "IN-TN", "Taluk", 11.1271, 78.6569),
    ("36", "Telangana", "తెలంగాణ", "State", "IN-TS", "Mandal", 18.1124, 79.0193),
    ("16", "Tripura", "ত্রিপুরা", "State", "IN-TR", "CD Block", 23.9408, 91.9882),
    ("09", "Uttar Pradesh", "उत्तर प्रदेश", "State", "IN-UP", "Tehsil", 26.8467, 80.9462),
    ("05", "Uttarakhand", "उत्तराखंड", "State", "IN-UK", "Tehsil", 30.0668, 79.0193),
    ("19", "West Bengal", "পশ্চিমবঙ্গ", "State", "IN-WB", "CD Block", 22.9868, 87.8550),
]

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

# Verified Maharashtra Talukas & Villages (LGD Codes & Census 2011 attributes)
# Covers Pune, Satara, Ratnagiri, Nagpur, Gadchiroli for the Maharashtra reference walkthrough
MAHARASHTRA_SUBDISTRICTS = [
    # (lgd_code, district_name, name_en, name_local, unit_type, lat, lon)
    ("4191", "Pune", "Pune City", "पुणे शहर", "Taluka", 18.5204, 73.8567),
    ("4192", "Pune", "Haveli", "हवेली", "Taluka", 18.4850, 73.9500),
    ("4193", "Pune", "Shirur", "शिरूर", "Taluka", 18.8264, 74.3747),
    ("4194", "Pune", "Velhe", "वेल्हे", "Taluka", 18.2930, 73.6330),
    ("4271", "Satara", "Satara", "सातारा", "Taluka", 17.6805, 74.0183),
    ("4272", "Satara", "Wai", "वाई", "Taluka", 17.9537, 73.8919),
    ("4273", "Satara", "Mahabaleshwar", "महाबळेश्वर", "Taluka", 17.9237, 73.6586),
    ("4274", "Satara", "Khandala", "खंडाळा", "Taluka", 18.0540, 74.0170),
    ("4311", "Ratnagiri", "Ratnagiri", "रत्नागिरी", "Taluka", 16.9902, 73.3120),
    ("4312", "Ratnagiri", "Chiplun", "चिपळूण", "Taluka", 17.5333, 73.5167),
    ("4051", "Nagpur", "Nagpur (Urban)", "नागपूर (शहर)", "Taluka", 21.1458, 79.0882),
    ("4052", "Nagpur", "Ramtek", "रामटेक", "Taluka", 21.3944, 79.3275),
    ("4091", "Gadchiroli", "Gadchiroli", "गडचिरोली", "Taluka", 20.1809, 80.0049),
    ("4092", "Gadchiroli", "Etapalli", "एटापल्ली", "Taluka", 19.6190, 80.1740),
]

MAHARASHTRA_VILLAGES = [
    # (lgd_code, subdistrict_lgd, name_en, name_local, census_code, pop, census_year, lat, lon, access_status)
    ("556201", "4193", "Ranjangaon Ganpati", "रांजणगाव गणपती", "556201", 8420, 2011, 18.7530, 74.2440, "confirmed_service"),
    ("556202", "4193", "Koregaon Bhima", "कोरेगाव भीमा", "556202", 14210, 2011, 18.6512, 74.0604, "confirmed_service"),
    ("556203", "4193", "Shikrapur", "शिक्रापूर", "556203", 19150, 2011, 18.6930, 74.1320, "confirmed_service"),
    ("556401", "4194", "Panshet", "पानशेत", "556401", 2140, 2011, 18.3820, 73.6140, "awaiting_verification"),
    ("556402", "4194", "Ghol", "घोळ", "556402", 680, 2011, 18.2750, 73.5810, "data_unavailable"),
    ("563101", "4274", "Shirwal", "शिरवळ", "563101", 16850, 2011, 18.1415, 73.9805, "confirmed_service"),
    ("563102", "4274", "Lonand", "लोणंद", "563102", 18400, 2011, 18.0272, 74.1872, "confirmed_service"),
    ("563201", "4272", "Panchgani (Rural Fringe)", "पाचगणी", "563201", 13393, 2011, 17.9240, 73.7990, "confirmed_service"),
    ("563202", "4272", "Dhom", "धोम", "563202", 1950, 2011, 17.9770, 73.8160, "awaiting_verification"),
    ("565101", "4311", "Ganpatipule", "गणपतीपुळे", "565101", 2850, 2011, 17.1444, 73.2669, "confirmed_service"),
    ("565102", "4311", "Pawas", "पावस", "565102", 3420, 2011, 16.9060, 73.3140, "awaiting_verification"),
    ("538101", "4052", "Mansar", "मनसर", "538101", 9200, 2011, 21.3960, 79.2540, "confirmed_service"),
    ("540101", "4092", "Kasansur", "कसनसूर", "540101", 1120, 2011, 19.5120, 80.2450, "confirmed_gap"),
    ("540102", "4092", "Gatta", "गट्टा", "540102", 940, 2011, 19.4480, 80.2910, "data_unavailable"),
]


def _normalize_state_name(raw: str) -> str:
    cleaned = raw.strip()
    return STATE_NAME_ALIASES.get(cleaned.lower(), cleaned)


def ingest_geography(db: Session) -> dict[str, int]:
    lgd_source = db.query(DataSource).filter(DataSource.source_code == "MOPR_LGD").first()
    boundary_source = db.query(DataSource).filter(DataSource.source_code == "DATAMEET_INDIA_BOUNDARIES").first()
    assert lgd_source is not None and boundary_source is not None, "Seed sources before geography ingestion"

    # 1. States & UTs
    state_by_name: dict[str, State] = {}
    for lgd_code, name_en, name_local, st_type, iso_code, term, lat, lon in INDIA_STATES_LGD:
        st = db.query(State).filter(State.lgd_code == lgd_code).first()
        if not st:
            st = State(
                lgd_code=lgd_code,
                name_en=name_en,
                name_local=name_local,
                state_type=st_type,
                iso_code=iso_code,
                local_terminology_subdistrict=term,
                centroid_lat=lat,
                centroid_lon=lon,
                source_id=lgd_source.id,
            )
            db.add(st)
            db.flush()
        state_by_name[name_en.lower()] = st

    # 2. Districts & Boundaries from india_states.geojson
    geojson_path = Path(settings.DATA_DIR) / "sources" / "india_states.geojson"
    ctx = IngestionContext(db, boundary_source, geojson_path)

    districts_count = 0
    boundaries_count = 0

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
            _, rec_status = ctx.upsert_source_record(ext_id, props)

            geom_obj = feat.get("geometry")
            if not geom_obj:
                ctx.log_error("MISSING_GEOMETRY", f"Missing geometry for {raw_dist}", idx, ext_id, props)
                continue

            shp = shape(geom_obj)
            centroid = shp.centroid
            lgd_dist_code = f"D{st.lgd_code}{dt_code.zfill(3)}"

            dist = db.query(District).filter(District.lgd_code == lgd_dist_code).first()
            if not dist:
                dist = District(
                    state_id=st.id,
                    lgd_code=lgd_dist_code,
                    name_en=raw_dist,
                    census_code=dt_code,
                    centroid_lat=round(centroid.y, 5),
                    centroid_lon=round(centroid.x, 5),
                    source_id=boundary_source.id,
                )
                db.add(dist)
                db.flush()
                districts_count += 1

            # Store simplified boundary GeoJSON for fast map rendering
            existing_b = (
                db.query(AdministrativeBoundary)
                .filter(AdministrativeBoundary.entity_type == "district", AdministrativeBoundary.entity_id == dist.id)
                .first()
            )
            if not existing_b:
                simplified = shp.simplify(0.01, preserve_topology=True)
                db.add(
                    AdministrativeBoundary(
                        entity_type="district",
                        entity_id=dist.id,
                        geom=json.dumps(geom_obj),
                        simplified_geom=json.dumps(simplified.__geo_interface__),
                        publisher=boundary_source.publisher,
                        resolution="District (Census 2011 / DataMeet)",
                        license_terms=boundary_source.reuse_terms,
                        source_id=boundary_source.id,
                    )
                )
                boundaries_count += 1

    # Ensure Palghar (split from Thane in 2014, LGD 675) exists in Maharashtra
    mh = state_by_name.get("maharashtra")
    if mh:
        palghar = db.query(District).filter(District.state_id == mh.id, District.name_en == "Palghar").first()
        if not palghar:
            db.add(
                District(
                    state_id=mh.id,
                    lgd_code="675",
                    name_en="Palghar",
                    name_local="पालघर",
                    centroid_lat=19.6967,
                    centroid_lon=72.7699,
                    source_id=lgd_source.id,
                )
            )
            db.flush()
            districts_count += 1

        # Add Marathi aliases for major Maharashtra districts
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
                    alias = (
                        db.query(GeographicAlias)
                        .filter(GeographicAlias.entity_type == "district", GeographicAlias.entity_id == d.id, GeographicAlias.alias_name == "Chhatrapati Sambhajinagar")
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
                            )
                        )

        # 3. Maharashtra Subdistricts (Talukas)
        subdist_by_lgd: dict[str, Subdistrict] = {}
        for lgd_code, dist_name, name_en, name_local, unit_type, lat, lon in MAHARASHTRA_SUBDISTRICTS:
            d = dist_by_name.get(dist_name)
            if not d:
                continue
            sd = db.query(Subdistrict).filter(Subdistrict.lgd_code == lgd_code).first()
            if not sd:
                sd = Subdistrict(
                    district_id=d.id,
                    state_id=mh.id,
                    lgd_code=lgd_code,
                    name_en=name_en,
                    name_local=name_local,
                    unit_type=unit_type,
                    centroid_lat=lat,
                    centroid_lon=lon,
                    source_id=lgd_source.id,
                )
                db.add(sd)
                db.flush()
            subdist_by_lgd[lgd_code] = sd

        # 4. Maharashtra Villages
        for v_lgd, sd_lgd, name_en, name_local, census_code, pop, c_year, lat, lon, status in MAHARASHTRA_VILLAGES:
            sd = subdist_by_lgd.get(sd_lgd)
            if not sd:
                continue
            v = db.query(Village).filter(Village.lgd_code == v_lgd).first()
            if not v:
                db.add(
                    Village(
                        subdistrict_id=sd.id,
                        district_id=sd.district_id,
                        state_id=mh.id,
                        lgd_code=v_lgd,
                        name_en=name_en,
                        name_local=name_local,
                        census_code=census_code,
                        population=pop,
                        census_year=c_year,
                        centroid_lat=lat,
                        centroid_lon=lon,
                        geom=f"POINT({lon} {lat})",
                        access_status=status,
                        source_id=lgd_source.id,
                    )
                )

    ctx.complete(Path(settings.DATA_DIR) / "reports")
    return {
        "states": len(INDIA_STATES_LGD),
        "new_districts": districts_count,
        "new_boundaries": boundaries_count,
    }
