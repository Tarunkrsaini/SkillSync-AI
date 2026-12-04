import sqlite3
import os

DB_NAME = "database/users.db"
os.makedirs("database", exist_ok=True)


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        college TEXT,
        branch TEXT,
        graduation_year TEXT,
        linkedin TEXT DEFAULT '',
        github TEXT DEFAULT '',
        youtube TEXT DEFAULT '',
        instagram TEXT DEFAULT '',
        portfolio TEXT DEFAULT '',
        leetcode_username TEXT DEFAULT '',
        user_track TEXT DEFAULT ''
    )
    """)

    # Add user_track column if upgrading from old DB
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN user_track TEXT DEFAULT ''")
    except Exception:
        pass

    # Language test scores
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS language_test_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        language TEXT,
        level TEXT,
        question TEXT,
        score INTEGER,
        tested_at TEXT
    )""")

    # Quiz scores
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quiz_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        track TEXT,
        topic TEXT,
        score INTEGER,
        total INTEGER,
        percentage INTEGER,
        taken_at TEXT
    )""")

    # Peer benchmark pool
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS peer_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        category TEXT,
        score INTEGER,
        recorded_at TEXT
    )""")

    conn.commit()
    conn.close()


init_db()

if __name__ == "__main__":
    print("✅ Database initialized successfully!")