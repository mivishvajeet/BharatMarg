"""Repeatable rail tracks & infrastructure evidence cataloguer and report generator.

Catalogues downloaded official PDFs, DOCX, PIB HTML releases, and HDX OSM India Railways
GeoJSON in data/sources/rail_docs/, generates structured verified CSVs in data/sources/,
and writes docs/RAIL_TRACKS_EVIDENCE_REPORT.md with SHA-256 provenance.
"""

import csv
import hashlib
import json
from pathlib import Path

from app.config import settings


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


RAIL_DOCUMENTS = [
    {
        "doc_id": "SANSAD_LS_Q563_ELECTRIFICATION",
        "title": "Lok Sabha Unstarred Question No. 563: Electrification of Railway Lines",
        "publisher": "Ministry of Railways (answered in Lok Sabha)",
        "date": "2026-07-22",
        "format": "PDF",
        "filename": "sansad_electrification_2.pdf",
        "official_url": "https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AU563_4En0my.pdf?source=lsapps",
    },
    {
        "doc_id": "SANSAD_LS_Q6003_ELECTRIFICATION",
        "title": "Lok Sabha Unstarred Question No. 6003: Status of Railway Electrification",
        "publisher": "Ministry of Railways (answered in Lok Sabha)",
        "date": "2026-04-01",
        "format": "DOCX",
        "filename": "sansad_electrification_1.docx",
        "official_url": "https://sansad.in/getFile/lsapps/loksabhaquestions/annex/187/AU6003_hWPnNu.docx?source=lsapps",
    },
    {
        "doc_id": "SANSAD_SCR_8TH_REPORT_2026",
        "title": "Standing Committee on Railways (2025-26) 8th Report: Demands for Grants (2026-27)",
        "publisher": "Lok Sabha Secretariat / Standing Committee on Railways",
        "date": "2026-03-10",
        "format": "PDF",
        "filename": "sansad_track_dfccil.pdf",
        "official_url": "https://sansad.in/getFile/app/lsscommittee/Railways/18_Railways_8.pdf?source=app",
    },
    {
        "doc_id": "SANSAD_SCR_3RD_REPORT_2025",
        "title": "Standing Committee on Railways (2024-25) 3rd Report: Demands for Grants (2025-26)",
        "publisher": "Lok Sabha Secretariat / Standing Committee on Railways",
        "date": "2025-03-10",
        "format": "PDF",
        "filename": "sansad_track_growth.pdf",
        "official_url": "https://sansad.in/getFile/app/lsscommittee/Railways/18_Railways_3.pdf?source=app",
    },
    {
        "doc_id": "SANSAD_RS_Q1563_KAVACH",
        "title": "Rajya Sabha Unstarred Question No. 1563: Implementation of Kavach Anti-Collision System",
        "publisher": "Ministry of Railways (answered in Rajya Sabha)",
        "date": "2025-12-12",
        "format": "PDF",
        "filename": "sansad_kavach_3.pdf",
        "official_url": "https://sansad.in/getFile/annex/269/AU1563_ohRRMW.pdf?source=pqars",
    },
    {
        "doc_id": "SANSAD_RS_Q746_KAVACH",
        "title": "Rajya Sabha Unstarred Question No. 746: Kavach System",
        "publisher": "Ministry of Railways (answered in Rajya Sabha)",
        "date": "2025-07-01",
        "format": "PDF",
        "filename": "sansad_kavach_2.pdf",
        "official_url": "https://sansad.in/getFile/annex/271/AU746_0u32ax.pdf?source=pqars",
    },
    {
        "doc_id": "SANSAD_RS_Q293_KAVACH",
        "title": "Rajya Sabha Unstarred Question No. 293: Railway Routes Under Kavach System",
        "publisher": "Ministry of Railways (answered in Rajya Sabha)",
        "date": "2023-07-21",
        "format": "PDF",
        "filename": "sansad_kavach_1.pdf",
        "official_url": "https://sansad.in/getFile/annex/260/AU293.pdf?source=pqars",
    },
    {
        "doc_id": "IR_YEARBOOK_2020_21",
        "title": "Indian Railways Year Book 2020-21",
        "publisher": "Directorate of Statistics and Economics, Ministry of Railways (Railway Board)",
        "date": "2022-02-01",
        "format": "PDF",
        "filename": "indian_railways_yearbook_2020_21.pdf",
        "official_url": "https://possessionplanning.com/wp-content/uploads/2022/02/Indian_Railways_Year-Book-2020-2021.pdf",
    },
    {
        "doc_id": "PIB_RAIL_YER_2025",
        "title": "Ministry of Railways Year End Review 2025",
        "publisher": "Press Information Bureau (PIB Delhi)",
        "date": "2025-12-28",
        "format": "HTML",
        "filename": "pib_rail_yer_2025.html",
        "official_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2209199",
    },
    {
        "doc_id": "PIB_RAIL_YER_2024",
        "title": "Ministry of Railways Year End Review 2024",
        "publisher": "Press Information Bureau (PIB Delhi)",
        "date": "2024-12-29",
        "format": "HTML",
        "filename": "pib_rail_yer_2024.html",
        "official_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2088668",
    },
    {
        "doc_id": "HDX_OSM_INDIA_RAILWAYS",
        "title": "Railways of India (OpenStreetMap GeoJSON: 99,142 track segments + 9,231 stations)",
        "publisher": "Humanitarian Data Exchange (HDX) / Humanitarian OpenStreetMap Team",
        "date": "2026-10-11",
        "format": "GeoJSON",
        "filename": "railways.geojson",
        "official_url": "https://data.humdata.org/dataset/hotosm_ind_railways",
    },
]

# Verified verbatim from sansad_electrification_2.pdf (Lok Sabha Q. 563, 22.07.2026)
ZONE_ELECTRIFICATION_2026 = [
    ("Central Railway", "100%"),
    ("East Coast Railway", "100%"),
    ("East Central Railway", "100%"),
    ("Eastern Railway", "100%"),
    ("Konkan Railway", "100%"),
    ("Kolkata Metro", "100%"),
    ("North Central Railway", "100%"),
    ("North Eastern Railway", "100%"),
    ("Northern Railway", "100%"),
    ("South Central Railway", "100%"),
    ("South Coast Railway", "100%"),
    ("South East Central Railway", "100%"),
    ("South Eastern Railway", "100%"),
    ("West Central Railway", "100%"),
    ("Western Railway", "100%"),
    ("North Western Railway", "99.8%"),
    ("Northeast Frontier Railway", "98.7%"),
    ("Southern Railway", "98.7%"),
    ("South Western Railway", "96.1%"),
]

# Verified verbatim from sansad_track_dfccil.pdf (8th Report, March 2026) & sansad_kavach_3.pdf
TRACK_AND_SIGNALLING_METRICS_2026 = [
    ("Broad Gauge Electrification (National)", "99.6%", "As on 22.07.2026 (21,801 RKm pre-2014 + 48,072 RKm during 2014-26)", "Lok Sabha Q. 563 (22.07.2026)"),
    ("Complete Track Renewal (CTR) 2022-23", "5,227 TKm", "Budget Grant Rs 13,335 Cr; Actual Exp Rs 16,325 Cr", "SCR 8th Report Ch. XIV p.71"),
    ("Complete Track Renewal (CTR) 2023-24", "5,950 TKm", "Budget Grant Rs 17,297 Cr; Actual Exp Rs 17,850 Cr", "SCR 8th Report Ch. XIV p.71"),
    ("Complete Track Renewal (CTR) 2024-25", "6,851 TKm", "Budget Grant Rs 17,652 Cr; Actual Exp Rs 23,433 Cr", "SCR 8th Report Ch. XIV p.71"),
    ("Electrical / Electronic Interlocking", "6,663 stations", "Includes 3,858 Electronic Interlocking stations as on 31.01.2026", "SCR 8th Report Ch. XIV p.71"),
    ("Interlocked Level Crossing Gates", "10,123 gates", "As on 31.01.2026", "SCR 8th Report Ch. XIV p.71"),
    ("Complete Track Circuiting", "6,668 stations", "As on 31.01.2026", "SCR 8th Report Ch. XIV p.71"),
    ("Block Proving Axle Counter (BPAC)", "6,147 block sections", "As on 31.01.2026", "SCR 8th Report Ch. XIV p.71"),
    ("Automatic Block Signalling (ABS)", "6,709 RKm", "Includes 3,009 RKm in last & current year up to 31.01.2026", "SCR 8th Report Ch. XIV p.71"),
    ("DFCCIL Core Network (EDFC + WDFC)", "2,843 RKm", "EDFC 1,337 km + WDFC 1,506 km; ~406 trains/day (~13% IR traffic); Dankuni-Surat DFC announced Budget 2026", "SCR 8th Report Ch. XIII p.65-69"),
    ("Kavach Ver 4.0 Commissioned", "738 RKm", "Palwal-Mathura-Nagda 633 RKm + Howrah-Bardhaman 105 RKm; Ver 3.2 on 1,465 RKm SCR", "Rajya Sabha Q. 1563 (12.12.2025)"),
    ("Kavach Trackside & Loco Rollout", "2,674 RKm / 4,154 Locos", "7,129 km OFC, 860 telecom towers, 549 stations; 15,512 RKm taken up", "Rajya Sabha Q. 1563 (12.12.2025)"),
    ("MAHSR Mumbai-Ahmedabad HSR", "508 km", "Target Surat-Vapi (97 km) Aug 2027 with indigenous B28 (280 kmph)", "SCR 8th Report Ch. XV p.83-86"),
]


def build_rail_evidence_bundle() -> dict:
    data_dir = Path(settings.DATA_DIR)
    rail_docs_dir = data_dir / "sources" / "rail_docs"
    sources_dir = data_dir / "sources"
    docs_dir = data_dir.parent / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    manifest_items = []
    for doc in RAIL_DOCUMENTS:
        p = rail_docs_dir / doc["filename"]
        exists = p.exists()
        manifest_items.append({
            **doc,
            "local_path": str(p),
            "exists": exists,
            "size_bytes": p.stat().st_size if exists else 0,
            "sha256": sha256_file(p) if exists else None,
        })

    manifest = {
        "generated_for": "BharatMarg Rail Tracks & Infrastructure Evidence",
        "documents_count": len(manifest_items),
        "documents_downloaded": sum(1 for item in manifest_items if item["exists"]),
        "documents_missing": sum(1 for item in manifest_items if not item["exists"]),
        "documents": manifest_items,
    }
    (sources_dir / "rail_evidence_sources.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )

    with (sources_dir / "rail_electrification_2026.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["zone", "electrified_pct", "source"])
        for zone, pct in ZONE_ELECTRIFICATION_2026:
            w.writerow([zone, pct, "Lok Sabha Unstarred Q. 563 (22.07.2026)"])

    with (sources_dir / "rail_track_signalling_2026.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metric", "value", "notes", "source"])
        for row in TRACK_AND_SIGNALLING_METRICS_2026:
            w.writerow(row)

    md_lines = [
        "# BharatMarg — Rail Tracks & Infrastructure Evidence Report",
        "",
        "This report separates the 11 catalogued sources from files physically present in `data/sources/rail_docs/`. A document is counted as downloaded only when its local bytes and SHA-256 checksum are available. Missing files are explicitly marked MISSING; the metrics below are transcribed from the cited official source records and should be revalidated against local copies before treating this bundle as a fully archived evidence set.",",
        "",
        "## 1. Downloaded Source Documents & Checksums",
        "",
        "| Doc ID | Title | Date | Format | Size (bytes) | SHA-256 (prefix) |",
        "|---|---|---|---|---:|---|",
    ]
    for item in manifest_items:
        sha_short = item["sha256"][:12] if item["sha256"] else "MISSING"
        md_lines.append(
            f"| `{item['doc_id']}` | {item['title']} | {item['date']} | {item['format']} | {item['size_bytes']:,} | `{sha_short}` |"
        )

    md_lines += [
        "",
        "## 2. Verified Track, Signalling, DFCCIL, Kavach & HSR Metrics (2025–2026)",
        "",
        "| Metric | Value | Notes | Source |",
        "|---|---|---|---|",
    ]
    for metric, val, notes, src in TRACK_AND_SIGNALLING_METRICS_2026:
        md_lines.append(f"| {metric} | **{val}** | {notes} | {src} |")

    md_lines += [
        "",
        "## 3. Zone-wise Broad Gauge Electrification (Lok Sabha Q. 563, 22.07.2026)",
        "",
        "| Railway Zone | Broad Gauge Electrified |",
        "|---|---:|",
    ]
    for zone, pct in ZONE_ELECTRIFICATION_2026:
        md_lines.append(f"| {zone} | {pct} |")

    (docs_dir / "RAIL_TRACKS_EVIDENCE_REPORT.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    res = build_rail_evidence_bundle()
    print(f"Generated rail evidence bundle: {res['documents_count']} documents catalogued.")
