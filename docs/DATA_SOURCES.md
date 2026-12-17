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

| `NWIC_SOI_VILLAGE_BOUNDARIES` | SoI state-wise village boundaries via NWIC | Survey of India / NWIC | Catalogued only; 36 state/UT resources listed, package completeness pending |
| `NIC_BHARATMAPS_ADMIN2024` | National administrative boundary ArcGIS service | NIC | Catalogued only; REST schema, counts and terms pending |
| `GEOboundaries_INDIA_ADMIN` | All-India historical admin boundaries | geoBoundaries / EduSpatia | Catalogued only; Census 2011 village geometry and mixed-vintage levels |
| `DATAMEET_INDIA_VILLAGE_BOUNDARIES` | State-wise village GeoJSON | DataMeet | Catalogued only; community geometry requires validation |
| `BHARATLAS_LGD_BOUNDARY_CATALOG` | LGD / SoI / Bhuvan / geoBoundaries comparison layers | Bharatlas | Catalogued only; third-party snapshots, documented coverage mismatches |
| `BHUVAN_ADMIN_BOUNDARIES` | State, district, block, panchayat and village layers | NRSC / ISRO | Catalogued only; thematic comparison source, not legal authority |

## Nationwide coverage research

The state-by-state SoI 2025 polygon/point counts, 36-state/UT source matrix, source quality caveats, download portals and recommended source hierarchy are maintained in [INDIA_BOUNDARY_DATA_CATALOG.md](INDIA_BOUNDARY_DATA_CATALOG.md).

**Important distinction:** the NWIC/NWDP page lists state-wise SoI KML, GeoJSON and SHP resources across all 36 state/UT units. This is broader than the public SoI village-boundary landing page, which currently lists only 27. Catalogue availability does not guarantee polygon completeness. SoI's 2025 catalogue totals 608,160 village polygons and 46,101 village points; seven states have polygon geometry marked NA.
