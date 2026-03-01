import os
import sqlite3
from typing import List, Optional

from passlib.context import CryptContext

DB_PATH = os.getenv("DB_PATH", "/data/sqlite.db")
DEFAULT_USER = os.getenv("DEFAULT_USER", "admin")
DEFAULT_PASSWORD = os.getenv("DEFAULT_PASSWORD", "admin123")

_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _ensure_db_dir() -> None:
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)


def get_conn() -> sqlite3.Connection:
    _ensure_db_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
            """
        )
        conn.commit()

    if get_user(DEFAULT_USER) is None:
        create_user(DEFAULT_USER, DEFAULT_PASSWORD)


def create_user(username: str, password: str) -> None:
    password_hash = _pwd.hash(password)
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        conn.commit()


def get_user(username: str) -> Optional[sqlite3.Row]:
    with get_conn() as conn:
        cur = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cur.fetchone()


def verify_user(username: str, password: str) -> bool:
    row = get_user(username)
    if row is None:
        return False
    return _pwd.verify(password, row["password_hash"])


def list_users() -> List[str]:
    with get_conn() as conn:
        cur = conn.execute("SELECT username FROM users ORDER BY username")
        return [r["username"] for r in cur.fetchall()]
