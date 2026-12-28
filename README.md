<!--
  BharatMarg README
  Keep claims aligned with the code, source registers and dated evidence reports.
  Do not describe source-imported records as operationally verified.
-->

<div align="center">

# भारतमार्ग · BharatMarg

### India's Public Transport & Infrastructure Atlas

**Explore places. Discover connections. Understand the evidence.**

A map-first platform that brings India's administrative geography and transport infrastructure into one searchable, evidence-aware atlas.

**Bus · Rail · Metro · Roads & Toll · Air · Water**

[Repository](https://github.com/mivishvajeet/BharatMarg) · [Issues](https://github.com/mivishvajeet/BharatMarg/issues) · [Architecture](docs/ARCHITECTURE.md) · [API reference](docs/API_DOCUMENTATION.md)

[![BharatMarg CI](https://github.com/mivishvajeet/BharatMarg/actions/workflows/ci.yml/badge.svg)](https://github.com/mivishvajeet/BharatMarg/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-61DAFB?logo=react&logoColor=20232A)](https://react.dev/)
[![PostGIS](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20PostGIS-4169E1?logo=postgresql&logoColor=white)](https://postgis.net/)
[![MapLibre](https://img.shields.io/badge/Maps-MapLibre-396CB2)](https://maplibre.org/)

</div>

---

> [!IMPORTANT]
> **BharatMarg is evidence-first, not a claim of complete live transport coverage.** A mapped facility does not prove that a passenger service currently operates there. A route proposal is not an approved project. Source-imported, estimated, incomplete and independently verified records must remain distinguishable. Read [Known limitations](docs/KNOWN_LIMITATIONS.md) before using coverage figures.

## What the project does

BharatMarg connects two kinds of information:

1. **Where things are:** states, districts, subdistricts, villages, terminals, stations, airports, ferry points and transport corridors.
2. **How connectivity is documented:** operators, services, route/stop evidence, project status, source documents, reporting periods and data-quality checks.

The platform is intended for public discovery, research and infrastructure analysis. It is not a live vehicle tracker, ticketing system, authoritative timetable publisher or substitute for operator advisories.

## Explore the atlas

The React application is organised around a full-screen, interactive map and dedicated research pages.

| Route | Atlas | Implemented experience |
|---|---|---|
| `/` | **Explore India** | MapLibre map, light/dark basemap, place search, mode filters, state → district → subdistrict → village navigation, viewport-based facility loading, map layers and a contextual detail drawer. |
| `/bus` | **National Government Bus Atlas** | 36 State/UT research tracker, government bus-organisation catalogue, MoRTH SRTU fleet history, indexed GTFS feed register, searchable tables and source notes. |
| `/rail` | **Rail Infrastructure Atlas** | Rail corridor map layer, electrification and signalling evidence, zone-level metrics, freight/high-speed corridor context and document provenance. |
| `/metro` | **India Metro Atlas** | 3D-capable MapLibre network view, city/network selector, line explorer, station search, route exploration, timeline and expansion/engineering evidence tabs. |
| `/sources` | **Research & Sources** | Source registry and live counts from local manifests, files and database records; separates discovered, downloaded, reviewed and database-record stages. |
| `/districts`, `/district/:id` | **District Access** | District-level coverage and village access analysis, with CSV export where data is available. |
| `/village/:id` | **Village Profile** | Village transport context and documented connections. |
| `/connections` | **Find a Connection** | Search and inspect possible connections using available service, stop and evidence records. |
| `/operators` | **Operators** | Transport operator directory and available operator statistics. |
| `/coverage` | **Coverage** | Geographic and mode-level coverage summaries. |

The interface supports English and Marathi navigation text. Map detail and available records depend on the selected geography, data source and zoom level.

## Transport domains and current implementation boundaries

### 🚌 Government bus atlas

The bus research layer includes:

- A tracker for all **28 States and 8 Union Territories**.
- A catalogue of **68 government and public-sector bus organisations**.
- A structured MoRTH SRTU dataset covering **58 reporting undertakings** for FY 2019–20 to FY 2021–22.
- An indexed register of **80 India GTFS bus feeds**.
- An APSRTC January 2026 official tender annexure with **64 bus-station records across 16 district codes**. Of these, 38 have unique OSM candidate matches (17 cross-reference existing hubs; 21 add candidate map points); five ambiguous and 21 unmatched records remain explicitly unmapped.
- APSRTC candidate points are labelled **OSM candidate / unverified** in the map. They are not official surveyed coordinates or proof of current service. See `docs/BUS_MAP_DATA_QUALITY_AND_EXPANSION.md` and `data/sources/apsrtc_bus_station_inventory_comm3_2026.csv`.
- GSRTC official directories add 128 depot-manager entries and 267 bus enquiry records across 16 divisions. Seven bus-station names have unique OSM candidate matches and are mapped as unverified candidates; the remaining stations/control points are not assigned guessed coordinates. See `data/sources/gsrtc_official_depot_inventory.csv` and `data/sources/gsrtc_bus_station_enquiry_inventory.csv`.
- MSRTC's official GIS portal is now registered as the preferred Maharashtra spatial source. Its directory page has OCR/encoding issues, so no unverified names or points were imported. The 31 published administrative units are catalogued separately. See `data/sources/msrtc_official_division_units.csv`.
- Source notes and state/UT-specific research gaps.

The MoRTH figures are historical reporting-period statistics, not a live fleet count. Organisation-level updates collected from different years are not necessarily comparable. Indexed GTFS feeds are not proof that every state operator publishes a current, official timetable. The bus map and database should not be interpreted as a complete village-level schedule.

Useful files:
- `data/sources/bus_36_states_ut_tracker.csv`
- `data/sources/bus_organizations_india.csv`
- `data/sources/bus_morth_srtu_fleet_2019_2022.csv`
- `data/sources/bus_evidence_sources.json`
- `docs/NATIONAL_BUS_ATLAS_REPORT.md`

### 🚇 Metro atlas and engineering evidence

The repository contains **18 metro/rapid-transit GTFS feed packages** with a corresponding import report and SHA-256 checks. The feed collection includes systems and agencies whose datasets may combine metro with other rapid-transit or urban-rail services; it must not be read as 18 independently verified, metro-only operational networks.

The Metro Atlas includes:
- Network and line data derived from imported feeds.
- Interactive 3D-capable MapLibre rendering, with explicit disclaimers where elevation/pillar presentation is illustrative.
- Station search and a route-exploration interface based on available imported stop/route records.
- Project and future-corridor evidence, including separate operational, under-construction, approved, DPR/proposal and unresolved statuses.
- Rolling-stock supplier and technology-partnership records.
- Separate registers for manufacturing facilities and engineering centres.
- Station-source evidence and a controlled document acquisition/inspection workflow.

Future corridor geometry is **not** drawn merely because a project appears in a plan, DPR or press release. The geometry endpoint remains empty until source geometry has passed review and promotion. Station rows marked as not geocoded are evidence records, not map-ready coordinates.

Key files:
- `data/sources/india_gtfs_feeds.json`
- `data/reports/metro_coverage_report.json`
- `data/sources/metro_future_corridors.csv`
- `data/sources/metro_station_source_evidence.csv`
- `data/sources/metro_rolling_stock.csv`
- `data/sources/metro_manufacturing_facilities.csv`
- `data/sources/metro_engineering_centres.csv`
- `data/sources/metro_technology_partnerships.csv`
- `data/sources/metro_evidence_sources.json`
- `docs/METRO_ATLAS_EVIDENCE_BUILD.md`
- `docs/METRO_COVERAGE_REPORT.md`
- `data/sources/metro_deep_research_2026-12.md`

### 🚆 Rail infrastructure atlas

The rail work focuses on infrastructure evidence rather than pretending to provide a complete passenger timetable. It brings together:

- Simplified named rail, dedicated freight corridor and high-speed rail corridor geometries for map context.
- Parliamentary and government-source metrics for broad-gauge electrification, track renewal, signalling and Kavach.
- Zone-wise electrification evidence.
- A document register that distinguishes a catalogued source from a file actually present and checksum-verified.

Indian Railways, metro, suburban rail, MRTS and RRTS are different service categories. Some community GTFS collections combine them; their records must be separated or clearly labelled before mode-specific totals are published.

Key files:
- `data/processed/rail/rail_tracks_trunk.geojson`
- `data/sources/rail_track_signalling_2026.csv`
- `data/sources/rail_electrification_2026.csv`
- `data/sources/rail_evidence_sources.json`
- `docs/RAIL_TRACKS_EVIDENCE_REPORT.md`

### 🛣️ Highways and toll infrastructure

The codebase now includes:
- Database models and a migration for state-scoped highway segments, dated project/status observations and toll-plaza records.
- Read APIs for highway segments, status observations and toll-plaza records.
- A nationwide 36-unit source audit and a machine-readable source inventory.
- A documented reconciliation approach for National Highways, State Highways, expressways and toll-plaza records.

**Important: the source audit is not nationwide imported coverage.** Candidate road geometry is not proof of statutory NH/SH classification. Toll-plaza source counts from different publishers and dates have different grains and must be reconciled. The source documents describe extraction, coordinate validation and record-level reconciliation as outstanding work.

Key files:
- `backend/app/models/highways.py`
- `backend/app/api/v1/highways.py`
- `data/sources/highways_source_inventory.json`
- `docs/HIGHWAYS_NATIONWIDE_SOURCE_AUDIT.md`
- `docs/HIGHWAYS_AND_TOLL_DATA_PLAN.md`

### ✈️ Air and ⛴️ water

Airport reference records and water/ferry facility records are part of the shared transport model and map. The current frontend does not yet provide dedicated Air and Water research pages with the depth of the Bus, Rail and Metro atlases. Airport presence is not flight schedule coverage; ferry points are not a complete passenger timetable or navigable water route.

### 🗺️ Administrative geography

The geography model is designed around:

`India → State / UT → District → Subdistrict → Village`

The project includes state and district reference data, a Maharashtra subdistrict/village pilot, map boundaries and a state/UT register of Survey of India / NWIC village-boundary package sources. A 36-entry package catalogue is an acquisition plan—not proof that all archives have been downloaded, reconciled or imported.

There is currently **no claim of complete nationwide village-polygon coverage**. Some source catalogues list village points where polygon geometry is unavailable. Points must never be substituted for boundaries. See [India Boundary Data Catalog](docs/INDIA_BOUNDARY_DATA_CATALOG.md), [Boundary Package Acquisition](docs/BOUNDARY_PACKAGE_ACQUISITION.md) and [Known Limitations](docs/KNOWN_LIMITATIONS.md).

## Evidence and data-quality principles

BharatMarg keeps source discovery, acquisition, processing and verification as separate stages.

| Label / state | How to interpret it |
|---|---|
| **Discovered / catalogued** | A source URL or dataset has been identified. It may still be a landing page or inaccessible document. |
| **Downloaded / collected** | A source file is physically present in the repository or staging area. |
| **Processed / reviewed** | Content has been parsed or inspected. Parsing alone does not prove that every extracted value is correct. |
| **Database imported** | Records have been loaded into the database. This does not automatically mean they are accurate or current. |
| **Verified** | A defined claim or record has passed its relevant source and validation checks. Verification is not implied by proximity or import. |
| **Unknown / pending** | Evidence is missing, conflicting, stale, not geocoded or awaiting review. Unknown must not be converted to zero or operational. |

For evidence-bearing records, retain the original publisher, URL, reporting period, retrieval date, source identifier, licence/reuse terms, extraction reference (page/table/cell where applicable), checksum and known limitations.

### Route and map semantics

- Operator-published geometry must be distinguishable from estimated or inferred geometry.
- A stop marker is not a complete route.
- Straight-line proximity is not a verified interchange or walking path.
- A project announcement, master plan or DPR is not equivalent to a sanctioned or operational corridor.
- Project status is time-bound; every status observation should carry its source and as-of date.
- Supplier nationality, technology origin, final assembly location and component manufacturing location are separate facts.

## Architecture

```mermaid
flowchart TD
  A["Official, operator and community sources"] --> B["Source registers and staged files"]
  B --> C["Acquisition, hashes and extraction"]
  C --> D["Validation and reconciliation"]
  D --> E["ETL and curated records"]
  E --> F[("PostgreSQL + PostGIS")]
  F --> G["FastAPI /api/v1"]
  G --> H["React + TypeScript"]
  H --> I["MapLibre interactive atlas"]
  E --> J["Coverage, evidence and quality reports"]
```

| Layer | Implementation |
|---|---|
| Web application | React 18, TypeScript, Vite, React Router |
| Map | MapLibre GL JS, GeoJSON layers and viewport-aware requests |
| API | Python 3.12, FastAPI |
| Data access | SQLAlchemy |
| Database | PostgreSQL + PostGIS for spatial deployment; SQLite for lightweight development/tests |
| Schema changes | Alembic migrations |
| Data processing | Python ETL, CSV/JSON/GTFS, GeoJSON and document inspection utilities |
| Quality | Pytest, validation rules, provenance manifests and GitHub Actions |
| Local orchestration | Docker Compose |

The backend is divided into API routers, ETL jobs, database models and spatial/connection services. The frontend separates map components, reusable UI components, pages, API client, formatting and translation resources.

## API overview

The API is versioned under `/api/v1`. Interactive documentation is available at `/docs` and `/redoc` when the backend is running.

| Domain | Router prefix | Examples |
|---|---|---|
| Geography and search | `/geography` | States, districts, subdistricts, villages, search, map config and vector tiles |
| Facilities | `/facilities` | Viewport-filtered facilities, nearby lookup and facility detail |
| Services and connections | `/services`, `/connections` | Services, ordered stops, route geometry and connection search |
| Villages and districts | `/villages`, `/districts` | Village transport context, district access and CSV export |
| Operators | `/operators` | Operator directory and statistics |
| Sources and coverage | `/sources`, `/coverage` | Source registry, live research statistics and coverage |
| Bus | `/bus` | Overview, state tracker, organisations, GTFS feed register and report |
| Rail | `/rail` | Track GeoJSON and infrastructure evidence |
| Metro | `/metro` | Networks, lines, 3D network, route explorer, coverage and engineering evidence |
| Highways and tolls | `/highways` | Segments, status records and toll-plaza records |
| Administration | `/admin` | Protected operational and verification endpoints |

See [API Documentation](docs/API_DOCUMENTATION.md) for query parameters and response details. The live OpenAPI schema is available at `/openapi.json`.

## Repository layout

```text
BharatMarg/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # FastAPI routers
│   │   ├── etl/             # Ingestion, source acquisition and validation
│   │   ├── models/          # Geography, transport, governance and highway models
│   │   └── services/        # Spatial utilities and connection logic
│   ├── alembic/             # Database migrations
│   └── tests/               # API, ETL, evidence and PostGIS tests
├── frontend/
│   └── src/
│       ├── components/      # Map, navigation, search and visual components
│       ├── pages/           # Explore and dedicated atlas pages
│       ├── i18n/            # English/Marathi translations
│       ├── lib/             # API client, icons and formatting
│       └── types/           # Shared TypeScript types
├── data/
│   ├── processed/           # Curated map-ready GeoJSON outputs
│   ├── reports/             # Import, coverage and quality reports
│   └── sources/             # Source registers, GTFS packages and evidence tables
├── docs/                    # Architecture, API, source audits and limitations
├── scripts/                 # Repeatable acquisition utilities
├── .github/workflows/       # CI and metro evidence acquisition
├── docker-compose.yml
└── README.md
```

Raw downloads and temporary acquisition output belong in ignored staging directories; they should not be committed by default.

## Run locally

### Prerequisites

- Git
- Docker Desktop with Docker Compose, **or** Python 3.12+ and Node.js/npm
- For full spatial behaviour: PostgreSQL with PostGIS

### Option A — Docker Compose

From a terminal:

```bash
git clone https://github.com/mivishvajeet/BharatMarg.git
cd BharatMarg
docker compose up --build
```

| Service | Local URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| Swagger / OpenAPI UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health check | http://localhost:8000/health |

Stop the services:

```bash
docker compose down
```

To also delete the local database volume (destructive):

```bash
docker compose down -v
```

### Option B — Local development

**Backend** (SQLite is suitable for lightweight development):

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.etl.run_all
uvicorn app.main:app --reload --port 8000
```

**Frontend** (in a second terminal):

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173.

Review [.env.example](.env.example) and [Setup & Deployment](docs/SETUP_AND_DEPLOYMENT.md) before changing database or deployment settings. Never commit credentials or production secrets.

## Tests and CI

GitHub Actions runs two jobs on pushes and pull requests targeting `main` or `master`:

1. **Backend/PostGIS:** starts PostgreSQL + PostGIS, installs Python dependencies, applies Alembic migrations, runs the ETL bootstrap and executes pytest.
2. **Frontend build:** installs locked npm dependencies and runs the TypeScript/Vite production build.

Run checks locally:

```bash
# Backend
cd backend
python -m pytest -v

# Frontend
cd ../frontend
npm ci
npm run build
```

A successful frontend build does not validate the accuracy of source data, the completeness of national coverage or the correctness of every route. Check the [CI workflow](.github/workflows/ci.yml) for the current run status rather than relying on a README test-count claim.

## Source research and documentation

| Document | Purpose |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | System components and design principles |
| [Database schema](docs/DATABASE_SCHEMA.md) | Data model and relationships |
| [Data dictionary](docs/DATA_DICTIONARY.md) | Field definitions |
| [API documentation](docs/API_DOCUMENTATION.md) | API endpoints and parameters |
| [Data sources](docs/DATA_SOURCES.md) | Source inventory and provenance |
| [Coverage report](docs/COVERAGE_REPORT.md) | Dated database coverage snapshot |
| [Data validation](docs/DATA_VALIDATION.md) | Validation and reconciliation rules |
| [Known limitations](docs/KNOWN_LIMITATIONS.md) | Gaps and interpretation warnings |
| [Ingestion pipelines](docs/INGESTION_PIPELINES.md) | ETL and refresh workflows |
| [National bus atlas report](docs/NATIONAL_BUS_ATLAS_REPORT.md) | State/UT bus research and MoRTH evidence |
| [Rail infrastructure evidence](docs/RAIL_TRACKS_EVIDENCE_REPORT.md) | Rail metrics and document evidence |
| [Metro coverage report](docs/METRO_COVERAGE_REPORT.md) | GTFS coverage and feed caveats |
| [Metro evidence build](docs/METRO_ATLAS_EVIDENCE_BUILD.md) | Future corridor, rolling-stock and document workflow |
| [Highways source audit](docs/HIGHWAYS_NATIONWIDE_SOURCE_AUDIT.md) | Nationwide NH/SH/toll source research |
| [Highways and toll plan](docs/HIGHWAYS_AND_TOLL_DATA_PLAN.md) | Schema, ingestion and reconciliation plan |
| [Boundary catalogue](docs/INDIA_BOUNDARY_DATA_CATALOG.md) | Candidate administrative boundary sources |
| [Boundary acquisition](docs/BOUNDARY_PACKAGE_ACQUISITION.md) | Safe state/UT package acquisition |
| [Setup and deployment](docs/SETUP_AND_DEPLOYMENT.md) | Local and deployment configuration |

## Roadmap

The next work should close the gap between research catalogues and validated, usable map data.

- [x] Map-first India explorer and geographic navigation
- [x] Shared transport/facility/service data model and versioned API
- [x] National government bus organisation and State/UT research registers
- [x] MoRTH SRTU fleet history and GTFS bus feed catalogue
- [x] Rail infrastructure evidence and document provenance endpoints
- [x] 18 metro/rapid-transit GTFS feed packages, import report and interactive atlas
- [x] Metro project, station, rolling-stock, engineering and technology evidence registers
- [x] Safe metro evidence acquisition, hashing, PDF/XLSX inspection and KML/KMZ conversion
- [x] Highways/toll data models, migration, read APIs and nationwide source audit
- [x] Survey of India / NWIC state/UT boundary package source catalogue and acquisition utility
- [ ] Complete and reconcile nationwide LGD village records and validated village boundaries
- [ ] Convert indexed bus feeds into fully reconciled operator, route, stop and timetable coverage
- [ ] Expand official state transport evidence and validate fleet/depot/stand counts state by state
- [ ] Promote only source-validated future metro corridor geometries and geocoded stations
- [ ] Reconcile metro, MRTS, suburban rail and RRTS records into clearly separated service categories
- [ ] Extract and reconcile national highway/toll records, then populate and validate map layers
- [ ] Add dedicated Air and Water research pages and richer service coverage
- [ ] Expand browser-level end-to-end, accessibility and performance testing

A checked item means the corresponding code or research artefact exists; it does not imply that every underlying dataset is complete or that a production deployment is running.

## Contributing

Contributions are welcome, especially official source material, data verification, geographic reconciliation, accessibility improvements and tests.

1. Open an issue with the problem or proposed dataset.
2. Include the original publisher and source URL.
3. Record the reporting period, retrieval date, reuse terms and geographic coverage.
4. Preserve source identifiers and extraction references.
5. Explain unresolved conflicts and limitations.
6. Add validation tests for ingestion or API changes.

Do not present scraped, restricted, estimated or unverifiable records as authoritative public transport information.

## Data use and licensing

Reuse conditions vary by source. Check each publisher's licence, attribution and redistribution terms before using or republishing its data. Community datasets and official datasets must retain their own provenance and obligations.

A repository-level software licence has not yet been specified. Until one is added, do not assume that the project code is available for unrestricted reuse.

## About the name

**BharatMarg (भारतमार्ग)** combines *Bharat* (India) and *Marg* (path or route): a shared atlas of the places, infrastructure and documented connections that make movement possible.

---

<div align="center">

**Every place has a story of connectivity. Every connection needs evidence.**

</div>
