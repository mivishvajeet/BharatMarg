import json
from datetime import date
from pathlib import Path
from sqlalchemy.orm import Session

from app.config import settings
from app.models import DataSource, FacilityType, ReportingPeriod, TransportMode


TRANSPORT_MODES = [
    {"code": "bus", "name_en": "Bus", "name_mr": "बस", "description": "SRTU, state, municipal, city & rural bus services", "display_order": 1},
    {"code": "rail", "name_en": "Rail", "name_mr": "रेल्वे", "description": "Indian Railways zones, divisions, stations & halts", "display_order": 2},
    {"code": "metro", "name_en": "Metro", "name_mr": "मेट्रो", "description": "Operational urban metro rail networks", "display_order": 3},
    {"code": "air", "name_en": "Air", "name_mr": "विमानसेवा", "description": "Operational domestic and international airports", "display_order": 4},
    {"code": "water", "name_en": "Water", "name_mr": "जलमार्ग", "description": "Inland waterways, ferries, jetties & maritime terminals", "display_order": 5},
]

FACILITY_TYPES = [
    ("bus", "bus_terminal", "Bus Terminal / CBS", "बस स्थानक", "terminal"),
    ("bus", "bus_depot", "Bus Depot", "बस आगार", "terminal"),
    ("bus", "bus_stand", "Bus Stand", "बस स्टँड", "station"),
    ("bus", "village_stop", "Documented Village Boarding Point", "गाव बस थांबा", "stop"),
    ("rail", "rail_junction", "Railway Junction", "रेल्वे जंक्शन", "hub"),
    ("rail", "rail_station", "Railway Station", "रेल्वे स्थानक", "station"),
    ("rail", "rail_halt", "Railway Halt", "रेल्वे हॉल्ट", "halt"),
    ("metro", "metro_interchange", "Metro Interchange Station", "मेट्रो इंटरचेंज स्थानक", "hub"),
    ("metro", "metro_station", "Metro Station", "मेट्रो स्थानक", "station"),
    ("air", "international_airport", "International Airport", "आंतरराष्ट्रीय विमानतळ", "airport"),
    ("air", "domestic_airport", "Domestic Airport", "देशांतर्गत विमानतळ", "airport"),
    ("water", "ferry_terminal", "Ferry Terminal / Port", "फेरी टर्मिनल / बंदर", "terminal"),
    ("water", "passenger_jetty", "Passenger Jetty / River Crossing", "प्रवासी धक्का", "jetty"),
]

REPORTING_PERIODS = [
    {"label": "FY 2023-24", "start_date": date(2023, 4, 1), "end_date": date(2024, 3, 31), "fiscal_year": "2023-24"},
    {"label": "2024-2025", "start_date": date(2024, 1, 1), "end_date": date(2025, 12, 31), "fiscal_year": "2024-25"},
    {"label": "2024", "start_date": date(2024, 1, 1), "end_date": date(2024, 12, 31), "fiscal_year": "2024"},
    {"label": "Census 2011", "start_date": date(2011, 1, 1), "end_date": date(2011, 12, 31), "fiscal_year": "2011"},
]


def _parse_date(val: str | None) -> date | None:
    if not val:
        return None
    return date.fromisoformat(val)


def seed_reference_data(db: Session) -> dict[str, int]:
    # 1. Transport modes
    mode_map: dict[str, TransportMode] = {}
    for item in TRANSPORT_MODES:
        m = db.query(TransportMode).filter(TransportMode.code == item["code"]).first()
        if not m:
            m = TransportMode(**item)
            db.add(m)
            db.flush()
        mode_map[item["code"]] = m

    # 2. Facility types
    ft_count = 0
    for mode_code, code, name_en, name_mr, category in FACILITY_TYPES:
        mode = mode_map[mode_code]
        ft = (
            db.query(FacilityType)
            .filter(FacilityType.mode_id == mode.id, FacilityType.code == code)
            .first()
        )
        if not ft:
            ft = FacilityType(mode_id=mode.id, code=code, name_en=name_en, name_mr=name_mr, category=category)
            db.add(ft)
            ft_count += 1

    # 3. Reporting periods
    for rp in REPORTING_PERIODS:
        existing_rp = db.query(ReportingPeriod).filter(ReportingPeriod.label == rp["label"]).first()
        if not existing_rp:
            db.add(ReportingPeriod(**rp))

    # 4. Data sources from source_inventory.json
    inv_path = Path(settings.DATA_DIR) / "sources" / "source_inventory.json"
    sources_data = json.loads(inv_path.read_text(encoding="utf-8"))
    for src in sources_data:
        existing = db.query(DataSource).filter(DataSource.source_code == src["source_code"]).first()
        payload = {
            "source_code": src["source_code"],
            "dataset_name": src["dataset_name"],
            "publisher": src["publisher"],
            "official_url": src["official_url"],
            "geographic_coverage": src["geographic_coverage"],
            "reporting_period": src.get("reporting_period"),
            "data_format": src["data_format"],
            "reuse_terms": src["reuse_terms"],
            "attribution_text": src["attribution_text"],
            "refresh_frequency": src.get("refresh_frequency"),
            "last_retrieval_date": _parse_date(src.get("last_retrieval_date")),
            "last_verification_date": _parse_date(src.get("last_verification_date")),
            "known_limitations": src.get("known_limitations"),
            "original_source_id": src.get("original_source_id"),
            "import_status": src.get("import_status", "pending"),
        }
        if not existing:
            db.add(DataSource(**payload))
        else:
            for k, v in payload.items():
                setattr(existing, k, v)

    db.commit()
    return {
        "modes": len(mode_map),
        "sources": len(sources_data),
        "new_facility_types": ft_count,
    }
