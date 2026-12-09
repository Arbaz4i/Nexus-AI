import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class Memory:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user','assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_messages_user_id_id ON messages(user_id, id)")

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA journal_mode=WAL")
        return db

    def add(self, user_id: int, role: str, content: str):
        if role not in {"user", "assistant"}:
            raise ValueError("Invalid memory role")
        with self._connect() as db:
            db.execute(
                "INSERT INTO messages(user_id, role, content, created_at) VALUES(?,?,?,?)",
                (user_id, role, content, datetime.now(timezone.utc).isoformat()),
            )

    def history(self, user_id: int, limit: int):
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [{"role": role, "content": content} for role, content in reversed(rows)]

    def forget(self, user_id: int):
        with self._connect() as db:
            db.execute("DELETE FROM messages WHERE user_id=?", (user_id,))

    def count(self, user_id: int) -> int:
        with self._connect() as db:
            return db.execute("SELECT COUNT(*) FROM messages WHERE user_id=?", (user_id,)).fetchone()[0]
