# YatraManch Architecture

## System Overview
```
Data Sources (LGD, DataMeet, OurAirports, MSRTC, DMRC, KMRL, IWAI)
  -> Ingestion Pipelines (backend/app/etl/)
  -> Validation & Place Reconciliation (validator.py, pipeline.py)
  -> PostgreSQL + PostGIS (or SQLite portable dev dialect)
  -> FastAPI Versioned REST API (/api/v1/*)
  -> React + TypeScript + Tailwind + MapLibre GL JS Frontend
```

## Key Architectural Principles
1. **Facility != Service != Route != RouteShape:** Infrastructure points (`facilities`), scheduled offerings (`services`), directional stop sequences (`routes` + `ordered_stops`), and map geometries (`route_shapes`) are modelled as separate entities.
2. **Evidence-Based Visualization:** Route overlays render as solid lines only for `operator_published` geometry, dashed lines for `estimated_road`, and stop markers only when geometry is unavailable.
3. **Viewport-Based Scalability:** `/api/v1/facilities` filters by `bbox` and `zoom`, surfacing major hubs/terminals/airports at national zoom and revealing smaller stops as the user zooms in.
4. **Statistical Integrity:** Statewide operator statistics (`operator_statistics`) carry an explicit `geographic_level` (`state`) and `reporting_period` and are never disaggregated to districts or villages.
