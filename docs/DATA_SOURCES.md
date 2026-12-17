# Data Sources Inventory

Master inventory is stored in `data/sources/source_inventory.json` and served at `GET /api/v1/sources`.

| Source Code | Dataset | Publisher | Status |
|---|---|---|---|
| `MOPR_LGD` | Local Government Directory (LGD) | Ministry of Panchayati Raj | Partial (36 States/UTs + MH reference) |
| `DATAMEET_INDIA_BOUNDARIES` | India States & Districts GeoJSON | DataMeet Community (CC BY 2.5 IN) | Imported (755 districts) |
| `DATAMEET_RAILWAYS` | Indian Railways Stations | DataMeet / Indian Railways | Imported (8,697 valid stations) |
| `AAI_AIRPORTS` | Operational Indian Airports | AAI / OurAirports IN | Imported (153 airports) |
| `MSRTC_OFFICIAL` | MSRTC Stations & ESM 2023-24 Stats | MSRTC / Govt of Maharashtra | Partial |
| `DMRC_OPEN_DATA` | Delhi Metro Hubs & Interchanges | DMRC | Imported (reference hubs) |
| `KMRL_OPEN_GTFS` | Kochi Metro Open GTFS Stations | KMRL (CC BY 4.0) | Imported (reference hubs) |
| `IWAI_WATERWAYS` | National Waterways & Ferry Jetties | IWAI / Kerala SWTD / MMB | Partial (reference terminals) |
| `MORTH_RTYB` | Road Transport Year Book | MoRTH | Catalogued only |
| `DELHI_OTD` | Delhi Open Transit Data GTFS | Govt of NCT of Delhi | Catalogued only |

| `SOI_INDIA_ADMIN_BOUNDARIES` | Administrative and Village Boundary Database | Survey of India | Catalogued only; package-level import and coverage validation pending |

## Administrative boundary geometry

Survey of India is the primary official boundary source being evaluated for nationwide state/UT, district, subdistrict and village geometry. Its portal publishes state-wise village-boundary downloads and documents Shapefile and Geodatabase formats. Package availability and feature counts must be checked state by state; catalogue presence does not establish that every village polygon is available.

The ingestion contract, staging controls, reconciliation rules and rollout gates are documented in [ADMIN_BOUNDARY_INGESTION.md](ADMIN_BOUNDARY_INGESTION.md). LGD remains the primary source for administrative identifiers and hierarchy reconciliation. Existing DataMeet geometries remain separately attributed and must not be silently overwritten.
