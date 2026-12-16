# Database Schema

Defined in `backend/app/models/` and managed via Alembic (`backend/alembic/versions/35701ab760e1_initial_schema.py`). Uses PostGIS `GEOMETRY(..., 4326)` on PostgreSQL and portable WKT/GeoJSON `Text` on SQLite via `GeometryColumn`.

## Core Entity Groups
- **Administrative Geography (`geography.py`):** `states`, `districts`, `subdistricts`, `villages`, `cities`, `administrative_boundaries`, `geographic_aliases`.
- **Transport Infrastructure (`transport.py`):** `transport_modes`, `facility_types`, `facilities`, `facility_entrances`, `facility_access_paths`.
- **Operations & Performance (`operations.py`):** `operators`, `services`, `service_directions`, `routes`, `route_shapes`, `ordered_stops`, `service_calendars`, `timetables`, `transfers`, `operator_statistics`, `operational_statistics`, `traffic_statistics`.
- **Data Governance (`governance.py`):** `data_sources`, `source_files`, `source_records`, `import_jobs`, `import_errors`, `place_reconciliation`, `verification_records`, `coverage_assessments`, `reporting_periods`.
