from app.db import get_connection


def _conflict(cursor, room_id, booking_date, start, end):
    cursor.execute(
        "SELECT COUNT(*) FROM timetable_entries "
        "WHERE room_id = %s AND day_of_week = %s "
        "AND start_time < %s AND end_time > %s",
        (room_id, booking_date.isoweekday(), end, start),
    )
    if cursor.fetchone()[0] > 0:
        return True

    cursor.execute(
        "SELECT COUNT(*) FROM bookings "
        "WHERE room_id = %s AND booking_date = %s AND status = 'active' "
        "AND start_time < %s AND end_time > %s",
        (room_id, booking_date, end, start),
    )
    return cursor.fetchone()[0] > 0


def has_conflict(room_id, booking_date, start, end):
    conn = get_connection()
    cursor = conn.cursor()
    result = _conflict(cursor, room_id, booking_date, start, end)
    cursor.close()
    conn.close()
    return result


def create_booking_if_free(room_id, user_id, booking_date, start, end):
    """Check and save in one transaction. Returns True if the booking was saved."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Lock the room row so two people cannot book the same slot at once
        cursor.execute("SELECT id FROM rooms WHERE id = %s FOR UPDATE", (room_id,))
        cursor.fetchall()

        if _conflict(cursor, room_id, booking_date, start, end):
            conn.rollback()
            return False

        cursor.execute(
            "INSERT INTO bookings (room_id, user_id, booking_date, start_time, end_time) "
            "VALUES (%s, %s, %s, %s, %s)",
            (room_id, user_id, booking_date, start, end),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def get_user_bookings(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT b.id, b.booking_date, b.start_time, b.end_time, b.status, "
        "r.id AS room_id, r.name AS room_name "
        "FROM bookings b JOIN rooms r ON r.id = b.room_id "
        "WHERE b.user_id = %s "
        "ORDER BY b.booking_date DESC, b.start_time DESC",
        (user_id,),
    )
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    return bookings


def cancel_booking(booking_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE bookings SET status = 'cancelled' "
        "WHERE id = %s AND user_id = %s AND status = 'active'",
        (booking_id, user_id),
    )
    conn.commit()
    changed = cursor.rowcount > 0
    cursor.close()
    conn.close()
    return changed