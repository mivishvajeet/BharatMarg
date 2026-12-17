from shapely.geometry import shape

from app.services.geo_utils import geometry_to_geojson

from app.database import SessionLocal
from app.models import AdministrativeBoundary, District


def test_no_synthetic_lgd_codes_on_census_districts():
    db = SessionLocal()
    try:
        pune = db.query(District).filter(District.name_en == "Pune").first()
        assert pune is not None
        assert pune.census_code is not None
        # Must NOT have a synthetic 'D27...' LGD code
        assert pune.lgd_code is None or not pune.lgd_code.startswith("D27")

        # Palghar has official LGD code 675
        palghar = db.query(District).filter(District.name_en == "Palghar").first()
        assert palghar is not None
        assert palghar.lgd_code == "675"
    finally:
        db.close()


def test_all_district_boundaries_are_valid_polygons():
    db = SessionLocal()
    try:
        boundaries = db.query(AdministrativeBoundary).filter(AdministrativeBoundary.entity_type == "district").limit(100).all()
        assert len(boundaries) > 0
        for b in boundaries:
            shp = shape(geometry_to_geojson(b.geom))
            assert shp.is_valid, f"Invalid boundary geometry for entity_id={b.entity_id}"
            assert b.simplified_geom is not None
    finally:
        db.close()
