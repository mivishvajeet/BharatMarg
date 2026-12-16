# API Documentation

Interactive OpenAPI/Swagger documentation is served at `/docs` and ReDoc at `/redoc`.

## Endpoints (`/api/v1`)
- **Geography & Search:**
  - `GET /api/v1/geography/states`
  - `GET /api/v1/geography/districts?state_id=&include_boundary=`
  - `GET /api/v1/geography/subdistricts?district_id=&state_id=`
  - `GET /api/v1/geography/villages?subdistrict_id=&district_id=&access_status=`
  - `GET /api/v1/geography/search?q=` (rate-limited, English + local/Devanagari + aliases)
  - `GET /api/v1/geography/{entity_type}/{id}`
- **Facilities:**
  - `GET /api/v1/facilities?mode=&state_id=&district_id=&bbox=&zoom=`
  - `GET /api/v1/facilities/nearby?lat=&lon=&radius_km=&mode=`
  - `GET /api/v1/facilities/{id}`
- **Services & Connections:**
  - `GET /api/v1/services?mode=&operator_id=&q=`
  - `GET /api/v1/services/{id}`
  - `GET /api/v1/services/{id}/stops?direction=`
  - `GET /api/v1/services/{id}/route?direction=`
  - `GET /api/v1/connections/find?from_query=&to_query=`
- **Village Profiles & District Analysis:**
  - `GET /api/v1/villages/{id}/transport`
  - `GET /api/v1/villages/{id}/connections`
  - `GET /api/v1/districts/{id}/access?status_filter=`
  - `GET /api/v1/districts/{id}/coverage`
  - `GET /api/v1/districts/{id}/villages/export` (CSV)
- **Operators, Sources & Coverage:**
  - `GET /api/v1/operators`, `GET /api/v1/operators/{id}/statistics`
  - `GET /api/v1/sources`, `GET /api/v1/sources/{id}`
  - `GET /api/v1/coverage/national`, `GET /api/v1/coverage/states/{id}`, `GET /api/v1/coverage/districts/{id}`
