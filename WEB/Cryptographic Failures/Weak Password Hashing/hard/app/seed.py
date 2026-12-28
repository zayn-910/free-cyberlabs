import json
import os
import sqlite3

DB_PATH = os.environ.get("DB_PATH", "/data/clinic.db")
BACKUP_PATH = os.path.join(os.path.dirname(__file__), "static", "backups", "users_2024.json.bak")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
os.makedirs(os.path.dirname(BACKUP_PATH), exist_ok=True)

db = sqlite3.connect(DB_PATH)
db.execute("DROP TABLE IF EXISTS reports")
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
    """CREATE TABLE reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        test_name TEXT NOT NULL,
        date TEXT NOT NULL,
        result TEXT NOT NULL
    )"""
)

users = [
    ("chief", "chief@medicare.example", "Chief Administrator", "admin", "849fd995a5fa92df078f95757d1fa978d1b3575c"),
    ("dr.anita", "dr.anita@medicare.example", "Dr. Anita Desai", "doctor", "0799799ee2d369cbd3b0b1623744f9d7d0552604"),
    ("vikram", "vikram@medicare.example", "Vikram Singh", "nurse", "a162109135de07e659936cf8938cdab5059331b5"),
    ("meera", "meera@example.com", "Meera Joshi", "patient", "9951588299adc0a29070c8830ec1614af9281adf"),
    ("guest", "guest@example.com", "Guest User", "patient", "b7a875fc1ea228b9061041b7cec4bd3c52ab3ce3"),
]
db.executemany(
    "INSERT INTO users (username, email, full_name, role, password_hash) VALUES (?, ?, ?, ?, ?)",
    users,
)

reports = [
    (4, "Complete blood count", "2026-01-14", "Normal"),
    (4, "Lipid profile", "2026-02-02", "Borderline"),
    (5, "Vitamin D", "2026-01-25", "Low"),
]
db.executemany(
    "INSERT INTO reports (user_id, test_name, date, result) VALUES (?, ?, ?, ?)",
    reports,
)
db.commit()

rows = db.execute(
    "SELECT id, username, email, full_name, role, password_hash FROM users ORDER BY id"
).fetchall()
db.close()

backup = [
    {
        "id": r[0],
        "username": r[1],
        "email": r[2],
        "full_name": r[3],
        "role": r[4],
        "password_hash": r[5],
    }
    for r in rows
]
with open(BACKUP_PATH, "w") as f:
    json.dump({"exported": "2024-11-30", "users": backup}, f, indent=2)
print("seeded", DB_PATH, "and", BACKUP_PATH)
