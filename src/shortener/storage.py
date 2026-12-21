"""Робота з базою SQLite: створення таблиці, додавання, пошук, видалення."""
import sqlite3
from datetime import datetime, timedelta, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    code TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT,
    clicks INTEGER NOT NULL DEFAULT 0
)
"""


class CodeExistsError(Exception):
    """Код уже зайнятий."""


def now():
    return datetime.now(timezone.utc)


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    conn.commit()
    return conn


def add_link(conn, code, url, expires_in_days=None):
    """Зберігає посилання. Якщо код зайнятий, викидає CodeExistsError."""
    created = now()
    expires = created + timedelta(days=expires_in_days) if expires_in_days else None
    try:
        conn.execute(
            "INSERT INTO links (code, url, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (code, url, created.isoformat(), expires.isoformat() if expires else None),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise CodeExistsError(code)
    return get_link(conn, code)


def get_link(conn, code):
    return conn.execute("SELECT * FROM links WHERE code = ?", (code,)).fetchone()


def is_expired(link):
    if link["expires_at"] is None:
        return False
    return datetime.fromisoformat(link["expires_at"]) <= now()


def register_click(conn, code):
    conn.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
    conn.commit()


def list_links(conn, limit=50, offset=0):
    return conn.execute(
        "SELECT * FROM links ORDER BY created_at DESC LIMIT ? OFFSET ?", (limit, offset)
    ).fetchall()


def delete_link(conn, code):
    """Видаляє посилання. Повертає True, якщо воно існувало."""
    cur = conn.execute("DELETE FROM links WHERE code = ?", (code,))
    conn.commit()
    return cur.rowcount > 0
