# Toll Plaza Data Source Expansion Audit

**Research snapshot:** 31 December 2026  
**Purpose:** Expand BharatMarg's toll-plaza source coverage and identify datasets suitable for inventory validation, map enrichment, operational analytics, and future barrier-less tolling support.

## Executive findings

The source landscape is broader than the IHMCL fee-plaza PDF and the Dataful master list. Dataful publishes several complementary MoRTH/IHMCL and NPCI datasets, while an independent GitHub project provides a machine-readable NHAI + state-highway reference with coordinates and rate cards.

These sources are not interchangeable:
- Use the IHMCL National Highways fee-plaza register as the primary official inventory reference.
- Use Dataful's NHAI master list as a recent administrative snapshot and its FASTag datasets as corroborating activity/coordinate evidence.
- Use the independent ForceGT dataset as a secondary discovery and comparison source only; it is not an official NHAI publication and its checked snapshot is dated 7 July 2026.
- Do not merge state-highway checkposts, toll collection points, and National Highway fee plazas into one undifferentiated class.

## Source inventory

| Source | Coverage / published metadata | Best use | Cautions |
|---|---|---|---|
| [IHMCL National Highways Fee Plazas](https://ihmcl.co.in/nh-toll-plaza/) | Official PDF; 17 pages; serial numbers through 1,221 in the checked version | Primary NH fee-plaza register; names, NETC code where present, state, district, highway, PIU and RO | Some records have missing NETC codes; wrapped PDF rows require careful extraction and review |
| [Dataful NHAI Toll Plaza Master List #21597](https://dataful.in/datasets/21597/) | 1,719 rows; 9 columns; 4 reporting dates; 1,263 distinct toll-plaza codes; last updated 28 Dec 2026 | Recent state / PIU / regional-office snapshot and candidate coordinates | Multiple date snapshots must be filtered before deduplication; not the same thing as 1,719 unique plazas |
| [Dataful FASTag Value & Volume #19664](https://dataful.in/datasets/19664/) | 61,189 rows; 14 columns; FY 2021-22 to 2026-27; 1,235 distinct toll-plaza codes; last updated 28 Dec 2026 | Historical activity, source-vs-standardized names, code and coordinate corroboration | Transaction rows repeat plazas by month; some periods and some plaza-months are missing; Dataful says names, codes and coordinates are enriched |
| [Dataful FASTag Vehicle Category #21607](https://dataful.in/datasets/21607/) | 411,152 rows; 15 columns; FY 2021-22 to 2026-27; last updated 28 Dec 2026 | Vehicle-class activity and revenue analytics; secondary plaza identity evidence | Repeated plaza-month-category rows; sample includes missing code/coordinate rows |
| [Dataful Annual Pass Transactions #21608](https://dataful.in/datasets/21608/) | 38,605 rows; 14 columns; FY 2025-26 to 2026-27; last updated 28 Dec 2026 | Annual-pass single/return/total transaction analysis | Transaction dataset, not an inventory; codes and coordinates are missing for some rows |
| [Dataful MLFF Tolling #23755](https://dataful.in/datasets/23755/) | 662 rows; 13 columns; 2026; last updated 16 Dec 2026 | MLFF plaza/category metrics: annual passes, e-notice counts/collections and ETC volume/value | Small, newer operational dataset; use as an MLFF status/activity layer, not a national master list |
| [NPCI NETC processing-time indicator #399](https://dataful.in/datasets/399/) | 85,924 rows; 8 columns; FY 2021-22 to 2026-27; last updated 13 Oct 2026 | Toll-plaza-level share of transactions processed within two minutes | Uses NPCI toll_plaza_id and toll_plaza_name; do not assume its ID namespace equals NETC codes without a crosswalk |
| [PIB / MoRTH MLFF announcement](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2287760&lang=1&reg=48) | Published 22 Jul 2026; 17 MLFF awards, 5 live plazas at that point, bids invited for 104 more | Official rollout context and named MLFF locations | Status is a dated snapshot; do not treat the 104 bid locations as operational |
| [ForceGT India Toll Plaza Database](https://github.com/ForceGT/india-toll-plazas) | Machine-readable JSON; 1,674 records in checked `data/latest.json`; repo's records report last_updated 7 Jul 2026 | Secondary discovery source with coordinates, NH number, chainage, rates and operational fields | Independent, not official; checked data is older than Dataful's Dec 2026 updates; no repository LICENSE file was found during this audit |

## Independent JSON snapshot: measured quality

The ForceGT `data/latest.json` file was retrieved from its public GitHub repository and parsed for this audit. The following are computed from that checked snapshot, not official national totals:

- 1,674 records total.
- 1,209 records tagged `data_source=nhai` and `data_confidence=complete`.
- 465 records tagged `data_source=state`; 459 are `partial` and 6 are `verified`.
- 1,671 non-placeholder toll-plaza codes; 3 records use a dash (`-`) instead of a code.
- 1,672 distinct plaza names.
- 1,672 records have both latitude and longitude populated; 2 have missing coordinates.
- One populated coordinate pair is suspicious: Ramagopalapuram Toll Plaza has identical latitude and longitude values (17.702725, 17.702725).
- One record has no state value.
- State labels are inconsistent (for example, ANDHRA PRADESH / ANDHRAPRADESH, TAMIL NADU / TAMILNADU, WEST BENGAL / WESTBENGAL); a combined PUNJAB AND HARYANA label also appears.
- One record is marked inactive; the rest are marked active.

The dataset's state-highway records include NETC-tagged checkposts as well as toll plazas. Some records cite route-based TollGuru car-rate estimates in their notes. Those should not be treated as official tariff notifications.

### ForceGT state distribution (raw labels)

The raw labels are intentionally shown separately so spelling variants are visible rather than silently merged.

| Raw state label | Records |
|---|---:|
| RAJASTHAN | 391 |
| MAHARASHTRA | 203 |
| UTTAR PRADESH | 133 |
| MADHYA PRADESH | 110 |
| GUJARAT | 97 |
| ANDHRA PRADESH | 94 |
| HARYANA | 88 |
| TAMIL NADU | 83 |
| KARNATAKA | 68 |
| TELANGANA | 67 |
| PUNJAB | 44 |
| BIHAR | 43 |
| ODISHA | 38 |
| WEST BENGAL | 31 |
| UTTARAKHAND | 28 |
| CHHATTISGARH | 25 |
| JHARKHAND | 24 |
| TAMILNADU | 23 |
| DELHI | 21 |
| ASSAM | 12 |
| HIMACHALPRADESH | 11 |
| KERALA | 11 |
| ANDHRAPRADESH | 9 |
| JAMMU AND KASHMIR | 8 |
| HIMACHAL PRADESH | 4 |
| MEGHALAYA | 4 |
| UNSPECIFIED | 1 |
| GOA | 1 |
| PUNJAB AND HARYANA | 1 |
| WESTBENGAL | 1 |


## Official MLFF rollout evidence

The 22 July 2026 PIB / MoRTH release identifies 17 fee plazas awarded for MLFF implementation and says five were live at that time: Choryasi (Gujarat), Mundka (Delhi), Gharaunda (Haryana), Manoharpura (Rajasthan), and Daulatpura (Rajasthan). It also lists 104 additional plazas for which bids had been invited. Preserve the distinction between awarded, live, and bid-invited states in BharatMarg; do not infer operational status from inclusion in a tender list.

## Recommended BharatMarg data model

Keep the canonical plaza identity separate from time-varying operational and transaction facts.

1. **Plaza entity:** stable internal ID, source IDs/codes, canonical name, aliases, state/district, road class, NH/SH number, chainage, coordinates, active status.
2. **Source assertion:** source name, source record ID, source URL, observed date, source update date, raw name/state/code, extraction timestamp, confidence, and reviewer status.
3. **Tariff history:** vehicle class, journey type, amount, effective-from/to dates, notification/source reference. Never copy a rate into the canonical entity as if timeless.
4. **Traffic and FASTag facts:** period, vehicle class, transaction count, amount collected, annual-pass count, e-notice metrics and NPCI processing-time metric.
5. **MLFF rollout:** announced / bid invited / awarded / implementation / live, with effective date and official source reference.

## Reconciliation and ingestion rules

- Filter Dataful master-list rows to the latest parseable `data_as_on` date before comparing or deduplicating.
- Treat null, blank, dash and other placeholder strings as missing codes.
- Exact code match is the strongest candidate only after confirming both sources use the same identifier namespace.
- Use exact normalized name + state as a fallback; keep ambiguous matches in review.
- Preserve source names and raw state labels; create a separate canonical state mapping.
- Validate coordinate ranges and flag suspicious pairs (including identical latitude/longitude); proximity is a review aid, not an identity key.
- Keep NH and SH / state toll records distinct using a `road_class` or `network_owner` field.
- Store the original source export and a reproducible ingestion manifest; record hashes and retrieval dates.
- Do not ingest third-party rate cards or personal contact fields into production until source rights, privacy and freshness have been reviewed.
- No source in this audit alone is sufficient to mark every record production-verified.

## Next validation sequence

1. Obtain the full Dataful exports for #21597, #19664 and #21607 (CSV or Parquet preferred).
2. Extract the IHMCL PDF into raw staging with page and serial provenance; separately parse name/state/highway fields and review malformed rows.
3. Compare IHMCL ↔ latest Dataful master snapshot ↔ ForceGT NHAI subset by code, then exact name + state.
4. Use FASTag activity and NPCI processing metrics to corroborate identity and operational activity, not to create new canonical plazas automatically.
5. Generate state-wise coverage, unmatched, ambiguous, duplicate, missing-code and coordinate-quality reports.
6. Add MLFF status as a dated overlay, not a boolean inferred from a press-release list.

**Current limitation:** This audit expands and profiles public source metadata plus one independently retrieved JSON snapshot. It does not claim that the full Dataful exports or the complete IHMCL PDF have been reconciled against one another.
