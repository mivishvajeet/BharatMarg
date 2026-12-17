# India Highways & Toll Infrastructure Layer

This layer extends BharatMarg Atlas with a state-scoped road network, official project-status observations, and toll-plaza locations. It coexists with administrative geography and existing public-transport layers.

## Scope
- National Highways (NH), State Highways (SH), and separately classified expressways.
- Completed, under-construction, planned, and unknown status.
- Toll plazas with highway/stretch, coordinates, ETC status, and published vehicle-class fee data.
- National and state KPIs with source dates and explicit coverage caveats.

## Source register

| Dataset | Candidate source | Intended use | Caveat |
|---|---|---|---|
| NH centerlines | [Bharatlas Gati Shakti highways](https://bharatlas.com/view/gs_highways) | NH geometry and identifiers | Snapshot, not construction progress; verify licence, date, schema, and download endpoint. |
| Road network | [HOT / HDX India roads](https://data.humdata.org/dataset/hotosm_ind_roads) | Candidate SH and other-road geometry | OSM road classes are not authoritative SH designations. Preserve tags and classify conservatively. |
| NH totals/progress | [MoRTH](https://morth.gov.in/) annual reports | Official aggregate baselines | PDF tables; retain report year, page/table, and extraction validation. |
| Road statistics | [MoRTH](https://morth.gov.in/) Basic Road Statistics | State/UT road-length baselines | Publication lag; never label as live/current without a fresh edition. |
| Project records | [OGD India](https://data.gov.in/) and [PIB](https://pib.gov.in/) | Planned and active project records | Schemas vary; retain source dates and original values. |
| National project GIS | [PM GatiShakti](https://ugi.pmgatishakti.gov.in/) | Project/corridor cross-checks | Access may require registration; no unrestricted bulk access assumed. |
| Toll plazas | [NHAI TIS](https://tis.nhai.gov.in/) and [NHAI](https://nhai.gov.in/) | Plaza master list and fee references | No public API assumed; use published annexures/exports and retrieval dates. |
| Toll compilation | [Dataful](https://dataful.in/) | Structured toll records | Secondary compilation; verify against NHAI and retain provenance. |
| Toll coordinates | [OpenStreetMap](https://www.openstreetmap.org/) / Overpass | Candidate toll-booth points | Candidate match only; fuzzy matches need confidence and review. |

## Data grain and reconciliation
- highway_segments: one source geometry segment per state partition; a cross-state highway is represented state-by-state.
- highway_status_records: one reported project/status observation per highway/state/project/as-of date.
- toll_plazas: one plaza per source identifier, with optional coordinates and fee payload.
- Every row references data_sources and optionally source_records.
- Normalize highway identifiers (for example NH-44), but preserve old identifiers and reviewed aliases.
- Scope SH codes by state. Aggregate lengths at (highway_code, state) before national rollups.
- Store geometry in EPSG:4326; calculate lengths geodesically or in a suitable India projection, never in degrees.
- OSM primary/secondary roads are candidate network geometry, not proof of SH designation.
- Join plazas by normalized highway code + state first; use spatial proximity only as fallback and preserve match method/confidence.
- Missing project status is unknown, not completed. Every KPI carries source and as-of date.
- Fee schedules are time-sensitive; store vehicle class and effective date.

## Delivery sequence
1. Schema and source contract (this branch).
2. Ingest Bharatlas NH geometry after licence/schema/date checks; add HDX/OSM as a separate candidate-road layer.
3. Parse MoRTH annual reports and Basic Road Statistics; ingest OGD/PIB records with source provenance. Source SH project status from state agencies where available.
4. Load NHAI/Dataful plaza records, geocode with OSM candidate points, and reconcile names/state/highway. Route ambiguous matches to review.
5. Expose viewport-filtered GeoJSON/vector tiles and map toggles for NH, SH, expressways, status, and toll plazas. Add state KPIs only when coverage is sufficient.

## Implementation status
The database model and migration are introduced in this branch. Ingestion, API endpoints, map controls, and populated national coverage are not yet implemented. Schema creation must not be interpreted as evidence that all-India data has been loaded.