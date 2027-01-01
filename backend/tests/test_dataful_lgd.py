from app.etl.dataful_lgd import normalize_lgd_rows, profile_lgd_rows


def row(**overrides):
    item = {
        "state_code": "09",
        "state_name": "Uttar Pradesh",
        "district_code": "001",
        "district_name": "Example District",
        "sub-district_code": "0001",
        "sub-district_name": "Example Tehsil",
        "village_code": "000001",
        "village_name": "Example Village",
    }
    item.update(overrides)
    return item


def test_lgd_codes_keep_leading_zeroes_and_profile_unique_hierarchy():
    rows = [row()]
    normalized = normalize_lgd_rows(rows)
    report = profile_lgd_rows(rows)

    assert normalized[0]["state_code"] == "09"
    assert normalized[0]["village_code"] == "000001"
    assert report["distinct_codes"]["village_code"] == 1
    assert report["safety"]["ready_for_reference_import"] is True
    assert report["safety"]["database_write_performed"] is False


def test_duplicate_full_village_key_is_reported_not_removed():
    rows = [row(), row()]
    report = profile_lgd_rows(rows)

    assert report["input_rows"] == 2
    assert report["duplicate_full_village_keys"] == 1
    assert report["safety"]["ready_for_reference_import"] is False
    assert len(normalize_lgd_rows(rows)) == 2


def test_conflicting_parent_path_is_flagged():
    rows = [
        row(),
        row(**{"district_code": "002", "district_name": "Other District"}),
    ]
    report = profile_lgd_rows(rows)

    assert report["codes_with_multiple_parent_paths"]["village_code"] == ["000001"]
    assert report["safety"]["ready_for_reference_import"] is False


def test_missing_hierarchy_fields_block_reference_import():
    rows = [row(**{"sub-district_code": "", "sub-district_name": ""})]
    report = profile_lgd_rows(rows)

    assert report["rows_missing_required_level_fields"] == 1
    assert report["missing_fields_by_level"]["sub-district_code"] == 1
    assert report["safety"]["ready_for_reference_import"] is False


def test_empty_export_is_rejected():
    import pytest

    with pytest.raises(ValueError, match="LGD export is empty"):
        profile_lgd_rows([])
