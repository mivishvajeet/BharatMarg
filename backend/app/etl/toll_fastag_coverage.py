"""Coverage diagnostics for toll-plaza master and FASTag activity extracts.

This is an offline, review-only report. Identifier namespaces must be selected
explicitly by the operator; this module never assumes NPCI IDs equal NETC codes.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

PLACEHOLDERS = {"", "-", "--", "na", "n/a", "null", "none", "unknown"}


def clean_code(value: Any) -> str:
    """Return a conservative normalized identifier, or empty for placeholders."""
    raw = str(value or "").strip()
    if raw.casefold() in PLACEHOLDERS:
        return ""
    return re.sub(r"\s+", "", raw).casefold()


def _value(row: dict[str, Any], column: str) -> str:
    value = row.get(column)
    return str(value).strip() if value is not None else ""


def build_coverage_report(
    master_rows: list[dict[str, Any]],
    activity_rows: list[dict[str, Any]],
    *,
    master_code_column: str,
    activity_code_column: str,
    master_state_column: str = "state",
    activity_state_column: str = "state",
    identifier_namespace: str = "NETC toll-plaza code",
) -> dict[str, Any]:
    """Compare code coverage and report data-quality gaps without matching names."""
    if not master_code_column or not activity_code_column:
        raise ValueError("Explicit master and activity code columns are required")

    master_codes = Counter(
        code for row in master_rows
        if (code := clean_code(_value(row, master_code_column)))
    )
    activity_codes = Counter(
        code for row in activity_rows
        if (code := clean_code(_value(row, activity_code_column)))
    )
    master_set, activity_set = set(master_codes), set(activity_codes)
    missing_master_codes = sorted(activity_set - master_set)
    master_without_activity = sorted(master_set - activity_set)

    master_state_counts = Counter(
        _value(row, master_state_column) or "UNSPECIFIED"
        for row in master_rows
    )
    activity_state_counts = Counter(
        _value(row, activity_state_column) or "UNSPECIFIED"
        for row in activity_rows
    )
    master_missing_code_rows = sum(
        not clean_code(_value(row, master_code_column)) for row in master_rows
    )
    activity_missing_code_rows = sum(
        not clean_code(_value(row, activity_code_column)) for row in activity_rows
    )

    return {
        "report_type": "toll_master_activity_code_coverage",
        "identifier_namespace": identifier_namespace,
        "matching_method": "exact_normalized_code_only",
        "master": {
            "rows": len(master_rows),
            "distinct_codes": len(master_set),
            "duplicate_code_rows": sum(count - 1 for count in master_codes.values()),
            "rows_missing_code": master_missing_code_rows,
            "state_row_counts": dict(sorted(master_state_counts.items())),
        },
        "activity": {
            "rows": len(activity_rows),
            "distinct_codes": len(activity_set),
            "duplicate_code_rows": sum(count - 1 for count in activity_codes.values()),
            "rows_missing_code": activity_missing_code_rows,
            "state_row_counts": dict(sorted(activity_state_counts.items())),
        },
        "coverage": {
            "master_codes_with_activity": len(master_set & activity_set),
            "master_codes_without_activity": len(master_without_activity),
            "activity_codes_absent_from_master": len(missing_master_codes),
            "master_code_activity_coverage_pct": round(
                100 * len(master_set & activity_set) / len(master_set), 2
            ) if master_set else None,
            "activity_code_master_coverage_pct": round(
                100 * len(master_set & activity_set) / len(activity_set), 2
            ) if activity_set else None,
            "master_codes_without_activity_list": master_without_activity,
            "activity_codes_absent_from_master_list": missing_master_codes,
        },
        "safety": {
            "ready_for_production_import": False,
            "name_based_matching_performed": False,
            "coordinate_promotion_performed": False,
            "warning": (
                "Exact code coverage is meaningful only when both extracts use "
                "the same verified identifier namespace. This report does not "
                "prove plaza identity, operational status, or completeness."
            ),
        },
    }


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", type=Path, required=True)
    parser.add_argument("--activity", type=Path, required=True)
    parser.add_argument("--master-code-column", required=True)
    parser.add_argument("--activity-code-column", required=True)
    parser.add_argument("--master-state-column", default="state")
    parser.add_argument("--activity-state-column", default="state")
    parser.add_argument("--identifier-namespace", default="NETC toll-plaza code")
    parser.add_argument("--out", type=Path, default=Path("data/staging/toll_fastag_coverage.json"))
    args = parser.parse_args()

    report = build_coverage_report(
        _read_csv(args.master),
        _read_csv(args.activity),
        master_code_column=args.master_code_column,
        activity_code_column=args.activity_code_column,
        master_state_column=args.master_state_column,
        activity_state_column=args.activity_state_column,
        identifier_namespace=args.identifier_namespace,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
