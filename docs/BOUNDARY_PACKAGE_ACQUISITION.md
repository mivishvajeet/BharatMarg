# SoI/NWIC boundary package acquisition

The state-wise GeoJSON package URLs are maintained in `data/sources/soi_village_boundary_packages.json`.
The downloader is deliberately a **staging tool**: it does not extract untrusted archives, write to PostGIS, reconcile entities, or claim that a package contains complete village polygons.

## Requirements

- Python 3.11+
- Network access to `nwdp.nwic.gov.in`
- Sufficient disk space for the selected ZIP packages (start with one state)

## Run

From the repository root:

```bash
# Test one small package first
python scripts/download_admin_boundaries.py --only delhi

# Download a few states/UTs
python scripts/download_admin_boundaries.py --only goa --only chandigarh --only puducherry

# Attempt all 36 packages (allow substantial disk space and time)
python scripts/download_admin_boundaries.py --workers 2
```

The script retries transient failures, resumes partial downloads when the server supports HTTP Range, verifies ZIP CRCs, calculates SHA-256, and writes `acquisition-report.json`. Existing valid archives are reused. Downloads remain under `data/staging/soi-village-boundaries/`; this directory must stay out of Git.

## What the report proves—and does not prove

A successful result proves only that the response was a readable ZIP archive and passed its internal CRC check. It also records archive members, byte size and SHA-256. It does **not** prove that the archive contains village polygons, that every expected feature is present, that geometry is valid, that IDs map to current LGD codes, or that the data may be redistributed.

## Next validation gates

1. Confirm the archive's source metadata, edition, licence and attribution.
2. Inventory every layer, feature count, CRS and field schema (use GDAL/OGR where available).
3. Check geometry types, null/empty/invalid geometries, coordinate bounds and duplicate source IDs.
4. Reconcile source identifiers and parent hierarchy against a dated LGD snapshot.
5. Publish a per-state report of matched, unmatched, ambiguous and rejected features.
6. Only then stage and promote geometry to PostGIS. Never synthesize polygons from village points.

If NWIC returns an HTML access-denied page or the host cannot be resolved, the script records a failure and preserves any partial download for retry. The NIC Bharatmaps ArcGIS service is catalogued as an alternate discovery path, but its query access, pagination, completeness and reuse terms still need independent verification before it is used as a bulk source.
