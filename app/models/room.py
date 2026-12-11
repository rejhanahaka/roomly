from app.db import get_connection


def format_time(value):
    total = int(value.total_seconds())
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"


def get_all_rooms():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, building, room_type, capacity FROM rooms ORDER BY name"
    )
    rooms = cursor.fetchall()
    cursor.close()
    conn.close()
    return rooms


def get_room(room_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, building, room_type, capacity FROM rooms WHERE id = %s",
        (room_id,),
    )
    room = cursor.fetchone()
    cursor.close()
    conn.close()
    return room


def get_lectures(room_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT day_of_week, start_time, end_time, title "
        "FROM timetable_entries WHERE room_id = %s "
        "ORDER BY day_of_week, start_time",
        (room_id,),
    )
    lectures = cursor.fetchall()
    cursor.close()
    conn.close()
    return lectures


def get_bookings_between(room_id, start_date, end_date):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT booking_date, start_time, end_time "
        "FROM bookings "
        "WHERE room_id = %s AND status = 'active' "
        "AND booking_date BETWEEN %s AND %s "
        "ORDER BY booking_date, start_time",
        (room_id, start_date, end_date),
    )
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    return bookings
ROOM_TYPES = ["classroom", "lab", "meeting_hall"]


def create_room(name, building, room_type, capacity):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO rooms (name, building, room_type, capacity) "
        "VALUES (%s, %s, %s, %s)",
        (name, building, room_type, capacity),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_room(room_id, name, building, room_type, capacity):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE rooms SET name = %s, building = %s, room_type = %s, capacity = %s "
        "WHERE id = %s",
        (name, building, room_type, capacity, room_id),
    )
    conn.commit()
    cursor.close()
    conn.close()


def delete_room(room_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM rooms WHERE id = %s", (room_id,))
    conn.commit()
    cursor.close()
    conn.close()


def get_room_lectures(room_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, day_of_week, start_time, end_time, title "
        "FROM timetable_entries WHERE room_id = %s "
        "ORDER BY day_of_week, start_time",
        (room_id,),
    )
    lectures = cursor.fetchall()
    cursor.close()
    conn.close()
    return lectures


def add_lecture(room_id, day_of_week, start_time, end_time, title):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO timetable_entries "
        "(room_id, day_of_week, start_time, end_time, title) "
        "VALUES (%s, %s, %s, %s, %s)",
        (room_id, day_of_week, start_time, end_time, title),
    )
    conn.commit()
    cursor.close()
    conn.close()


def delete_lecture(lecture_id, room_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM timetable_entries WHERE id = %s AND room_id = %s",
        (lecture_id, room_id),
    )
    conn.commit()
    cursor.close()
    conn.close()

def get_filtered_rooms(room_type, min_capacity):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = (
        "SELECT id, name, building, room_type, capacity "
        "FROM rooms WHERE capacity >= %s"
    )
    params = [min_capacity]
    if room_type:
        query += " AND room_type = %s"
        params.append(room_type)
    query += " ORDER BY name"
    cursor.execute(query, params)
    rooms = cursor.fetchall()
    cursor.close()
    conn.close()
    return rooms


def get_lectures_on_day(day_of_week):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT room_id, start_time, end_time "
        "FROM timetable_entries WHERE day_of_week = %s",
        (day_of_week,),
    )
    lectures = cursor.fetchall()
    cursor.close()
    conn.close()
    return lectures


def get_bookings_on_date(booking_date):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT room_id, start_time, end_time "
        "FROM bookings WHERE booking_date = %s AND status = 'active'",
        (booking_date,),
    )
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    return bookings