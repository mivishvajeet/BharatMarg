import json
from app.database import SessionLocal
from app.etl.ingest_geography import ingest_geography
from app.etl.ingest_osm_india import ingest_all_india_osm
from app.etl.ingest_transport import run_all_transport_ingestion
from app.etl.seed_sources import seed_reference_data


def main() -> None:
    db = SessionLocal()
    try:
        ref = seed_reference_data(db)
        geo = ingest_geography(db)
        trn = run_all_transport_ingestion(db)
        osm = ingest_all_india_osm(db)
        print(json.dumps({"reference": ref, "geography": geo, "transport": trn, "osm_india": osm}, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    main()
