# Metro Atlas — Evidence-first build

## Goal

Build an India-wide metro atlas that can distinguish operating networks from construction, approved, DPR-stage and feasibility-stage corridors, and connect metro fleets to manufacturers, technology partners and manufacturing facilities.

## Current implementation boundary

This change introduces the evidence data layer and a reproducible acquisition/inspection utility. It does not fabricate corridor geometries, station coordinates, factory coordinates or unverified manufacturing origins. The supplied corridor CSV is a research register, not a ready-to-render line layer.

## Evidence hierarchy

1. Signed government sanction, operator DPR, official alignment KML/KMZ, official GTFS or contract award.
2. Operator/manufacturer annual report, tender or official project release.
3. Reputable media report that identifies an official filing, RTI response or named authority.
4. Secondary/community source pending reconciliation.

A record's project status and evidence grade are separate. An official DPR can describe a proposal; it does not make that proposal approved.

## Files

- `data/sources/metro_evidence_sources.json`: acquisition register. A landing page is never treated as a downloadable file. The register now includes parliamentary answers, operator reports/DPRs, GMRC sanction letters/alignment maps and manufacturer evidence pages.
- `data/sources/metro_future_corridors.csv`: corridor-level project evidence, status and geometry readiness.
- `data/sources/metro_rolling_stock.csv`: train supplier, technology origin and assembly evidence.
- `data/sources/metro_manufacturing_facilities.csv`: physical manufacturing and component facilities with operational status.
- `data/sources/metro_engineering_centres.csv`: design/engineering centres, explicitly separate from factories.
- `data/sources/metro_station_source_evidence.csv`: station labels and order transcribed from GMRC's official Ahmedabad Phase II map and MMRDA's Mumbai Metro Line 2B project page. Coordinates remain un-geocoded. The Ahmedabad map's 20-station summary versus 19 legible red-corridor labels is flagged; the MMRDA Line 2B page's 20-versus-19 count discrepancy is also preserved.
- `data/sources/metro_technology_partnerships.csv`: documented propulsion, TCMS and technology-transfer partnerships.
- `backend/app/etl/metro_evidence_acquisition.py`: controlled download, hashing, archive inspection, PDF/XLSX inspection and KML/KMZ conversion.
- `backend/app/etl/metro_document_findings.py`: page-indexed, short evidence snippets with OCR fallback for scanned pages.
- `backend/tests/test_metro_evidence_acquisition.py`: offline parser and safety tests.
- `backend/tests/test_metro_evidence_api.py`: API contract tests for evidence registers and the empty-until-verified geometry endpoint.
- `GET /api/v1/metro/expansion`, `/rolling-stock`, `/manufacturing-facilities`, `/engineering-centres`, `/station-evidence`, `/technology-partnerships` and `/expansion/geometry`: read APIs consumed by the Metro Atlas Engineering tab.

## Acquisition workflow

From the repository root:

```bash
cd backend
python -m app.etl.metro_evidence_acquisition --list
python -m app.etl.metro_evidence_acquisition --inspect
python -m app.etl.metro_evidence_acquisition --download --only bmrc_phase3_dpr
python -m app.etl.metro_evidence_acquisition --convert-kml data/staging/metro_evidence/<source-id>/<file>.kmz
```

Downloads are opt-in. The utility enforces HTTPS, a source-domain allowlist, redirect-domain validation, a configurable maximum size, SHA-256, and archive checks. It writes only under `data/staging/metro_evidence`; staged source files are not automatically imported into PostGIS. The `Metro evidence acquisition` GitHub Actions workflow downloads registered direct files in selectable `priority`, `city_dprs` or `all` batches, performs page-aware PDF inspection/OCR and publishes short page references as a reviewable CSV. Original PDFs and full extraction text are retained as a 14-day workflow artifact, not committed into the source tree.

## KML/KMZ geometry rules

- KML Point and LineString placemarks are converted to GeoJSON.
- MultiGeometry is retained as separate features.
- Source name, source ID, original placemark name and description are retained in properties.
- Coordinates are kept in WGS84 longitude/latitude order.
- No route is inferred by joining stations or straight-line interpolation.
- The resulting GeoJSON is staging output until checked against the DPR revision and known station/track control points.

## PDF and spreadsheet rules

- PDF inspection is page-aware and uses pdfplumber when installed. Text output is an extraction aid, not a substitute for checking scanned alignment drawings.
- XLSX inspection preserves sheet names and cell coordinates. It does not silently coerce values or discard formula metadata.
- No automated table is marked verified until its rows/columns are reconciled against the source page.

## Map publication gate

A future corridor can be published as geometry only when:
- the project/corridor identity is resolved;
- the document revision and status are known;
- the line geometry is extracted from an official alignment/KML or digitised from a cited drawing;
- station points are independently validated;
- geometry passes validity and coordinate-range checks;
- the map style reflects project status;
- the source document and page/figure reference are available from the feature details.

## Known limitations

- The MMRDA and DMRC portal entries are landing pages because their attachment URLs must be captured from the portals; guessed URLs are intentionally not used.
- Some rolling-stock rows verify supplier and contract quantity but not completed delivery or final assembly location. Unknown fields remain blank/unknown.
- Media-only proposed corridors remain excluded from the default operational map.
- Coordinates for factories and future stations have not been added because no facility/station coordinate source has yet been reconciled.

## Rolling-stock provenance examples

- **Delhi Phase I:** contemporary reporting identifies 60 of 240 coaches as imported from Korea; the remaining 180 were progressively manufactured by BEML in Bengaluru through Japanese/Korean technology transfer. DMRC's annual report describes the technology absorption and local manufacture. Treat the consortium as a technology partner, not as the Indian final assembler.
- **Mumbai Metro Line 1:** PTI reporting identifies 16 four-car trainsets supplied by CSR Nanjing Puzhen in China. The 64-car total is calculated from the reported four-car formation and should retain that derivation note.
- **Nagpur Phase I:** CRRC Dalian's own release confirms an order for 69 metro cars. Keep the supplier country and overseas manufacturing location distinct from Indian depot/maintenance locations.
- **Hyderabad Phase I:** the operator confirms 57 trains / 171 cars supplied by Hyundai Rotem; its press release documents the first trainset rollout at Changwon, South Korea.
- **Alstom India:** project releases identify Sri City as the train manufacturing location for Delhi Phase IV, Chennai Phase II and Mumbai Metro Line 3/4 trainsets. Bengaluru is separately recorded as a rolling-stock design/engineering centre; Coimbatore propulsion and Savli bogies are component facilities, not complete-train assembly sites.
- **Mitsubishi Electric:** the Bidadi factory produces traction inverters and motors for rolling-stock propulsion. This is a component-manufacturing pin, not a metro coach factory.

## Intended map symbology

- Operational track: solid line using the operator's official line colour.
- Under construction: dashed line, only when an official alignment geometry is available.
- Partially operational corridor: split the geometry by commissioned phase; draw commissioned segments as operational and only the remaining sections as under construction.
- Approved but not yet under construction: long-dash line.
- DPR / feasibility proposal: faint dotted line, hidden by default and only when a sourced alignment is available.
- Media-reported concepts without official alignment: project record in the evidence panel only; no map line.
- Manufacturing locations: separate factory layer with distinct symbols for complete train assembly, component manufacture and overseas OEM facilities.
- Engineering/design centres: separate symbol and layer; never style these as factories.
- A click on a project/facility should expose status, supplier/partner roles, source date, document title, page/figure reference and verification grade.

Factory coordinates and future corridor station coordinates are not yet in this change. The station evidence table now includes MMRDA Line 2B (20), Line 4 (30), Line 4A (2), Line 5 phases 1/2/5A (6/6/7), Line 6 (13) and Line 10 (5) station records. These are text records only until coordinates are independently reconciled. Do not place pins at approximate city centres and present them as facility locations. Geocode exact factory addresses from official facility sources and validate them against a second source before publishing.


### Mumbai Metro source additions (18 December 2026)

- MMRDA's Metro PIU portal publishes Google Earth alignment files for Lines 1, 2A, 2B, 4, 5, 6, 7, 7A, 9 and 12. These are still marked for manual acquisition because the portal's exact attachment URLs/revisions have not yet been captured. Do not substitute the small portal preview images for the source geometry.
- Direct primary PDFs now registered for the MMRDA Phase II/III status report (June 2023), Metro Line 2B EIA and Metro Line 4A DPR (October 2017). Historical DPR/EIA alignments are not current as-built geometry.
- MMRDA's Line 2B page gives a 23.643 km corridor and lists 20 stations, while its project-feature field says 19. The station sequence is transcribed with this discrepancy retained. The same page reports the 5.5 km Phase I segment (5 stations) operational from 7 April 2026 and the 0.29 km Phase IA segment (1 station) operational from 13 August 2026; the entire corridor must not be styled as operational.
- MMRDA's Line 4 project page is retained as the current station/count reference (32.32 km, 30 stations). Older Line 4/4A DPRs are revision evidence, not a substitute for the current project page.


## Additional Mumbai-region planning evidence

The MMRDA Metro PIU page identifies Google Earth alignment attachments for 11 corridors: Lines 1, 2A, 2B, 4, 5, 6, 7, 7A, 9 and 12, plus the Monorail. Each is listed as a 218.74 KB Google Earth file. The page is registered as a manual attachment source because the exact download URLs have not yet been captured; no KML/KMZ URL has been guessed.

New phase-level records separate:
- Line 4A Kasarvadavali–Gaimukh (2.668 km, 2 stations): MMRDA lists 100% completion of the listed civil work activities as of 31-Aug-2026 and references a trial-run milestone. The atlas treats it as pre-commissioning pending operator/CMRS confirmation.
- Line 5 Phase 1 (11.9 km / 6 stations), Phase 2 (10.48 km / 6 stations), and Phase 5A extension (11.83 km / 7 stations). The live overview's separate 24.90 km / 15-station list is also preserved as its own snapshot. The May 2026 phase-wise release conflicts with the live overview's 24.90 km / 15-station total; both snapshots are preserved rather than silently reconciled.
- Line 6 (15.31 km / 13 stations): MMRDA's 31-Aug-2026 progress page records station and viaduct progress.
- Line 10 (9.718 km / 5 stations): 2026 tender details differ from the 9.2 km master-plan summary.
- Line 12 (23.57 km / 19 stations): live overview differs from the 2026 tender document's 20.756 km plus 0.5 km depot connection / 17 stations; both snapshots are stored separately.

Lines 8, 11 and 13 are recorded only as MMRDA master-plan proposals; they are not treated as sanctioned construction projects. Line 14's media-reported revised alignment is retained separately from the 45 km master-plan entry. All length/station discrepancies remain visible to prevent mixing revisions.
