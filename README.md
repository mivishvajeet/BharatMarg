# BharatMarg (भारतमार्ग) — India's Public Transport Atlas

BharatMarg is a nationwide, map-first public transport discovery and infrastructure intelligence platform for India. It connects administrative geography (India → State/UT → District → Taluka/Tehsil → Village), all five transport modes (**Bus, Rail, Metro, Air, Water**), transport operators, services, routes, and traceable source provenance.

**Core principle:** BharatMarg never fabricates transport infrastructure, routes, coordinates, timetables, or coverage statistics. When information is unavailable, it explicitly communicates that it is unavailable.

## Key Capabilities
- **Map-First National Discovery:** Interactive MapLibre GL JS atlas with progressive zoom detail, viewport-filtered queries, and neutral cartography.
- **Administrative Geography & Search:** 36 States/UTs (LGD-aligned), 755 Districts with boundaries, and disambiguated search (`Place | Taluka | District | State`) in English and Marathi/Devanagari.
- **Five Transport Modes:** Bus (MSRTC Maharashtra reference), Rail (8,697+ real Indian Railways stations from DataMeet), Metro (DMRC, KMRL, Pune Metro), Air (153 operational Indian airports from OurAirports/AAI), and Water (IWAI, Kerala SWTD, Maharashtra Maritime Board).
- **Village Transport Profiles:** Local boarding facilities, nearest connections across district boundaries (explicitly distinguishing straight-line distance from verified walking paths), and honest same-day return verification.
- **District Access Analysis:** Separates *Confirmed service*, *Confirmed service gap*, *Awaiting verification*, and *Data unavailable*, with clickable records and CSV export.
- **Idempotent ETL & Provenance:** SHA-256 source file tracking, record-level hashing, 12-point validation, and place reconciliation queue.

## Quick Start (Local)

### Backend
```bash
cd backend
alembic upgrade head
python -m app.etl.run_all
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Docker Compose (PostgreSQL + PostGIS)
```bash
docker compose up --build
```

## Documentation
- [Architecture](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [Data Sources](docs/DATA_SOURCES.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Ingestion Pipelines](docs/INGESTION_PIPELINES.md)
- [Data Validation](docs/DATA_VALIDATION.md)
- [Coverage Report](docs/COVERAGE_REPORT.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Maharashtra Walkthrough](docs/MAHARASHTRA_WALKTHROUGH.md)
- [Setup and Deployment](docs/SETUP_AND_DEPLOYMENT.md)
- [Known Limitations](docs/KNOWN_LIMITATIONS.md)
