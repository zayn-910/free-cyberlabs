import hashlib
import os
import secrets
import sqlite3

DB_PATH = "/app/data/app.db"


def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        DROP TABLE IF EXISTS clinicians;
        CREATE TABLE clinicians (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            code_hash TEXT,
            role TEXT
        );

        DROP TABLE IF EXISTS records;
        CREATE TABLE records (
            id INTEGER PRIMARY KEY,
            patient TEXT,
            dob TEXT,
            ref INTEGER
        );

        DROP TABLE IF EXISTS secrets;
        CREATE TABLE secrets (
            id INTEGER PRIMARY KEY,
            label TEXT,
            value TEXT
        );
        """
    )

    clinicians = [
        ("Avery Sterling", "admin@nimbus.health", "admin"),
        ("Bianca Lopez", "bianca@nimbus.health", "staff"),
        ("Devon Patel", "devon@nimbus.health", "staff"),
    ]
    for name, email, role in clinicians:
        code = secrets.token_urlsafe(12)
        cur.execute(
            "INSERT INTO clinicians (name, email, code_hash, role) VALUES (?, ?, ?, ?)",
            (name, email, hashlib.sha256(code.encode()).hexdigest(), role),
        )
        print("Clinician onboarding issued for %s (role %s)." % (email, role), flush=True)

    records = [
        (1, "Jordan Avery", "1990-04-12", 1001),
        (2, "Casey Brooks", "1985-11-03", 1002),
        (3, "Riley Chen", "2001-07-21", 1003),
        (4, "Sam Devlin", "1978-02-09", 1004),
        (5, "Taylor Imran", "1996-09-30", 1005),
    ]
    cur.executemany(
        "INSERT INTO records (id, patient, dob, ref) VALUES (?, ?, ?, ?)",
        records,
    )

    console_token = secrets.token_hex(16)
    cur.execute(
        "INSERT INTO secrets (label, value) VALUES (?, ?)",
        ("console_token", console_token),
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
