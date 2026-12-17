# India Administrative Boundary Ingestion

## Objective

Build a repeatable, provenance-preserving pipeline for importing India's administrative boundary geometry into BharatMarg:

`State/UT → District → Subdistrict → Village`.

This pipeline enriches the existing administrative entities and `administrative_boundaries` geometry table. It must not create synthetic administrative units, infer village polygons from centroids, or label a geometry as verified merely because it was imported.

## Primary source

**Survey of India (SoI) — Administrative Boundary / Village Boundary Database**

- Portal: https://onlinemaps.surveyofindia.gov.in/
- State-wise village boundary catalogue: https://surveyofindia.gov.in/pages/village-boundary-data-base-of-entire-india
- Formats documented by SoI: Shapefile (`.shp`) and Geodatabase (`.gdb`).
- The SoI 2025 Vector Data Catalog describes state/UT, district, sub-district and village boundaries, with harmonisation reference to ORGI Version 01.
- The SoI portal FAQ states that Administrative Boundary and Village Boundary products are free to users and that selected Administrative Boundary products are available through Quick Access without registration. Confirm the exact product metadata and reuse/attribution terms at retrieval time.

**Important:** the source catalogue is not proof that every state's village polygons are complete or current. The 2025 catalogue marks some state-level village polygon counts as NA. Keep source coverage and missing geometry explicit.

## Secondary reconciliation sources

1. **Local Government Directory (LGD), Ministry of Panchayati Raj** — canonical current administrative codes and hierarchy. Use official LGD codes for entity matching; do not match solely on names.
2. **Census / ORGI reference codes** — retain census identifiers as crosswalk attributes where available.
3. **Existing DataMeet geometries** — retain as a separately attributed fallback/reference layer. Do not silently replace SoI geometry with community geometry or merge their provenance.

## Import design

### 1. Acquire and stage

- Download one state/UT package at a time from the SoI portal.
- Preserve the original archive unchanged under a non-public staging directory.
- Record source URL, product name, state/UT, retrieval timestamp, package filename, byte size, SHA-256, stated publication/version date, licence/attribution text and operator.
- Never commit large source archives or derived national geometry files to Git.
- Do not run a production import directly from an unverified download.

### 2. Inspect before loading

For every package, produce a manifest containing:

- Layer names and feature counts.
- Geometry types and declared CRS.
- Attribute field names and candidate administrative identifiers.
- Null/empty geometry count.
- Invalid geometry count.
- Duplicate source identifier count.
- Extent and coordinate-range checks.
- Per-level coverage counts.

Require an explicit mapping from source fields to BharatMarg identifiers. If a package does not contain a reliable code, route records to reconciliation instead of guessing from a name.

### 3. Reconcile entities

- Match state, district, subdistrict and village records by official LGD code whenever present.
- Use census/ORGI codes as a documented secondary crosswalk.
- Names and parent hierarchy may generate reconciliation candidates but must not automatically establish identity.
- Keep unmatched, ambiguous and conflicting records out of the curated geometry table until resolved.
- Preserve source IDs and source names for auditability.

### 4. Validate geometry

- Transform to WGS84 (EPSG:4326) before writing to the current geometry schema.
- Accept polygon and multipolygon geometries only for administrative boundaries.
- Reject null, empty, non-finite, out-of-India and implausibly large geometries for review.
- Repair invalid geometries only with a recorded repair outcome; retain the original feature in staging.
- Check that child geometries are plausibly contained by their parent. Flag slivers, overlaps and gaps; do not silently clip boundaries.
- Preserve islands and disconnected multipart features.
- Never create village polygons from centroids or Voronoi/Thiessen partitions.

### 5. Load and publish

- Load into staging first; do not overwrite the active boundary for an entity during validation.
- Use an idempotent key of source + source feature ID + entity type + matched entity ID.
- Store publisher, source ID, publication/version date, resolution and licence on each boundary record.
- Promote a validated state package atomically.
- Keep older boundary versions or their immutable source package/hash for reproducibility.
- Rebuild vector tiles only after successful promotion.

## Coverage and acceptance gates

A state package is publishable only when:

- Its source package hash and metadata are recorded.
- All expected layers are identified and their counts are reported.
- No unresolved identifier collision is silently accepted.
- Rejected and unmatched counts are visible in an import report.
- Geometry validation and parent-child checks have completed.
- A sample of each administrative level has been inspected in the map.
- Existing entity counts and transport/facility relationships remain unchanged.

Track at least these metrics by state/UT and administrative level:

`source_features`, `matched_entities`, `new_geometries`, `updated_geometries`, `unchanged_geometries`, `unmatched_features`, `ambiguous_features`, `invalid_geometries`, `out_of_bounds_geometries`, `parent_mismatch`.

## Rollout sequence

1. Delhi — small, contained pilot with all four administrative levels where the source package provides them.
2. Maharashtra — validate against the existing LGD sample and district hierarchy.
3. One state with a large village count — test memory, load time and spatial-index behaviour.
4. Remaining states/UTs in batches, with a per-package report and rollback boundary.
5. Nationwide coverage audit and vector-tile performance pass.

## Current repository constraints

- BharatMarg currently has 36 State/UT entities, 755 districts and 14 village records in the committed coverage snapshot.
- `AdministrativeBoundary` already supports `state`, `district`, `subdistrict` and `village` entity geometries.
- The current map tile API can expose geometries once they are loaded.
- Current source inventory has partial LGD administrative records and DataMeet state/district geometries; SoI must be catalogued separately.
- Do not report nationwide village coverage until source-package counts and successful entity reconciliation support that claim.

## References

- Survey of India, Village Boundary Data Base of Entire India: https://surveyofindia.gov.in/pages/village-boundary-data-base-of-entire-india
- Survey of India, Online Maps Portal / About Portal: https://onlinemaps.surveyofindia.gov.in/AboutPortal.aspx
- Survey of India, Online Maps Portal FAQs: https://onlinemaps.surveyofindia.gov.in/FAQs.aspx
- Survey of India, Vector Data Catalog 2025: https://www.surveyofindia.gov.in/UserFiles/files/Vector%20Data%20Catalog%202025%281%29.pdf
- Local Government Directory: https://lgdirectory.gov.in/


## Nationwide source discovery

The complete 36-state/UT data-source inventory and SoI 2025 state-by-state geometry coverage matrix are documented in [INDIA_BOUNDARY_DATA_CATALOG.md](INDIA_BOUNDARY_DATA_CATALOG.md). Use the NWIC/NWDP state-wise SoI package listing for acquisition discovery; do not limit acquisition to the 27 entries on the SoI landing page. Cross-check with NIC Bharatmaps admin2024, geoBoundaries/Census 2011, DataMeet, Bharatlas and Bhuvan as separately attributed alternatives. Each package must retain its own vintage, licence, source hash and feature counts.
