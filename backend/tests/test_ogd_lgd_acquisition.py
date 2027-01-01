import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from app.etl.ogd_lgd_acquisition import (
    OGDAPIError,
    acquire_lgd_villages,
    build_api_url,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def test_build_url_encodes_key_and_pagination():
    url = build_api_url("resource-123", "secret-key", 200, 100)
    query = parse_qs(urlparse(url).query)

    assert query["api-key"] == ["secret-key"]
    assert query["offset"] == ["200"]
    assert query["limit"] == ["100"]
    assert query["format"] == ["json"]


def test_acquisition_paginates_and_writes_hash_manifest(tmp_path: Path):
    pages = [
        {"total": 3, "records": [{"villageCode": 10}, {"villageCode": 11}]},
        {"total": 3, "records": [{"villageCode": 12}]},
    ]
    requested = []

    def opener(request, timeout):
        requested.append(request.full_url)
        return FakeResponse(pages[len(requested) - 1])

    output = tmp_path / "villages.jsonl"
    metadata = acquire_lgd_villages(
        api_key="do-not-persist-me",
        output_path=output,
        resource_id="resource-123",
        page_size=2,
        opener=opener,
    )

    lines = output.read_text(encoding="utf-8").splitlines()
    sidecar = json.loads(output.with_suffix(".jsonl.metadata.json").read_text())
    assert len(lines) == 3
    assert metadata["records_written"] == 3
    assert metadata["reported_total"] == 3
    assert metadata["sha256"] == sidecar["sha256"]
    assert metadata["api_key_stored"] is False
    assert "do-not-persist-me" not in output.read_text()
    assert "do-not-persist-me" not in json.dumps(sidecar)
    assert len(requested) == 2


def test_empty_response_does_not_publish_snapshot(tmp_path: Path):
    output = tmp_path / "empty.jsonl"

    with pytest.raises(OGDAPIError, match="zero records"):
        acquire_lgd_villages(
            api_key="secret",
            output_path=output,
            opener=lambda request, timeout: FakeResponse({"total": 0, "records": []}),
        )

    assert not output.exists()


def test_partial_response_is_not_published(tmp_path: Path):
    output = tmp_path / "partial.jsonl"

    responses = iter([
        {"total": 3, "records": [{"villageCode": 10}]},
        {"total": 3, "records": []},
    ])

    with pytest.raises(OGDAPIError, match="Partial acquisition"):
        acquire_lgd_villages(
            api_key="secret",
            output_path=output,
            opener=lambda request, timeout: FakeResponse(next(responses)),
        )

    assert not output.exists()


def test_existing_snapshot_is_never_overwritten(tmp_path: Path):
    output = tmp_path / "existing.jsonl"
    output.write_text("keep me\n", encoding="utf-8")

    with pytest.raises(FileExistsError):
        acquire_lgd_villages(
            api_key="secret",
            output_path=output,
            opener=lambda request, timeout: FakeResponse({"total": 1, "records": [{"x": 1}]}),
        )

    assert output.read_text(encoding="utf-8") == "keep me\n"
