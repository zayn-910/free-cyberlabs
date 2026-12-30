import os
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/portal.db")
RUNTIME_DIR = os.environ.get("LAB_RUNTIME_DIR", "/run/lab")
FLAG_PATH = os.path.join(RUNTIME_DIR, "flag")

PATIENTS = [
    ("P-1001", "Aarav Sharma", "1988-04-12", "sunrise-demo"),
    ("P-1002", "Meera Patel", "1975-09-03", "patient-1002"),
    ("P-1003", "Rohan Gupta", "1992-01-27", "patient-1003"),
    ("P-1004", "Vikram Rao", "1968-11-15", "patient-1004"),
    ("P-1005", "Sana Iqbal", "1984-06-08", "patient-1005"),
]

RECORDS = [
    ("P-1001", "Complete Blood Count", "Within normal limits", "2026-12-18"),
    ("P-1001", "Lipid Panel", "LDL slightly raised", "2026-12-18"),
    ("P-1002", "Thyroid Function", "Normal", "2026-12-19"),
    ("P-1003", "Blood Glucose (fasting)", "92 mg/dL", "2026-12-20"),
    ("P-1004", "ECG", "Sinus rhythm", "2026-12-21"),
    ("P-1005", "Vitamin D", "28 ng/mL", "2026-12-22"),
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
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='patients'")
    if cur.fetchone() is None:
        cur.executescript(
            """
            CREATE TABLE patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                dob TEXT NOT NULL,
                passphrase_hash TEXT NOT NULL
            );
            CREATE TABLE records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL REFERENCES patients(id),
                test_name TEXT NOT NULL,
                result TEXT NOT NULL,
                collected_on TEXT NOT NULL,
                internal_reference TEXT NOT NULL
            );
            """
        )
        for code, name, dob, passphrase in PATIENTS:
            cur.execute(
                "INSERT INTO patients (code, name, dob, passphrase_hash) VALUES (?, ?, ?, ?)",
                (code, name, dob, generate_password_hash(passphrase)),
            )
        for code, test, result, collected in RECORDS:
            cur.execute("SELECT id FROM patients WHERE code = ?", (code,))
            patient_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO records (patient_id, test_name, result, collected_on, internal_reference) "
                "VALUES (?, ?, ?, ?, ?)",
                (patient_id, test, result, collected, "REF-%04d-CLINIC" % patient_id),
            )
        conn.commit()
    flag = read_flag()
    if flag:
        cur.execute(
            "UPDATE records SET internal_reference = ? "
            "WHERE patient_id = (SELECT id FROM patients WHERE code = 'P-1001')",
            (flag,),
        )
        conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
