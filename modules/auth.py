import sqlite3
import hashlib
from modules.database import init_db, DB_NAME

init_db()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(full_name, email, password, college, branch, graduation_year):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO users (full_name, email, password, college, branch, graduation_year)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (full_name, email, hash_password(password), college, branch, graduation_year))
        conn.commit()
        conn.close()
        return True, "Registration Successful!"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Email already exists."


def login_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM users WHERE email=? AND password=?
    """, (email, hash_password(password)))
    user = cursor.fetchone()
    conn.close()
    return user


def save_user_track(user_id: int, track: str):
    """Save user's career track choice (IT or Government)."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET user_track=? WHERE id=?", (track, user_id))
    conn.commit()
    conn.close()


def get_user_track(user_id: int) -> str:
    """Get user's saved career track."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_track FROM users WHERE id=?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row and row[0] else ""


def update_social_links(user_id, linkedin="", github="", youtube="", instagram="", portfolio="", leetcode_username=""):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE users SET linkedin=?, github=?, youtube=?, instagram=?, portfolio=?, leetcode_username=?
    WHERE id=?
    """, (linkedin, github, youtube, instagram, portfolio, leetcode_username, user_id))
    conn.commit()
    conn.close()


def update_user_password(user_id: int, current_password: str, new_password: str):
    """Verify current password and update to new password."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE id=?", (user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return False, "User account not found."
    if row[0] != hash_password(current_password):
        conn.close()
        return False, "Current password is incorrect."
    cursor.execute("UPDATE users SET password=? WHERE id=?", (hash_password(new_password), user_id))
    conn.commit()
    conn.close()
    return True, "Password updated successfully!"