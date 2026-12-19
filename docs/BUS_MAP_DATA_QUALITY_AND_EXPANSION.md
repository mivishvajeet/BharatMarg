# Bus Atlas: nationwide facility research and map-quality plan

**Audit date:** 19 December 2026  
**Working branch:** `data/bus-national-facility-expansion`

## First audit findings

| Measure | Current value | Meaning |
|---|---:|---|
| State/UT tracker | 36 | Research coverage, not mapped coverage |
| Government bus organisations | 68 | Organisation catalogue |
| GTFS feeds indexed / ingested | 80 / 75 | Feed catalogue / processed feeds |
| GTFS stops scanned | 222,453 | Raw feed stop records, not unique places |
| GTFS depot / terminal candidates | 820 / 3,733 | Classifier output from feed archives |
| Bus facilities in database | 9,621 | All bus facility types in DB |
| DB depots / terminals | 813 / 3,725 | Database type counts |
| Static hub GeoJSON | 3,387 | Depot/terminal candidate features |
| State/UTs represented in hub GeoJSON | 26 / 36 | Ten tracked units currently have no feature in this layer |

The 3,387 GeoJSON features have 2,912 distinct name/state pairs. This is diagnostic only: repeated names can refer to separate facilities, so name/state alone must never be used as a deduplication key.

## Map rules

1. Map physical facilities, not aggregate numbers. Fleet held, sanctioned buses and buses tendered belong in operator/city panels, not as invented map points.
2. No centroid substitution. A district or state centroid is not a depot or bus station.
3. Keep entity types separate: depot, terminal, bus station, pickup stand, ordinary stop, village boarding point and city bus stop.
4. Every point should carry source ID, source URL, source date/as-of, operator, facility type, coordinate source and verification status.
5. Keep confidence states distinct: official coordinate, official address geocoded pending review, GTFS coordinate unverified, OSM candidate unverified, verified and pending.
6. A GTFS stop is evidence that a feed publishes a stop record, not proof of current service frequency or current village connectivity.
7. National zoom must use fair clustering/viewport filtering and must not silently truncate to the first N records by database ID. Show represented vs unrepresented State/UT units.

## First source acquisition: Andhra Pradesh

APSRTC publishes a depot-manager directory naming depot locations: [official depot directory](https://www.apsrtc.ap.gov.in/Depots.php).

Its June 2024 tender includes a district-wise bus-station annexure recording district, depot, bus station and station class: [official district-wise bus station list](https://www.apsrtc.ap.gov.in/Tenders/Big%20scrns%2024%20Dist%20jun%202024.pdf).

Other official references:
- [APSRTC bus-station enquiry directory](https://www.apsrtc.ap.gov.in/Bus_Stations.php)
- [APSRTC profile and at-a-glance data](https://www.apsrtc.ap.gov.in/profile.php)

The initial depot-name extraction is in `data/sources/apsrtc_official_depot_inventory.csv` (129 names). Coordinates are intentionally blank until each facility can be matched to a defensible coordinate source. The directory page does not state a clear as-of date.

A newer APSRTC Tender Notification **Comm 3/2026** (Jan 2026) includes an Annexure-I with **64 bus-station rows across 16 published district codes**, stored in `data/sources/apsrtc_bus_station_inventory_comm3_2026.csv`. The annexure names the depot, bus station and class (A/B/C/Major). It is an advertising-eligibility list, not a complete bus network inventory or proof that every listed station is currently operating. The station list was compared with the repository's 16-Dec-2026 OpenStreetMap bus-station snapshot. A conservative rule accepted 38 unique APSRTC-named/operator candidates, rejected 5 ambiguous station names (Chodavaram, Annavaram, Tenali, Kota, Kurnool), and left 21 unmatched. Of the 38 unique candidates, 17 already had a GTFS hub within 100 m; those hubs were cross-referenced rather than duplicated. The remaining **21 new points** were added to the national bus-hub GeoJSON as `candidate_unverified` map features. All 38 candidate coordinates are marked `osm_candidate_unverified`; none are represented as official surveyed coordinates. The candidate records retain OSM node IDs and ODbL attribution.

APSRTC profile text contains multiple depot figures (129 in profile/history text and 126 computerized depots). These are retained as a source discrepancy, not reconciled by guesswork.

## Second source acquisition: Gujarat

GSRTC's About page states 16 divisions, 127 depots, 226 bus stations, 1,554 pickup stands and 8,322 buses. Its achievements page says 125 depots and approximately 8,229 buses as of September 2025. Keep these source snapshots separately until a current official annual report resolves the discrepancy.

- [GSRTC About Us](https://gsrtc.in/site/downloads/innerPages/aboutus.html)
- [GSRTC Achievements](https://gsrtc.in/site/downloads/innerPages/achievements.html)
- [GSRTC division/depot directory](https://www.gsrtc.in/site/downloads/innerPages/divisions.html)

## Gujarat: GSRTC official directory and map candidates

GSRTC publishes two useful official directories:
- [Division-wise depot manager directory](https://www.gsrtc.in/site/downloads/innerPages/divisions.html), last updated 10-Apr-2026. The extracted register contains 128 Depot Manager entries across 16 divisions and 125 distinct name strings. Three entries are labelled Volvo. The corporation's About page separately states 127 depots. These are source-specific counts and are not treated as a reconciled depot census. The depot inventory is in `data/sources/gsrtc_official_depot_inventory.csv`; no depot coordinates are inferred from the division's location field.
- [Bus and booking enquiry directory](https://gsrtc.in/site/downloads/innerPages/busEnquiry.html), last updated 08-Aug-2026. The extraction contains 267 entries across 16 divisions: 140 bus stations/stands/ports, 124 control points and 3 service points. The normalized list is in `data/sources/gsrtc_bus_station_enquiry_inventory.csv`.

Seven GSRTC bus-station records have been matched to uniquely named OSM candidates and added to the map with explicit `osm_candidate_unverified` status. The candidates are Dhandhuka, Bharuch, Dwarka, Dhrol, Mahesana Old, Patan and Anand New. OSM is community-mapped coordinate evidence, not a GSRTC survey. Similar-looking but weaker matches (for example a town-only label or a different operator's city-bus stop) were not promoted to map points. The other 133 station entries and all 124 control points remain unmapped pending stronger location evidence.

## Maharashtra: MSRTC source discovery

MSRTC has a more valuable primary spatial source than a simple text directory: its [official GIS portal](https://www.msrtc.indiagis.org/msrtc/pages/home.jsp). The official [GIS user guide](https://msrtc.indiagis.org/msrtc/help/GIS_USER_GUIDE.pdf) says the public directory supports filters by location type and division, and describes establishment layers for bus depots, bus termini, division offices, workshops, region offices, training facilities and tyre-retreading plants. This is the preferred source for coordinates, but its current public directory/export still needs to be inspected before any points are imported.

The official [Bus Stands / Depots directory](https://msrtc.innowave.co.in/GeneralPages/Bus-Stands-Depots.aspx) is dated 05-Dec-2023. Its extracted text contains obvious OCR/encoding corruption and mixes depots, bus stations and traffic control centres. It is recorded as a discovery source only; corrupted names are not imported or mapped. The separate divisional-office page lists 31 administrative units (26 divisions, 3 departments and 2 sections as labelled in the source), stored in `data/sources/msrtc_official_division_units.csv`. These are administrative units, not depot counts.

## National source hierarchy

- MoRTH SRTU performance review: baseline for reporting SRTU fleet held/operated, not all bus operators.
- State transport corporation portals and annual reports: operator fleet, depots, stations, divisions, routes and village coverage.
- State transport department / city SPV portals: city bus and rural service data.
- PM-eBus Sewa: sanctioned/tendered city bus programme data; do not label sanctioned buses as deployed.
- GTFS feeds: route/stop/trip schedule geometry, with feed validity and publisher provenance.
- OSM: discovery/cross-check candidate only unless separately verified.

See `data/sources/bus_operator_official_source_register.csv` and `data/sources/bus_map_coverage_audit.json` for structured registers.

## Next implementation sequence

1. Compare APSRTC's 64-row January 2026 station inventory with the older June 2024 / September 2025 annexures and reconcile changes by district/depot/station/class.
2. Match the 64 station records to GTFS/OSM coordinates only where district + station identity are unambiguous; queue ambiguous and unmatched names rather than guessing.
3. Repeat for all 36 State/UT units, including municipal operators and city SPVs where no SRTC exists.
4. Add map filters/legend/popup provenance for depot, terminal, station, stop and confidence state.
5. Fix national map sampling/clustering and expose represented vs unrepresented State/UT units.
6. Validate ETL output, map coverage counts and tests before merging.

## Current limitation

This branch begins the official source register and the first APSRTC depot-name inventory. It does **not** claim the APSRTC depot inventory has been geocoded, the station annexure fully extracted, or the nationwide map completed.
