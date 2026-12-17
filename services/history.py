import sqlite3
from contextlib import closing

import config


def _connect() -> sqlite3.Connection:
    return sqlite3.connect(config.DB_PATH)


def init_db() -> None:
    """Создаёт таблицу, если её ещё нет. Вызывается один раз при старте."""
    with closing(_connect()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                role       TEXT    NOT NULL,
                content    TEXT    NOT NULL,
                created_at TEXT    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_messages_user ON messages (user_id, id)"
        )
        conn.commit()


def get(user_id: int) -> list[dict]:
    """Возвращает последние MAX_HISTORY сообщений пользователя по порядку."""
    with closing(_connect()) as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages "
            "WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, config.MAX_HISTORY),
        ).fetchall()
    # выбрали от новых к старым, поэтому разворачиваем
    return [{"role": role, "content": content} for role, content in reversed(rows)]


def add(user_id: int, role: str, content: str) -> None:
    with closing(_connect()) as conn:
        conn.execute(
            "INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)",
            (user_id, role, content),
        )
        conn.commit()


def clear(user_id: int) -> None:
    with closing(_connect()) as conn:
        conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
        conn.commit()