# Data Validation Rules

Implemented in `backend/app/etl/validator.py`:
1. **Invalid coordinates:** Rejects non-numeric, non-finite, or out-of-India-bounds (`lat` 6.5–37.5, `lon` 68.0–97.6) records.
2. **Duplicate facilities / routes:** Enforced via unique `(source_id, external_source_id)` and `(source_id, external_route_id)` constraints.
3. **Invalid stop sequences:** `validate_stop_sequence` enforces positive, unique, strictly increasing `stop_sequence`.
4. **Invalid timetable values:** `validate_timetable_entry` rejects `departure_time < arrival_time` or empty pairs.
5. **Missing source attribution:** `validate_source_attribution` requires `source_id` and `external_id`.
6. **Inconsistent geographic references:** `validate_geographic_consistency` checks parent state/district alignment.
7. **Invalid reporting units / periods:** `validate_reporting_unit` and `validate_reporting_period` guard statistical imports.
8. **Unmatched / ambiguous places:** Queued to `place_reconciliation` without auto-attaching to villages.
