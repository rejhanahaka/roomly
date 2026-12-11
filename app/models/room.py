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