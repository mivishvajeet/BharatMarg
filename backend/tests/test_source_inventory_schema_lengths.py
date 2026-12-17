import json
from pathlib import Path

from app.models import DataSource


def test_source_inventory_refresh_frequency_fits_database_column():
    repo_root = Path(__file__).resolve().parents[2]
    inventory_path = repo_root / "data" / "sources" / "source_inventory.json"
    sources = json.loads(inventory_path.read_text(encoding="utf-8"))
    max_length = DataSource.__table__.columns["refresh_frequency"].type.length

    oversized = [
        (source["source_code"], len(source["refresh_frequency"]))
        for source in sources
        if source.get("refresh_frequency")
        and len(source["refresh_frequency"]) > max_length
    ]

    assert not oversized, (
        f"source_inventory refresh_frequency exceeds VARCHAR({max_length}): "
        f"{oversized}"
    )
