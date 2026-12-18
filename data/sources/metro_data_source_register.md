# India Metro Atlas — data source register

Purpose: expand the India-wide metro atlas using traceable, downloadable source material. This register separates network geometry from project status and operating statistics. A source being listed here does not mean its data has already been ingested.

## Primary geometry and station sources

| Priority | Source | Download / access | Material available | Trust and limitations |
|---|---|---|---|---|
| P0 | India_GTFS metro feeds | https://github.com/reclaimchennai/India_GTFS and https://raw.githubusercontent.com/reclaimchennai/India_GTFS/main/feeds.json | City ZIP archives with GTFS agency, routes, stops, trips, stop_times, shapes, calendars and sometimes frequencies/fares | Community-curated; route geometry/stations largely OSM-derived. Validate each city and feed date. Not every feed is official. |
| P0 | Mobility Database | https://mobilitydatabase.org/ | Searchable feed catalogue, ZIP downloads, validation reports, producer URL and license metadata | Discovery/validation index; inspect actual producer, service dates and route types. |
| P0 | OpenStreetMap / Overpass | https://overpass-turbo.eu/ ; https://www.openstreetmap.org/ | Metro station nodes, subway route relations, railway/subway ways, entrances and interchange tags | ODbL attribution required. Community mapping; geometry and lifecycle tags may be incomplete or stale. |
| P0 | Geofabrik India extract | https://download.geofabrik.de/asia/india.html | Full India OSM PBF and shapefile extracts | Large regional fallback; filter railway=subway, route=subway, station=subway. Not authoritative for operational status. |
| P1 | OpenCity data catalogue | https://data.opencity.in/dataset/?tags=Mobility | Chennai Metro monthly usage (CSV/PDF), Hyderabad Metro GTFS ZIP, Bengaluru Metro project PDFs | Dataset-specific license and date checks required. |
| P1 | Delhi Transport Stack / OTD | https://delhi.transportstack.in/data-services | DMRC GTFS, station gate locations (Excel), hourly station footfall (Excel; approval-based) | Strong agency data for Delhi NCR. Gate and footfall access may require approval. |
| P1 | Kochi Metro Open Data | https://corporate.kochimetro.org/open-data | Official KMRL GTFS static/realtime, station coordinates, route geometries, transfers, fares/API | Official operator source; retain feed version and terms. |
| P1 | Hyderabad Metro Open Data | https://hmrl.co.in/open-data.html | HMRL GTFS feed, routes, stops, shapes, colors | Official-feed listing available through Mobility Database; confirm latest operator file and license. |
| P2 | City operator portals | DMRC https://delhimetrorail.com/ ; BMRCL https://english.bmrc.co.in/ ; MMRCL https://mmrcl.com/ ; CMRL https://chennaimetrorail.org/ ; HMRL https://hmrl.co.in/ ; KMRL https://kochimetro.org/ ; Maha Metro https://www.mahametro.org/ ; GMRC https://www.gujaratmetrorail.com/ ; UPMRC https://www.upmetro.in/ ; JMRC https://transport.rajasthan.gov.in/jmrc/ | Network maps, station lists, project reports, DPRs, annual reports, press releases, commissioning notices | Best authority for line names, station spelling, status and opening dates. PDFs may be scanned; OCR and manual review required. |
| P0 | MoHUA / Sansad parliamentary answers | https://sansad.in/ | Annexures containing city/state operational and under-construction length, project progress, ridership, revenue and funds | Government-reported aggregate/project metrics. Not station-level route data. Capture question number, answer date and page/table. |
| P1 | PIB | https://pib.gov.in/ | Government releases and metro network summaries | Good for dated milestones; use underlying MoHUA/agency sources for detail. |
| P1 | Dataful MoHUA collection | https://dataful.in/collections/1937/ | State/city physical status and project-wise fund allocation/release; CSV/XLSX/Parquet | Secondary repackaging of MoHUA. Preserve ministry attribution and verify values against official annexures. |

## Important national documents located

1. Lok Sabha Unstarred Question 1054, answered 05-Feb-2026 — Status of Metro Projects. PDF: https://sansad.in/getFile/lsapps/loksabhaquestions/annex/187/AU1054_J10HGm.pdf?source=lsapps . Annexure I: city/state operational and under-construction length. Annexure II: project funds released. Annexure III: average daily ridership by financial year. Annexure IIIA: project revenue.
2. Rajya Sabha Unstarred Question 68, answered 20-Jul-2026 — Metro Rail Expansion and Urban Mass Transit Projects. PDF: https://www.sansad.in/getFile/annex/271/AU68_EWIkT1.pdf?source=pqars . Annexure I includes physical progress by project as of June 2026.
3. Rajya Sabha Unstarred Question 227, answered 02-Feb-2026 — Expansion of the Metro Rail Network. PDF: https://sansad.in/getFile/annex/270/AU227_Oypwlh.pdf?source=pqars . Reports national network/ridership and 2025 project details.
4. PIB, Metro Rail in India (June 2025). PDF: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/jun/doc2025620574001.pdf

## Existing repository baseline — not complete coverage

The repository has data/sources/india_gtfs_feeds.json and backend/app/etl/ingest_india_gtfs_metro.py. The current catalogue identifies 18 metro feeds. This is a baseline, not proof that every Indian metro system, branch, station or current route geometry is represented. Feed counts in metro_gtfs_feed_audit.csv are upstream catalogue metadata, not database row counts.

Chennai's feed explicitly includes MRTS; exclude non-metro modes from the metro atlas rather than classifying every GTFS route as metro. Delhi NCR includes Noida, Rapid Metro Gurugram and Namo Bharat; keep RRTS in a separate rapid-transit layer. Patna's feed is very partial and must be verified against PMRCL/operator notices.

## Extraction and ingestion rules

- Download ZIP/PDF/XLS/XLSX/CSV/GeoJSON/PBF to raw-source staging. Never overwrite the previous raw snapshot.
- Record source URL, publisher, retrieval timestamp, SHA-256, file format, license/terms, coverage, reporting period and confidence.
- GTFS: inspect agency.txt, routes.txt, stops.txt, trips.txt, stop_times.txt, shapes.txt, calendar.txt, calendar_dates.txt, frequencies.txt, transfers.txt and feed_info.txt. Validate route_type; exclude bus/suburban/monorail/RRTS from the metro layer unless supported as a separate mode.
- PDF: preserve original PDF; extract text/tables first, OCR scanned pages, then validate numbers against page images. Store source page and table reference with each extracted metric.
- Excel: preserve workbook; inspect all sheets, hidden rows/columns, merged cells, formulas and units. Export normalized rows only after reviewing sheet metadata.
- Geometry: prefer GTFS shapes/operator GIS; use OSM as a gap-filler. Do not draw straight station-to-station lines where source geometry is absent.
- Entity resolution: preserve source station IDs and aliases; match by operator + line + normalized name + spatial proximity. Never merge same-name stations across cities.
- Status values: operational, under_construction, approved, proposed, suspended, unknown. Store effective dates and source evidence. Do not infer operational status from a GTFS stop.
- Updates: upsert changed source records, detect removed records, retain history and avoid insert-only ingestion. Flag conflicts for review.

## Minimum acceptance checks

1. Every city in the latest MoHUA/Sansad city list has a coverage row, including cities with zero or unknown station-level data.
2. Every displayed line has a source, mode, status, operator, color provenance and route geometry.
3. Every displayed station has a source ID, coordinates, city/operator/line association and coordinate-quality check.
4. All branches/extensions are checked against dated operator maps and commissioning notices.
5. Interchanges are explicit source-backed relationships, not name-only proximity guesses.
6. Metro, RRTS, suburban rail, MRTS, monorail and light rail are separate transport modes.
7. A repeatable coverage report lists missing cities, lines, stops, shapes, stale feeds, unlicensed data and unresolved conflicts.

## License caution

Do not assume a public download is open-licensed. OSM-derived data is ODbL and requires attribution/share-alike compliance for derivative databases. GTFS availability does not itself grant a license. Operator documents may be copyrighted; store source links and extracted factual fields with attribution, and do not republish full documents or proprietary files without permission.