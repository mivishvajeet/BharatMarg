# BharatMarg — National Government Bus Transport Atlas Report

Complete 36-entry research tracker across **all 28 Indian States and 8 Union Territories**, anchored by the official 151-page **MoRTH SRTU Performance Review (2019–20 to 2021–22)** downloaded and parsed directly via `pdfplumber`.

- **Reporting SRTUs parsed from MoRTH Annexure I**: **58**
- **Total government bus organizations catalogued** (incl. non-reporting/UT/revived): **68**
- **MoRTH 2021–22 Official Fleet Held / Operated**: **147,032 / 106,293**
- **GTFS Bus Feeds indexed in `india_gtfs_feeds.json`**: **80**
- **Data quality audit**: Flagged **16 `ZuPeshawar` (Pakistan)** records contaminating `osm_india_bus.json`.

## All 36 States & Union Territories Research Tracker

| State / UT | Type | Orgs | MoRTH Fleet (2021-22) | Buses/10L | DB Facilities | GTFS Feeds | Key 2024-26 Update | Remaining Gap |
|---|---|---:|---:|---:|---:|---:|---|---|
| Andhra Pradesh | State | 1 | 11282 | 133 | 1656 | 2 | APSRTC ~10,600-10,951 buses, 129 depots (2024-26) | Official depot coordinates & village-level schedule verification |
| Arunachal Pradesh | State | 1 | 390 | 282 | 15 | 1 | APSTS frontier hill network active; GTFS feed indexed | Depot inventory & village-level timetable verification |
| Assam | State | 1 | 866 | 28 | 41 | 2 | ASTC 1,100+ owned/operated + 1,200+ partnered; 371 e-buses; PM-eBus Sewa Guwahati active | Village route coverage & depot coordinates |
| Bihar | State | 1 | 516 | 5 | 64 | 2 | BSRTC 960+ active, expanding +549 buses (incl. PM-eBus); 31 stands revamping | Subdistrict/village connectivity verification |
| Chhattisgarh | State | 1 | NIL | NIL | 20 | 0 | No SRTC (MoRTH: NIL); municipal SPVs & private intercity dominate | Confirm municipal city bus fleet (Raipur, Bilaspur, Durg) |
| Goa | State | 1 | 533 | 365 | 57 | 1 | KTCL operating diesel + growing AC e-bus fleet from Panaji/Margao/Mapusa/Vasco | Verify exact 2026 e-bus count & village stops |
| Gujarat | State | 3 | 9552 | 158 | 191 | 4 | GSRTC 8,000-8,500+ buses, 126-127 depots; AMTS, Janmarg BRTS, Bhavnagar PM-eBus Sewa | Village-level schedule extraction |
| Haryana | State | 1 | 3461 | 137 | 92 | 2 | Haryana Roadways 4,000-4,500+ buses, 24 depots + 13 sub-depots | Confirm rural feeder & PM-eBus city rollout |
| Himachal Pradesh | State | 1 | 3108 | 453 | 81 | 1 | HRTC 3,180-3,300+ buses, 31 depots, 4 divisions; hill e-buses expanding | Village route schedules & seasonal snow closures |
| Jharkhand | State | 1 | NIL | NIL | 14 | 0 | No SRTC (MoRTH: NIL); municipal/urban transport in Ranchi/Jamshedpur/Dhanbad | Audit JNRDA/Ranchi Smart City bus fleet PDFs |
| Karnataka | State | 4 | 24132 | 395 | 906 | 7 | KSRTC ~8,800, BMTC ~6,800-7,050 (1,700+ e-buses), NWKRTC ~4,750, KKRTC ~4,650 (26,000+ total) | Rural village stop reconciliation with LGD |
| Kerala | State | 2 | 5481 | 164 | 1858 | 9 | Kerala KSRTC (incl. SWIFT) ~4,600-5,400+ owned, 93-94 depots/sub-depots | Reconcile depot list & KSRTC SWIFT split counts |
| Madhya Pradesh | State | 3 | NIL | NIL | 115 | 4 | Revived 2026 via Mukhyamantri Sugam Parivahan Sewa (351 initial PPP buses) + AICTSL/BCLL | Verify formal 2026-27 subsidiary company fleet allocations |
| Maharashtra | State | 8 | 24348 | 217 | 965 | 4 | MSRTC 16,199-19,000+ buses, 250+ depots; BEST 2,700-3,800; PMPML ~1,900-2,000; Nagpur PM-eBus | Scale village-level LGD boarding verification beyond pilot |
| Manipur | State | 1 | NIL | NIL | 17 | 1 | Manipur State Transport (MST) active (not in MoRTH 2021-22 58-SRTU table); GTFS indexed | Collect official MST fleet & depot counts |
| Meghalaya | State | 1 | 67 | 23 | 13 | 0 | Meghalaya STC hill routes linking Shillong, Tura, Jowai, Guwahati | Updated 2025-26 fleet count & depot coords |
| Mizoram | State | 1 | 29 | 26 | 1 | 1 | Mizoram ST mountain routes from Aizawl; GTFS feed indexed | Updated 2025-26 operational fleet & rural stops |
| Nagaland | State | 1 | 241 | 122 | 8 | 0 | NST ~170+ passenger/city/pink buses (Kohima/Dimapur) & rural routes | Reconcile MoRTH 241 vs Dept 170+ active vehicles |
| Odisha | State | 1 | 596 | 14 | 527 | 2 | OSRTC 577 mainline + 1,422 rural buses (~2,000 total), 23 depots | Verify CRUT/Ama Bus urban fleet separation |
| Punjab | State | 3 | 2693 | 97 | 77 | 3 | PUNBUS + Punjab Roadways + PRTC combined 3,500+ buses after 1,200+ additions | Separate PRTC vs PUNBUS vs Direct Dept 2026 totals |
| Rajasthan | State | 2 | 4599 | 67 | 120 | 7 | RSRTC ~3,700 buses, 52 depots (target ~5,000); JCTSL + PM-eBus cities (Kota/Jodhpur/Bikaner/Bhilwara) | Rural panchayat route inventory |
| Sikkim | State | 1 | 111 | 182 | 12 | 1 | Sikkim Nationalised Transport (SNT) Gangtok–Siliguri & hill routes; GTFS indexed | Updated 2025-26 fleet & depot coordinates |
| Tamil Nadu | State | 8 | 20096 | 279 | 617 | 2 | TN STUs ~20,000-21,000 buses (300+ depots); MTC Chennai ~4,304 buses, 35 depots; e-bus GCC rollout | Town/village schedule verification per TNSTC division |
| Telangana | State | 1 | 9702 | 133 | 842 | 2 | TGSRTC ~10,221 buses (6,600+ owned, 3,500+ hired), 98 depots, 11 regions | Reconcile hired vs owned fleet & rural stops |
| Tripura | State | 1 | 11 | 3 | 3 | 0 | TRTC operating from Agartala; lowest MoRTH buses/10 lakh (3 in 2021-22) | Updated 2025-26 TRTC + urban e-bus fleet counts |
| Uttar Pradesh | State | 5 | 12752 | 64 | 226 | 14 | UPSRTC ~13,000-14,110+ buses, 115 depots; 5 city TSLs + electric depot expansion | Separate city SPVs & rural UPSRTC coverage |
| Uttarakhand | State | 1 | 1347 | 134 | 39 | 1 | UTC ~1,250-1,345+ buses, 18-19 depots, 3 divisions; BS-VI & Char Dham updates | Hill village feeder coverage |
| West Bengal | State | 3 | 2358 | 26 | 530 | 2 | WBTC + SBSTC (~898) + NBSTC (~954 MoRTH 2022); cumulative state target 2,200+ | Updated 2025-26 split for WBTC vs SBSTC vs NBSTC |
| Andaman and Nicobar Islands | UT | 1 | 300 | 788 | 3 | 0 | State Transport Service (STS, est. 1956); highest MoRTH buses/10 lakh (788) | Island-wise depot coordinates & ferry-bus links |
| Chandigarh | UT | 1 | 622 | 589 | 17 | 1 | CTU 4 depots, scaling to 500 e-buses across Tricity; PM-eBus Sewa early launch | Reconcile long-route vs tricity e-bus split |
| Dadra and Nagar Haveli and Daman and Diu | UT | 1 | NIL | NIL | 3 | 0 | No SRTC (MoRTH: NIL); regional/municipal/PPP transit arrangements | Confirm UT electric/city bus tenders |
| Delhi | UT | 2 | 7001 | 417 | 398 | 1 | DTC + DIMTS cluster ~7,000+ buses, 37+ depots; leading Indian e-bus transition | Reconcile active CNG retirements vs e-bus inductions |
| Jammu and Kashmir | UT | 1 | 698 | 56 | 66 | 3 | JKRTC ~500-570+ inventory (~470-488 operational), 10 depots; e-bus rollout | Verify Smart City Jammu/Srinagar e-bus counts |
| Ladakh | UT | 1 | NIL | NIL | 23 | 0 | UT Transport Dept regulates routes; seasonal & JKRTC coordination | Collect UT Ladakh e-bus / Leh city bus records |
| Lakshadweep | UT | 1 | NIL | NIL | 0 | 0 | Dept of Road Transport (Kavaratti, est. 1990); maritime/e-rickshaw model (0 bus facilities in DB) | Document ferry-primary island mobility policy |
| Puducherry | UT | 1 | 140 | 112 | 4 | 0 | PRTC (restructured 2005) serving Puducherry, Karaikal, Mahe, Yanam | Updated 2025-26 operational fleet & depot coords |
