import json
from app.database import SessionLocal
from app.etl.ingest_geography import ingest_geography
from app.etl.ingest_india_gtfs_metro import download_and_ingest_india_gtfs_metro
from app.etl.ingest_osm_india import ingest_all_india_osm
from app.etl.ingest_transport import run_all_transport_ingestion
from app.etl.seed_sources import seed_reference_data


def main() -> None:
    db = SessionLocal()
    try:
        ref = seed_reference_data(db)
        geo = ingest_geography(db)
        trn = run_all_transport_ingestion(db)
        metro_gtfs = download_and_ingest_india_gtfs_metro(db)
        osm = ingest_all_india_osm(db)
        print(json.dumps({"reference": ref, "geography": geo, "transport": trn, "metro_gtfs": metro_gtfs, "osm_india": osm}, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    main()
