"""Deterministic, review-first reconciliation of IHMCL and Dataful toll-plaza CSVs.

No fuzzy matching and no automatic coordinate promotion: ambiguous candidates remain
unresolved for human review. Inputs are source extracts, not production records.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import date, datetime
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any

IHMCL_SOURCE = "https://ihmcl.co.in/nh-toll-plaza/"
DATAFUL_SOURCE = "https://dataful.in/datasets/21597/"


def normalize(value: Any) -> str:
    """Normalize text for conservative exact comparisons."""
    text = unicodedata.normalize("NFKD", str(value or "")).casefold()
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _first(row: dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def _candidate_summary(row: dict[str, Any], index: int) -> dict[str, Any]:
    return {
        "dataful_row": index,
        "toll_plaza_code": _first(row, "toll_plaza_code"),
        "toll_plaza_name": _first(row, "toll_plaza_name"),
        "state": _first(row, "state"),
        "latitude": _first(row, "latitude"),
        "longitude": _first(row, "longitude"),
        "project_implementation_unit": _first(row, "project_implementation_unit"),
        "regional_office": _first(row, "regional_office"),
    }



def _parse_source_date(value: Any) -> date | None:
    """Parse the date formats used by Dataful without guessing ambiguous values."""
    raw = str(value or "").strip()
    if not raw:
        return None
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def latest_dataful_snapshot(
    rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Keep only the newest parseable data_as_on snapshot.

    Rows with missing or unparseable dates are excluded from matching and counted
    in diagnostics; they are never silently mixed into a dated snapshot.
    """
    dated: list[tuple[date, dict[str, Any]]] = []
    invalid_date_rows = 0
    for row in rows:
        parsed = _parse_source_date(_first(row, "data_as_on"))
        if parsed is None:
            invalid_date_rows += 1
        else:
            dated.append((parsed, row))

    if not dated:
        return [], {
            "all_dataful_rows": len(rows),
            "selected_data_as_on": None,
            "latest_snapshot_rows": 0,
            "excluded_older_snapshot_rows": 0,
            "excluded_missing_or_invalid_date_rows": invalid_date_rows,
            "snapshot_filter_status": "no_parseable_dates",
        }

    selected_date = max(item[0] for item in dated)
    selected_rows = [row for parsed, row in dated if parsed == selected_date]
    return selected_rows, {
        "all_dataful_rows": len(rows),
        "selected_data_as_on": selected_date.isoformat(),
        "latest_snapshot_rows": len(selected_rows),
        "excluded_older_snapshot_rows": len(dated) - len(selected_rows),
        "excluded_missing_or_invalid_date_rows": invalid_date_rows,
        "snapshot_filter_status": "latest_snapshot_selected",
    }

def reconcile(
    ihmcl_rows: list[dict[str, Any]], dataful_rows: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Return review rows and aggregate diagnostics; row indices are 1-based."""
    by_code: dict[str, list[int]] = defaultdict(list)
    by_name_state: dict[tuple[str, str], list[int]] = defaultdict(list)
    for index, row in enumerate(dataful_rows, start=1):
        code = normalize(_first(row, "toll_plaza_code"))
        name = normalize(_first(row, "toll_plaza_name"))
        state = normalize(_first(row, "state"))
        if code:
            by_code[code].append(index)
        if name and state:
            by_name_state[(name, state)].append(index)

    output: list[dict[str, Any]] = []
    counts: dict[str, int] = defaultdict(int)
    for ihmcl_index, row in enumerate(ihmcl_rows, start=1):
        code = normalize(_first(row, "netc_plaza_code", "toll_plaza_code"))
        name = normalize(_first(row, "plaza_name", "toll_plaza_name", "raw_text"))
        state = normalize(_first(row, "state", "state_name"))

        candidates: list[int] = []
        method = ""
        if code and by_code.get(code):
            candidates = by_code[code]
            method = "exact_code"
        elif name and state and by_name_state.get((name, state)):
            candidates = by_name_state[(name, state)]
            method = "exact_name_and_state"
        elif name and state:
            # Exact name-only candidates are surfaced as ambiguous review leads,
            # never accepted as matches without a state match.
            name_candidates = [
                i for (candidate_name, _), indices in by_name_state.items()
                if candidate_name == name for i in indices
            ]
            candidates = name_candidates
            method = "name_only_review" if candidates else ""

        status = "unmatched"
        if len(candidates) == 1 and method in {"exact_code", "exact_name_and_state"}:
            status = "matched"
        elif candidates:
            status = "ambiguous"

        summaries = [
            _candidate_summary(dataful_rows[index - 1], index)
            for index in candidates
        ]
        selected = summaries[0] if status == "matched" else {}
        result = {
            "ihmcl_row": ihmcl_index,
            "ihmcl_serial_number": _first(row, "serial_number"),
            "ihmcl_netc_plaza_code": _first(row, "netc_plaza_code", "toll_plaza_code"),
            "ihmcl_plaza_name": _first(row, "plaza_name", "toll_plaza_name", "raw_text"),
            "ihmcl_state": _first(row, "state", "state_name"),
            "match_status": status,
            "match_method": method,
            "candidate_count": len(candidates),
            "candidate_dataful_rows": json.dumps(summaries, ensure_ascii=False),
            "matched_dataful_row": selected.get("dataful_row", ""),
            "matched_dataful_code": selected.get("toll_plaza_code", ""),
            "matched_dataful_name": selected.get("toll_plaza_name", ""),
            "matched_dataful_state": selected.get("state", ""),
            "candidate_latitude": selected.get("latitude", ""),
            "candidate_longitude": selected.get("longitude", ""),
            "coordinate_status": (
                "candidate_only_not_validated" if status == "matched" and
                selected.get("latitude") and selected.get("longitude")
                else "not_available_or_not_unique"
            ),
        }
        output.append(result)
        counts[status] += 1

    duplicate_codes = {
        code: indices for code, indices in sorted(by_code.items()) if len(indices) > 1
    }
    duplicate_name_state = {
        f"{name}|{state}": indices
        for (name, state), indices in sorted(by_name_state.items())
        if len(indices) > 1
    }
    report = {
        "ihmcl_source": IHMCL_SOURCE,
        "dataful_source": DATAFUL_SOURCE,
        "ihmcl_rows": len(ihmcl_rows),
        "dataful_rows": len(dataful_rows),
        "matched": counts["matched"],
        "ambiguous": counts["ambiguous"],
        "unmatched": counts["unmatched"],
        "duplicate_dataful_codes": duplicate_codes,
        "duplicate_dataful_name_state": duplicate_name_state,
        "ready_for_production_import": False,
        "limitations": [
            "Only normalized exact identifiers or exact name-and-state matches are accepted.",
            "Name-only candidates are review leads, not accepted matches.",
            "No fuzzy matching, coordinate validation, or automatic coordinate promotion is performed.",
            "Source dates, licensing, and the official NHAI TIS reference must be checked before production use.",
        ],
    }
    return output, report


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ihmcl", type=Path, required=True, help="IHMCL raw staging CSV")
    parser.add_argument("--dataful", type=Path, required=True, help="Dataful toll-plaza CSV")
    parser.add_argument("--out", type=Path, default=Path("data/staging/toll_plaza_reconciliation.csv"))
    parser.add_argument("--report", type=Path, default=Path("data/staging/toll_plaza_reconciliation_report.json"))
    args = parser.parse_args()

    ihmcl_rows = _read_csv(args.ihmcl)
    all_dataful_rows = _read_csv(args.dataful)
    dataful_rows, snapshot_report = latest_dataful_snapshot(all_dataful_rows)
    rows, report = reconcile(ihmcl_rows, dataful_rows)
    report["dataful_snapshot"] = snapshot_report
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if rows:
        with args.out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    else:
        args.out.write_text("", encoding="utf-8")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
