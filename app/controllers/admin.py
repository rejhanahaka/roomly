from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)
from mysql.connector.errors import IntegrityError

from app.controllers.auth import admin_required
from app.models import room as room_model

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

DAYS = {1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday", 5: "Friday"}


def read_room_form():
    name = request.form.get("name", "").strip()
    building = request.form.get("building", "").strip()
    room_type = request.form.get("room_type", "")
    try:
        capacity = int(request.form.get("capacity", ""))
    except ValueError:
        capacity = 0
    return name, building, room_type, capacity


def room_form_error(name, building, room_type, capacity):
    if not name or not building:
        return "Room name and building are required."
    if room_type not in room_model.ROOM_TYPES:
        return "Choose a valid room type."
    if capacity < 1:
        return "Capacity must be at least 1."
    return None


def lectures_for_page(room_id):
    lectures = []
    for item in room_model.get_room_lectures(room_id):
        lectures.append({
            "id": item["id"],
            "day_of_week": item["day_of_week"],
            "day_name": DAYS.get(item["day_of_week"], str(item["day_of_week"])),
            "start": room_model.format_time(item["start_time"]),
            "end": room_model.format_time(item["end_time"]),
            "title": item["title"],
        })
    return lectures


def lecture_overlaps(room_id, day, start, end):
    for item in lectures_for_page(room_id):
        if item["day_of_week"] == day and start < item["end"] and end > item["start"]:
            return True
    return False


@admin_bp.route("/")
@admin_required
def dashboard():
    rooms = room_model.get_all_rooms()
    return render_template(
        "admin.html", rooms=rooms, room_types=room_model.ROOM_TYPES
    )


@admin_bp.route("/rooms/new", methods=["POST"])
@admin_required
def add_room():
    name, building, room_type, capacity = read_room_form()
    error = room_form_error(name, building, room_type, capacity)
    if error:
        flash(error, "error")
        return redirect(url_for("admin.dashboard"))

    try:
        room_id = room_model.create_room(name, building, room_type, capacity)
    except IntegrityError:
        flash("A room with that name already exists.", "error")
        return redirect(url_for("admin.dashboard"))

    flash("Room " + name + " added. Now add its lectures.", "success")
    return redirect(url_for("admin.manage_room", room_id=room_id))


@admin_bp.route("/rooms/<int:room_id>")
@admin_required
def manage_room(room_id):
    room = room_model.get_room(room_id)
    if room is None:
        abort(404)
    return render_template(
        "admin_room.html",
        room=room,
        lectures=lectures_for_page(room_id),
        room_types=room_model.ROOM_TYPES,
        days=DAYS,
    )


@admin_bp.route("/rooms/<int:room_id>/edit", methods=["POST"])
@admin_required
def edit_room(room_id):
    if room_model.get_room(room_id) is None:
        abort(404)

    name, building, room_type, capacity = read_room_form()
    error = room_form_error(name, building, room_type, capacity)
    if error:
        flash(error, "error")
        return redirect(url_for("admin.manage_room", room_id=room_id))

    try:
        room_model.update_room(room_id, name, building, room_type, capacity)
    except IntegrityError:
        flash("A room with that name already exists.", "error")
        return redirect(url_for("admin.manage_room", room_id=room_id))

    flash("Room updated.", "success")
    return redirect(url_for("admin.manage_room", room_id=room_id))


@admin_bp.route("/rooms/<int:room_id>/delete", methods=["POST"])
@admin_required
def remove_room(room_id):
    if room_model.get_room(room_id) is None:
        abort(404)
    try:
        room_model.delete_room(room_id)
    except IntegrityError:
        flash("This room has bookings, so it cannot be deleted.", "error")
        return redirect(url_for("admin.manage_room", room_id=room_id))

    flash("Room deleted.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/rooms/<int:room_id>/lectures", methods=["POST"])
@admin_required
def add_lecture(room_id):
    if room_model.get_room(room_id) is None:
        abort(404)

    title = request.form.get("title", "").strip()
    start = request.form.get("start_time", "")
    end = request.form.get("end_time", "")
    try:
        day = int(request.form.get("day", ""))
    except ValueError:
        day = 0

    if not title or day not in DAYS or not start or not end:
        flash("Please fill in all the fields.", "error")
    elif end <= start:
        flash("The end time must be after the start time.", "error")
    elif lecture_overlaps(room_id, day, start, end):
        flash("That time overlaps another lecture in this room.", "error")
    else:
        room_model.add_lecture(room_id, day, start, end, title)
        flash("Lecture added.", "success")

    return redirect(url_for("admin.manage_room", room_id=room_id))


@admin_bp.route("/rooms/<int:room_id>/lectures/<int:lecture_id>/delete",
                methods=["POST"])
@admin_required
def remove_lecture(room_id, lecture_id):
    room_model.delete_lecture(lecture_id, room_id)
    flash("Lecture removed.", "success")
    return redirect(url_for("admin.manage_room", room_id=room_id))