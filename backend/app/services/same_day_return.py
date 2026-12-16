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


def evaluate_same_day_return(db: Session, village_facility_ids: list[int]) -> list[dict]:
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

    # Find ordered stops at these village facilities
    stops = (
        db.query(OrderedStop)
        .filter(OrderedStop.facility_id.in_(village_facility_ids))
        .all()
    )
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

        # Outbound timetable at village stop
        out_tt = db.query(Timetable).filter(Timetable.stop_id == stop.id).first()

        # Find destination stop (last stop of outbound route)
        all_out_stops = (
            db.query(OrderedStop)
            .filter(OrderedStop.route_id == route.id)
            .order_by(OrderedStop.stop_sequence.asc())
            .all()
        )
        dest_stop = all_out_stops[-1] if all_out_stops else None
        dest_fac = db.query(Facility).filter(Facility.id == dest_stop.facility_id).first() if dest_stop else None
        dest_tt = db.query(Timetable).filter(Timetable.stop_id == dest_stop.id).first() if dest_stop else None

        # Find explicit opposite direction on the same service
        opp_code = "inbound" if sdir.direction_code == "outbound" else "outbound"
        opp_dir = (
            db.query(ServiceDirection)
            .filter(ServiceDirection.service_id == svc.id, ServiceDirection.direction_code == opp_code)
            .first()
        )
        opp_route = db.query(Route).filter(Route.service_direction_id == opp_dir.id).first() if opp_dir else None
        opp_start_tt = None
        opp_village_tt = None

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
                opp_start_tt = db.query(Timetable).filter(Timetable.stop_id == opp_dest_stop.id).first()
            if opp_vil_stop:
                opp_village_tt = db.query(Timetable).filter(Timetable.stop_id == opp_vil_stop.id).first()

        # Require complete outbound AND explicit return timetable + calendar
        if not (
            cal
            and out_tt
            and out_tt.departure_time
            and dest_tt
            and dest_tt.arrival_time
            and opp_start_tt
            and opp_start_tt.departure_time
            and opp_village_tt
            and opp_village_tt.arrival_time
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

        possible = opp_start_tt.departure_time > dest_tt.arrival_time
        days = []
        for d_name, flag in [
            ("Mon", cal.monday), ("Tue", cal.tuesday), ("Wed", cal.wednesday),
            ("Thu", cal.thursday), ("Fri", cal.friday), ("Sat", cal.saturday), ("Sun", cal.sunday),
        ]:
            if flag:
                days.append(d_name)

        results.append(
            {
                "verifiable": True,
                "same_day_return_possible": possible,
                "service_id": svc.id,
                "service_name": svc.name_en,
                "destination": dest_fac.name_en if dest_fac else sdir.headsign_en,
                "operating_days": ", ".join(days),
                "outbound_departure": out_tt.departure_time.strftime("%H:%M"),
                "outbound_arrival": dest_tt.arrival_time.strftime("%H:%M"),
                "return_departure": opp_start_tt.departure_time.strftime("%H:%M"),
                "return_arrival": opp_village_tt.arrival_time.strftime("%H:%M"),
                "message": (
                    f"Verified same-day return available: depart {out_tt.departure_time.strftime('%H:%M')}, "
                    f"arrive {dest_tt.arrival_time.strftime('%H:%M')}, return {opp_start_tt.departure_time.strftime('%H:%M')}."
                    if possible
                    else "Return departure is earlier than outbound arrival; same-day return not possible on this service."
                ),
                "source": src.dataset_name if src else None,
            }
        )

    return results
