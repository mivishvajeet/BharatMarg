from app.etl.toll_plaza_reconciliation import reconcile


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
