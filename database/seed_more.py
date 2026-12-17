import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE.parent / ".env")

ROOMS = [
    ("A2", "Building A", "classroom", 35),
    ("A4", "Building A", "classroom", 45),
    ("A6", "Building A", "classroom", 30),
    ("B1", "Building B", "classroom", 40),
    ("B2", "Building B", "classroom", 60),
    ("B3", "Building B", "classroom", 25),
    ("C1", "Building C", "classroom", 50),
    ("C2", "Building C", "classroom", 35),
    ("Lab 2", "Building B", "lab", 24),
    ("Lab 3", "Building C", "lab", 30),
    ("Lab 4", "Building C", "lab", 20),
    ("Seminar Room", "Main Building", "meeting_hall", 40),
    ("Conference Hall", "Main Building", "meeting_hall", 120),
]

# (room, day 1=Mon..5=Fri, start, end, title)
LECTURES = [
    ("A1", 1, "11:00", "13:00", "Calculus"),
    ("A1", 3, "09:00", "11:00", "Statistics"),
    ("A1", 4, "14:00", "16:00", "English"),
    ("A3", 2, "09:00", "11:00", "Algorithms"),
    ("A3", 3, "13:00", "15:00", "Computer Networks"),
    ("A3", 5, "10:00", "12:00", "Marketing"),
    ("B12", 1, "09:00", "11:00", "Economics"),
    ("B12", 3, "12:00", "14:00", "Operating Systems"),
    ("B12", 4, "10:00", "12:00", "Physics"),
    ("Lab 1", 1, "13:00", "15:00", "Web Systems Development"),
    ("Lab 1", 3, "10:00", "12:00", "Databases Lab"),
    ("Lab 1", 5, "13:00", "15:00", "Cloud Computing Lab"),
    ("Meeting Hall", 2, "14:00", "16:00", "Career Day"),
    ("Meeting Hall", 4, "11:00", "13:00", "Guest Lecture"),
    ("A2", 1, "09:00", "11:00", "Data Structures"),
    ("A2", 2, "11:00", "13:00", "Calculus"),
    ("A2", 4, "09:00", "11:00", "Statistics"),
    ("A4", 1, "14:00", "16:00", "Software Engineering"),
    ("A4", 3, "09:00", "11:00", "Algorithms"),
    ("A4", 5, "11:00", "13:00", "Economics"),
    ("A6", 2, "10:00", "12:00", "English"),
    ("A6", 4, "13:00", "15:00", "Physics"),
    ("B1", 1, "10:00", "12:00", "Operating Systems"),
    ("B1", 3, "14:00", "16:00", "Marketing"),
    ("B2", 2, "09:00", "12:00", "Computer Networks"),
    ("B2", 4, "12:00", "15:00", "Databases"),
    ("B2", 5, "09:00", "11:00", "Software Engineering"),
    ("B3", 1, "12:00", "14:00", "Data Structures"),
    ("B3", 5, "14:00", "16:00", "English"),
    ("C1", 2, "13:00", "15:00", "Web Systems Development"),
    ("C1", 3, "11:00", "13:00", "Cloud Computing"),
    ("C1", 4, "15:00", "17:00", "Statistics"),
    ("C2", 1, "15:00", "17:00", "Economics"),
    ("C2", 3, "08:00", "10:00", "Calculus"),
    ("Lab 2", 2, "09:00", "11:00", "Networks Lab"),
    ("Lab 2", 4, "14:00", "16:00", "Databases Lab"),
    ("Lab 3", 1, "10:00", "12:00", "Programming Lab"),
    ("Lab 3", 3, "13:00", "15:00", "Operating Systems Lab"),
    ("Lab 3", 5, "09:00", "11:00", "Web Lab"),
    ("Lab 4", 2, "12:00", "14:00", "Cloud Lab"),
    ("Lab 4", 4, "10:00", "12:00", "Algorithms Lab"),
    ("Seminar Room", 3, "10:00", "12:00", "Thesis Seminar"),
    ("Seminar Room", 5, "12:00", "14:00", "Student Club"),
    ("Conference Hall", 1, "16:00", "18:00", "Open Lecture"),
    ("Conference Hall", 4, "16:00", "18:00", "Guest Lecture"),
]

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "roomly"),
)
cursor = conn.cursor()

for name, building, room_type, capacity in ROOMS:
    cursor.execute(
        "INSERT IGNORE INTO rooms (name, building, room_type, capacity) "
        "VALUES (%s, %s, %s, %s)",
        (name, building, room_type, capacity),
    )

cursor.execute("SELECT id, name FROM rooms")
ids = {name: room_id for room_id, name in cursor.fetchall()}

added = 0
for room, day, start, end, title in LECTURES:
    room_id = ids.get(room)
    if room_id is None:
        continue
    cursor.execute(
        "SELECT COUNT(*) FROM timetable_entries "
        "WHERE room_id = %s AND day_of_week = %s AND start_time = %s",
        (room_id, day, start),
    )
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO timetable_entries "
            "(room_id, day_of_week, start_time, end_time, title) "
            "VALUES (%s, %s, %s, %s, %s)",
            (room_id, day, start, end, title),
        )
        added += 1

conn.commit()
cursor.close()
conn.close()
print("Done. Lectures added:", added)