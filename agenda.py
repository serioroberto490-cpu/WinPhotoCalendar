import sqlite3
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Entry:
    kind: str
    title: str = ""
    body: str = ""
    day: date | None = None
    start_minute: int | None = None
    duration: int | None = None
    color: str | None = None
    id: int | None = None


class Agenda:
    def __init__(self, path: Path):
        self.path = path
        self.initialized = False

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path, timeout=1)) as db:
            if not self.initialized:
                # Initialize both objects atomically; an interrupted first run is retryable.
                with db:
                    db.execute("BEGIN")
                    db.execute("""
                        CREATE TABLE IF NOT EXISTS entries (
                            id INTEGER PRIMARY KEY,
                            kind TEXT NOT NULL CHECK (kind IN ('note', 'event')),
                            title TEXT NOT NULL CHECK (length(trim(title)) > 0),
                            body TEXT NOT NULL,
                            day TEXT,
                            start_minute INTEGER,
                            duration INTEGER,
                            color TEXT,
                            CHECK (
                                (kind = 'note' AND start_minute IS NULL
                                    AND duration IS NULL AND color IS NULL)
                                OR (kind = 'event' AND day IS NOT NULL AND color IS NOT NULL
                                    AND ((start_minute IS NULL AND duration IS NULL)
                                         OR (start_minute IS NOT NULL AND duration IS NOT NULL
                                             AND start_minute BETWEEN 0 AND 1439
                                             AND duration BETWEEN 1 AND 1440)))
                            )
                        )
                    """)
                    db.execute("CREATE INDEX IF NOT EXISTS entries_day ON entries(day, kind, start_minute)")
                self.initialized = True
            db.row_factory = sqlite3.Row
            with db:
                yield db

    def entries(self, day=None, *, undated_only=False):
        with self.connect() as db:
            if day is not None:
                rows = db.execute("""
                    SELECT * FROM entries WHERE day = ?
                    ORDER BY kind, start_minute, id
                """, (day.isoformat(),))
            elif undated_only:
                rows = db.execute("SELECT * FROM entries WHERE day IS NULL ORDER BY id DESC")
            else:
                rows = db.execute("""
                    SELECT * FROM entries WHERE kind = 'note' ORDER BY day DESC, id DESC
                """)
            return [
                Entry(row["kind"], row["title"], row["body"],
                      date.fromisoformat(row["day"]) if row["day"] else None,
                      row["start_minute"], row["duration"], row["color"], row["id"])
                for row in rows
            ]

    def month_days(self, month):
        prefix = month.isoformat()[:8]
        with self.connect() as db:
            rows = db.execute("""
                SELECT day, kind FROM entries WHERE day BETWEEN ? AND ? GROUP BY day, kind
            """, (prefix + "01", prefix + "31"))
            return {(int(row["day"][-2:]), row["kind"]) for row in rows}

    def event_count(self, day):
        with self.connect() as db:
            return db.execute(
                "SELECT count(*) FROM entries WHERE day = ? AND kind = 'event'",
                (day.isoformat(),),
            ).fetchone()[0]

    def save(self, entry):
        values = (entry.kind, entry.title, entry.body, entry.day.isoformat() if entry.day else None,
                  entry.start_minute, entry.duration, entry.color)
        with self.connect() as db:
            if entry.id is None:
                db.execute("""
                    INSERT INTO entries (kind, title, body, day, start_minute, duration, color)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, values)
            else:
                result = db.execute("""
                    UPDATE entries SET kind = ?, title = ?, body = ?, day = ?,
                                       start_minute = ?, duration = ?, color = ?
                    WHERE id = ?
                """, (*values, entry.id))
                if result.rowcount != 1:
                    raise sqlite3.DatabaseError("Voce non trovata.")

    def delete(self, entry):
        with self.connect() as db:
            db.execute("DELETE FROM entries WHERE id = ?", (entry.id,))
