""""Extract the IHMCL NH fee-plaza PDF into a loss-aware review staging CSV.

This deliberately preserves each row's raw text. It does not publish/import records.
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from pathlib import Path

import pdfplumber

SOURCE_URL = "https://ihmcl.co.in/wp-content/uploads/2026/07/NH-Fee-Plazas-5.pdf"
EXPECTED_LAST_SERIAL = 1221
ROW_START = re.compile(r"^\\s*(\\d{1,4})\\s+(.*)$")
CODE = re.compile(r"^(\\d{3,7})\\s+(.*)$")


def _append_continuation(current: dict[str, object] | None, text: str) -> None:
    if current is not None and text.strip():
        current["raw_text"] = f"{current['raw_text']} {text.strip()}".strip()


def _new_row(serial: int, remainder: str, page_number: int) -> dict[str, object]:
    code_match = CODE.match(remainder.strip())
    code = code_match.group(1) if code_match else ""
    detail = code_match.group(2).strip() if code_match else remainder.strip()
    return {
        "serial_number": serial,
        "netc_plaza_code": code,
        "raw_text": detail,
        "pdf_page": page_number,
    }


def extract_rows(pdf_path: Path) -> list[dict[str, object]]:
    """Extract sequentially numbered entries, including multiple rows on one text line.

    Some PDF text extractors concatenate adjacent table rows. The expected serial
    sequence is used as a boundary hint; all non-code text remains in raw_text.
    """
    rows: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    expected_serial = 1

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text(layout=False) or ""
            for raw_line in page_text.splitlines():
                line = " ".join(raw_line.split())
                if not line:
                    continue

                remainder = line
                while remainder:
                    boundary = re.search(
                        rf"(?<!\\d){expected_serial}\\s+(?=\\S)", remainder
                    )
                    if boundary is None:
                        _append_continuation(current, remainder)
                        break

                    _append_continuation(current, remainder[:boundary.start()])
                    if current is not None:
                        rows.append(current)

                    entry_text = remainder[boundary.end():]
                    # If the serial starts the line, this is a normal row start.
                    # If it occurs later, the prefix was retained on the prior row.
                    current = _new_row(expected_serial, entry_text, page_number)
                    expected_serial += 1
                    remainder = ""

                    # Process any subsequent sequential serial on the same line.
                    next_boundary = re.search(
                        rf"(?<!\\d){expected_serial}\\s+(?=\\S)", entry_text
                    )
                    if next_boundary is not None:
                        current["raw_text"] = entry_text[:next_boundary.start()].strip()
                        remainder = entry_text[next_boundary.start():]

    if current is not None:
        rows.append(current)

    for row in rows:
        row["missing_netc_code"] = not bool(row["netc_plaza_code"])
    return rows


def build_report(rows: list[dict[str, object]]) -> dict[str, object]:
    serials = [int(row["serial_number"]) for row in rows]
    codes = [str(row["netc_plaza_code"]) for row in rows if row["netc_plaza_code"]]
    counts = Counter(codes)
    return {
        "source_url": SOURCE_URL,
        "extracted_rows": len(rows),
        "first_serial": min(serials) if serials else None,
        "last_serial": max(serials) if serials else None,
        "missing_serials": sorted(set(range(1, EXPECTED_LAST_SERIAL + 1)) - set(serials)),
        "duplicate_serials": sorted(value for value, count in Counter(serials).items() if count > 1),
        "missing_netc_code_rows": [int(row["serial_number"]) for row in rows if row["missing_netc_code"]],
        "duplicate_netc_codes": sorted(code for code, count in counts.items() if count > 1),
        "ready_for_import": False,
        "note": "Raw-text staging only. Human field parsing, source/version confirmation and NHAI reconciliation are required before import.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Locally downloaded official IHMCL PDF")
    parser.add_argument("--out", type=Path, default=Path("data/staging/ihmcl_nh_fee_plazas_raw.csv"))
    parser.add_argument("--report", type=Path, default=Path("data/staging/ihmcl_nh_fee_plazas_extraction_report.json"))
    args = parser.parse_args()

    rows = extract_rows(args.pdf)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "serial_number", "netc_plaza_code", "raw_text", "pdf_page", "missing_netc_code"
        ])
        writer.writeheader()
        writer.writerows(rows)

    import json
    report = build_report(rows)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
