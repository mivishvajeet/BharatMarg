# Toll-plaza source reconciliation (review staging)

This utility compares two locally supplied source extracts:

- IHMCL's official National Highway fee-plaza register: https://ihmcl.co.in/nh-toll-plaza/
- Dataful's NHAI PIU/Regional Office toll-plaza dataset: https://dataful.in/datasets/21597/

It is deliberately a **review tool**, not a production importer. The repository research found that the IHMCL register contains rows without NETC codes and wrapped descriptions, while the Dataful dataset has repeated codes/names and candidate coordinates. The source files must be downloaded and checked independently; the tool does not fetch them.

## Run

First create the IHMCL raw staging CSV using `backend/app/etl/ihmcl_fee_plazas.py`. Obtain the Dataful CSV from its publisher and retain its original file and metadata. Then, from the backend environment:

```bash
python -m app.etl.toll_plaza_reconciliation \
  --ihmcl data/staging/ihmcl_nh_fee_plazas_raw.csv \
  --dataful /path/to/original-dataful-export.csv
```

Outputs default to:

- `data/staging/toll_plaza_reconciliation.csv`
- `data/staging/toll_plaza_reconciliation_report.json`

## Dataful snapshot handling

The CLI automatically parses `data_as_on` and selects only the newest parseable reporting date before reconciliation. Older snapshots are excluded so repeated monthly snapshots do not create false duplicate-code ambiguities. Rows with blank or unparseable dates are excluded from matching and counted in the JSON report. If no row has a parseable date, the selected snapshot is empty and the report records `no_parseable_dates`; the tool fails closed rather than mixing undated records into a dated inventory.

The report records the original Dataful row count, selected date, selected-snapshot row count, older rows excluded, and undated/invalid rows excluded. Retain the untouched source export alongside the report.

## Matching policy

1. Match a unique normalized NETC/toll-plaza code.
2. If no code match exists, match a unique normalized plaza name **and** state.
3. Name-only candidates are surfaced as ambiguous review leads, never accepted automatically.
4. Multiple candidates remain ambiguous. No arbitrary row or coordinate is selected.
5. Unmatched rows remain visible.

Normalization is limited to case folding, Unicode accent normalization, and punctuation/whitespace normalization. There is no fuzzy matching or geospatial proximity matching.

## Important limitations

- IHMCL raw-text staging may not have a separately parsed plaza-name or state column. The utility accepts optional `plaza_name` and `state` columns; otherwise it uses `raw_text` and leaves state blank. For reliable name/state matching, parse those fields in a separately reviewed step.
- Coordinates copied into the reconciliation output are labelled candidate-only and are not validated or production-ready.
- Confirm each source's retrieval date, effective date, licence, attribution, schema and checksum.
- Reconcile unresolved records against NHAI Toll Information System and authoritative state/PIU records.
- Never infer national completeness from the number of rows in either source.
