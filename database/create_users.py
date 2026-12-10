import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

BASE = Path(__file__).resolve().parent
load_dotenv(BASE.parent / ".env")

# Test accounts for local development only
USERS = [
    ("admin", "Admin User", "Admin123", "admin"),
    ("student", "Test Student", "Student123", "student"),
]

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "roomly"),
)
cursor = conn.cursor()

for username, full_name, password, role in USERS:
    password_hash = generate_password_hash(password)
    cursor.execute(
        "INSERT INTO users (username, full_name, password_hash, role) "
        "VALUES (%s, %s, %s, %s) "
        "ON DUPLICATE KEY UPDATE full_name = %s, password_hash = %s, role = %s",
        (username, full_name, password_hash, role,
         full_name, password_hash, role),
    )

conn.commit()
cursor.close()
conn.close()
print("Test users created: admin / Admin123 and student / Student123")