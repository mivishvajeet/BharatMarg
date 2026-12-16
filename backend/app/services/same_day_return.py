from datetime import date, datetime, time, timedelta
from sqlalchemy.orm import Session

from app.models import (
    DataSource,
    Facility,
    OrderedStop,
    Route,
    Service,
    ServiceCalendar,
    ServiceDirection,
    Timetable,
)


WEEKDAY_FIELDS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def _is_calendar_active(cal: ServiceCalendar, travel_date: date | None) -> tuple[bool, str | None]:
    if travel_date is None:
        return True, None
    if cal.start_date and travel_date < cal.start_date:
        return False, f"Service operates seasonally starting {cal.start_date.isoformat()}."
    if cal.end_date and travel_date > cal.end_date:
        return False, f"Service seasonal calendar ended on {cal.end_date.isoformat()}."
    weekday_attr = WEEKDAY_FIELDS[travel_date.weekday()]
    if not getattr(cal, weekday_attr, True):
        return False, f"Service does not operate on {travel_date.strftime('%A')}."
    return True, None


def _to_minutes(t: time) -> int:
    return t.hour * 60 + t.minute


def evaluate_same_day_return(
    db: Session,
    village_facility_ids: list[int],
    travel_date: date | None = None,
    min_turnaround_minutes: int = 15,
) -> list[dict]:
    """
    Evaluates whether a resident boarding at a village facility can reach a destination
    and return on the same day using verified outbound and inbound timetables.
    Never infers a return service from an outbound service.
    """
    if not village_facility_ids:
        return [
            {
                "verifiable": False,
                "same_day_return_possible": None,
                "message": "Same-day return cannot be verified because timetable information is unavailable.",
                "destination": None,
            }
        ]

    stops = db.query(OrderedStop).filter(OrderedStop.facility_id.in_(village_facility_ids)).all()
    if not stops:
        return [
            {
                "verifiable": False,
                "same_day_return_possible": None,
                "message": "Same-day return cannot be verified because timetable information is unavailable.",
                "destination": None,
            }
        ]

    results: list[dict] = []
    seen_services: set[int] = set()

    for stop in stops:
        route = db.query(Route).filter(Route.id == stop.route_id).first()
        if not route:
            continue
        sdir = db.query(ServiceDirection).filter(ServiceDirection.id == route.service_direction_id).first()
        if not sdir or sdir.service_id in seen_services:
            continue
        seen_services.add(sdir.service_id)

        svc = db.query(Service).filter(Service.id == sdir.service_id).first()
        src = db.query(DataSource).filter(DataSource.id == svc.source_id).first() if svc else None
        cal = db.query(ServiceCalendar).filter(ServiceCalendar.service_id == svc.id).first() if svc else None

        out_tt = db.query(Timetable).filter(Timetable.stop_id == stop.id).first()
        all_out_stops = (
            db.query(OrderedStop)
            .filter(OrderedStop.route_id == route.id)
            .order_by(OrderedStop.stop_sequence.asc())
            .all()
        )
        dest_stop = all_out_stops[-1] if all_out_stops else None
        dest_fac = db.query(Facility).filter(Facility.id == dest_stop.facility_id).first() if dest_stop else None
        dest_tt = db.query(Timetable).filter(Timetable.stop_id == dest_stop.id).first() if dest_stop else None

        opp_code = "inbound" if sdir.direction_code == "outbound" else "outbound"
        opp_dir = (
            db.query(ServiceDirection)
            .filter(ServiceDirection.service_id == svc.id, ServiceDirection.direction_code == opp_code)
            .first()
        )
        opp_route = db.query(Route).filter(Route.service_direction_id == opp_dir.id).first() if opp_dir else None

        opp_start_trips: list[Timetable] = []
        opp_village_trips_by_code: dict[str, Timetable] = {}
        if opp_route and dest_fac:
            opp_dest_stop = (
                db.query(OrderedStop)
                .filter(OrderedStop.route_id == opp_route.id, OrderedStop.facility_id == dest_fac.id)
                .first()
            )
            opp_vil_stop = (
                db.query(OrderedStop)
                .filter(OrderedStop.route_id == opp_route.id, OrderedStop.facility_id == stop.facility_id)
                .first()
            )
            if opp_dest_stop:
                opp_start_trips = db.query(Timetable).filter(Timetable.stop_id == opp_dest_stop.id).all()
            if opp_vil_stop:
                for t in db.query(Timetable).filter(Timetable.stop_id == opp_vil_stop.id).all():
                    opp_village_trips_by_code[t.trip_code] = t

        if not (
            cal
            and out_tt
            and out_tt.departure_time
            and dest_tt
            and dest_tt.arrival_time
            and opp_start_trips
        ):
            results.append(
                {
                    "verifiable": False,
                    "same_day_return_possible": None,
                    "service_id": svc.id if svc else None,
                    "service_name": svc.name_en if svc else None,
                    "destination": dest_fac.name_en if dest_fac else sdir.headsign_en,
                    "message": "Same-day return cannot be verified because timetable information is unavailable.",
                    "source": src.dataset_name if src else None,
                }
            )
            continue

        # Check weekday & seasonal calendar restrictions
        cal_ok, cal_reason = _is_calendar_active(cal, travel_date)
        if not cal_ok:
            results.append(
                {
                    "verifiable": True,
                    "same_day_return_possible": False,
                    "service_id": svc.id,
                    "service_name": svc.name_en,
                    "destination": dest_fac.name_en if dest_fac else sdir.headsign_en,
                    "message": cal_reason,
                    "source": src.dataset_name if src else None,
                }
            )
            continue

        # Overnight outbound check (arrival clock time < departure clock time)
        is_overnight = _to_minutes(dest_tt.arrival_time) < _to_minutes(out_tt.departure_time)
        if is_overnight:
            results.append(
                {
                    "verifiable": True,
                    "same_day_return_possible": False,
                    "is_overnight": True,
                    "service_id": svc.id,
                    "service_name": svc.name_en,
                    "destination": dest_fac.name_en if dest_fac else sdir.headsign_en,
                    "outbound_departure": out_tt.departure_time.strftime("%H:%M"),
                    "outbound_arrival": dest_tt.arrival_time.strftime("%H:%M"),
                    "message": "Outbound journey arrives the following day (overnight); same-day return is not possible.",
                    "source": src.dataset_name if src else None,
                }
            )
            continue

        # Find earliest valid return trip respecting turnaround buffer
        earliest_return_min = _to_minutes(dest_tt.arrival_time) + min_turnaround_minutes
        valid_returns: list[tuple[Timetable, Timetable]] = []
        for r_start in opp_start_trips:
            r_end = opp_village_trips_by_code.get(r_start.trip_code)
            if r_start.departure_time and r_end and r_end.arrival_time:
                if _to_minutes(r_start.departure_time) >= earliest_return_min:
                    valid_returns.append((r_start, r_end))

        valid_returns.sort(key=lambda pair: _to_minutes(pair[0].departure_time))

        days = [
            d_name
            for d_name, flag in [
                ("Mon", cal.monday), ("Tue", cal.tuesday), ("Wed", cal.wednesday),
                ("Thu", cal.thursday), ("Fri", cal.friday), ("Sat", cal.saturday), ("Sun", cal.sunday),
            ]
            if flag
        ]

        if not valid_returns:
            results.append(
                {
                    "verifiable": True,
                    "same_day_return_possible": False,
                    "service_id": svc.id,
                    "service_name": svc.name_en,
                    "destination": dest_fac.name_en if dest_fac else sdir.headsign_en,
                    "operating_days": ", ".join(days),
                    "outbound_departure": out_tt.departure_time.strftime("%H:%M"),
                    "outbound_arrival": dest_tt.arrival_time.strftime("%H:%M"),
                    "message": f"No return departure available at least {min_turnaround_minutes} minutes after arrival.",
                    "source": src.dataset_name if src else None,
                }
            )
            continue

        best_start, best_end = valid_returns[0]
        results.append(
            {
                "verifiable": True,
                "same_day_return_possible": True,
                "service_id": svc.id,
                "service_name": svc.name_en,
                "destination": dest_fac.name_en if dest_fac else sdir.headsign_en,
                "operating_days": ", ".join(days),
                "outbound_departure": out_tt.departure_time.strftime("%H:%M"),
                "outbound_arrival": dest_tt.arrival_time.strftime("%H:%M"),
                "return_departure": best_start.departure_time.strftime("%H:%M"),
                "return_arrival": best_end.arrival_time.strftime("%H:%M"),
                "valid_return_options": len(valid_returns),
                "message": (
                    f"Verified same-day return available: depart {out_tt.departure_time.strftime('%H:%M')}, "
                    f"arrive {dest_tt.arrival_time.strftime('%H:%M')}, return {best_start.departure_time.strftime('%H:%M')}."
                ),
                "source": src.dataset_name if src else None,
            }
        )

    return results
