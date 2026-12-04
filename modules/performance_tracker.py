import sqlite3
import os
from datetime import datetime

DB_NAME = "database/users.db"
os.makedirs("database", exist_ok=True)


def init_performance_tables():
    """Initialize all performance tracking tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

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


def save_language_score(user_id: int, language: str, level: str, question: str, score: int):
    init_performance_tables()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO language_test_scores (user_id, language, level, question, score, tested_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, language, level, question, score, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_language_progress(user_id: int, language: str) -> dict:
    """Get avg score per level for a language."""
    init_performance_tables()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT level, AVG(score) FROM language_test_scores
    WHERE user_id=? AND language=?
    GROUP BY level
    """, (user_id, language))
    rows = cursor.fetchall()
    conn.close()
    return {row[0]: round(row[1], 1) for row in rows}


def save_quiz_score(user_id: int, track: str, topic: str, score: int, total: int, percentage: int):
    init_performance_tables()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO quiz_scores (user_id, track, topic, score, total, percentage, taken_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, track, topic, score, total, percentage, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_quiz_history(user_id: int, track: str) -> list:
    init_performance_tables()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT topic, MAX(percentage) as best_score, COUNT(*) as attempts
    FROM quiz_scores WHERE user_id=? AND track=?
    GROUP BY topic
    ORDER BY best_score DESC
    """, (user_id, track))
    rows = cursor.fetchall()
    conn.close()
    return [{"topic": r[0], "best_score": r[1], "attempts": r[2]} for r in rows]


def get_peer_benchmark(user_id: int, category: str, user_score: int) -> dict:
    """Calculate where user stands among all users."""
    init_performance_tables()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Save this score
    cursor.execute("""
    INSERT INTO peer_scores (user_id, category, score, recorded_at)
    VALUES (?, ?, ?, ?)
    """, (user_id, category, user_score, datetime.now().isoformat()))

    # Get all scores for category
    cursor.execute("""
    SELECT score FROM peer_scores WHERE category=?
    """, (category,))
    all_scores = [row[0] for row in cursor.fetchall()]
    conn.commit()
    conn.close()

    if len(all_scores) <= 1:
        return {"percentile": 100, "better_than": 100, "total_users": 1}

    better_than = sum(1 for s in all_scores if user_score > s)
    percentile = int((better_than / len(all_scores)) * 100)
    return {
        "percentile": percentile,
        "better_than": percentile,
        "total_users": len(all_scores)
    }


def get_readiness_score(user_id: int) -> int:
    """
    Overall AI Readiness Score (0-100) based on:
    - Language test scores (40%)
    - Quiz scores (35%)
    - Quiz attempt breadth (25%)
    """
    init_performance_tables()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Language tests avg
    cursor.execute("SELECT AVG(score) FROM language_test_scores WHERE user_id=?", (user_id,))
    lang_avg = cursor.fetchone()[0] or 0
    lang_score = int((lang_avg / 10) * 100)

    # Quiz avg percentage
    cursor.execute("SELECT AVG(percentage) FROM quiz_scores WHERE user_id=?", (user_id,))
    quiz_avg = cursor.fetchone()[0] or 0

    # Quiz breadth (how many different topics)
    cursor.execute("SELECT COUNT(DISTINCT topic) FROM quiz_scores WHERE user_id=?", (user_id,))
    topics_count = cursor.fetchone()[0] or 0
    breadth_score = min(100, topics_count * 15)

    conn.close()

    overall = int(lang_score * 0.40 + quiz_avg * 0.35 + breadth_score * 0.25)
    return min(100, overall)
