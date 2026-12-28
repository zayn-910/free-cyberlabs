import os
import sqlite3

DB_PATH = os.environ.get("DB_PATH", "/data/clinic.db")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

db = sqlite3.connect(DB_PATH)
db.execute("DROP TABLE IF EXISTS appointments")
db.execute("DROP TABLE IF EXISTS users")
db.execute(
    """CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL,
        password_hash TEXT NOT NULL
    )"""
)
db.execute(
    """CREATE TABLE appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        doctor TEXT NOT NULL,
        date TEXT NOT NULL,
        reason TEXT NOT NULL
    )"""
)

users = [
    ("dr.rahul", "dr.rahul@citycare.example", "Dr. Rahul Sharma", "admin", "0d107d09f5bbe40cade3de5c71e9e9b7"),
    ("priya", "priya@citycare.example", "Priya Nair", "nurse", "0571749e2ac330a7455809c6b0e7af90"),
    ("amit", "amit@citycare.example", "Amit Patel", "receptionist", "d8578edf8458ce06fbc5bb76a58c5ca4"),
    ("demo", "demo@example.com", "Demo Patient", "patient", "5f4dcc3b5aa765d61d8327deb882cf99"),
    ("sara", "sara@example.com", "Sara Khan", "patient", "40be4e59b9a2a2b5dffb918c0e86b3d7"),
]
db.executemany(
    "INSERT INTO users (username, email, full_name, role, password_hash) VALUES (?, ?, ?, ?, ?)",
    users,
)

appointments = [
    (4, "Dr. Rahul Sharma", "2026-01-12", "Annual check-up"),
    (4, "Dr. Meera Iyer", "2026-02-03", "Blood test review"),
    (5, "Dr. Rahul Sharma", "2026-01-20", "Vaccination"),
    (2, "Dr. Meera Iyer", "2026-01-15", "Wound dressing"),
]
db.executemany(
    "INSERT INTO appointments (user_id, doctor, date, reason) VALUES (?, ?, ?, ?)",
    appointments,
)
db.commit()
db.close()
print("seeded", DB_PATH)
