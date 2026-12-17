from pathlib import Path

from app.etl.ihmcl_fee_plazas import build_report, extract_rows


def test_build_report_flags_missing_codes_and_duplicate_codes():
    rows = [
        {"serial_number": 1, "netc_plaza_code": "1002", "raw_text": "A Toll Plaza", "pdf_page": 1, "missing_netc_code": False},
        {"serial_number": 2, "netc_plaza_code": "", "raw_text": "B Toll Plaza", "pdf_page": 1, "missing_netc_code": True},
        {"serial_number": 3, "netc_plaza_code": "1002", "raw_text": "C Toll Plaza", "pdf_page": 2, "missing_netc_code": False},
    ]
    report = build_report(rows)
    assert report["extracted_rows"] == 3
    assert report["missing_netc_code_rows"] == [2]
    assert report["duplicate_netc_codes"] == ["1002"]
    assert report["missing_serials"][:3] == [4, 5, 6]
    assert report["ready_for_import"] is False


def test_extract_rows_keeps_wrapped_text_and_page(monkeypatch, tmp_path: Path):
    class FakePage:
        def __init__(self, text):
            self.text = text

        def extract_text(self, layout=False):
            return self.text

    class FakePdf:
        pages = [
            FakePage("S. No. NETC Plaza Code Fee Plaza Name\n1 1002 Alpha Toll Plaza\ncontinued section details\n2 Bravo Toll Plaza"),
            FakePage("3 3003 Charlie Toll Plaza"),
        ]

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setattr("app.etl.ihmcl_fee_plazas.pdfplumber.open", lambda path: FakePdf())
    rows = extract_rows(tmp_path / "fixture.pdf")
    assert [row["serial_number"] for row in rows] == [1, 2, 3]
    assert rows[0]["raw_text"] == "Alpha Toll Plaza continued section details"
    assert rows[1]["netc_plaza_code"] == ""
    assert rows[2]["pdf_page"] == 2
