# Ingestion Pipelines

Pipelines live in `backend/app/etl/` and are executed via `python -m app.etl.run_all`.

## Idempotency & Auditing
1. `IngestionContext` computes the SHA-256 hash of each source file (`source_files`).
2. Each record is hashed deterministically (`source_records.record_hash`).
3. Re-running an unchanged import skips existing records (`records_unchanged`) and produces `records_new = 0`.
4. Every run creates an `import_jobs` row and writes a JSON audit summary to `data/reports/import_<SOURCE>_<JOB_ID>.json`.
5. Unmatched state/place names are queued in `place_reconciliation` rather than auto-attached.
