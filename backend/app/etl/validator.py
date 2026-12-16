import math
from dataclasses import dataclass
from datetime import time
from typing import Any


# India bounding box (approximate extreme points including A&N and Lakshadweep)
INDIA_LAT_MIN = 6.5
INDIA_LAT_MAX = 37.5
INDIA_LON_MIN = 68.0
INDIA_LON_MAX = 97.6


@dataclass
class ValidationIssue:
    error_code: str
    error_message: str
    severity: str = "error"  # "error" or "warning"


def validate_coordinates(lat: Any, lon: Any) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    try:
        lat_f = float(lat)
        lon_f = float(lon)
    except (TypeError, ValueError):
        return [ValidationIssue("INVALID_COORDINATES", f"Non-numeric coordinates: lat={lat}, lon={lon}")]

    if not (math.isfinite(lat_f) and math.isfinite(lon_f)):
        return [ValidationIssue("INVALID_COORDINATES", f"Non-finite coordinates: lat={lat}, lon={lon}")]

    if not (INDIA_LAT_MIN <= lat_f <= INDIA_LAT_MAX and INDIA_LON_MIN <= lon_f <= INDIA_LON_MAX):
        issues.append(
            ValidationIssue(
                "COORDINATES_OUT_OF_INDIA_BOUNDS",
                f"Coordinates ({lat_f}, {lon_f}) fall outside India bounds",
            )
        )
    return issues


def validate_source_attribution(source_id: Any, external_id: Any) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not source_id:
        issues.append(ValidationIssue("MISSING_SOURCE_ATTRIBUTION", "Record lacks a valid data_source reference"))
    if not external_id or not str(external_id).strip():
        issues.append(ValidationIssue("MISSING_EXTERNAL_ID", "Record lacks an original source identifier"))
    return issues


def validate_stop_sequence(stops: list[dict[str, Any]]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not stops:
        return [ValidationIssue("EMPTY_STOP_LIST", "Route has no ordered stops")]

    seen_seqs: set[int] = set()
    prev_seq = 0
    for idx, stop in enumerate(stops):
        seq = stop.get("stop_sequence")
        if not isinstance(seq, int) or seq <= 0:
            issues.append(ValidationIssue("INVALID_STOP_SEQUENCE", f"Stop at index {idx} has invalid sequence {seq}"))
            continue
        if seq in seen_seqs:
            issues.append(ValidationIssue("DUPLICATE_STOP_SEQUENCE", f"Duplicate stop_sequence {seq}"))
        if seq <= prev_seq:
            issues.append(ValidationIssue("NON_MONOTONIC_STOP_SEQUENCE", f"Stop sequence {seq} not > {prev_seq}"))
        seen_seqs.add(seq)
        prev_seq = seq
    return issues


def validate_timetable_entry(arrival: time | None, departure: time | None) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if arrival is None and departure is None:
        issues.append(ValidationIssue("EMPTY_TIMETABLE_TIMES", "Both arrival_time and departure_time are null"))
    if arrival is not None and departure is not None and departure < arrival:
        issues.append(
            ValidationIssue(
                "INVALID_TIMETABLE_ORDER",
                f"Departure time {departure} is earlier than arrival time {arrival}",
            )
        )
    return issues


def validate_reporting_unit(geographic_level: str, allowed_levels: set[str] | None = None) -> list[ValidationIssue]:
    allowed = allowed_levels or {"national", "state", "division", "district", "subdistrict", "facility"}
    if geographic_level not in allowed:
        return [
            ValidationIssue(
                "INVALID_REPORTING_UNIT",
                f"Geographic level '{geographic_level}' is not in {sorted(allowed)}",
            )
        ]
    return []


def validate_reporting_period(label: str | None) -> list[ValidationIssue]:
    if not label or not label.strip():
        return [ValidationIssue("INCORRECT_REPORTING_PERIOD", "Reporting period label is required")]
    return []


def validate_geographic_consistency(
    district_state_id: int | None,
    declared_state_id: int | None,
) -> list[ValidationIssue]:
    if district_state_id is not None and declared_state_id is not None and district_state_id != declared_state_id:
        return [
            ValidationIssue(
                "INCONSISTENT_GEOGRAPHIC_REFERENCE",
                f"District state_id={district_state_id} does not match declared state_id={declared_state_id}",
            )
        ]
    return []
