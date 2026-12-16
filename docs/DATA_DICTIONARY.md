# Data Dictionary

- **lgd_code**: Official Local Government Directory identifier assigned by Ministry of Panchayati Raj.
- **access_status** (on `villages`):
  - `confirmed_service`: Documented passenger boarding point with at least one verified operating service.
  - `confirmed_gap`: Verified absence of scheduled public transport boarding service.
  - `awaiting_verification`: Unverified or partially reported; requires field/official confirmation.
  - `data_unavailable`: No transport survey or operator dataset imported yet.
- **evidence_type** (on `routes` and `route_shapes`):
  - `operator_published`: Official geometry published by the operator (rendered as solid line).
  - `estimated_road`: Estimated path connecting verified ordered stops (rendered as dashed line).
  - `stops_only`: Boarding points verified; route path geometry unavailable (stop markers only).
- **distance_method** (on `facility_access_paths` and `/villages/{id}/connections`):
  - `verified_walking`: Physically verified pedestrian connection.
  - `road_network`: Road-network distance.
  - `straight_line`: Haversine great-circle distance (never presented as walking).
