"""Review-first profiler for Dataful's Local Government Directory export.

The tool preserves LGD identifiers as strings (including leading zeroes), writes a
normalized candidate crosswalk, and emits validation diagnostics. It never writes
to the application database or declares the file production-ready.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

REQUIRED_COLUMNS = (
    "state_code",
    "state_name",
    "district_code",
    "district_name",
    "sub-district_code",
    "sub-district_name",
    "village_code",
    "village_name",
)
LEVELS = (
    ("state_code", "state_name"),
    ("district_code", "district_name"),
    ("sub-district_code", "sub-district_name"),
    ("village_code", "village_name"),
)


def _clean(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def profile_lgd_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Profile hierarchy integrity without guessing or repairing identifiers."""
    if not rows:
        raise ValueError("LGD export is empty; refusing to mark it import-ready")

    missing_columns = sorted(
        column for column in REQUIRED_COLUMNS
        if rows and column not in rows[0]
    )
    if missing_columns:
        raise ValueError(f"Missing required LGD columns: {', '.join(missing_columns)}")

    counts = {code: set() for code, _ in LEVELS}
    names_by_code: dict[str, dict[str, set[str]]] = {
        code: defaultdict(set) for code, _ in LEVELS
    }
    parent_by_child: dict[str, dict[str, set[tuple[str, ...]]]] = {
        "district_code": defaultdict(set),
        "sub-district_code": defaultdict(set),
        "village_code": defaultdict(set),
    }
    missing_by_level = {code: 0 for code, _ in LEVELS}
    duplicate_village_keys: set[tuple[str, ...]] = set()
    seen_village_keys: set[tuple[str, ...]] = set()
    invalid_rows = 0

    for row in rows:
        values = {column: _clean(row.get(column)) for column in REQUIRED_COLUMNS}
        row_invalid = False
        for code_column, name_column in LEVELS:
            code, name = values[code_column], values[name_column]
            if not code or not name:
                missing_by_level[code_column] += 1
                row_invalid = True
            if code:
                counts[code_column].add(code)
                if name:
                    names_by_code[code_column][code].add(name)

        if values["district_code"]:
            parent_by_child["district_code"][values["district_code"]].add(
                (values["state_code"],)
            )
        if values["sub-district_code"]:
            parent_by_child["sub-district_code"][values["sub-district_code"]].add(
                (values["state_code"], values["district_code"])
            )
        if values["village_code"]:
            parent_by_child["village_code"][values["village_code"]].add(
                (values["state_code"], values["district_code"], values["sub-district_code"])
            )

        village_key = (
            values["state_code"],
            values["district_code"],
            values["sub-district_code"],
            values["village_code"],
        )
        if all(village_key):
            if village_key in seen_village_keys:
                duplicate_village_keys.add(village_key)
            seen_village_keys.add(village_key)

        if row_invalid:
            invalid_rows += 1

    code_name_conflicts = {
        code_column: sorted(code for code, names in mapping.items() if len(names) > 1)
        for code_column, mapping in names_by_code.items()
    }
    parent_conflicts = {
        code_column: sorted(code for code, parents in mapping.items() if len(parents) > 1)
        for code_column, mapping in parent_by_child.items()
    }
    conflict_count = sum(len(values) for values in code_name_conflicts.values())
    parent_conflict_count = sum(len(values) for values in parent_conflicts.values())

    return {
        "report_type": "dataful_lgd_hierarchy_profile",
        "input_rows": len(rows),
        "distinct_codes": {code: len(values) for code, values in counts.items()},
        "rows_missing_required_level_fields": invalid_rows,
        "missing_fields_by_level": missing_by_level,
        "duplicate_full_village_keys": len(duplicate_village_keys),
        "codes_with_multiple_names": code_name_conflicts,
        "codes_with_multiple_parent_paths": parent_conflicts,
        "safety": {
            "ready_for_reference_import": (
                invalid_rows == 0
                and conflict_count == 0
                and parent_conflict_count == 0
                and not duplicate_village_keys
            ),
            "database_write_performed": False,
            "identifier_coercion": "none; all codes remain strings",
            "automatic_parent_repair": False,
            "automatic_deduplication": False,
            "warning": (
                "A structurally consistent LGD export still requires source-version, "
                "licence, geography-vintage and application crosswalk review before import."
            ),
        },
    }


def normalize_lgd_rows(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Return the eight canonical fields, retaining every source row and code."""
    return [
        {column: _clean(row.get(column)) for column in REQUIRED_COLUMNS}
        for row in rows
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Dataful LGD CSV export")
    parser.add_argument(
        "--candidate-out",
        type=Path,
        default=Path("data/staging/dataful_lgd_candidate.csv"),
    )
    parser.add_argument(
        "--report-out",
        type=Path,
        default=Path("data/staging/dataful_lgd_profile.json"),
    )
    args = parser.parse_args()

    with args.input.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("Input CSV has no header row")
        missing = sorted(set(REQUIRED_COLUMNS) - set(reader.fieldnames))
        if missing:
            raise ValueError(f"Missing required LGD columns: {', '.join(missing)}")
        rows = list(reader)

    report = profile_lgd_rows(rows)
    normalized = normalize_lgd_rows(rows)
    args.candidate_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.parent.mkdir(parents=True, exist_ok=True)

    with args.candidate_out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(normalized)

    args.report_out.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
