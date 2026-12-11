from datetime import date, timedelta

from flask import Blueprint, abort, render_template

from app.controllers.auth import admin_required
from app.models.room import (format_time, get_all_rooms,
                             get_bookings_between, get_lectures, get_room)

main_bp = Blueprint("main", __name__)

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


@main_bp.route("/")
def index():
    rooms = get_all_rooms()
    return render_template("index.html", rooms=rooms)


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


@main_bp.route("/admin")
@admin_required
def admin():
    return render_template("admin.html")