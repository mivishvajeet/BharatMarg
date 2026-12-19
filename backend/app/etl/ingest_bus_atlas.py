"""Idempotent ETL to ingest all 68 Indian government bus organizations and 3-year MoRTH
SRTU fleet statistics (FY 2019-20, FY 2020-21, FY 2021-22) into BharatMarg DB.
"""

import csv
from datetime import date
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models import (
    DataSource, Operator, OperatorStatistic, ReportingPeriod, State, TransportMode,
)


def ingest_bus_atlas(db: Session) -> dict:
    sources_dir = Path(settings.DATA_DIR) / "sources"
    orgs_csv = sources_dir / "bus_organizations_india.csv"
    srtu_csv = sources_dir / "bus_morth_srtu_fleet_2019_2022.csv"

    bus_mode = db.query(TransportMode).filter(TransportMode.code == "bus").first()
    if not bus_mode:
        raise RuntimeError("TransportMode 'bus' not seeded")

    # 1. Upsert MoRTH DataSource
    src = db.query(DataSource).filter(DataSource.source_code == "MORTH_SRTU_REVIEW_2019_22").first()
    if not src:
        src = DataSource(
            source_code="MORTH_SRTU_REVIEW_2019_22",
            dataset_name="Review of the Performance of State Road Transport Undertakings (2019-20 to 2021-22)",
            publisher="Ministry of Road Transport and Highways (Transport Research Wing)",
            official_url="https://morth.gov.in/",
            geographic_coverage="All India (58 reporting SRTUs across States/UTs)",
            reporting_period="FY 2019-20 to FY 2021-22",
            data_format="PDF (151 pages)",
            reuse_terms="Government of India public statistical publication",
            attribution_text="Ministry of Road Transport and Highways (MoRTH), Government of India",
            refresh_frequency="Annual",
            last_retrieval_date=date(2026, 12, 19),
            last_verification_date=date(2026, 12, 19),
            known_limitations="Covers 58 reporting SRTUs out of 69. Several states (Chhattisgarh, Jharkhand, Madhya Pradesh in 2022, Manipur, Ladakh, Lakshadweep, DNHDD) reported NIL or did not report.",
            original_source_id="morth_srtu_review_2019_22_pdf",
            import_status="completed",
        )
        db.add(src)
        db.flush()

    # 2. Upsert ReportingPeriods for FY 2019-20, 2020-21, 2021-22
    period_defs = [
        ("FY 2019-20", date(2019, 4, 1), date(2020, 3, 31), "2019-20"),
        ("FY 2020-21", date(2020, 4, 1), date(2021, 3, 31), "2020-21"),
        ("FY 2021-22", date(2021, 4, 1), date(2022, 3, 31), "2021-22"),
    ]
    period_map: dict[str, ReportingPeriod] = {}
    for label, s_dt, e_dt, fy in period_defs:
        rp = db.query(ReportingPeriod).filter(ReportingPeriod.label == label).first()
        if not rp:
            rp = ReportingPeriod(label=label, start_date=s_dt, end_date=e_dt, fiscal_year=fy)
            db.add(rp)
            db.flush()
        period_map[fy] = rp

    # Map states by lowercase name (handle Delhi / NCT alias cleanly)
    states = db.query(State).all()
    state_lookup: dict[str, State] = {s.name_en.lower(): s for s in states}
    for s in states:
        nl = s.name_en.lower()
        if "delhi" in nl:
            state_lookup["delhi"] = s
        if "jammu" in nl:
            state_lookup["jammu and kashmir"] = s
        if "andaman" in nl:
            state_lookup["andaman and nicobar islands"] = s
        if "dadra" in nl:
            state_lookup["dadra and nagar haveli and daman and diu"] = s

    # 3. Upsert all 68 government bus organizations
    op_new = 0
    op_updated = 0
    op_map: dict[str, Operator] = {}
    with orgs_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            code = row["code"].strip()
            st = state_lookup.get(row["state_ut"].strip().lower())
            existing = db.query(Operator).filter(Operator.code == code).first()
            if existing:
                # Preserve MSRTC's richer existing name/source if already present
                if not existing.official_url and row["official_url"]:
                    existing.official_url = row["official_url"]
                if not existing.state_id and st:
                    existing.state_id = st.id
                op_map[code] = existing
                op_updated += 1
            else:
                op = Operator(
                    code=code,
                    name_en=row["name"].strip(),
                    mode_id=bus_mode.id,
                    operator_type=row["ownership_category"].strip(),
                    state_id=st.id if st else None,
                    official_url=row["official_url"].strip() or None,
                    reporting_level="state",
                    source_id=src.id,
                )
                db.add(op)
                db.flush()
                op_map[code] = op
                op_new += 1

    # 4. Upsert 3-year MoRTH OperatorStatistic rows (58 x 3 = 174)
    stat_new = 0
    stat_updated = 0
    with srtu_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            code = row["code"].strip()
            op = op_map.get(code) or db.query(Operator).filter(Operator.code == code).first()
            if not op:
                continue
            for fy, h_col, o_col, u_col in [
                ("2019-20", "fleet_held_2019_20", "fleet_operated_2019_20", "utilization_pct_2019_20"),
                ("2020-21", "fleet_held_2020_21", "fleet_operated_2020_21", "utilization_pct_2020_21"),
                ("2021-22", "fleet_held_2021_22", "fleet_operated_2021_22", "utilization_pct_2021_22"),
            ]:
                rp = period_map[fy]
                held = int(float(row[h_col]))
                operated = int(float(row[o_col]))
                util = float(row[u_col])
                note = f"Fleet held: {held:,}; Operated: {operated:,}; Utilization: {util:.2f}% (MoRTH Annexure I p.90)"
                existing_stat = (
                    db.query(OperatorStatistic)
                    .filter(
                        OperatorStatistic.operator_id == op.id,
                        OperatorStatistic.reporting_period_id == rp.id,
                        OperatorStatistic.geographic_level == "operator",
                        OperatorStatistic.geographic_entity_id == op.id,
                    )
                    .first()
                )
                if existing_stat:
                    existing_stat.fleet_size = held
                    existing_stat.notes = note
                    stat_updated += 1
                else:
                    st_row = OperatorStatistic(
                        operator_id=op.id,
                        reporting_period_id=rp.id,
                        geographic_level="operator",
                        geographic_entity_id=op.id,
                        fleet_size=held,
                        notes=note,
                        source_id=src.id,
                        last_verified_at=date(2026, 12, 19),
                    )
                    db.add(st_row)
                    stat_new += 1

    db.commit()
    return {
        "operators_new": op_new,
        "operators_updated": op_updated,
        "stats_new": stat_new,
        "stats_updated": stat_updated,
        "total_bus_operators_in_db": db.query(Operator).filter(Operator.mode_id == bus_mode.id).count(),
        "total_operator_stats_in_db": db.query(OperatorStatistic).count(),
    }


if __name__ == "__main__":
    session = SessionLocal()
    try:
        print(ingest_bus_atlas(session))
    finally:
        session.close()
