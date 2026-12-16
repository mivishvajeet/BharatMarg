# Nationwide Data Coverage Report

Generated from verified imports as of `2026-12-16`:

## National Totals
- **States & Union Territories:** 36 (all 28 States + 8 UTs with LGD codes)
- **Districts & Boundaries:** 755 (reconciled from DataMeet India Maps + Palghar LGD 675)
- **Rail Facilities:** 8,697 valid Indian Railways stations imported (293 source rows rejected for missing/out-of-bounds geometry; 29 unmatched state strings queued in `place_reconciliation`)
- **Air Facilities:** 153 operational Indian airports imported from OurAirports/AAI
- **Metro, Water & Bus:** Reference hubs and Maharashtra MSRTC corridor services imported; nationwide SRTU/GTFS feeds remain pending.

## Mode-by-Mode Availability
- **Bus:** Partially available (Maharashtra MSRTC reference terminals, village stops, 3 reference routes, and FY 2023-24 state-level stats; 28+ other state SRTUs pending).
- **Rail:** Facility locations available nationwide; official timetables & track geometries unavailable.
- **Metro:** Partially available (DMRC, KMRL, Pune Metro reference hubs; full GTFS feeds pending).
- **Air:** Facility locations available nationwide; airline schedules require authorised DGCA/OAG feed.
- **Water:** Partially available (IWAI Varanasi, Kerala SWTD, Maharashtra Maritime Board terminals; rural river crossings awaiting verification).
