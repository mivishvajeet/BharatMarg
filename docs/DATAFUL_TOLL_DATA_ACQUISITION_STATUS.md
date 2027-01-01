# Dataful toll dataset acquisition status

**Checked:** 2027-01-01  
**Purpose:** Record current metadata and actual download-access results before any national toll-plaza reconciliation is reported.

## Access result

The connected Dataful account can retrieve dataset metadata and previews. CSV download requests were attempted for all five datasets below. Dataful returned **"not available to this account here"** for each request. No signed download URL or dataset file was returned.

This is an account-access limitation, not evidence that the datasets are unavailable on Dataful. Do not claim that full CSVs have been acquired or reconciled.

## Metadata confirmed

| Dataset ID | Dataset | Rows | Columns | Updated |
|---|---|---:|---:|---|
| 21597 | NHAI toll plaza master list | 1,719 | 9 | 2026-12-28 |
| 19664 | FASTag value and volume | 61,189 | 14 | 2026-12-28 |
| 21607 | FASTag vehicle-category value and volume | 411,152 | 15 | 2026-12-28 |
| 21608 | Annual pass transactions | 38,605 | 14 | 2026-12-28 |
| 23755 | MLFF tolling indicators | 897 | 14 | 2026-12-28 |

Metadata pages:
- https://dataful.in/datasets/21597/
- https://dataful.in/datasets/19664/
- https://dataful.in/datasets/21607/
- https://dataful.in/datasets/21608/
- https://dataful.in/datasets/23755/

## Important interpretation

- Row counts are not unique toll-plaza counts.
- The master list contains four `data_as_on` values; select the latest parseable snapshot before comparing identifiers.
- FASTag datasets contain missing toll-plaza codes and incomplete plaza-month coverage. Preserve missingness; do not infer zero activity.
- Dataset 23755 currently reports 897 rows, not the earlier 662-row snapshot. Its metadata reports no populated toll-plaza code or coordinates, so it cannot be joined to the master by code without an independently verified crosswalk.
- NPCI `toll_plaza_id` is a separate identifier namespace unless an authoritative crosswalk proves equivalence with NETC toll-plaza codes.
- Metadata previews are not full-file extracts and cannot support national coverage or reconciliation statistics.

## Next acquisition requirement

Obtain authorized CSV exports through an account with download access, or obtain source files directly from publishers under applicable terms. Record retrieval date, file checksum, source URL, format, and dataset vintage. Then run the existing snapshot and exact-code coverage diagnostics against the actual files.

**Current validation status:** metadata inspected; file downloads blocked for the connected account; full source reconciliation not run; production import not authorized.
