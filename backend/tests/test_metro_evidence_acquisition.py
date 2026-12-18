from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import pytest

from app.etl.metro_evidence_acquisition import (
    convert_kml_file,
    extract_xlsx,
    kml_to_geojson_bytes,
    load_manifest,
    validate_https_url,
)


def test_manifest_contains_only_explicit_https_direct_downloads():
    manifest = load_manifest()
    assert manifest["sources"]
    for source in manifest["sources"]:
        if source["acquisition_mode"] == "direct_download":
            assert source["download_url"].startswith("https://")
        else:
            assert source.get("download_url") is None


def test_http_and_credentials_are_rejected():
    with pytest.raises(ValueError):
        validate_https_url("http://example.com/file.pdf")
    with pytest.raises(ValueError):
        validate_https_url("https://user:password@example.com/file.pdf")


def test_kml_point_line_and_polygon_are_preserved():
    kml = b"""<?xml version="1.0"?>
    <kml xmlns="http://www.opengis.net/kml/2.2"><Document>
      <Placemark><name>Station A</name><Point><coordinates>77.1,28.1,0</coordinates></Point></Placemark>
      <Placemark><name>Line A</name><LineString><coordinates>77.1,28.1,0 77.2,28.2,0</coordinates></LineString></Placemark>
      <Placemark><name>Area A</name><Polygon><outerBoundaryIs><LinearRing>
        <coordinates>77,28 78,28 78,29 77,28</coordinates>
      </LinearRing></outerBoundaryIs></Polygon></Placemark>
    </Document></kml>"""
    payload = json.loads(kml_to_geojson_bytes(kml, "fixture"))
    assert payload["type"] == "FeatureCollection"
    assert [f["geometry"]["type"] for f in payload["features"]] == ["Point", "LineString", "Polygon"]
    assert payload["features"][1]["properties"]["source_id"] == "fixture"


def test_kml_rejects_out_of_range_coordinates():
    kml = b'<kml xmlns="http://www.opengis.net/kml/2.2"><Placemark><Point><coordinates>250,95</coordinates></Point></Placemark></kml>'
    with pytest.raises(ValueError):
        kml_to_geojson_bytes(kml)


def test_kmz_conversion(tmp_path: Path):
    kmz = tmp_path / "alignment.kmz"
    kml = b'<kml xmlns="http://www.opengis.net/kml/2.2"><Placemark><name>Corridor</name><LineString><coordinates>77,28 77.1,28.1</coordinates></LineString></Placemark></kml>'
    with zipfile.ZipFile(kmz, "w") as archive:
        archive.writestr("doc.kml", kml)
    output = convert_kml_file(kmz, "kmz-fixture")
    assert output.exists()
    assert json.loads(output.read_text())["features"][0]["properties"]["source_id"] == "kmz-fixture"


def test_xlsx_cells_keep_cell_references_and_formulas(tmp_path: Path):
    workbook = tmp_path / "tiny.xlsx"
    with zipfile.ZipFile(workbook, "w") as archive:
        archive.writestr("xl/workbook.xml", """<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Stations" sheetId="1" r:id="rId1"/></sheets></workbook>""")
        archive.writestr("xl/_rels/workbook.xml.rels", """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>""")
        archive.writestr("xl/worksheets/sheet1.xml", """<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Station</t></is></c></row><row r="2"><c r="A2"><v>Central</v></c><c r="B2"><f>1+1</f><v>2</v></c></row></sheetData></worksheet>""")
    result = extract_xlsx(workbook)
    assert result["sheets"][0]["cells"] == 3
    rows = (tmp_path / "tiny_sheets" / "Stations.csv").read_text()
    assert "A2,Central," in rows
    assert "B2,2,1+1" in rows
