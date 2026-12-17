import sqlite3
from datetime import datetime
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    starts_at TEXT NOT NULL,
    recurrence TEXT NOT NULL DEFAULT 'none'
        CHECK(recurrence IN ('none', 'weekly', 'yearly')),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source TEXT NOT NULL DEFAULT 'local',
    external_id TEXT
);
CREATE TABLE IF NOT EXISTS sent_reminders (
    event_id INTEGER NOT NULL,
    occurrence TEXT NOT NULL,
    minutes_before INTEGER NOT NULL,
    sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(event_id, occurrence, minutes_before),
    FOREIGN KEY(event_id) REFERENCES events(id) ON DELETE CASCADE
);
"""


class Database:
    def __init__(self, path: Path):
        self.path = path
        self.init()

    def connect(self):
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def init(self):
        with self.connect() as connection:
            connection.executescript(SCHEMA)
            columns = {row[1] for row in connection.execute("PRAGMA table_info(events)")}
            if "source" not in columns:
                connection.execute("ALTER TABLE events ADD COLUMN source TEXT NOT NULL DEFAULT 'local'")
            if "external_id" not in columns:
                connection.execute("ALTER TABLE events ADD COLUMN external_id TEXT")
            connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_events_external ON events(source, external_id) WHERE external_id IS NOT NULL"
            )

    def add_event(self, title: str, starts_at: datetime, recurrence: str, notes: str = ""):
        if recurrence not in {"none", "weekly", "yearly"}:
            raise ValueError("Invalid recurrence")
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO events(title, starts_at, recurrence, notes) VALUES (?, ?, ?, ?)",
                (title.strip(), starts_at.isoformat(), recurrence, notes.strip()),
            )

    def events(self):
        with self.connect() as connection:
            return [dict(row) for row in connection.execute("SELECT * FROM events ORDER BY starts_at")]

    def delete_event(self, event_id: int):
        with self.connect() as connection:
            connection.execute("DELETE FROM events WHERE id = ? AND source = 'local'", (event_id,))

    def sync_google_events(self, events: list[dict]):
        external_ids = {event["external_id"] for event in events}
        with self.connect() as connection:
            for event in events:
                connection.execute(
                    """INSERT INTO events(title, starts_at, recurrence, notes, source, external_id)
                       VALUES (?, ?, 'none', ?, 'google', ?)
                       ON CONFLICT DO UPDATE SET
                         title=excluded.title, starts_at=excluded.starts_at, notes=excluded.notes""",
                    (event["title"], event["starts_at"], event.get("notes", ""), event["external_id"]),
                )
            existing = connection.execute("SELECT external_id FROM events WHERE source='google'").fetchall()
            stale = [row[0] for row in existing if row[0] not in external_ids]
            connection.executemany(
                "DELETE FROM events WHERE source='google' AND external_id=?",
                [(external_id,) for external_id in stale],
            )

    def was_sent(self, event_id: int, occurrence: str, minutes: int) -> bool:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM sent_reminders WHERE event_id=? AND occurrence=? AND minutes_before=?",
                (event_id, occurrence, minutes),
            ).fetchone()
            return row is not None

    def mark_sent(self, event_id: int, occurrence: str, minutes: int):
        with self.connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO sent_reminders(event_id, occurrence, minutes_before) VALUES (?, ?, ?)",
                (event_id, occurrence, minutes),
            )

