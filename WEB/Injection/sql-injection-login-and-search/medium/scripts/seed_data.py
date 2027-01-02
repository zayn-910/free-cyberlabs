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
        DROP TABLE IF EXISTS books;
        CREATE TABLE books (
            id INTEGER PRIMARY KEY,
            title TEXT,
            author TEXT,
            year INTEGER
        );

        DROP TABLE IF EXISTS vault;
        CREATE TABLE vault (
            id INTEGER PRIMARY KEY,
            note TEXT
        );
        """
    )

    books = [
        (1, "The Silent Library", "M. Hart", 2019),
        (2, "Cities of Paper", "L. Okafor", 2021),
        (3, "A Short History of Maps", "R. Bianchi", 2017),
        (4, "Nightshift at the Bookshop", "J. Cohen", 2022),
        (5, "Recipes for One", "S. Nakamura", 2020),
        (6, "The Grammar of Clouds", "P. Andersen", 2018),
        (7, "Used Bookstore Saints", "T. Mwangi", 2023),
    ]
    cur.executemany(
        "INSERT INTO books (id, title, author, year) VALUES (?, ?, ?, ?)",
        books,
    )

    cur.execute("INSERT INTO vault (note) VALUES (?)", (flag,))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
