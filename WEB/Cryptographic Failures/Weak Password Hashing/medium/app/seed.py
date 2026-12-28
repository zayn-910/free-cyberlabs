import os
import sqlite3

DB_PATH = os.environ.get("DB_PATH", "/data/clinic.db")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

db = sqlite3.connect(DB_PATH)
db.execute("DROP TABLE IF EXISTS visits")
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
    """CREATE TABLE visits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        doctor TEXT NOT NULL,
        date TEXT NOT NULL,
        notes TEXT NOT NULL
    )"""
)

users = [
    ("admin", "admin@carepoint.example", "System Admin", "admin", "ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f"),
    ("dr.meera", "dr.meera@carepoint.example", "Dr. Meera Iyer", "doctor", "daaad6e5604e8e17bd9f108d91e26afe6281dac8fda0091040a7a6d7bd9b43b5"),
    ("sara", "sara@carepoint.example", "Sara Thomas", "nurse", "9b0eb22aef89516d6fb4b31ccf008a68abe0d10a3fc606316389613eccf96854"),
    ("patient1", "patient1@example.com", "Patient One", "patient", "a68349561396ec264a350847024a4521d00beaa3358660c2709a80f31c7acdd0"),
    ("rohan", "rohan@example.com", "Rohan Verma", "patient", "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"),
]
db.executemany(
    "INSERT INTO users (username, email, full_name, role, password_hash) VALUES (?, ?, ?, ?, ?)",
    users,
)

visits = [
    (4, "Dr. Meera Iyer", "2026-01-10", "Blood pressure check"),
    (4, "Dr. Meera Iyer", "2026-02-01", "Follow-up"),
    (5, "Dr. Arjun Rao", "2026-01-18", "Skin review"),
    (3, "Dr. Meera Iyer", "2026-01-22", "Vaccination round"),
]
db.executemany(
    "INSERT INTO visits (user_id, doctor, date, notes) VALUES (?, ?, ?, ?)",
    visits,
)
db.commit()
db.close()
print("seeded", DB_PATH)
