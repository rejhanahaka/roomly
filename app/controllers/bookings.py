from datetime import date, datetime

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, session, url_for)

from app.controllers.auth import login_required
from app.models import booking as booking_model
from app.models import room as room_model

bookings_bp = Blueprint("bookings", __name__)


def validate_booking(chosen, start, end):
    if chosen is None or not start or not end:
        return "Please fill in the date and both times."
    if end <= start:
        return "The end time must be after the start time."
    if chosen < date.today():
        return "You cannot book a day that has passed."
    if chosen.isoweekday() > 5:
        return "Rooms can be booked from Monday to Friday."
    if chosen == date.today() and start < datetime.now().strftime("%H:%M"):
        return "That time has already passed."
    return None


def find_alternatives(room, chosen, start, end, limit=3):
    found = []
    for other in room_model.get_filtered_rooms(room["room_type"], 0):
        if other["id"] == room["id"]:
            continue
        if not booking_model.has_conflict(other["id"], chosen, start, end):
            found.append(other)
        if len(found) == limit:
            break
    return found


@bookings_bp.route("/rooms/<int:room_id>/book", methods=["GET", "POST"])
@login_required
def book_room(room_id):
    room = room_model.get_room(room_id)
    if room is None:
        abort(404)

    values = request.form if request.method == "POST" else request.args
    form = {
        "date": values.get("date", date.today().strftime("%Y-%m-%d")),
        "start": values.get("start", ""),
        "end": values.get("end", ""),
    }
    unavailable = False
    alternatives = []

    if request.method == "POST":
        try:
            chosen = datetime.strptime(form["date"], "%Y-%m-%d").date()
        except ValueError:
            chosen = None

        error = validate_booking(chosen, form["start"], form["end"])
        if error:
            flash(error, "error")
        elif booking_model.create_booking_if_free(
                room_id, session["user_id"], chosen, form["start"], form["end"]):
            flash("Booked " + room["name"] + " on " + chosen.strftime("%d %b")
                  + ", " + form["start"] + " to " + form["end"] + ".", "success")
            return redirect(url_for("bookings.my_bookings"))
        else:
            unavailable = True
            flash("Room unavailable at that time.", "error")
            alternatives = find_alternatives(
                room, chosen, form["start"], form["end"])

    return render_template(
        "book.html", room=room, form=form,
        unavailable=unavailable, alternatives=alternatives,
    )


@bookings_bp.route("/my-bookings")
@login_required
def my_bookings():
    today = date.today()
    upcoming = []
    past = []
    for item in booking_model.get_user_bookings(session["user_id"]):
        entry = {
            "id": item["id"],
            "room_id": item["room_id"],
            "room_name": item["room_name"],
            "date": item["booking_date"],
            "start": room_model.format_time(item["start_time"]),
            "end": room_model.format_time(item["end_time"]),
            "status": item["status"],
        }
        if item["status"] == "active" and item["booking_date"] >= today:
            upcoming.append(entry)
        else:
            past.append(entry)

    upcoming.sort(key=lambda e: (e["date"], e["start"]))
    return render_template("my_bookings.html", upcoming=upcoming, past=past)


@bookings_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel(booking_id):
    if booking_model.cancel_booking(booking_id, session["user_id"]):
        flash("Booking cancelled.", "success")
    else:
        flash("That booking could not be cancelled.", "error")
    return redirect(url_for("bookings.my_bookings"))