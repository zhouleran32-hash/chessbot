"""When a cleared board should come back."""

from contextlib import closing
from datetime import date, datetime
from pathlib import Path
import sqlite3

from core.study_plan import advance_review


class ReviewSchedule:
    def __init__(self, path: str | Path, player: str):
        self.path = Path(path)
        self.player = player.strip().casefold() or "local-learner"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS review_due (
                    player TEXT NOT NULL,
                    course TEXT NOT NULL,
                    lesson TEXT NOT NULL,
                    stage INTEGER NOT NULL,
                    due TEXT,
                    PRIMARY KEY (player, course, lesson)
                )
            """)

    def _row(self, connection, course: str, lesson: str):
        return connection.execute(
            "SELECT stage, due FROM review_due WHERE player=? AND course=? AND lesson=?",
            (self.player, course, lesson),
        ).fetchone()

    def _write(self, connection, course: str, lesson: str, stage: int, due: date | None) -> None:
        connection.execute("""
            INSERT INTO review_due (player, course, lesson, stage, due)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(player, course, lesson) DO UPDATE SET
                stage=excluded.stage, due=excluded.due
        """, (self.player, course, lesson, stage, due.isoformat() if due else None))

    def cleared(self, course: str, lesson: str, today: date) -> None:
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            with connection:
                row = self._row(connection, course, lesson)
                if row and row[0] >= 1:
                    return
                stage, due = advance_review(0, today, correct=True, first_clear=True)
                self._write(connection, course, lesson, stage, due)

    def reviewed(self, course: str, lesson: str, correct: bool, today: date) -> None:
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            with connection:
                row = self._row(connection, course, lesson)
                stage = row[0] if row else 1
                stage, due = advance_review(stage, today, correct=correct, first_clear=False)
                self._write(connection, course, lesson, stage, due)

    def due(self, today: date) -> list[tuple[str, str]]:
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            rows = connection.execute(
                """
                SELECT course, lesson, due FROM review_due
                WHERE player=? AND stage<3 AND due IS NOT NULL AND due<=?
                ORDER BY due, course, lesson
                """,
                (self.player, today.isoformat()),
            )
            return [(course, lesson) for course, lesson, _due in rows]


def parse_day(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()
