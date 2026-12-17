# India-wide Administrative Boundary Data Catalog

Research snapshot: 17 December 2026

## Scope

This catalog covers all 28 states and 8 Union Territories (36 state/UT units). It separates:
- **Administrative roster and identifiers** — official LGD codes and hierarchy.
- **Boundary geometry** — state, district, subdistrict, block, village polygons and village points.
- **Historical reference geometry** — useful for comparison, not a substitute for current administrative geography.
- **Discovery/aggregation portals** — useful for locating packages, but each underlying dataset retains its own provenance and licence.

A listing or download link is not proof that the file is complete, current, correctly coded, or legally reusable. Every acquired package must pass the validation and attribution gates in [ADMIN_BOUNDARY_INGESTION.md](ADMIN_BOUNDARY_INGESTION.md).

## Primary sources and resources

| Priority | Source | Available levels / formats | Use in BharatMarg | Caveat |
|---|---|---|---|---|
| P0 | Survey of India (SoI), disseminated through National Water Data Portal (NWIC): https://nwdp.nwic.gov.in/dataset/village-boundary | State-wise village KML, GeoJSON and SHP; portal lists packages for all 36 state/UT units | Primary candidate for current village geometry; prefer GeoJSON for inspection, SHP/GDB for complete source package | The NWIC dataset page metadata says last update 2 May 2025. Catalogue counts reveal polygon gaps; do not treat points as polygons. Confirm package-specific metadata and reuse terms |
| P0 | SoI Vector Data Catalogue 2025: https://www.surveyofindia.gov.in/UserFiles/files/Vector%20Data%20Catalog%202025%281%29.pdf | State/UT, district, subdistrict and village; SHP/GDB | Official coverage benchmark and feature-count expectations | Several states have village points but no village polygons; source reference is ORGI Version 01 harmonisation |
| P0 | Local Government Directory (LGD), Ministry of Panchayati Raj: https://lgdirectory.gov.in/ | State, district, subdistrict, village and local-body codes; monthly CSV/portal resources | Canonical current identifiers, names, hierarchy and status; reconcile every geometry to LGD codes | Roster is not geometry. Administrative units are updated and can differ from older boundary vintages |
| P0 | OGD India — LGD catalog: https://data.gov.in/catalog/local-government-directory-lgd | Separate monthly resources for states, districts, subdistricts, villages and villages with PIN codes; CSV/API/download | Machine-readable official roster refresh and reproducible identifier snapshots | OGD resource records may require state selection/session and have separate update dates; retain retrieval metadata |
| P1 | NIC Bharatmaps / admin2024 ArcGIS service: https://webgis1.nic.in/nicstreet/rest/services/admin2024/MapServer | Layer 9 state, 10 district, 11 subdistrict, 12 village; REST supports JSON, GeoJSON and PBF | Candidate national geometry service; inspect layer 12 schema, pagination, record counts and LGD/Census fields | Service spatial reference is Web Mercator (EPSG:3857); query limits and reuse terms need verification before bulk extraction |
| P1 | Bharatlas layer catalog: https://bharatlas.com/layers | India-wide LGD, SOI, Bhuvan and geoBoundaries alternates; Parquet, PMTiles, GeoJSON, KML and SHP | Fast cross-source audit and state-sliced download candidate | Third-party compilation, not the authority. Its own 2026 audit reports substantial LGD-vintage mismatches and missing states |
| P1 | geoBoundaries / EduSpatia India catalog: https://eduspatia.com/knowledge-centre/data-library/administrative-boundaries/india/ | 36 states/UTs; 735 districts (2021), 6,820 subdistricts (2018), 649,708 Census 2011 village polygons; GeoPackage/SHP/GeoJSON/KML | Historical fallback, hierarchy comparison and geometry gap analysis | Mixed vintages; lower-level features are not all coded with official LGD IDs; ODbL 1.0 for districts/subdistricts/blocks/villages; state outlines CC BY 2.5 India |
| P1 | DataMeet Indian Village Boundaries: https://projects.datameet.org/maps/indian_village_boundaries/ | State-organised GeoJSON, WGS84/EPSG:4326 | Additional historical/community geometry comparison | DataMeet explicitly warns that errors exist in attributes and boundaries; inspect state-level availability and licence before use |
| P2 | Bhuvan / NRSC: https://bhuvan.nrsc.gov.in/ and https://bhuvan-rcc.nrsc.gov.in/sisdpu/ | State, district, block, panchayat, village and cadastral thematic layers in viewers/services | Alternate geometry and thematic cross-check, especially where SoI polygons are missing | Bhuvan's GIS viewer disclaims completeness/accuracy and says data cannot be used for legal purposes; do not use as legal boundary authority |
| P2 | India Geodata catalog: https://yashveeeeeer.github.io/india-geodata/ | Aggregated boundaries and reference datasets in Parquet, PMTiles, GeoJSONL and SHP | Convenient alternate format and discovery index | Aggregator; inspect per-file source, date and terms rather than applying one blanket licence |
| P2 | India Village Finder releases: https://github.com/mchittineni/india-village-finder/releases | LGD roster and some state packages with boundary GeoJSON and CSV | Supplemental state data and cross-check | Release history indicates complete geometry packages for selected southern states, not a verified all-India polygon source |

## SoI 2025 state/UT coverage matrix

The values below are transcribed from the SoI Vector Data Catalogue 2025. `NA` means the catalogue says the corresponding geometry is not available; it does not mean zero administrative units exist.

| State / UT | Districts | Subdistricts | Village polygons | Village points |
|---|---:|---:|---:|---:|
| Andaman and Nicobar Islands | 3 | 9 | 582 | — |
| Andhra Pradesh | 26 | 686 | 18,050 | — |
| Arunachal Pradesh | 27 | NA | NA | 4,457 |
| Assam | 35 | 162 | 21,024 | 18,113 |
| Bihar | 38 | 534 | 44,082 | — |
| Chandigarh | 1 | 1 | 35 | — |
| Chhattisgarh | 33 | 251 | 21,715 | — |
| Dadra and Nagar Haveli and Daman and Diu | 3 | 3 | 91 | — |
| Delhi | 11 | 34 | 369 | — |
| Goa | 2 | 12 | 433 | — |
| Gujarat | 33 | 252 | 18,884 | — |
| Haryana | 22 | 142 (48 sub-tehsils) | 7,001 | — |
| Himachal Pradesh | 12 | 185 (72 sub-tehsils) | NA | 15,027 |
| Jammu and Kashmir | 22 | 206 | 6,828 | — |
| Jharkhand | 24 | 259 | 32,565 | — |
| Karnataka | 31 | 238 | 30,160 | — |
| Kerala | 14 | 78 | 1,671 | — |
| Ladakh | 2 | 13 | NA | 230 |
| Lakshadweep | 1 | 10 | 28 | — |
| Madhya Pradesh | 55 | 449 | 58,697 | — |
| Maharashtra | 36 | 358 | 44,659 | — |
| Manipur | 16 | 36 | NA | 2,555 |
| Meghalaya | 12 | NA | NA | 2,522 |
| Mizoram | 11 | 23 | NA | 859 |
| Nagaland | 16 | 115 | NA | 1,437 |
| Odisha | 30 | 317 | 52,524 | — |
| Puducherry | 2 | 8 | 129 | — |
| Punjab | 23 | 97 | 12,830 | — |
| Rajasthan | 41 | 426 | 46,814 | — |
| Sikkim | 6 | 19 | 444 | — |
| Tamil Nadu | 38 | 317 | 17,379 | — |
| Telangana | 33 | 621 | 10,455 | — |
| Tripura | 8 | 23 | 899 | 901 |
| Uttar Pradesh | 75 | 351 | 101,735 | — |
| Uttarakhand | 13 | 111 | 16,779 | — |
| West Bengal | 23 | 347 | 41,298 | — |
| **SoI catalogue total** | **778** | **6,693 (120 sub-tehsils)** | **608,160** | **46,101** |

Important: the SoI catalogue totals are the source's 2025 benchmark, not BharatMarg's imported counts. The catalogue's polygon gaps include Arunachal Pradesh, Himachal Pradesh, Ladakh, Manipur, Meghalaya, Mizoram and Nagaland. The NWIC portal lists state-wise GeoJSON/SHP/KML resources across all 36 state/UT units, but a listed resource may contain points, partial geometry or different layers; inspect each file.

## Additional cross-source coverage findings

### NIC Bharatmaps / Bharatlas

The December 2026 Bharatlas audit of NIC Bharatmaps-derived LGD layers reports:
- 36 state/UT polygons.
- 792 districts in the current LGD directory; 786 district shapes drawn by NIC at the audit date.
- 6,471 subdistrict shapes from a December 2023 boundary vintage, checked against a newer LGD list.
- 584,615 village polygons from a December 2024 boundary vintage.
- 142,657 villages on the newer LGD list were not drawn; 37,560 drawn village shapes had no LGD code; 9,363 drawn villages now sit in another district; 6,428 shapes refer to units no longer in LGD.
- No village polygons are drawn in Arunachal Pradesh, Himachal Pradesh, Jammu and Kashmir, Ladakh, Manipur, Meghalaya, Mizoram, Nagaland and Sikkim in that layer.
- A separate SoI village point layer has 576k points, but its coverage is spatially uneven.

These findings make NIC/Bharatlas useful for cross-checking and for identifying gaps, not a clean current nationwide truth layer. Inspect original per-layer licence and download metadata before ingestion.

### Historical Census village polygons

EduSpatia's 2 December 2026 catalog exposes 649,708 Census 2011 village polygons across all 36 state/UT units. It is a strong historical geometry fallback for gap analysis. Its own notes warn that the country/state, district, subdistrict and block layers are from different vintages, that some parent assignments were spatially inferred, and that some units have poor parent overlap. It uses ODbL 1.0 for village and lower administrative levels. Do not silently label these polygons as current LGD revenue villages.

### LGD current roster

OGD India lists monthly resources for LGD states, districts, subdistricts, villages and villages with PIN codes. The village roster is the current entity list to compare against, not a spatial geometry download. Use code + parent code; names alone are not safe keys.

## Recommended BharatMarg source strategy

1. **Current IDs and hierarchy:** monthly LGD / OGD India snapshots.
2. **Current polygon geometry:** SoI / NWIC state-wise package, with each state package inspected and imported independently.
3. **Cross-check and fill documented geometry gaps:** NIC Bharatmaps, SoI alternate service, and Bhuvan, each stored as a separate source/version until quality and terms are confirmed.
4. **Historical fallback:** Census 2011 / geoBoundaries village geometry, retained with its source vintage and ODbL attribution.
5. **Independent comparison:** DataMeet and India Geodata, with their own licences and known errors preserved.
6. **Publish only reconciled geometry:** never synthesize a polygon from a point, never infer an official LGD match solely from a name, and never hide missing states/units.

## Download / inspection priority

- Fetch and inspect all 36 NWIC SoI state/UT GeoJSON packages (or SHP if GeoJSON is incomplete).
- Fetch SoI SHP/GDB packages where available to preserve full attribute tables.
- Download LGD/OGD monthly state, district, subdistrict and village roster snapshots.
- Inspect NIC Bharatmaps admin2024 layer 12 with pagination and compare its codes/feature counts against LGD.
- Obtain all-state Census 2011 GeoPackage from EduSpatia as historical fallback.
- Record source hash, size, metadata, licence and exact feature counts before writing any geometry to PostGIS.

## Source references

- Survey of India, Vector Data Catalogue 2025: https://www.surveyofindia.gov.in/UserFiles/files/Vector%20Data%20Catalog%202025%281%29.pdf
- SoI village boundary dissemination page: https://surveyofindia.gov.in/pages/village-boundary-data-base-of-entire-india
- NWIC / NWDP SoI village boundary packages: https://nwdp.nwic.gov.in/dataset/village-boundary
- LGD: https://lgdirectory.gov.in/
- OGD India LGD catalog: https://data.gov.in/catalog/local-government-directory-lgd
- NIC Bharatmaps admin2024 ArcGIS service: https://webgis1.nic.in/nicstreet/rest/services/admin2024/MapServer
- Bharatlas layer catalog: https://bharatlas.com/layers
- EduSpatia / geoBoundaries India admin boundaries: https://eduspatia.com/knowledge-centre/data-library/administrative-boundaries/india/
- DataMeet Indian village boundaries: https://projects.datameet.org/maps/indian_village_boundaries/
- Bhuvan SISDP: https://bhuvan-rcc.nrsc.gov.in/sisdpu/
- India Geodata: https://yashveeeeeer.github.io/india-geodata/
- India Village Finder releases: https://github.com/mchittineni/india-village-finder/releases

## State/UT package links — NWIC SoI GeoJSON

The NWIC Village Boundary page exposes a separate GeoJSON ZIP download for each of the following 36 state/UT units. These are the direct targets behind the portal's Download links. Use the portal page for metadata and alternate SHP/KML formats. The direct ZIPs were discovered from the page, but their archive contents have not yet been fetched or inspected by BharatMarg.

| State / UT | GeoJSON ZIP |
|---|---|
| Andaman and Nicobar Islands | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/8ecd1271-1838-4413-9d9a-599b122a2e8a/download/vb_soi_an_geojson.zip) |
| Andhra Pradesh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/80335829-b05e-4b0f-a920-91971a93bce1/download/vb_soi_ap_geojson.zip) |
| Arunachal Pradesh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/e47e23ab-7f6a-432a-8218-aa7e778e170c/download/vb_soi_ar_geojson.zip) |
| Assam | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/bd9571d5-4874-4cfd-a78e-9d1fdddbe0b2/download/vb_soi_as_geojson.zip) |
| Bihar | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/6f68ad30-a395-4037-a64a-ff42b3fd5a25/download/vb_soi_br_geojson.zip) |
| Chandigarh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/f7c76b46-75a6-4ab8-a64e-fe0764f20c55/download/vb_soi_ch_geojson.zip) |
| Chhattisgarh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/f91bf1e3-b973-46ae-9c5e-1a815a366f61/download/vb_soi_cg_geojson.zip) |
| Dadra and Nagar Haveli and Daman and Diu | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/2f408b46-6b7b-4cd1-95e6-95b4101b0041/download/vb_soi_dh_dd_geojson.zip) |
| Delhi | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/634ff8c6-03e6-45d1-b1a1-fcc9cc4a6842/download/vb_soi_dl_geojson.zip) |
| Goa | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/1e2bab81-768d-475b-884c-3409d2b5dbd8/download/vb_soi_ga_geojson.zip) |
| Gujarat | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/4ce4dc83-fe99-4394-b4db-55b51554828c/download/vb_soi_gj_geojson.zip) |
| Haryana | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/534d7cd1-357e-4919-a672-a2eb77265f72/download/vb_soi_hr_geojson.zip) |
| Himachal Pradesh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/5e83ba19-b3bc-4dbc-be5f-33b0d229b1b3/download/vb_soi_hp_geojson.zip) |
| Jharkhand | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/fb3b2f75-430c-4830-abec-5cec058b777d/download/vb_soi_jh_geojson.zip) |
| Jammu and Kashmir | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/c65985c9-8e44-45e1-9ade-a54e9c747b63/download/vb_soi_jk_geojson.zip) |
| Karnataka | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/1fd9b5a0-2a73-4404-9e45-7c1f3968e545/download/vb_soi_ka_geojson.zip) |
| Kerala | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/e7968f1b-b9dc-4d30-9f55-6dbefba9fff6/download/vb_soi_kl_geojson.zip) |
| Lakshadweep | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/d9e5840a-76cc-4456-88e6-b5d5c4bbab6d/download/vb_soi_ld_geojson.zip) |
| Ladakh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/72cbc4f1-acb2-46d6-87b9-9496572318d4/download/vb_soi_lk_geojson.zip) |
| Madhya Pradesh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/6312f443-cbb0-4bad-b889-daf09d45d39f/download/vb_soi_mp_geojson.zip) |
| Maharashtra | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/41bc7681-d90c-4338-8fdc-35f5f98bc417/download/vb_soi_mh_geojson.zip) |
| Manipur | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/dcb99b37-d358-481c-af8e-42ae64723511/download/vb_soi_mn_geojson.zip) |
| Meghalaya | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/b11b4193-c185-477c-8eab-7e365f0bf751/download/vb_soi_ml_geojson.zip) |
| Mizoram | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/d6c6f0f1-981b-4f31-8708-0c01e95637ed/download/vb_soi_mz_geojson.zip) |
| Nagaland | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/41739322-d899-4471-ba51-adf8cb44c622/download/vb_soi_nl_geojson.zip) |
| Odisha | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/8b78c6a6-1e58-485f-bb37-c7812fb93d18/download/vb_soi_or_geojson.zip) |
| Punjab | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/2d014771-e5ff-4ee4-8b3d-730daa2e0d88/download/vb_soi_pb_geojson.zip) |
| Puducherry | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/dd9cd307-f03a-49e1-8409-bad2d5568afc/download/vb_soi_py_geojson.zip) |
| Rajasthan | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/fac4d409-954a-477d-8124-6607fcbd5a74/download/vb_soi_rj_geojson.zip) |
| Sikkim | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/53071bb3-7403-4963-ace9-4f08ca1954ee/download/vb_soi_sk_geojson.zip) |
| Tamil Nadu | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/6ffc418d-317b-42e7-9191-26612a05f1ad/download/vb_soi_tn_geojson.zip) |
| Telangana | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/4e8ef6b2-d503-4258-b843-c342895d97de/download/vb_soi_ts_geojson.zip) |
| Tripura | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/7a3a4855-2271-4f2b-a588-fd36d54e4af6/download/vb_soi_tr_geojson.zip) |
| Uttar Pradesh | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/4756a27b-afc6-470f-af40-b418d830e298/download/vb_soi_up_geojson.zip) |
| Uttarakhand | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/a2897943-3b36-4a3e-a4cf-7c0d247c8b7b/download/vb_soi_uk_geojson.zip) |
| West Bengal | [Download](https://nwdp.nwic.gov.in/dataset/9bad17f2-9d88-428d-98ad-831ef01ae2e4/resource/1a8e4af1-42ad-4403-b116-3e8e6f357a88/download/vb_soi_wb_geojson.zip) |

