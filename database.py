import sqlite3
import hashlib
from datetime import datetime

DB_PATH = "blogapp.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT    UNIQUE NOT NULL,
            email      TEXT    UNIQUE NOT NULL,
            password   TEXT    NOT NULL,
            created_at TEXT    NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS blogs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            topic      TEXT    NOT NULL,
            content    TEXT    NOT NULL,
            wiki_used  INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(username: str, email: str, password: str):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, email, password, created_at) VALUES (?, ?, ?, ?)",
            (username.strip(), email.strip().lower(), hash_password(password), datetime.now().isoformat()),
        )
        conn.commit()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError as e:
        if "username" in str(e):
            return False, "Username already taken."
        return False, "Email already registered."
    finally:
        conn.close()


def login_user(username: str, password: str):
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username.strip(), hash_password(password)),
    ).fetchone()
    conn.close()
    return user


def save_blog(user_id: int, topic: str, content: str, wiki_used: bool):
    conn = get_connection()
    conn.execute(
        "INSERT INTO blogs (user_id, topic, content, wiki_used, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, topic, content, int(wiki_used), datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_user_blogs(user_id: int):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM blogs WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_blog(blog_id: int, user_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM blogs WHERE id = ? AND user_id = ?", (blog_id, user_id))
    conn.commit()
    conn.close()


def get_user_stats(user_id: int):
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM blogs WHERE user_id = ?", (user_id,)).fetchone()[0]
    wiki  = conn.execute("SELECT COUNT(*) FROM blogs WHERE user_id = ? AND wiki_used = 1", (user_id,)).fetchone()[0]
    conn.close()
    return {"total": total, "wiki": wiki}