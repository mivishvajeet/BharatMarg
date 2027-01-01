# Dataful toll dataset access check — 1 January 2027

## Purpose

Record a fresh metadata and download-access check for the toll-plaza datasets used by the national toll validation workstream. This is an access audit only; it is not a data reconciliation or a production import.

## Metadata observed

All five datasets below report an update date of 28 December 2026 and support CSV, XLSX and Parquet formats in their catalogue metadata.

| Dataset ID | Dataset | Rows | Columns | Temporal coverage | Listed source |
|---|---|---:|---:|---|---|
| 21597 | NHAI toll-plaza master list | 1,719 | 9 | 2026 | NHAI |
| 19664 | FASTag value and volume by plaza | 61,189 | 14 | 2021-22 to 2026-27 | IHMCL, NPCI |
| 21607 | FASTag value and volume by plaza and vehicle category | 411,152 | 15 | 2021-22 to 2026-27 | IHMCL |
| 21608 | Annual-pass transactions by plaza | 38,605 | 14 | 2025-26 to 2026-27 | IHMCL |
| 23755 | MLFF tolling metrics by plaza and vehicle category | 897 | 14 | 2026 | IHMCL |

Catalogue metadata is useful for planning and profiling, but row counts are not counts of unique toll plazas. In particular, the MLFF dataset's current catalogue count is 897 rows; an earlier audit snapshot recorded 662 rows. Treat the counts as versioned metadata, not a fixed inventory.

## Download access result

A CSV download was attempted for each of the five dataset IDs through the connected Dataful account. Each request returned the same access refusal:

`dataset <id> is not available to this account here`

No signed download URL was issued. No dataset file was retrieved or processed. Do not claim that full exports have been acquired.

## Consequences

- The existing reconciliation and coverage diagnostics remain unexecuted against the full source files.
- No national unique-plaza total, state coverage percentage, master-to-FASTag match rate, or unmatched-code count can be reported from this check.
- Dataset previews and catalogue metadata must not be substituted for full-file validation.
- The IHMCL fee-plaza PDF download was also retried on 1 January 2027 and failed; the local extraction utility therefore has no new real PDF input.

## Next required input

Obtain account-authorised CSV exports for datasets 21597, 19664 and 21607 at minimum, plus the official IHMCL fee-plaza PDF. Datasets 21608 and 23755 are useful supplementary layers. After acquisition, preserve original files and retrieval metadata, run latest-snapshot filtering on the master, profile each identifier namespace, then run exact-code coverage diagnostics. Keep ambiguous or unmatched records in review; do not promote them automatically.
