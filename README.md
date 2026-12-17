<!--
  BharatMarg README
  Keep all coverage numbers tied to docs/COVERAGE_REPORT.md.
  Do not describe source-imported records as operationally verified.
-->

<div align="center">

# भारतमार्ग · BharatMarg

### India's Public Transport Atlas

**Explore places. Discover connections. Understand the evidence.**

A map-first public transport discovery and infrastructure data platform connecting India's administrative geography with **Bus · Rail · Metro · Air · Water**.

[![CI](https://github.com/mivishvajeet/BharatMarg/actions/workflows/ci.yml/badge.svg)](https://github.com/mivishvajeet/BharatMarg/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=20232A)](https://react.dev/)
[![PostGIS](https://img.shields.io/badge/Spatial-PostGIS-4169E1?logo=postgresql&logoColor=white)](https://postgis.net/)
[![MapLibre](https://img.shields.io/badge/Maps-MapLibre-396CB2)](https://maplibre.org/)

[Explore the repository](https://github.com/mivishvajeet/BharatMarg) · [Open an issue](https://github.com/mivishvajeet/BharatMarg/issues) · [Read the documentation](docs/ARCHITECTURE.md)

</div>

---

> [!IMPORTANT]
> **Data integrity comes first.** A mapped facility is not automatically an operational service. A road or railway line passing through a village is not proof of a boarding point. BharatMarg distinguishes source presence, verification, operational status and missing information. See [Known Limitations](docs/KNOWN_LIMITATIONS.md) before interpreting coverage.

## At a glance

| | What BharatMarg brings together |
|---|---|
| 🗺️ **Geography** | India → State / UT → District → Subdistrict → Village |
| 🚌 **Transport** | Bus, Rail, Metro, Air and Water |
| 🔎 **Discovery** | Place search, facility lookup, map exploration and connection discovery |
| 🧾 **Evidence** | Source inventory, source identifiers, import history and verification context |
| 📍 **Access** | Village profiles, nearby facilities and district-level access analysis |
| 🧰 **Data engineering** | Repeatable ingestion, validation, reconciliation and coverage reporting |

## Why BharatMarg?

Transport information in India is spread across government departments, public operators, transit agencies and community datasets. Their geographic coverage, update cycles, formats and reuse conditions differ.

BharatMarg is designed to connect these datasets without pretending that they are equally complete or equally authoritative.

It aims to help:

- **Residents** find documented boarding points and understand which destinations may be reachable.
- **Travellers** inspect routes, stops, directions and possible interchanges where evidence exists.
- **Researchers and planners** distinguish confirmed service, confirmed gaps and areas where information is simply unavailable.

## Explore the transport network

<table>
  <tr>
    <td width="20%" align="center"><h2>🚌</h2><b>Bus</b><br/><sub>State, city and rural services</sub></td>
    <td width="20%" align="center"><h2>🚆</h2><b>Rail</b><br/><sub>Stations, halts and services</sub></td>
    <td width="20%" align="center"><h2>🚇</h2><b>Metro</b><br/><sub>Lines and interchanges</sub></td>
    <td width="20%" align="center"><h2>✈️</h2><b>Air</b><br/><sub>Airports and connections</sub></td>
    <td width="20%" align="center"><h2>⛴️</h2><b>Water</b><br/><sub>Ferries, jetties and waterways</sub></td>
  </tr>
</table>

### The map is the starting point

1. Search for a state, district, village, station or terminal.
2. Select a transport mode.
3. Zoom from the national view into local geography.
4. Inspect facilities, services and route evidence.
5. Open the source context to understand what is known—and what is not.

### Evidence-aware map language

| Map representation | Meaning |
|---|---|
| Solid route | Operator-published route geometry |
| Dashed route | Estimated path; not an operator-confirmed alignment |
| Stop markers | Boarding points are known, but a complete path may not be |
| Confirmed service | Evidence supports the defined service claim |
| Confirmed gap | Evidence supports a service-gap claim |
| Awaiting verification | Evidence is incomplete or unresolved |
| Data unavailable | No usable record is currently available |

The application should never turn proximity into a verified interchange or infer a timetable that has not been sourced.

## How the platform fits together

```mermaid
flowchart TD
    A["Official and community datasets"] --> B["Source registry and raw files"]
    B --> C["Ingestion and checksum tracking"]
    C --> D["Validation and normalisation"]
    D --> E["Place reconciliation"]
    E --> F["Curated transport and geography records"]
    F --> G[("PostgreSQL + PostGIS")]
    G --> H["FastAPI"]
    H --> I["React + MapLibre"]
    I --> J["Explore · Village profiles · District access"]
    F --> K["Coverage and data-quality reports"]
```

### Technology

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Mapping | MapLibre GL JS, PostGIS vector tiles (MVT/PBF), GeoJSON fallback |
| API | Python, FastAPI, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy, PostGIS |
| Migrations | Alembic |
| Geospatial processing | Shapely and spatial SQL |
| Data ingestion | Python ETL pipelines |
| Local environment | Docker Compose |
| Tests and automation | Pytest, GitHub Actions |

## Current data snapshot

The figures below are taken from the repository's committed [Coverage Report](docs/COVERAGE_REPORT.md), generated at **2026-12-16 16:40 UTC**. They are a snapshot of imported records, not a claim that every record is operationally verified or that every place has service.

| Dataset / measure | Snapshot |
|---|---:|
| States and Union Territories | 36 |
| Districts | 755 |
| Villages imported | 14 |
| Active facility records | 15,574 |
| Facilities marked verified in that report | 0 |
| Pending place reconciliation | 29 |
| Import validation errors | 1,172 |

### Facility records by mode

| Mode | Imported records |
|---|---:|
| Bus | 5,087 |
| Rail | 8,697 |
| Metro | 1,172 |
| Air | 153 |
| Water | 465 |

> [!WARNING]
> These counts describe the committed report snapshot only. In particular, **15,574 source-imported facility records must not be read as 15,574 operationally verified facilities**. Check the live repository's latest [coverage report](docs/COVERAGE_REPORT.md), [source inventory](docs/DATA_SOURCES.md) and [known limitations](docs/KNOWN_LIMITATIONS.md) for current status.

## Data sources and provenance

The source inventory is maintained in `data/sources/source_inventory.json` and documented in [DATA_SOURCES.md](docs/DATA_SOURCES.md).

| Domain | Sources currently catalogued or used | Coverage note |
|---|---|---|
| Administrative geography | Ministry of Panchayati Raj LGD; DataMeet boundaries | National hierarchy and boundary reconciliation remain distinct tasks |
| Rail | DataMeet / Indian Railways station dataset | Station locations are not a complete passenger timetable |
| Air | AAI / OurAirports dataset | Airport presence does not provide flight schedules |
| Bus | MSRTC and state transport material; Delhi Open Transit Data catalogued | Open, nationwide bus timetables are not generally available |
| Metro | DMRC and Kochi Metro datasets | Imported reference hubs are not a complete national metro feed |
| Water | IWAI, Kerala SWTD and Maharashtra Maritime Board references | Passenger service schedules and route coverage are partial |

Every dataset should carry its publisher, source URL, coverage, reporting period, format, reuse terms, attribution, retrieval date, refresh expectations and known limitations.


## Administrative geography and nationwide boundary acquisition

BharatMarg's geography hierarchy is designed to move from **India → State / UT → District → Subdistrict → Village**. Administrative boundaries are treated as governed source data: each dataset needs provenance, a reporting vintage, reuse terms, attribution and reconciliation against current Local Government Directory (LGD) identifiers.

### Map rendering

For PostgreSQL + PostGIS deployments, BharatMarg supports zoom-aware administrative vector tiles:

- `GET /api/v1/geography/map-config` — map layer configuration.
- `GET /api/v1/geography/tiles/{z}/{x}/{y}.pbf` — Mapbox Vector Tile (PBF) response for the requested tile.
- The frontend uses MapLibre layers, with GeoJSON fallback where vector-tile support is unavailable.

This keeps large administrative geometries out of oversized all-at-once GeoJSON responses and allows detail to be rendered progressively as users zoom.

### Survey of India / NWIC source acquisition

The repository now includes a state/UT package manifest and a safe, repeatable downloader for the Survey of India village-boundary packages published through the National Water Data Portal (NWIC).

| Resource | Repository path |
|---|---|
| Nationwide boundary source catalog and source notes | [`docs/INDIA_BOUNDARY_DATA_CATALOG.md`](docs/INDIA_BOUNDARY_DATA_CATALOG.md) |
| State/UT GeoJSON ZIP URL manifest (36 entries) | [`data/sources/soi_village_boundary_packages.json`](data/sources/soi_village_boundary_packages.json) |
| Downloader and archive-level checks | [`scripts/download_admin_boundaries.py`](scripts/download_admin_boundaries.py) |
| Acquisition instructions and validation gates | [`docs/BOUNDARY_PACKAGE_ACQUISITION.md`](docs/BOUNDARY_PACKAGE_ACQUISITION.md) |

Try one package first:

```bash
python scripts/download_admin_boundaries.py --only delhi
```

Or select multiple state/UT packages:

```bash
python scripts/download_admin_boundaries.py --only goa --only chandigarh --only puducherry
```

The downloader stages ZIP files under `data/staging/soi-village-boundaries/`, retries transient errors, resumes partial downloads when the server supports HTTP Range, verifies ZIP CRC integrity, calculates SHA-256 hashes and writes an `acquisition-report.json` inventory.

> [!IMPORTANT]
> **Acquisition tooling is not imported boundary coverage.** The manifest catalogs 36 state/UT download resources, but that does not establish that every archive contains complete village polygons. At this stage, the downloader does not extract archives, validate geometries, reconcile features to current LGD codes or import boundaries into PostGIS. No nationwide package coverage or import is claimed. The SoI catalogue also identifies states/UTs where village polygon data is listed as unavailable; village points must never be treated as polygon substitutes.

Before any boundary is promoted to the application database, validate its source edition and reuse terms, layer inventory, feature counts, coordinate reference system, geometry validity, identifiers and parent hierarchy. Publish per-state matched, unmatched, ambiguous and rejected counts. See the [acquisition guide](docs/BOUNDARY_PACKAGE_ACQUISITION.md) for the full gates.

## Quick start

### Prerequisites

- Git
- Docker Desktop with Docker Compose **or** Python 3.11+ and Node.js
- npm

### Option A — Docker Compose

From the repository root:

```bash
git clone https://github.com/mivishvajeet/BharatMarg.git
cd BharatMarg
docker compose up --build
```

Once the containers are healthy:

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

Stop the stack with:

```bash
docker compose down
```

To remove the local database volume as well (this deletes local database data):

```bash
docker compose down -v
```

### Option B — Local development with SQLite

**Backend**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.etl.run_all
uvicorn app.main:app --reload --port 8000
```

**Frontend** — in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

> [!NOTE]
> The local SQLite mode is intended for lightweight development. Use PostgreSQL + PostGIS for production spatial behaviour. Review [.env.example](.env.example) and [Setup and Deployment](docs/SETUP_AND_DEPLOYMENT.md) before configuring another environment. Never commit real credentials.

## API

The FastAPI service exposes versioned endpoints for geography, facilities, services, villages, districts, operators, sources, coverage and administrative data workflows.

- Interactive API docs: `/docs`
- OpenAPI schema: `/openapi.json`
- API base path: `/api/v1`

See [API Documentation](docs/API_DOCUMENTATION.md) for endpoint details.

## Repository structure

```text
BharatMarg/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # Versioned API routes
│   │   ├── etl/             # Ingestion, validation and coverage jobs
│   │   ├── models/          # Geography, transport and governance models
│   │   └── services/        # Spatial and connection logic
│   ├── alembic/             # Database migrations
│   └── tests/               # Backend and domain tests
├── frontend/
│   └── src/
│       ├── components/      # Map, navigation and search
│       ├── pages/           # Explore, village, district and operator views
│       ├── lib/             # API client and formatting
│       └── types/           # Shared frontend types
├── data/
│   ├── reports/             # Import and quality reports
│   ├── staging/             # Ignored raw acquisition staging area
│   └── sources/             # Source inventory and boundary package manifest
├── docs/                    # Architecture, sources, boundary acquisition, setup and limitations
├── scripts/                 # Repeatable source acquisition utilities
├── docker-compose.yml
└── README.md
```

## Tests and quality checks

Run the backend tests:

```bash
cd backend
pytest -v
```

Build and type-check the frontend:

```bash
cd frontend
npm install
npm run build
```

For spatial integration tests, use the PostgreSQL + PostGIS environment described in [Setup and Deployment](docs/SETUP_AND_DEPLOYMENT.md). A successful frontend build alone does not verify data correctness or route accuracy.

## Documentation

<details>
<summary><b>Architecture and data model</b></summary>

- [System architecture](docs/ARCHITECTURE.md)
- [Database schema](docs/DATABASE_SCHEMA.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [API documentation](docs/API_DOCUMENTATION.md)

</details>

<details>
<summary><b>Data engineering and governance</b></summary>

- [Data sources inventory](docs/DATA_SOURCES.md)
- [Ingestion pipelines](docs/INGESTION_PIPELINES.md)
- [Data validation](docs/DATA_VALIDATION.md)
- [Coverage report](docs/COVERAGE_REPORT.md)
- [Known limitations](docs/KNOWN_LIMITATIONS.md)

</details>

<details>
<summary><b>Run and understand the project</b></summary>

- [Setup and deployment](docs/SETUP_AND_DEPLOYMENT.md)
- [Maharashtra walkthrough](docs/MAHARASHTRA_WALKTHROUGH.md)

</details>

## Roadmap

- [x] Core FastAPI, React and PostGIS-oriented project structure
- [x] Initial transport and geography data models
- [x] Source inventory and ingestion pipeline foundation
- [x] Map-based exploration and core discovery pages
- [x] Zoom-aware PostGIS vector-tile endpoint and MapLibre layer configuration
- [x] Nationwide SoI/NWIC boundary source catalog and state/UT package manifest
- [x] Safe ZIP acquisition tooling with checksum, archive integrity and report generation
- [ ] Download, inspect and validate SoI/NWIC packages state by state
- [ ] Complete nationwide LGD village import and administrative reconciliation
- [ ] Improve source verification and stale-data workflows
- [ ] Expand operator-published route and timetable coverage
- [ ] Complete evidence-backed village access assessment
- [ ] Improve large-scale boundary and facility rendering
- [ ] Expand automated PostGIS and end-to-end acceptance tests

The roadmap reflects the intended direction; it is not a declaration that unchecked items are complete.

## Contributing

Contributions are welcome—especially official datasets, source verification, geographic reconciliation, accessibility improvements, bug reports and tests.

1. Open an issue describing the problem or proposed dataset.
2. Include the original publisher, source URL, reporting period and reuse terms.
3. Explain geographic coverage and known limitations.
4. Create a focused branch and add tests where applicable.
5. Submit a pull request with import evidence and documentation updates.

**Please do not submit scraped, restricted or unverifiable data as authoritative public transport information.**

## Data use and licensing

Dataset reuse terms vary by publisher. Check the relevant source's licence and attribution requirements before redistribution. Community datasets and official datasets must retain their respective provenance.

A repository-level software licence has not yet been specified. Until one is added, do not assume that the project code is available for unrestricted reuse.

## A note on the name

**BharatMarg (भारतमार्ग)** brings together *Bharat* (India) and *Marg* (path/route): a shared map of the places, facilities and connections that make movement possible.

---

<div align="center">

**Every place has a story of connectivity. Every connection needs evidence.**

Built with care for India's public transport data ecosystem.

[Back to top](#भारतमार्ग--bharatmarg)

</div>
