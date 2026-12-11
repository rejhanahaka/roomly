from datetime import date, datetime, timedelta

from flask import Blueprint, abort, render_template, request

from app.models.room import (ROOM_TYPES, format_time, get_all_rooms,
                             get_bookings_between, get_bookings_on_date,
                             get_filtered_rooms, get_lectures,
                             get_lectures_on_day, get_room)

main_bp = Blueprint("main", __name__)

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


@main_bp.route("/")
def index():
    rooms = get_all_rooms()
    return render_template("index.html", rooms=rooms)


@main_bp.route("/free")
def free_rooms():
    now = datetime.now()
    later = now + timedelta(hours=1)
    default_start = now.strftime("%H:%M")
    default_end = later.strftime("%H:%M") if later.date() == now.date() else "23:59"

    date_text = request.args.get("date") or now.strftime("%Y-%m-%d")
    try:
        chosen_date = datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError:
        chosen_date = now.date()
        date_text = now.strftime("%Y-%m-%d")

    start = request.args.get("start") or default_start
    end = request.args.get("end") or default_end

    room_type = request.args.get("type", "")
    if room_type not in ROOM_TYPES:
        room_type = ""

    try:
        min_seats = max(int(request.args.get("seats") or 0), 0)
    except ValueError:
        min_seats = 0

    error = None
    results = []
    busy_count = 0

    if end <= start:
        error = "The end time must be after the start time."
    else:
        rooms = get_filtered_rooms(room_type, min_seats)

        events = {}
        for item in get_lectures_on_day(chosen_date.isoweekday()):
            events.setdefault(item["room_id"], []).append(
                (format_time(item["start_time"]), format_time(item["end_time"]))
            )
        for item in get_bookings_on_date(chosen_date):
            events.setdefault(item["room_id"], []).append(
                (format_time(item["start_time"]), format_time(item["end_time"]))
            )

        for room in rooms:
            room_events = events.get(room["id"], [])
            clash = any(s < end and e > start for s, e in room_events)
            if clash:
                busy_count += 1
                continue
            next_starts = sorted(s for s, e in room_events if s >= end)
            results.append({
                "room": room,
                "free_until": next_starts[0] if next_starts else None,
            })

    return render_template(
        "free.html",
        results=results,
        busy_count=busy_count,
        error=error,
        room_types=ROOM_TYPES,
        form={
            "date": date_text,
            "start": start,
            "end": end,
            "type": room_type,
            "seats": min_seats if min_seats else "",
        },
    )


@main_bp.route("/rooms/<int:room_id>")
def room_detail(room_id):
    room = get_room(room_id)
    if room is None:
        abort(404)

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    friday = monday + timedelta(days=4)

    lectures = get_lectures(room_id)
    bookings = get_bookings_between(room_id, monday, friday)

    days = []
    for i in range(5):
        day_date = monday + timedelta(days=i)
        items = []

        for lecture in lectures:
            if lecture["day_of_week"] == i + 1:
                items.append({
                    "kind": "lecture",
                    "title": lecture["title"],
                    "start": format_time(lecture["start_time"]),
                    "end": format_time(lecture["end_time"]),
                })

        for booking in bookings:
            if booking["booking_date"] == day_date:
                items.append({
                    "kind": "booking",
                    "title": "Booked",
                    "start": format_time(booking["start_time"]),
                    "end": format_time(booking["end_time"]),
                })

        items.sort(key=lambda item: item["start"])
        days.append({
            "name": DAY_NAMES[i],
            "date": day_date,
            "is_today": day_date == today,
            "items": items,
        })

    return render_template(
        "room.html", room=room, days=days, week_start=monday, week_end=friday
    )