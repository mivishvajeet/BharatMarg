# Nationwide Indian Metro Coverage Report

## Official Government Benchmark (PIB / MoHUA — March 15, 2026)
- **Operational Network:** 1,095 km (including 55 km of Delhi–Meerut RRTS) across **26 cities** (up from 248 km across 5 cities in 2014).
- **Annual Metro Budget (FY 2025–26):** ₹29,550 crore.
- **Sanctioned Projects since 2014:** 38 projects covering 1,051 km (estimated cost ₹3.44 lakh crore).
- **Source:** `data/sources/pib_metro_backgrounder_mar2026.pdf` (`https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/mar/doc2026315824501.pdf`).

## Imported Spatial & GTFS Coverage (All 18 `India_GTFS` Metro Systems + 123 OSM Relations)
All 18 `*-india-metro` GTFS feeds from `reclaimchennai/India_GTFS` (`data/sources/india_gtfs_feeds.json`) were downloaded, SHA-256 verified, and ingested into PostgreSQL/SQLite (`data/reports/metro_coverage_report.json`):

| Feed ID | Metro System | State | Routes | Stops | Trips | SHA-256 Verified |
|---|---|---|---:|---:|---:|---|
| `delhi-india-metro` | Delhi NCR Metro (DMRC, NMRC, RMGL, NCRTC) | Delhi | 17 | 348 | 2,772 | Yes |
| `mumbai-india-metro` | Mumbai Metro (1, 2A, 2B, 3, 7) & Navi Mumbai | Maharashtra | 7 | 110 | 1,367 | Yes |
| `bengaluru-india-metro` | Bengaluru Namma Metro (BMRCL) | Karnataka | 4 | 94 | 1,966 | Yes |
| `chennai-india-metro` | Chennai Metro (CMRL) & MRTS | Tamil Nadu | 4 | 327 | 1,267 | Yes |
| `kolkata-india-metro` | Kolkata Metro (Metro Railway, KMRCL) | West Bengal | 5 | 59 | 1,669 | Yes |
| `hyderabad-india-metro` | Hyderabad Metro (HMRL) | Telangana | 3 | 63 | 2,758 | Yes |
| `ahmedabad-india-metro` | Ahmedabad & Gandhinagar Metro (GMRC) | Gujarat | 4 | 59 | 1,316 | Yes |
| `pune-india-metro` | Pune Metro (Maha Metro, PMRDA Line 3) | Maharashtra | 3 | 47 | 1,602 | Yes |
| `nagpur-india-metro` | Nagpur Metro (Maha Metro) | Maharashtra | 2 | 39 | 1,044 | Yes |
| `kochi-india-metro` | Kochi Metro (KMRL) | Kerala | 1 | 25 | 728 | Yes |
| `jaipur-india-metro` | Jaipur Metro (JMRC) | Rajasthan | 1 | 11 | 600 | Yes |
| `lucknow-india-metro` | Lucknow Metro (UPMRC) | Uttar Pradesh | 1 | 21 | 22 | Yes |
| `kanpur-india-metro` | Kanpur Metro (UPMRC) | Uttar Pradesh | 1 | 14 | 26 | Yes |
| `agra-india-metro` | Agra Metro (UPMRC) | Uttar Pradesh | 1 | 6 | 22 | Yes |
| `meerut-india-metro` | Meerut Metro (NCRTC) | Uttar Pradesh | 1 | 12 | 30 | Yes |
| `indore-india-metro` | Indore Metro (MPMRCL) | Madhya Pradesh | 1 | 16 | 292 | Yes |
| `bhopal-india-metro` | Bhopal Metro (MPMRCL) | Madhya Pradesh | 1 | 8 | 124 | Yes |
| `patna-india-metro` | Patna Metro (PMRCL) | Bihar | 1 | 4 | 6 | Yes |

## Known Caveats
- `India_GTFS` feeds are community-compiled from operator timetables/headways and OpenStreetMap track/stations (`ODbL`).
- Sansad PDF `AU227_Oypwlh.pdf` failed TLS certificate verification on `sansad.in` in this environment and remains catalogued for manual verification.
