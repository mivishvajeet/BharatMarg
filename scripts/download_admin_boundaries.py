#!/usr/bin/env python3
"""Download and perform safe archive-level checks on SoI/NWIC state-wise packages.

Uses only the Python standard library. Downloads are staged locally and never
imported into the application database.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import random
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "data" / "sources" / "soi_village_boundary_packages.json"
USER_AGENT = "BharatMarg-data-acquisition/1.0 (+https://github.com/mivishvajeet/BharatMarg)"
CHUNK_SIZE = 1024 * 1024


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_one(item: dict, output_dir: Path, timeout: int, retries: int) -> dict:
    slug = item["slug"]
    final_path = output_dir / f'{slug}.zip'
    partial_path = output_dir / f'{slug}.zip.part'
    if final_path.exists():
        try:
            with zipfile.ZipFile(final_path) as archive:
                bad_member = archive.testzip()
                if bad_member is None:
                    return inspect_archive(item, final_path, "already_present")
        except (OSError, zipfile.BadZipFile):
            pass
        final_path.unlink()

    last_error = None
    for attempt in range(retries + 1):
        offset = partial_path.stat().st_size if partial_path.exists() else 0
        headers = {"User-Agent": USER_AGENT, "Accept": "application/zip,application/octet-stream,*/*"}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        request = Request(item["url"], headers=headers)
        try:
            with urlopen(request, timeout=timeout) as response:
                status = getattr(response, "status", response.getcode())
                append_mode = offset > 0 and status == 206
                if offset and not append_mode:
                    offset = 0
                mode = "ab" if append_mode else "wb"
                with partial_path.open(mode) as target:
                    while True:
                        chunk = response.read(CHUNK_SIZE)
                        if not chunk:
                            break
                        target.write(chunk)
            if not zipfile.is_zipfile(partial_path):
                raise ValueError("Response is not a ZIP archive (possible portal HTML/error response)")
            with zipfile.ZipFile(partial_path) as archive:
                bad_member = archive.testzip()
                if bad_member:
                    raise ValueError(f"ZIP CRC check failed for member: {bad_member}")
                members = archive.namelist()
            os.replace(partial_path, final_path)
            return inspect_archive(item, final_path, "downloaded", members)
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, zipfile.BadZipFile) as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < retries:
                time.sleep(min(30, (2 ** attempt) + random.random()))
    return {
        "slug": slug, "name": item["name"], "status": "failed",
        "url": item["url"], "error": last_error,
        "partial_file": str(partial_path) if partial_path.exists() else None,
    }


def inspect_archive(item: dict, path: Path, status: str, members: list[str] | None = None) -> dict:
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        bad_member = archive.testzip()
        names = [info.filename for info in infos]
    suffixes = {Path(name).suffix.lower() for name in names if not name.endswith("/")}
    return {
        "slug": item["slug"], "name": item["name"], "status": status,
        "path": str(path), "bytes": path.stat().st_size,
        "sha256": sha256_file(path), "zip_members": len(infos),
        "zip_crc_check": "passed" if bad_member is None else f"failed: {bad_member}",
        "geojson_files": [n for n in names if Path(n).suffix.lower() in {".geojson", ".json"}],
        "shapefile_components_present": ".shp" in suffixes,
        "other_formats": sorted(suffixes - {".geojson", ".json", ".shp", ".shx", ".dbf", ".prj", ".cpg"}),
        "source_url": item["url"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "staging" / "soi-village-boundaries")
    parser.add_argument("--only", action="append", default=[], help="State/UT slug; repeat to select multiple")
    parser.add_argument("--workers", type=int, default=2, help="Concurrent downloads (default: 2)")
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--retries", type=int, default=3)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    packages = manifest["packages"]
    if args.only:
        wanted = set(args.only)
        packages = [p for p in packages if p["slug"] in wanted]
        unknown = wanted - {p["slug"] for p in packages}
        if unknown:
            parser.error("Unknown slug(s): " + ", ".join(sorted(unknown)))
    if not packages:
        parser.error("No packages selected")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(download_one, item, args.output_dir, args.timeout, args.retries) for item in packages]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            print(f'{result["status"]:>16}  {result["slug"]}', flush=True)

    results.sort(key=lambda r: r["slug"])
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_catalog": manifest.get("catalog_url"),
        "selected_packages": len(packages),
        "downloaded_or_present": sum(r["status"] in {"downloaded", "already_present"} for r in results),
        "failed": sum(r["status"] == "failed" for r in results),
        "results": results,
        "warning": "Archive integrity is not boundary validation. Inspect CRS, schema, feature counts, geometry validity, IDs, coverage and reuse terms before import.",
    }
    report_path = args.output_dir / "acquisition-report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"\nReport: {report_path}")
    print(f'Complete: {report["downloaded_or_present"]}/{len(packages)}; failed: {report["failed"]}')
    return 1 if report["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
