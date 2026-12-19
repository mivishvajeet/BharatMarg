"""Evidence-first acquisition and inspection for Metro Atlas source documents.

All network access is opt-in. Files are staged, hashed and inspected; nothing is
automatically promoted into the production database.
"""
from __future__ import annotations

import argparse
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import io
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "data" / "sources" / "metro_evidence_sources.json"
STAGING = ROOT / "data" / "staging" / "metro_evidence"
USER_AGENT = "BharatMarg-MetroEvidenceBot/1.0 (public research; contact via GitHub)"
MAX_DOWNLOAD_BYTES = 250 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".xlsx", ".xls", ".csv", ".kml", ".kmz", ".geojson", ".json", ".zip"}
KML_NS = "http://www.opengis.net/kml/2.2"


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def load_manifest(path: Path = MANIFEST) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or not isinstance(payload.get("sources"), list):
        raise ValueError("Unsupported metro evidence manifest schema")
    seen: set[str] = set()
    for source in payload["sources"]:
        source_id = source.get("id")
        if not source_id or source_id in seen:
            raise ValueError(f"Missing or duplicate source id: {source_id!r}")
        seen.add(source_id)
        if source.get("acquisition_mode") == "direct_download":
            validate_https_url(source.get("download_url", ""))
    return payload


def validate_https_url(url: str) -> urllib.parse.ParseResult:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError(f"Only credential-free HTTPS source URLs are allowed: {url!r}")
    return parsed


def allowed_hosts(source: dict[str, Any]) -> set[str]:
    hosts = set()
    for key in ("landing_page", "download_url"):
        value = source.get(key)
        if value:
            parsed = validate_https_url(value)
            hosts.add((parsed.hostname or "").lower())
    hosts.update(host.lower() for host in source.get("allowed_redirect_hosts", []))
    return hosts


def safe_filename(source: dict[str, Any]) -> str:
    url = source.get("download_url") or ""
    path_name = Path(urllib.parse.urlparse(url).path).name
    suffix = Path(path_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        suffix = next((f".{ext}" for ext in source.get("expected_formats", []) if f".{ext}" in ALLOWED_EXTENSIONS), ".bin")
    return f"source{suffix}"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _redirect_checked_url(original_url: str, allowed: set[str]) -> urllib.request.Request:
    parsed = validate_https_url(original_url)
    if parsed.hostname.lower() not in allowed:
        raise ValueError(f"Source host is not allowlisted: {parsed.hostname}")
    return urllib.request.Request(original_url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})


def download_source(source: dict[str, Any], max_bytes: int = MAX_DOWNLOAD_BYTES, timeout_seconds: int = 20) -> dict[str, Any]:
    """Download one explicitly registered direct file, enforcing host and size checks."""
    if source.get("acquisition_mode") != "direct_download" or not source.get("download_url"):
        return {"source_id": source["id"], "status": "manual_acquisition_required"}
    url = source["download_url"]
    allowed = allowed_hosts(source)
    request = _redirect_checked_url(url, allowed)
    target_dir = STAGING / source["id"]
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / safe_filename(source)
    if target.exists() and target.stat().st_size:
        return {
            "source_id": source["id"], "status": "already_staged",
            "path": display_path(target), "bytes": target.stat().st_size,
            "sha256": sha256_file(target),
        }

    opener = urllib.request.build_opener()
    try:
        with opener.open(request, timeout=timeout_seconds) as response:
            final_url = response.geturl()
            final = validate_https_url(final_url)
            if final.hostname.lower() not in allowed:
                raise ValueError(f"Redirect host is not allowlisted: {final.hostname}")
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > max_bytes:
                raise ValueError(f"Source exceeds maximum size of {max_bytes} bytes")
            payload = response.read(max_bytes + 1)
            if len(payload) > max_bytes:
                raise ValueError(f"Source exceeds maximum size of {max_bytes} bytes")
            if not payload:
                raise ValueError("Downloaded source is empty")
            _validate_payload(target.suffix, payload, response.headers.get("Content-Type", ""))
            temp = target.with_suffix(target.suffix + ".part")
            temp.write_bytes(payload)
            os.replace(temp, target)
            result = {
                "source_id": source["id"], "status": "downloaded",
                "path": str(target.relative_to(ROOT)), "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "final_url": final_url, "content_type": response.headers.get("Content-Type"),
            }
            (target_dir / "acquisition.json").write_text(
                json.dumps({**result, "publisher": source.get("publisher"),
                            "title": source.get("title"), "landing_page": source.get("landing_page"),
                            "retrieved_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                           indent=2), encoding="utf-8")
            return result
    except ValueError as exc:
        return {"source_id": source["id"], "status": "download_rejected", "error": str(exc)}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"source_id": source["id"], "status": "download_failed", "error": str(exc)}


def _validate_payload(suffix: str, payload: bytes, content_type: str) -> None:
    if suffix == ".pdf" and not payload.startswith(b"%PDF-"):
        raise ValueError(f"Downloaded payload is not a PDF (Content-Type: {content_type})")
    if suffix in {".zip", ".kmz", ".xlsx"} and not zipfile.is_zipfile(io.BytesIO(payload)):
        raise ValueError(f"Downloaded payload is not a valid ZIP container ({suffix})")
    if suffix in {".kml", ".geojson", ".json"}:
        try:
            if suffix == ".kml":
                ET.fromstring(payload)
            else:
                json.loads(payload.decode("utf-8-sig"))
        except (ET.ParseError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Downloaded payload is not valid {suffix}: {exc}") from exc


def _coordinates(text: str) -> list[list[float]]:
    points: list[list[float]] = []
    for token in text.strip().split():
        parts = token.split(",")
        if len(parts) < 2:
            continue
        lon, lat = float(parts[0]), float(parts[1])
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError(f"Coordinate outside WGS84 range: {lon},{lat}")
        points.append([lon, lat])
    return points


def _parse_xml_bytes(data: bytes) -> ET.Element:
    """Parse XML via ElementTree, falling back to a minimal pure-Python parser if pyexpat is unavailable."""
    try:
        return ET.fromstring(data)
    except ImportError:
        text = data.decode("utf-8", errors="replace")
        # Strip XML declarations and comments
        text = re.sub(r"<\?.*?\?>", "", text, flags=re.S)
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        token_re = re.compile(r"<(/?)([^\s/>]+)([^>]*?)(/?)>|([^<]+)", re.S)
        attr_re = re.compile(r'([^\s=]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
        stack: list[ET.Element] = []
        root: ET.Element | None = None
        for m in token_re.finditer(text):
            closing, tag, raw_attrs, self_close, char_data = m.groups()
            if char_data is not None:
                if stack:
                    last = stack[-1]
                    if len(last):
                        last[-1].tail = (last[-1].tail or "") + char_data
                    else:
                        last.text = (last.text or "") + char_data
                continue
            local = tag.split(":", 1)[1] if ":" in tag else tag
            qtag = f"{{fallback}}{local}"
            if closing:
                if stack:
                    stack.pop()
                continue
            attrib = {}
            for am in attr_re.finditer(raw_attrs or ""):
                k, v1, v2 = am.groups()
                k_clean = k.split(":", 1)[1] if ":" in k else k
                attrib[f"{{fallback}}{k_clean}" if ":" in k else k_clean] = v1 if v1 is not None else v2
            el = ET.Element(qtag, attrib)
            if stack:
                stack[-1].append(el)
            else:
                root = el
            if not self_close:
                stack.append(el)
        if root is None:
            raise ValueError("Empty or invalid XML document")
        return root


def kml_to_geojson_bytes(kml_bytes: bytes, source_id: str = "unknown") -> bytes:
    """Convert KML Point/LineString/Polygon placemarks to a GeoJSON FeatureCollection."""
    root = _parse_xml_bytes(kml_bytes)
    features: list[dict[str, Any]] = []
    for placemark in root.findall(".//{*}Placemark"):
        name_el = placemark.find("./{*}name")
        desc_el = placemark.find("./{*}description")
        name = name_el.text.strip() if name_el is not None and name_el.text else None
        description = desc_el.text.strip() if desc_el is not None and desc_el.text else None
        for point in placemark.findall(".//{*}Point"):
            coord_el = point.find("./{*}coordinates")
            coords = _coordinates(coord_el.text or "") if coord_el is not None else []
            if coords:
                features.append(_feature("Point", coords[0], source_id, name, description))
        for line in placemark.findall(".//{*}LineString"):
            coord_el = line.find("./{*}coordinates")
            coords = _coordinates(coord_el.text or "") if coord_el is not None else []
            if len(coords) >= 2:
                features.append(_feature("LineString", coords, source_id, name, description))
        for polygon in placemark.findall(".//{*}Polygon"):
            ring_el = polygon.find(".//{*}outerBoundaryIs/{*}LinearRing/{*}coordinates")
            coords = _coordinates(ring_el.text or "") if ring_el is not None else []
            if len(coords) >= 4:
                if coords[0] != coords[-1]:
                    coords.append(coords[0])
                features.append(_feature("Polygon", [coords], source_id, name, description))
    return json.dumps({"type": "FeatureCollection", "features": features},
                      ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _feature(geometry_type: str, coordinates: Any, source_id: str,
             name: str | None, description: str | None) -> dict[str, Any]:
    return {
        "type": "Feature",
        "geometry": {"type": geometry_type, "coordinates": coordinates},
        "properties": {"source_id": source_id, "placemark_name": name, "description": description},
    }


def convert_kml_file(path: Path, source_id: str | None = None) -> Path:
    source_id = source_id or path.parent.name
    if path.suffix.lower() == ".kmz":
        with zipfile.ZipFile(path) as archive:
            kml_names = [n for n in archive.namelist() if n.lower().endswith(".kml")]
            if not kml_names:
                raise ValueError(f"No KML document found inside {path}")
            kml_bytes = archive.read(kml_names[0])
    else:
        kml_bytes = path.read_bytes()
    output = path.with_suffix(".geojson")
    output.write_bytes(kml_to_geojson_bytes(kml_bytes, source_id))
    return output


def extract_xlsx(path: Path) -> dict[str, Any]:
    """Extract XLSX cells with coordinates/formulas to CSV, using only the stdlib."""
    output_dir = path.parent / f"{path.stem}_sheets"
    output_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = _parse_xml_bytes(archive.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in item.findall(".//{*}t")) for item in root.findall("./{*}si")]
        workbook = _parse_xml_bytes(archive.read("xl/workbook.xml"))
        rels = _parse_xml_bytes(archive.read("xl/_rels/workbook.xml.rels"))
        rel_map = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        sheet_results = []
        for sheet in workbook.findall(".//{*}sheet"):
            sheet_name = sheet.attrib.get("name", "sheet")
            rel_id = next((v for k, v in sheet.attrib.items() if k.endswith("}id")), None)
            target = rel_map.get(rel_id or "")
            if not target:
                continue
            target = target.replace("\\", "/").lstrip("/")
            sheet_path = target if target.startswith("xl/") else f"xl/{target}"
            if sheet_path not in names:
                continue
            xml = _parse_xml_bytes(archive.read(sheet_path))
            csv_path = output_dir / (re.sub(r"[^A-Za-z0-9._-]+", "_", sheet_name) + ".csv")
            row_count = 0
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["cell_ref", "value", "formula"])
                writer.writeheader()
                for cell in xml.findall(".//{*}sheetData/{*}row/{*}c"):
                    cell_type = cell.attrib.get("t")
                    value_el = cell.find("./{*}v")
                    formula_el = cell.find("./{*}f")
                    value = value_el.text if value_el is not None else ""
                    if cell_type == "s" and value:
                        value = shared[int(value)]
                    elif cell_type == "inlineStr":
                        value = "".join(t.text or "" for t in cell.findall(".//{*}t"))
                    writer.writerow({"cell_ref": cell.attrib.get("r", ""),
                                     "value": value or "",
                                     "formula": formula_el.text if formula_el is not None else ""})
                    row_count += 1
            sheet_results.append({"sheet": sheet_name, "cells": row_count,
                                  "csv": display_path(csv_path)})
    return {"file": display_path(path), "sheets": sheet_results}


def inspect_pdf(path: Path) -> dict[str, Any]:
    try:
        import pdfplumber
    except ImportError:
        return {"file": display_path(path), "status": "pdfplumber_not_installed"}
    pages: list[str] = []
    with pdfplumber.open(path) as pdf:
        for index, page in enumerate(pdf.pages, start=1):
            pages.append(f"\n===== PAGE {index} =====\n{page.extract_text() or '[NO TEXT EXTRACTED; POSSIBLE SCAN]'}")
        page_count = len(pdf.pages)
    output = path.with_suffix(".extracted.txt")
    output.write_text("\n".join(pages), encoding="utf-8")
    return {"file": display_path(path), "status": "inspected",
            "pages": page_count, "text_output": display_path(output)}


def inspect_staged_file(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    result: dict[str, Any] = {"file": display_path(path), "bytes": path.stat().st_size,
                              "sha256": sha256_file(path)}
    if suffix == ".pdf":
        result.update(inspect_pdf(path))
    elif suffix == ".xlsx":
        result.update(extract_xlsx(path))
    elif suffix in {".kml", ".kmz"}:
        geojson = convert_kml_file(path)
        result.update({"status": "converted_to_geojson", "geojson": display_path(geojson)})
    elif suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            rows = sum(1 for _ in reader)
        result.update({"status": "inspected", "rows_including_header": rows})
    elif suffix in {".geojson", ".json"}:
        payload = json.loads(path.read_text(encoding="utf-8"))
        result.update({"status": "inspected", "top_level_type": payload.get("type") if isinstance(payload, dict) else type(payload).__name__})
    else:
        result["status"] = "unsupported_for_extraction"
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="list registered sources")
    parser.add_argument("--download", action="store_true", help="download registered direct files")
    parser.add_argument("--inspect", action="store_true", help="inspect files already in staging")
    parser.add_argument("--only", action="append", default=[], help="limit to a source id (repeatable)")
    parser.add_argument("--convert-kml", type=Path, help="convert one local KML/KMZ to GeoJSON")
    args = parser.parse_args(argv)
    manifest = load_manifest()
    sources = manifest["sources"]
    if args.only:
        unknown = set(args.only) - {source["id"] for source in sources}
        if unknown:
            parser.error(f"Unknown source id(s): {', '.join(sorted(unknown))}")
        sources = [source for source in sources if source["id"] in set(args.only)]
    if args.convert_kml:
        print(convert_kml_file(args.convert_kml))
        return 0
    if args.list or not (args.download or args.inspect):
        for source in sources:
            print(f'{source["id"]}: {source["acquisition_mode"]} — {source["title"]}')
        return 0
    results: list[dict[str, Any]] = []
    if args.download:
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {executor.submit(download_source, source): source for source in sources}
            for future in as_completed(futures):
                source = futures[future]
                try:
                    result = future.result()
                except Exception as exc:
                    result = {"source_id": source["id"], "status": "unexpected_error", "error": str(exc)}
                results.append(result)
                print(json.dumps(result, ensure_ascii=False), flush=True)
        manifest_order = {source["id"]: index for index, source in enumerate(sources)}
        results.sort(key=lambda item: manifest_order.get(item.get("source_id", ""), len(manifest_order)))
    if args.inspect:
        for source in sources:
            folder = STAGING / source["id"]
            if folder.exists():
                for path in sorted(folder.iterdir()):
                    if path.is_file() and path.name != "acquisition.json" and not path.name.endswith((".extracted.txt", ".part")):
                        try:
                            result = inspect_staged_file(path)
                        except Exception as exc:
                            result = {"file": display_path(path), "status": "inspection_failed", "error": str(exc)}
                        results.append(result)
                        print(json.dumps(result, ensure_ascii=False), flush=True)
    report_dir = ROOT / "data" / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    report = {"generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "results": results}
    report_path = report_dir / "metro_evidence_acquisition_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
