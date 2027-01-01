from app.etl.toll_fastag_coverage import build_coverage_report, clean_code


def test_clean_code_treats_placeholders_as_missing():
    assert clean_code(" 1002 ") == "1002"
    assert clean_code("-") == ""
    assert clean_code("N/A") == ""


def test_coverage_report_counts_intersection_and_unmatched_codes():
    master = [
        {"code": "1001", "state": "Haryana"},
        {"code": "1002", "state": "Punjab"},
        {"code": "1002", "state": "Punjab"},
        {"code": "-", "state": "Goa"},
    ]
    activity = [
        {"plaza_id": "1001", "state": "Haryana"},
        {"plaza_id": "1003", "state": "Delhi"},
        {"plaza_id": "", "state": "Delhi"},
    ]

    report = build_coverage_report(
        master,
        activity,
        master_code_column="code",
        activity_code_column="plaza_id",
    )

    assert report["master"]["rows"] == 4
    assert report["master"]["distinct_codes"] == 2
    assert report["master"]["duplicate_code_rows"] == 1
    assert report["master"]["rows_missing_code"] == 1
    assert report["activity"]["distinct_codes"] == 2
    assert report["activity"]["rows_missing_code"] == 1
    assert report["coverage"]["master_codes_with_activity"] == 1
    assert report["coverage"]["master_codes_without_activity_list"] == ["1002"]
    assert report["coverage"]["activity_codes_absent_from_master_list"] == ["1003"]
    assert report["coverage"]["master_code_activity_coverage_pct"] == 50.0
    assert report["safety"]["ready_for_production_import"] is False


def test_coverage_report_handles_empty_inputs():
    report = build_coverage_report(
        [], [],
        master_code_column="code",
        activity_code_column="plaza_id",
    )
    assert report["coverage"]["master_code_activity_coverage_pct"] is None
    assert report["coverage"]["activity_code_master_coverage_pct"] is None


def test_identifier_namespace_is_explicit_and_not_inferred():
    report = build_coverage_report(
        [{"code": "abc"}],
        [{"id": "abc"}],
        master_code_column="code",
        activity_code_column="id",
        identifier_namespace="NPCI toll_plaza_id (unverified crosswalk)",
    )
    assert report["identifier_namespace"].startswith("NPCI")
    assert report["safety"]["ready_for_production_import"] is False
