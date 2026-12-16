from datetime import date, time
import uuid

from app.database import SessionLocal
from app.models import (
    DataSource,
    Facility,
    Operator,
    OrderedStop,
    Route,
    Service,
    ServiceCalendar,
    ServiceDirection,
    Timetable,
    TransportMode,
)
from app.services.same_day_return import evaluate_same_day_return


def _create_test_service(
    db,
    out_dep: time | None,
    out_arr: time | None,
    ret_trips: list[tuple[time, time]],
    sunday: bool = True,
    start_date: date | None = None,
    end_date: date | None = None,
):
    uid = uuid.uuid4().hex[:8]
    mode = db.query(TransportMode).filter(TransportMode.code == "bus").first()
    op = db.query(Operator).filter(Operator.code == "MSRTC").first()
    src = db.query(DataSource).filter(DataSource.source_code == "MSRTC_OFFICIAL").first()
    facs = db.query(Facility).filter(Facility.mode_id == mode.id).limit(2).all()
    f_orig, f_dest = facs[0], facs[1]

    svc = Service(
        operator_id=op.id,
        mode_id=mode.id,
        external_service_id=f"TEST-SVC-{uid}",
        service_code=f"T-{uid}",
        name_en=f"Test Service {uid}",
        source_id=src.id,
    )
    db.add(svc)
    db.flush()

    cal = ServiceCalendar(
        service_id=svc.id,
        monday=True, tuesday=True, wednesday=True, thursday=True,
        friday=True, saturday=True, sunday=sunday,
        start_date=start_date, end_date=end_date,
        source_id=src.id,
    )
    db.add(cal)
    db.flush()

    d_out = ServiceDirection(service_id=svc.id, direction_code="outbound", headsign_en=f_dest.name_en)
    d_in = ServiceDirection(service_id=svc.id, direction_code="inbound", headsign_en=f_orig.name_en)
    db.add_all([d_out, d_in])
    db.flush()

    r_out = Route(service_direction_id=d_out.id, external_route_id=f"RO-{uid}", name_en="Out", evidence_type="stops_only", source_id=src.id)
    r_in = Route(service_direction_id=d_in.id, external_route_id=f"RI-{uid}", name_en="In", evidence_type="stops_only", source_id=src.id)
    db.add_all([r_out, r_in])
    db.flush()

    os1 = OrderedStop(route_id=r_out.id, facility_id=f_orig.id, stop_sequence=1, stop_name_en=f_orig.name_en, source_id=src.id)
    os2 = OrderedStop(route_id=r_out.id, facility_id=f_dest.id, stop_sequence=2, stop_name_en=f_dest.name_en, source_id=src.id)
    is1 = OrderedStop(route_id=r_in.id, facility_id=f_dest.id, stop_sequence=1, stop_name_en=f_dest.name_en, source_id=src.id)
    is2 = OrderedStop(route_id=r_in.id, facility_id=f_orig.id, stop_sequence=2, stop_name_en=f_orig.name_en, source_id=src.id)
    db.add_all([os1, os2, is1, is2])
    db.flush()

    if out_dep and out_arr:
        db.add(Timetable(service_direction_id=d_out.id, trip_code=f"O-{uid}", calendar_id=cal.id, stop_id=os1.id, arrival_time=out_dep, departure_time=out_dep, source_id=src.id))
        db.add(Timetable(service_direction_id=d_out.id, trip_code=f"O-{uid}", calendar_id=cal.id, stop_id=os2.id, arrival_time=out_arr, departure_time=out_arr, source_id=src.id))

    for idx, (r_dep, r_arr) in enumerate(ret_trips):
        tcode = f"R{idx}-{uid}"
        db.add(Timetable(service_direction_id=d_in.id, trip_code=tcode, calendar_id=cal.id, stop_id=is1.id, arrival_time=r_dep, departure_time=r_dep, source_id=src.id))
        db.add(Timetable(service_direction_id=d_in.id, trip_code=tcode, calendar_id=cal.id, stop_id=is2.id, arrival_time=r_arr, departure_time=r_arr, source_id=src.id))

    db.flush()
    return svc.id, f_orig.id


def test_overnight_journey_not_same_day_return():
    db = SessionLocal()
    try:
        svc_id, orig_id = _create_test_service(db, time(22, 0), time(5, 30), [(time(18, 0), time(23, 0))])
        res = evaluate_same_day_return(db, [orig_id])
        match = next(r for r in res if r.get("service_id") == svc_id)
        assert match["verifiable"] is True
        assert match["same_day_return_possible"] is False
        assert match.get("is_overnight") is True
    finally:
        db.rollback()
        db.close()


def test_weekday_and_seasonal_restrictions():
    db = SessionLocal()
    try:
        svc_id, orig_id = _create_test_service(
            db, time(8, 0), time(10, 0), [(time(16, 0), time(18, 0))],
            sunday=False, start_date=date(2026, 6, 1), end_date=date(2026, 9, 30),
        )
        # Sunday in season -> blocked by weekday
        sunday_res = evaluate_same_day_return(db, [orig_id], travel_date=date(2026, 7, 5))
        m_sun = next(r for r in sunday_res if r.get("service_id") == svc_id)
        assert m_sun["same_day_return_possible"] is False
        assert "Sunday" in m_sun["message"]

        # Monday out of season -> blocked by seasonal calendar
        winter_res = evaluate_same_day_return(db, [orig_id], travel_date=date(2026, 12, 14))
        m_win = next(r for r in winter_res if r.get("service_id") == svc_id)
        assert m_win["same_day_return_possible"] is False
        assert "ended" in m_win["message"]
    finally:
        db.rollback()
        db.close()


def test_multiple_return_trips_and_turnaround_buffer():
    db = SessionLocal()
    try:
        # Outbound arrives 10:00. Return 1 is 10:05 (too tight for 15m turnaround), Return 2 is 15:30 (valid).
        svc_id, orig_id = _create_test_service(
            db, time(8, 0), time(10, 0),
            [(time(10, 5), time(12, 5)), (time(15, 30), time(17, 30))],
        )
        res = evaluate_same_day_return(db, [orig_id], min_turnaround_minutes=15)
        match = next(r for r in res if r.get("service_id") == svc_id)
        assert match["same_day_return_possible"] is True
        assert match["return_departure"] == "15:30"
        assert match["valid_return_options"] == 1
    finally:
        db.rollback()
        db.close()


def test_missing_timetable_never_infers_return():
    db = SessionLocal()
    try:
        svc_id, orig_id = _create_test_service(db, time(8, 0), time(10, 0), [])
        res = evaluate_same_day_return(db, [orig_id])
        match = next(r for r in res if r.get("service_id") == svc_id)
        assert match["verifiable"] is False
        assert "unavailable" in match["message"]
    finally:
        db.rollback()
        db.close()
