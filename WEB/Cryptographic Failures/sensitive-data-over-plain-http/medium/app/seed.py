import os
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/claims.db")
RUNTIME_DIR = os.environ.get("LAB_RUNTIME_DIR", "/run/lab")
FLAG_PATH = os.path.join(RUNTIME_DIR, "flag")

USERS = [
    ("jstaff", "claims-demo", "staff", "J. Staff"),
    ("adminops", "admin-demo", "admin", "Operations Admin"),
]

CLAIMS = [
    ("CLM-2026-0000", "QC Sample", "POL-0000-AUDIT", "audit", 0, "2026-12-01"),
    ("CLM-2026-0001", "Neha Raman", "POL-1001-8823", "paid", 4200, "2026-12-04"),
    ("CLM-2026-0002", "Arjun Mehta", "POL-1002-1140", "pending", 1750, "2026-12-05"),
    ("CLM-2026-0003", "Sara Khan", "POL-1003-5541", "paid", 9900, "2026-12-06"),
    ("CLM-2026-0004", "David D'Souza", "POL-1004-2210", "pending", 2600, "2026-12-08"),
    ("CLM-2026-0005", "Meena Iyer", "POL-1005-8871", "paid", 5300, "2026-12-09"),
    ("CLM-2026-0006", "Rahul Verma", "POL-1006-3302", "pending", 1280, "2026-12-11"),
    ("CLM-2026-0007", "Anita Desai", "POL-1007-4478", "paid", 7150, "2026-12-12"),
    ("CLM-2026-0008", "Vivek Nair", "POL-1008-9920", "pending", 3400, "2026-12-15"),
    ("CLM-2026-0009", "Pooja Jain", "POL-1009-1187", "paid", 6100, "2026-12-16"),
    ("CLM-2026-0010", "Karan Malhotra", "POL-1010-7745", "pending", 2200, "2026-12-17"),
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
            CREATE TABLE claims (
                id TEXT PRIMARY KEY,
                member_name TEXT NOT NULL,
                policy_number TEXT NOT NULL,
                status TEXT NOT NULL,
                amount_cents INTEGER NOT NULL,
                submitted_on TEXT NOT NULL,
                internal_referral_code TEXT NOT NULL
            );
            """
        )
        for username, passphrase, role, display in USERS:
            cur.execute(
                "INSERT INTO users (username, passphrase_hash, role, display_name) VALUES (?, ?, ?, ?)",
                (username, generate_password_hash(passphrase), role, display),
            )
        for claim_id, member, policy, status, amount, submitted in CLAIMS:
            cur.execute(
                "INSERT INTO claims (id, member_name, policy_number, status, amount_cents, submitted_on, internal_referral_code) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (claim_id, member, policy, status, amount, submitted, "REF-" + claim_id[-4:] + "-NTSK"),
            )
        conn.commit()
    flag = read_flag()
    if flag:
        cur.execute(
            "UPDATE claims SET internal_referral_code = ? WHERE id = 'CLM-2026-0000'",
            (flag,),
        )
        conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
