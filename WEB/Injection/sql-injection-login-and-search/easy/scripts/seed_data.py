import os
import sqlite3

DB_PATH = "/app/data/app.db"
FLAG_PATH = "/run/lab/flag"


def main():
    with open(FLAG_PATH, "r") as fh:
        flag = fh.read().strip()

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        DROP TABLE IF EXISTS members;
        CREATE TABLE members (
            id INTEGER PRIMARY KEY,
            member_id TEXT,
            name TEXT,
            pin TEXT,
            tier TEXT,
            memo TEXT
        );
        """
    )

    # The admin row is inserted first on purpose: a broad match surfaces it first.
    cur.execute(
        "INSERT INTO members (member_id, name, pin, tier, memo) VALUES (?, ?, ?, ?, ?)",
        ("admin", "Avery Sterling", "2847", "admin", flag),
    )

    members = [
        ("m1001", "Bianca Lopez", "5521", "member", ""),
        ("m1002", "Devon Patel", "9034", "member", ""),
        ("m1003", "Elena Rossi", "1188", "member", ""),
        ("m1004", "Marcus Cole", "4470", "member", ""),
    ]
    cur.executemany(
        "INSERT INTO members (member_id, name, pin, tier, memo) VALUES (?, ?, ?, ?, ?)",
        members,
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
