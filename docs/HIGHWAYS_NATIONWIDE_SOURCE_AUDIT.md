# Nationwide Highways & Toll Source Audit

**Audit date:** 2026-12-17  
**Coverage frame:** 28 states + 8 Union Territories (36 LGD units)  
**Machine-readable register:** `data/sources/highways_source_inventory.json`

## Executive finding

BharatMarg now has a nationwide source register and a 36-unit state/UT audit frame. This is a research and validation inventory, **not an assertion that highway or toll records have been imported**.

The strongest current path is to separate the problem into three independently validated datasets:

1. **NH aggregate baseline:** dated MoRTH and NHAI state/UT tables.
2. **NH/SH/expressway geometry:** candidate GIS layers whose statutory classification, vintage, licence and feature counts must be verified.
3. **Toll plaza master:** NHAI TIS as the primary validation target, with Dataful's reported 1,719-row structured dataset as an import candidate only.

## Source findings

| Source | Role | Audit outcome | Main caveat |
|---|---|---|---|
| [MoRTH Annual Report 2024-25](https://morth.gov.in/backend/documents/uploaded/1755600919_Annual-Report-English-with-Cover.pdf) | NH length and state-wise NH schedules | Official aggregate reference identified | Annual snapshot; not line geometry or live project status |
| [NHAI Sustainability Report FY 2023-24](https://nhai.gov.in/nhai/sites/default/files/2025-07/Sustainability-Report-of-NHAI-for-FY-2023-24.pdf) | Independent state/UT NH length cross-check | Official aggregate reference identified | Dated FY 2023-24 snapshot |
| [Bharatlas Gati Shakti highways](https://bharatlas.com/view/gs_highways) | Candidate NH centerlines | Candidate only | Publisher lineage, download, licence, schema, date and counts still need verification |
| [HOT/HDX India roads](https://data.humdata.org/dataset/hotosm_ind_roads) | Candidate road geometry/topology | Candidate only | OSM road tags do not establish statutory NH/SH designation |
| [IHMCL National Highways Fee Plazas](https://ihmcl.co.in/nh-toll-plaza/) ([July 2026 PDF](https://ihmcl.co.in/wp-content/uploads/2026/07/NH-Fee-Plazas-5.pdf)) | Primary NH fee-plaza master | Official 17-page PDF; serial-numbered entries run through 1,221 | PDF extraction and record-level deduplication pending; no coordinates in visible table |
| [NHAI Toll Information System](https://tis.nhai.gov.in/) | Plaza identity and fee validation | Primary source identified | Public bulk export/API and reuse terms not assumed |
| [Dataful NHAI toll-plaza dataset](https://dataful.in/datasets/21597/) | Structured toll-plaza import candidate | 1,719 records reported; last updated 2026-12-16 | Secondary distribution; downloadable payload and every record require validation |
| [RoadAccidents.in NH toll-plaza index](https://roadaccidents.in/road-safety/highways-tolls) | Secondary index attributed to IHMCL | 1,159 NH fee plazas, 23 states/UTs and 296 highways reported; updated 2026-12-07 | Third-party index; counts differ from the July 2026 primary PDF and require version/scope reconciliation |
| [OpenStreetMap](https://www.openstreetmap.org/) | Toll coordinate cross-check | Candidate only | Community coverage is incomplete; ODbL obligations apply |
| [OGD India](https://www.data.gov.in/) / [PIB](https://pib.gov.in/) | Project and status observations | Catalogue discovery pending | Different datasets/releases may have incompatible grains and dates |

The MoRTH annual report states a national NH network length of 146,195 km for FY 2024-25 and includes state/UT-wise schedules. NHAI's FY 2023-24 sustainability report publishes a state/UT table. These are useful aggregate controls, but neither is a substitute for segment geometry. The Dataful listing reports 1,719 rows as of 2026-12-16, but its published column profile already exposes material coverage and quality gaps: only 26 distinct state/UT values, 1,263 distinct plaza codes among 1,716 non-null codes, 1,279 distinct plaza names, and 1,584 non-null PIU/Regional Office values. Coordinates are present on all rows but are typed as strings in the published metadata. Treat these as profile indicators pending raw-file inspection, not a verified count of active or complete plazas.

## Toll candidate: initial quality profile

The official [IHMCL National Highways Fee Plazas page](https://ihmcl.co.in/nh-toll-plaza/) links a July 2026, 17-page [PDF master](https://ihmcl.co.in/wp-content/uploads/2026/07/NH-Fee-Plazas-5.pdf). Its table carries NETC plaza code, fee-plaza name, state, district, highway section, NH/NE designation, PIU and NHAI Regional Office; serial numbering runs through 1,221. This is the primary source now identified for NH fee-plaza identity and highway association. The PDF is not yet machine-extracted or deduplicated, and its visible table does not provide coordinates.

The [Dataful dataset page](https://dataful.in/datasets/21597/) reports nine columns: reference date, state, plaza code, plaza name, plaza type, PIU, Regional Office, latitude and longitude. Its published profile shows:

| Field | Published profile | Implication |
|---|---:|---|
| Rows | 1,719 | Candidate rows, not necessarily unique plazas |
| Distinct state/UT values | 26 (1,718 non-null) | Does not cover all 36 LGD units in the published profile |
| Distinct plaza codes | 1,263 (1,716 non-null) | Code repetition requires reconciliation; do not blindly deduplicate |
| Distinct plaza names | 1,279 | Names are not reliable unique keys |
| PIU / Regional Office | 1,584 non-null each | Administrative metadata is incomplete |
| Latitude / longitude | 1,719 non-null each | Coordinates exist, but are typed as strings in the metadata |
| Reference date | 4 distinct values | Rows may reflect multiple data snapshots |

These are counts published by the distributor's metadata, not our independent raw-file validation. The page exposes preview rows and metadata, but the downloadable payload has not yet been retrieved in this audit; no download URL is assumed. The 1,719 rows must not be interpreted as 1,719 unique plazas: the field profile shows four reference dates and only 1,263 distinct non-null plaza codes. The official IHMCL PDF's 1,221 serial-numbered entries are a separate dated source snapshot and a more authoritative identity reference, but its entries still need extraction and duplicate analysis. Dataful's metadata identifies MoRTH as the organisation and NHAI as the source, with monthly updates and a 2026-12-16 last-updated date. [Source page](https://dataful.in/datasets/21597/).

### Official IHMCL master and independent index

The IHMCL source page directly links the July 2026 [National Highways Fee Plazas PDF](https://ihmcl.co.in/wp-content/uploads/2026/07/NH-Fee-Plazas-5.pdf). The 17-page table includes NETC code, plaza name, state, district, highway section, NH/NE number, PIU and regional office. The extracted page text reaches serial number 1,221. This provides a primary identity/highway-association reference, but not coordinates; the PDF still needs structured extraction, exact duplicate checks and state coverage profiling.

The [RoadAccidents.in index](https://roadaccidents.in/road-safety/highways-tolls) reports 1,159 NH fee plazas across 23 states/UTs and 296 highways, last updated 2026-12-07, and attributes its list to IHMCL. Its count differs from the July 2026 IHMCL PDF's final serial number. Treat it as a separately dated third-party index, not as the official source or as proof that the primary PDF contains only 1,159 records. The count difference must be reconciled against versions, scope and record-level changes.

The IHMCL PDF and Dataful list also have different grains: IHMCL is an NH fee-plaza register with highway/district details, while Dataful adds coordinates and PIU/RO metadata plus four reference dates. Do not compare their raw row counts as if they were unique plaza totals. Normalize NETC codes, names, state and highway references, retain source/version, and report matched, unmatched and ambiguous records.

The next step for Dataful remains to retrieve the actual CSV/Parquet, parse coordinate strings safely, inspect the four reference dates, and group repeated codes by date/name/coordinate before deciding whether they are duplicate snapshots or separate operational records.

## State/UT coverage register

The JSON inventory enumerates every current LGD state/UT unit and tracks these independently:

- NH aggregate reference extraction
- NH geometry
- SH geometry
- Expressway geometry
- Project status
- Toll-plaza record validation

At audit start, **no state is marked geometry-verified or toll-verified**. The 36 entries are intentionally set to pending validation. This avoids the misleading implication that a national source listing provides complete state-level coverage.

The roster is sourced from the repository's `data/sources/lgd_states.json` (LGD codes, names and unit type).

## Import gates

A source is not eligible for production ingestion until the audit records:

1. Publisher and upstream lineage.
2. Exact download URL and retrieval timestamp.
3. Licence/reuse terms and required attribution.
4. File checksum, format, CRS, schema and feature count.
5. Geometry validity, duplicates, null identifiers and geographic extent.
6. LGD state/UT reconciliation and unresolved-feature counts.
7. NH identifier and aggregate-length cross-check against dated MoRTH/NHAI tables.
8. Per-state accepted/rejected counts and known gaps.

### Classification rules

- OSM/HDX primary or secondary road classes are **candidate road geometry**, not proof of a statutory State Highway.
- NH and SH codes must be normalized without discarding source identifiers or old route numbers.
- Cross-state highways must be partitioned by state before state-level length aggregation.
- Project status must be dated and source-attributed. Missing status remains `unknown`.
- Toll-plaza matching should prefer official plaza identifiers; name/state/highway matching is secondary, spatial proximity is a fallback. Store match method and confidence.
- Toll fees require vehicle class and effective date; never treat a historical rate as current.

## Recommended execution order

1. **Extract and profile the official IHMCL PDF.** Convert its 1,221 numbered rows into a staging file, preserve source text/page and check duplicate/missing NETC codes, state coverage and NH/NE fields.
2. **Retrieve and validate the Dataful toll payload and NHAI lineage.** Inspect schema, coordinates, four reference dates, duplicate codes and null rates. Do not write to production tables yet.
3. **Reconcile IHMCL, Dataful and NHAI TIS.** Report matched/unmatched/ambiguous records and keep source-specific versions. The RoadAccidents.in list is only a secondary comparator.
4. **Extract and reconcile official NH aggregate tables.** Build a 36-unit baseline with report year, page/table citation and discrepancy flags.
5. **Resolve NH geometry access.** Verify the Bharatlas layer's actual upstream source, licence, vintage, fields and download endpoint before selecting it.
6. **Evaluate HDX/OSM separately.** Use it for topology and candidate roads, never as automatic NH/SH classification.
7. **Build repeatable staged ingestion.** Validate in staging, preserve source records and publish only accepted features.
8. **Add per-state coverage QA and map layers** after accepted geometry exists.

## Status

- [x] Establish all-India source candidates and validation rules.
- [x] Add all 36 LGD state/UT units to the machine-readable audit.
- [ ] Retrieve and independently profile Dataful toll-plaza file (download URL/payload still unverified).
- [ ] Extract and profile the official IHMCL July 2026 fee-plaza PDF (1,221 numbered entries; record-level validation pending).
- [ ] Reconcile toll records against NHAI TIS.
- [ ] Extract MoRTH/NHAI aggregate tables into a validated state/UT baseline.
- [ ] Verify NH geometry download, licence and schema.
- [ ] Validate NH/SH/expressway geometry state by state.
- [ ] Implement staged ingestion and populate the database.
- [ ] Add map controls and nationwide coverage indicators.

**No highway or toll data is imported by this audit commit.** It establishes traceable source discovery and prevents unverified candidate data from being presented as official nationwide coverage.
