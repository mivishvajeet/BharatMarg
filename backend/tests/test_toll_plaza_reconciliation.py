from app.etl.toll_plaza_reconciliation import latest_dataful_snapshot, reconcile


def test_reconcile_matches_by_code_before_name():
    ihmcl = [
        {"serial_number": "1", "netc_plaza_code": " 1002 ", "raw_text": "Old name", "state": "Haryana"},
    ]
    dataful = [
        {"toll_plaza_code": "1002", "toll_plaza_name": "New name", "state": "Haryana", "latitude": "28.4", "longitude": "77.1"},
    ]
    rows, report = reconcile(ihmcl, dataful)
    assert rows[0]["match_status"] == "matched"
    assert rows[0]["match_method"] == "exact_code"
    assert rows[0]["candidate_latitude"] == "28.4"
    assert rows[0]["coordinate_status"] == "candidate_only_not_validated"
    assert report["ready_for_production_import"] is False


def test_duplicate_code_is_ambiguous_and_does_not_select_coordinates():
    ihmcl = [{"serial_number": "1", "netc_plaza_code": "1002", "raw_text": "Alpha", "state": "Haryana"}]
    dataful = [
        {"toll_plaza_code": "1002", "toll_plaza_name": "Alpha", "state": "Haryana", "latitude": "28.4", "longitude": "77.1"},
        {"toll_plaza_code": "1002", "toll_plaza_name": "Alpha East", "state": "Haryana", "latitude": "28.5", "longitude": "77.2"},
    ]
    rows, report = reconcile(ihmcl, dataful)
    assert rows[0]["match_status"] == "ambiguous"
    assert rows[0]["candidate_count"] == 2
    assert rows[0]["candidate_latitude"] == ""
    assert "1002" in report["duplicate_dataful_codes"]


def test_exact_name_and_state_fallback_and_name_only_review():
    ihmcl = [
        {"serial_number": "1", "netc_plaza_code": "", "plaza_name": "Alpha Toll Plaza", "state": "Haryana"},
        {"serial_number": "2", "netc_plaza_code": "", "plaza_name": "Beta Toll Plaza", "state": "Haryana"},
    ]
    dataful = [
        {"toll_plaza_code": "2001", "toll_plaza_name": "Alpha Toll Plaza", "state": "Haryana"},
        {"toll_plaza_code": "2002", "toll_plaza_name": "Beta Toll Plaza", "state": "Punjab"},
    ]
    rows, report = reconcile(ihmcl, dataful)
    assert rows[0]["match_status"] == "matched"
    assert rows[0]["match_method"] == "exact_name_and_state"
    assert rows[1]["match_status"] == "ambiguous"
    assert rows[1]["match_method"] == "name_only_review"
    assert report["matched"] == 1
    assert report["ambiguous"] == 1


def test_unmatched_when_no_exact_candidate_exists():
    rows, report = reconcile(
        [{"serial_number": "1", "netc_plaza_code": "9999", "plaza_name": "Missing", "state": "Goa"}],
        [{"toll_plaza_code": "1001", "toll_plaza_name": "Other", "state": "Goa"}],
    )
    assert rows[0]["match_status"] == "unmatched"
    assert report["unmatched"] == 1



def test_latest_dataful_snapshot_excludes_older_and_undated_rows():
    rows = [
        {"data_as_on": "14-12-2026", "toll_plaza_code": "1001"},
        {"data_as_on": "28-12-2026", "toll_plaza_code": "1001"},
        {"data_as_on": "28-12-2026", "toll_plaza_code": "1002"},
        {"data_as_on": "", "toll_plaza_code": "9999"},
    ]
    latest, report = latest_dataful_snapshot(rows)
    assert [row["toll_plaza_code"] for row in latest] == ["1001", "1002"]
    assert report["selected_data_as_on"] == "2026-12-28"
    assert report["all_dataful_rows"] == 4
    assert report["latest_snapshot_rows"] == 2
    assert report["excluded_older_snapshot_rows"] == 1
    assert report["excluded_missing_or_invalid_date_rows"] == 1


def test_latest_dataful_snapshot_supports_iso_dates():
    latest, report = latest_dataful_snapshot([
        {"data_as_on": "2026-12-14", "toll_plaza_code": "1001"},
        {"data_as_on": "2026-12-28", "toll_plaza_code": "1002"},
    ])
    assert len(latest) == 1
    assert latest[0]["toll_plaza_code"] == "1002"
    assert report["selected_data_as_on"] == "2026-12-28"


def test_latest_dataful_snapshot_fails_closed_when_dates_are_unparseable():
    latest, report = latest_dataful_snapshot([
        {"data_as_on": "", "toll_plaza_code": "1001"},
        {"data_as_on": "not-a-date", "toll_plaza_code": "1002"},
    ])
    assert latest == []
    assert report["snapshot_filter_status"] == "no_parseable_dates"
    assert report["excluded_missing_or_invalid_date_rows"] == 2
