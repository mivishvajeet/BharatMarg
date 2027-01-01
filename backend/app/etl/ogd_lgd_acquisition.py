"""Acquire the official OGD India LGD villages API into immutable JSONL staging.

Requires a data.gov.in API key supplied through OGD_API_KEY. The key is sent only
in request URLs and is never written to output, logs, or metadata. This utility
does not import data into BharatMarg's application database.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

DEFAULT_RESOURCE_ID = "c967fe8f-69c4-42df-8afc-8a2c98057437"
API_BASE = "https://api.data.gov.in/resource"
USER_AGENT = "BharatMarg-LGD-acquisition/1.0"


class OGDAPIError(RuntimeError):
    """Raised when the OGD API response cannot be safely consumed."""


def build_api_url(resource_id: str, api_key: str, offset: int, limit: int) -> str:
    if not resource_id.strip() or not api_key.strip():
        raise ValueError("resource_id and api_key are required")
    if offset < 0 or limit < 1:
        raise ValueError("offset must be >= 0 and limit must be >= 1")
    query = urlencode(
        {"api-key": api_key, "format": "json", "offset": offset, "limit": limit}
    )
    return f"{API_BASE}/{resource_id}?{query}"


def _read_page(
    resource_id: str,
    api_key: str,
    offset: int,
    limit: int,
    opener: Callable[..., Any],
    timeout: int,
) -> dict[str, Any]:
    url = build_api_url(resource_id, api_key, offset, limit)
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with opener(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise OGDAPIError(
            f"OGD API returned HTTP {exc.code}; check API key, resource ID and quota"
        ) from None
    except URLError as exc:
        raise OGDAPIError(f"OGD API request failed: {exc.reason}") from None
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise OGDAPIError(f"OGD API returned invalid JSON: {type(exc).__name__}") from None

    if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
        message = payload.get("message") if isinstance(payload, dict) else None
        safe_message = str(message or "response has no records array")[:240]
        raise OGDAPIError(f"Unexpected OGD API response: {safe_message}")
    return payload


def acquire_lgd_villages(
    *,
    api_key: str,
    output_path: Path,
    resource_id: str = DEFAULT_RESOURCE_ID,
    page_size: int = 1000,
    timeout: int = 60,
    opener: Callable[..., Any] = urlopen,
) -> dict[str, Any]:
    """Fetch all available records into JSONL and return a hash-backed manifest."""
    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing snapshot: {output_path}")
    if page_size < 1:
        raise ValueError("page_size must be at least 1")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{output_path.name}.", suffix=".partial", dir=output_path.parent
    )
    temporary_path = Path(temporary_name)
    digest = hashlib.sha256()
    rows_written = 0
    reported_total: int | None = None
    try:
        with os.fdopen(fd, "wb") as handle:
            offset = 0
            while True:
                page = _read_page(
                    resource_id, api_key, offset, page_size, opener, timeout
                )
                records = page["records"]
                if reported_total is None and page.get("total") is not None:
                    try:
                        reported_total = int(page["total"])
                    except (TypeError, ValueError):
                        raise OGDAPIError("OGD API returned a non-numeric total") from None
                if not records:
                    break
                for record in records:
                    if not isinstance(record, dict):
                        raise OGDAPIError("OGD API records must be JSON objects")
                    line = (
                        json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
                    ).encode("utf-8")
                    handle.write(line)
                    digest.update(line)
                    rows_written += 1
                offset += len(records)
                if reported_total is not None:
                    if offset >= reported_total:
                        break
                elif len(records) < page_size:
                    break
                if len(records) > page_size:
                    raise OGDAPIError("OGD API returned more records than requested")
            handle.flush()
            os.fsync(handle.fileno())

        if rows_written == 0:
            raise OGDAPIError("OGD API returned zero records; no snapshot was published")
        if reported_total is not None and rows_written != reported_total:
            raise OGDAPIError(
                f"Partial acquisition: received {rows_written} of {reported_total} records"
            )
        os.replace(temporary_path, output_path)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise

    metadata = {
        "source": "Open Government Data Platform India",
        "publisher": "Ministry of Panchayati Raj",
        "resource_id": resource_id,
        "source_url": f"{API_BASE}/{resource_id}",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "format": "jsonl",
        "records_written": rows_written,
        "reported_total": reported_total,
        "sha256": digest.hexdigest(),
        "output_file": output_path.name,
        "api_key_stored": False,
        "database_import_performed": False,
        "source_updated_at": "2026-12-29",
        "caveat": (
            "Review the resource schema, licence, source vintage and hierarchy "
            "consistency before any application import."
        ),
    }
    metadata_path = output_path.with_suffix(output_path.suffix + ".metadata.json")
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("../data/staging/lgd_villages_ogd_2026-12-29.jsonl"),
    )
    parser.add_argument("--resource-id", default=DEFAULT_RESOURCE_ID)
    parser.add_argument("--page-size", type=int, default=1000)
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()

    api_key = os.environ.get("OGD_API_KEY", "").strip()
    if not api_key:
        parser.error("Set OGD_API_KEY in the environment; never pass the key as a CLI argument")
    try:
        metadata = acquire_lgd_villages(
            api_key=api_key,
            output_path=args.output,
            resource_id=args.resource_id,
            page_size=args.page_size,
            timeout=args.timeout,
        )
    except (OGDAPIError, OSError, ValueError) as exc:
        print(f"LGD acquisition failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
