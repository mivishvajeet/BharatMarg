# Known Limitations

1. **LGD Full Village Census (~6.4 Lakh Villages):** The Ministry of Panchayati Raj LGD portal requires interactive session/captcha for bulk national village CSV export. Currently all 36 States/UTs and 755 Districts are imported, along with a verified Maharashtra reference village set; bulk LGD village CSV ingestion can be run via the ETL pipeline once downloaded.
2. **Bus GTFS Feeds:** MSRTC and most Indian SRTUs do not publish open GTFS feeds. Only verified reference services and published state-level ESM 2023-24 statistics are included.
3. **Rail & Air Timetables:** Station/airport locations are imported nationwide (8,697 rail stations, 153 airports), but live/full schedules require authorised IRCTC/NTES and OAG/DGCA feeds.
4. **Road/Walking Routing:** Nearest connections use Haversine `straight_line` distance unless a `FacilityAccessPath` with `verified_walking` evidence exists (such as New Delhi Metro ↔ NDLS Railway Station and Swargate Bus ↔ Swargate Metro).
5. **Local SQLite Mode:** When PostgreSQL+PostGIS is not running, `GeometryColumn` stores WKT/GeoJSON text and spatial filtering uses bounding-box + Haversine queries. Production deployment uses PostGIS `GEOMETRY(..., 4326)`.
