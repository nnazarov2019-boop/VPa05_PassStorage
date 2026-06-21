"""
Модуль для работы с SQLite3 базой данных.
"""

import sqlite3

DB_FILE = "passwords.db"


def get_connection() -> sqlite3.Connection:
    """Возвращает подключение к SQLite БД."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Создаёт таблицы, если их нет."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS master_password (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                password_hash TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                login TEXT NOT NULL,
                password TEXT NOT NULL
            )
        """)
        conn.commit()


def is_master_password_set() -> bool:
    """Проверяет, установлен ли мастер-пароль."""
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) as cnt FROM master_password").fetchone()
        return row["cnt"] > 0


def get_master_password_hash() -> str | None:
    """Возвращает хеш мастер-пароля или None."""
    with get_connection() as conn:
        row = conn.execute("SELECT password_hash FROM master_password WHERE id = 1").fetchone()
        return row["password_hash"] if row else None


def set_master_password(password_hash: str) -> None:
    """Сохраняет хеш мастер-пароля."""
    with get_connection() as conn:
        conn.execute("DELETE FROM master_password")
        conn.execute("INSERT INTO master_password (id, password_hash) VALUES (1, ?)", (password_hash,))
        conn.commit()


def add_entry(title: str, login: str, encrypted_password: str) -> None:
    """Добавляет новую запись."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO entries (title, login, password) VALUES (?, ?, ?)",
            (title, login, encrypted_password),
        )
        conn.commit()


def get_entry(title: str) -> dict | None:
    """Возвращает запись по названию или None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT title, login, password FROM entries WHERE title = ?", (title,)
        ).fetchone()
        return dict(row) if row else None


def list_entries() -> list[dict]:
    """Возвращает список всех записей (название и логин)."""
    with get_connection() as conn:
        rows = conn.execute("SELECT title, login FROM entries ORDER BY title").fetchall()
        return [dict(r) for r in rows]


def delete_entry(title: str) -> bool:
    """Удаляет запись по названию. Возвращает True, если запись была удалена."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM entries WHERE title = ?", (title,))
        conn.commit()
        return cursor.rowcount > 0