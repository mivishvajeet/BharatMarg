# Toll master ↔ FASTag coverage report

This report generator compares a master toll-plaza extract with a FASTag / toll
activity extract using explicitly selected identifier columns.

## Run

From `backend/`:

```bash
python -m app.etl.toll_fastag_coverage \
  --master ../data/staging/dataful_toll_master.csv \
  --activity ../data/staging/fastag_value_volume.csv \
  --master-code-column toll_plaza_code \
  --activity-code-column toll_plaza_code \
  --identifier-namespace "NETC toll-plaza code" \
  --out ../data/staging/toll_fastag_coverage.json
```

For vehicle-category data, pass its corresponding code column explicitly.
Do not use NPCI's `toll_plaza_id` as a NETC code unless an authoritative
crosswalk has verified that namespace equivalence.

## Output

The JSON report includes:
- source row counts, distinct identifiers, duplicate identifier rows and
  missing-identifier rows;
- exact-code intersection and coverage percentages in both directions;
- master codes with no activity and activity codes absent from the master;
- raw state row counts from each input.

This is a diagnostic, not an identity adjudication. It does not perform name
matching, fuzzy matching, coordinate matching, or production imports. A code
appearing in both files does not prove that the source records are current,
complete, or operational.
