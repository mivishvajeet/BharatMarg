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

## Dedicated mode atlases & research pages

| Route | Page | What is implemented |
|---|---|---|
| `/` | **Explore (Map-First)** | Full-viewport OpenFreeMap vector map (`light`/`dark`), custom retina transport mode icons, `3,387` clustered national bus hubs (`zoom < 8.5`), `660` OSM/DFC/HSR rail corridors, and a contextual slide-over **Atlas Inspector** drawer (no permanent right-side state sidebar) |
| `/bus` | **National Government Bus Atlas** | 36-unit State/UT research tracker, **68** government bus organizations, **MoRTH FY 2019–22** 58-SRTU official fleet charts (`1,47,032` held / `1,06,293` operated in FY 2021–22), **75/75 ingested GTFS bus feeds** (`222,453` stops, `70,722` routes, `721,225` trips scanned), Top 10 States facility chart, and OSM cross-border `ZuPeshawar` contamination audit |
| `/rail` | **Rail Tracks & Infrastructure Atlas** | Archival editorial infographic (`1853–2027+` chronology strip + interactive Golden Quad / EDFC / WDFC / Kavach 4.0 / MAHSR schematic), `99.6%` Broad Gauge electrification charts & UIC global comparison, CTR track renewals (`2022–25`), Kavach rollout pipeline, 19-zone electrification table, and 11-document SHA-256 vault |
| `/metro` | **India Metro Atlas (with 3D Map)** | Interactive **3D MapLibre GL JS** view (`pitch: 56°`, tilt/orbit/rotate, toggleable 3D buildings, line isolation) for 18 GTFS metro systems, enriched with OSM `layer`/`tunnel`/`wheelchair` tags and explicit illustrative pillar disclaimer, plus route explorer, timeline, and engineering tabs |
| `/sources` | **Research & Sources Transparency** | Live counts from disk registries, SHA-256 manifests, and DB rows (`537` unique URLs across `143` domains), separating *discovered*, *downloaded*, *processed/reviewed*, and *database verified* records — explicitly reporting `0` OCR PDFs and `0` historical images |
| `/districts` · `/village/:id` | **District Access & Village Profiles** | Administrative access summaries, CSV exports, and honest same-day return / interchange checks |

## Current data snapshot

The figures below are queried directly from the live local database (`backend/yatramanch.db`) and committed ingestion reports. They reflect **source-imported records**, not operationally verified field coverage.

| Dataset / measure | Current count |
|---|---:|
| States and Union Territories | **36** |
| Districts | **758** |
| Subdistricts / Villages imported (pilot) | **14 / 14** |
| Total facilities in DB | **22,480** |
| Transport operators (**Bus operators**) | **119** (**68**) |
| Operator statistics (`OperatorStatistic`) | **175** |
| Services / Routes / Ordered stops | **314 / 439 / 4,057** |
| Registered `DataSource` rows / `ImportJob` runs | **14 / 119** |

### Facility records by mode

| Mode | Imported records | Breakdown / notes |
|---|---:|---|
| **Bus** | **9,621** | **`3,725`** terminals · **`813`** depots · **`5,078`** stands · **`5`** village stops (`35/36` units; `Lakshadweep`: `0`) |
| **Rail** | **9,770** | DataMeet Indian Railways stations + suburban/RRTS GTFS + `660` simplified OSM/DFC/HSR track corridors |
| **Metro** | **2,435** | 18 GTFS metro systems + OSM station tags (`264` `layer` tags, `261` `wheelchair` tags) |
| **Air** | **153** | OurAirports / AAI reference records |
| **Water** | **501** | OSM India ferry terminals + Kolkata Hooghly ferry GTFS |

### Key national reference datasets added

- **MoRTH SRTU Performance Review PDF (2019–20 to 2021–22)**: 151-page official PDF parsed verbatim (`Annexure I`, p. 90) — **58 reporting SRTUs**, `1,51,802` (FY 19–20) → `1,48,793` (FY 20–21) → **`1,47,032`** held / **`1,06,293`** operated (`72.29%` util., FY 21–22).
- **75 India GTFS Bus Feeds**: Downloaded (`298.8 MB`) and scanned into `gtfs_bus_ingestion_report.json` (`222,453` stops, `70,722` routes, `721,225` trips); `3,387` deduplicated depots & terminals exported to `data/processed/bus/bus_hubs_india.geojson` (`794.6 KB`).
- **Indian Railways Parliamentary & GIS Evidence (11 sources)**: Standing Committee on Railways 8th Report (Mar 2026) & 3rd Report (Mar 2025), Lok Sabha Q. 563 (22.07.2026 — `99.6%` BG electrified), Rajya Sabha Kavach Qs (`738 RKm` Ver 4.0 live), PIB Year End Reviews 2024–25, Indian Railways Year Book 2020–21, and HDX/OSM `railways.geojson` (`99,142` track segments merged to `660` named corridors).
- **Data quality audit**: `16` cross-border `ZuPeshawar` (Pakistan) elements caught in `osm_india_bus.json` and filtered in `ingest_osm_india.py`; `0` OCR scanned PDFs and `0` historical images explicitly reported on `/sources`.

> [!WARNING]
> Source-imported facility counts (**22,480**) must **not** be read as 22,480 operationally verified facilities. Check `/sources`, `docs/NATIONAL_BUS_ATLAS_REPORT.md`, `docs/RAIL_TRACKS_EVIDENCE_REPORT.md`, and [Known Limitations](docs/KNOWN_LIMITATIONS.md) for current provenance and gaps.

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

The FastAPI service exposes versioned endpoints under `/api/v1`:

- **Bus Atlas (`/api/v1/bus`)**: `/overview`, `/states`, `/organizations`, `/gtfs-feeds`, `/gtfs-report`, `/hubs`
- **Rail Tracks Atlas (`/api/v1/rail`)**: `/tracks`, `/evidence`
- **Metro & 3D Atlas (`/api/v1/metro`)**: `/networks`, `/lines`, `/3d-network`, `/route-explorer`, `/railway-corridors`, `/coverage`, `/expansion`
- **Sources & Research Transparency (`/api/v1/sources`)**: `/`, `/{id}`, `/research-stats`
- **Core Atlas**: `/geography/*`, `/facilities/*` (prioritizing bus depots/terminals at `zoom < 9.0`), `/services/*`, `/villages/*`, `/districts/*`, `/operators/*`, `/coverage/*`, `/admin/*`

- Interactive API docs: http://127.0.0.1:8000/docs
- OpenAPI schema: `/openapi.json`

See [API Documentation](docs/API_DOCUMENTATION.md) for full details.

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

Run the backend tests (latest run: **65 passed, 0 failed**):

```bash
cd backend
.venv/bin/python -m pytest -v
```

Build and type-check the frontend (latest run: **0 TypeScript errors**):

```bash
cd frontend
npx tsc --noEmit && npm run build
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
- [National Government Bus Atlas report (36 States/UTs)](docs/NATIONAL_BUS_ATLAS_REPORT.md)
- [Rail Tracks & Infrastructure Evidence report](docs/RAIL_TRACKS_EVIDENCE_REPORT.md)
- [Metro Atlas Evidence Build](docs/METRO_ATLAS_EVIDENCE_BUILD.md)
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
- [x] Full-viewport map-first Explore UI with OpenFreeMap vector cartography, light/dark switching, custom retina mode icons & contextual slide-over inspector drawer
- [x] National Government Bus Atlas (`/bus`): 36-unit tracker, 68 DB bus operators, MoRTH FY 2019–22 58-SRTU dataset (`1,47,032` held), 75/75 GTFS bus feeds scanned (`813` depots, `3,725` terminals ingested), and `ZuPeshawar` OSM contamination filter
- [x] Indian Railways Tracks & Evidence Atlas (`/rail`): 11-document SHA-256 vault, archival editorial infographic, 19-zone electrification table, and 660 merged OSM/DFC/HSR track corridors on the map
- [x] Interactive 3D Metro Atlas (`/metro`): 3D MapLibre GL JS scene with OSM `layer`/`tunnel`/`wheelchair` tags and honest illustrative elevation notice across 18 GTFS systems
- [x] Live Research & Sources Transparency Dashboard (`/sources`)
- [x] Zoom-aware PostGIS vector-tile endpoint and MapLibre layer configuration
- [x] Nationwide SoI/NWIC boundary source catalog and safe ZIP acquisition tooling
- [x] Automated backend test suite passing (`65/65` pytest tests, including pure-Python XML/KML/KMZ/XLSX fallback)
- [ ] Ingest full bus route/timetable/stop sequences from the 75 downloaded GTFS ZIPs (currently depots, terminals & feed metrics are ingested)
- [ ] Improve 3D Metro interchange & underground/elevated recall via spatial proximity matching against `osm_india_metro_routes.json`
- [ ] Add Air & Water dedicated atlas pages
- [ ] Implement OCR pipeline for scanned regional-language PDFs & historical infrastructure image cataloguing
- [ ] Download, inspect and validate SoI/NWIC village boundary packages & complete nationwide LGD village import
- [ ] Expand automated PostGIS & end-to-end browser acceptance tests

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
