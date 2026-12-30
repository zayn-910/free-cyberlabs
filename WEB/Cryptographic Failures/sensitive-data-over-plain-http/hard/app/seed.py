import os
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/diagnostics.db")
RUNTIME_DIR = os.environ.get("LAB_RUNTIME_DIR", "/run/lab")
FLAG_PATH = os.path.join(RUNTIME_DIR, "flag")

USERS = [
    ("priya", "patient-demo", "patient", "Priya Nair"),
    ("rstaff", "staff-demo", "staff", "R. Staff"),
    ("adminops", "admin-demo", "admin", "Operations Admin"),
]

REPORTS = [
    ("R-1000", None, "QC Sample", "Cross-check panel", "Control within range", "2026-12-20", "audit"),
    ("R-2001", "priya", "Priya Nair", "Complete Blood Count", "Mild iron deficiency", "2026-12-18", "patient"),
    ("R-2002", "priya", "Priya Nair", "Vitamin B12", "Normal", "2026-12-18", "patient"),
    ("R-2003", None, "Arjun Mehta", "Lipid Panel", "HDL low", "2026-12-19", "patient"),
    ("R-2004", None, "Sara Khan", "Thyroid Function", "Normal", "2026-12-19", "patient"),
    ("R-2005", None, "Rahul Verma", "Blood Glucose (fasting)", "101 mg/dL", "2026-12-20", "patient"),
    ("R-2006", None, "Anita Desai", "ECG", "Sinus rhythm", "2026-12-21", "patient"),
    ("R-2007", None, "Vivek Nair", "Urinalysis", "No abnormality", "2026-12-22", "patient"),
    ("R-2008", None, "Pooja Jain", "Liver Function", "ALT slightly raised", "2026-12-23", "patient"),
]

DELIVERIES = [
    ("R-1000", "https://partner.meridian-diagnostics.example/inbox", "delivered", "2026-12-20T09:15:00+00:00"),
    ("R-2001", "https://partner.meridian-diagnostics.example/inbox", "delivered", "2026-12-18T14:02:00+00:00"),
    ("R-2003", "https://partner.meridian-diagnostics.example/inbox", "failed", "2026-12-19T11:40:00+00:00"),
]


def read_flag():
    try:
        with open(FLAG_PATH, encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return None


def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if cur.fetchone() is None:
        cur.executescript(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                passphrase_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                display_name TEXT NOT NULL
            );
            CREATE TABLE reports (
                id TEXT PRIMARY KEY,
                patient_username TEXT,
                patient_name TEXT NOT NULL,
                test_name TEXT NOT NULL,
                result TEXT NOT NULL,
                reported_on TEXT NOT NULL,
                accession_code TEXT NOT NULL,
                kind TEXT NOT NULL
            );
            CREATE TABLE deliveries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id TEXT NOT NULL,
                destination TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        for username, passphrase, role, display in USERS:
            cur.execute(
                "INSERT INTO users (username, passphrase_hash, role, display_name) VALUES (?, ?, ?, ?)",
                (username, generate_password_hash(passphrase), role, display),
            )
        for report_id, patient_username, patient_name, test, result, reported_on, kind in REPORTS:
            cur.execute(
                "INSERT INTO reports (id, patient_username, patient_name, test_name, result, reported_on, accession_code, kind) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (report_id, patient_username, patient_name, test, result, reported_on, "ACC-" + report_id[-4:] + "-MRD", kind),
            )
        for report_id, destination, status, created_at in DELIVERIES:
            cur.execute(
                "INSERT INTO deliveries (report_id, destination, status, created_at) VALUES (?, ?, ?, ?)",
                (report_id, destination, status, created_at),
            )
        cur.execute(
            "INSERT INTO settings (key, value) VALUES ('approved_endpoint', ?)",
            ("https://partner.meridian-diagnostics.example/inbox",),
        )
        conn.commit()
    flag = read_flag()
    if flag:
        cur.execute("UPDATE reports SET accession_code = ? WHERE id = 'R-1000'", (flag,))
        conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
