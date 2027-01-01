# Dataful ingestion foundation and LGD crosswalk

**Status:** implementation foundation / acquisition pending  
**Reviewed:** 1 January 2027  
**Scope:** Dataful catalogue register, review-first LGD export profiling, and safe ingestion conventions.

## Objective

Establish one repeatable process for discovering Dataful datasets, preserving their provenance, validating their structure, and preparing geography crosswalks before any application database import.

This change does not download Dataful files, change production records, or claim nationwide transport coverage.

## Catalogue register

The machine-readable register is `data/sources/dataful_dataset_register.json`. It records nine priority datasets and separates metadata discovery from actual download access.

Initial priorities:

| Dataset | Intended use | Important boundary |
|---|---|---|
| 21838 — LGD codes | Administrative hierarchy and crosswalk | Codes must remain strings; check snapshot and hierarchy |
| 23369 — EV chargers | Charging-location point layer | Validate coordinates and district LGD codes |
| 23747 — Metro status | City/state operational and construction length | Aggregate statistics, not station/line geometry |
| 23574 — SRTU performance | Historical bus fleet and passenger indicators | State/SRTU grain only |
| 14866 — DGCA city-pair traffic | Aviation activity | Not a live flight schedule |
| 20863 — Waterway length | State/river-level indicators | Not route geometry |
| 21597 — NHAI toll master | Toll-plaza candidates | Connected-account download was refused |
| 19664 — FASTag plaza activity | Monthly activity | Connected-account download was refused |
| 21607 — FASTag vehicle categories | Vehicle-category activity | Connected-account download was refused |

Metadata and access statuses are deliberately explicit. A catalogue listing, metadata preview, or reported row count is not evidence that a full export was acquired.

## Preferred official LGD source

The OGD Platform's LGD catalogue lists a dedicated **LGD - Villages** resource updated on 29 December 2026, with monthly updates. Prefer this current official resource over Dataful dataset 21838 (snapshot dated 12 October 2026).

- Catalogue: https://data.gov.in/catalog/local-government-directory-lgd
- Villages resource: https://data.gov.in/resource/c967fe8f-69c4-42df-8afc-8a2c98057437
- The resource UUID is recorded as a candidate from an independent mirror's citation and must be checked against the official OGD API tab before production acquisition.
- OGD API access requires a data.gov.in API key. Store it locally as `OGD_API_KEY`; never commit it or pass it as a command-line argument.
- An independent mirror observed 717,855 records and 17 columns on 23 December 2026. Treat this as a comparison snapshot, not as the official live count.

## Official OGD LGD API acquisition

The utility `backend/app/etl/ogd_lgd_acquisition.py` pages the OGD resource API and writes JSON Lines to staging. It writes a SHA-256 sidecar manifest and refuses to overwrite an existing snapshot. It does not write to the application database.

After verifying the resource UUID in the official OGD API tab and obtaining an API key:

```bash
cd backend
export OGD_API_KEY='[your data.gov.in API key]'
python -m app.etl.ogd_lgd_acquisition \
  --resource-id c967fe8f-69c4-42df-8afc-8a2c98057437 \
  --output ../data/staging/lgd_villages_ogd_snapshot.jsonl
```

The API client uses offset/limit pagination, checks the reported total when supplied, refuses empty or partial snapshots, and never stores the API key in the output. The resource UUID is intentionally marked unverified until the official API tab confirms it.

## LGD export profiler

The new utility is `backend/app/etl/dataful_lgd.py`.

It expects the Dataful LGD CSV columns:

- `state_code`, `state_name`
- `district_code`, `district_name`
- `sub-district_code`, `sub-district_name`
- `village_code`, `village_name`

Example:

```bash
cd backend
python -m app.etl.dataful_lgd \
  --input ../data/staging/dataful_lgd_export.csv \
  --candidate-out ../data/staging/dataful_lgd_candidate.csv \
  --report-out ../data/staging/dataful_lgd_profile.json
```

The tool:

1. Reads UTF-8 CSV exports, including a BOM.
2. Preserves all LGD identifiers as strings, including leading zeroes.
3. Writes the eight canonical columns to a candidate CSV without dropping source rows.
4. Reports missing hierarchy fields, duplicate full village keys, code/name conflicts and multiple parent paths.
5. Marks the candidate as not ready when structural conflicts exist.

It does not silently deduplicate, repair parent relationships, assign missing codes, infer geometry, write to the database or promote records. Even a clean structural report still requires source-version, licence and application crosswalk review.

## Acquisition and staging contract

For every acquired file, retain:

- Dataful dataset ID and canonical catalogue URL.
- Upstream publisher and original source URL, where supplied.
- Retrieval timestamp and reporting/as-of period.
- Original filename and format.
- SHA-256 checksum.
- Licence/reuse terms and attribution.
- Raw file unchanged in ignored staging storage.
- Validation report and any transformation version.

Never commit large raw downloads by default. Never overwrite a prior snapshot. Keep raw, candidate, reviewed and production-imported states separate.

## Shared geography crosswalk

Use LGD codes as the preferred administrative join key when present and validated. Preserve source-specific codes alongside the LGD code. Name-only matches are candidates for review, not automatic joins.

For district-level source fields, retain both source district text and standardised LGD district identity. A source's city name, airport city or operator reporting unit is not automatically a district.

## Transport data modelling rules

- Facilities, network geometries, services and statistical observations are separate entities.
- Do not create route geometry from city-pair passenger counts or river-length statistics.
- Do not interpret metro length as station count or route shape.
- Do not disaggregate state/SRTU indicators to districts or villages.
- Missing time-series observations are not zero.
- Preserve units and reporting periods with every metric.
- Keep original source values and normalised values traceable.
- No source is production-approved solely because its metadata is available.

## Current access status

As of 1 January 2027, metadata was retrieved for the listed datasets through the connected Dataful integration. Dataful issued a signed CSV link for LGD dataset 21838, but the file bytes could not be retrieved in this execution environment, so no file hash or content validation is claimed. The OGD API client is implemented but has not been run because no OGD API key was available and the resource UUID still needs official-tab verification. Download access was not tested for EV, metro, SRTU, aviation or waterways. Previous download attempts for toll datasets 21597, 19664 and 21607 were refused for the connected account. No LGD file was acquired by this change.

## Validation

Unit tests cover leading-zero preservation, duplicate hierarchy keys, conflicting parent paths and missing hierarchy fields. CI must run these tests alongside the existing backend and frontend checks.

## Next stage

After an authorised LGD export is obtained, run the profiler and review the resulting report. Then acquire EV dataset 23369 and validate coordinates, district codes, connector fields and duplicates. Do not begin production imports until source terms and validation outcomes are accepted.
