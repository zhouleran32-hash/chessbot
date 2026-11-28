"""Best First board mark for one player, stored beside Primer progress."""

from contextlib import closing
from pathlib import Path
import sqlite3


class PathProgress:
    def __init__(self, path: str | Path, player: str):
        self.path = Path(path)
        self.player = player.strip().casefold() or "local-learner"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS path_levels (
                    player TEXT NOT NULL,
                    level TEXT NOT NULL,
                    stars INTEGER NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (player, level)
                )
            """)

    def record(self, level: str, stars: int) -> None:
        if stars not in {1, 2, 3}:
            raise ValueError("Stars are 1, 2, or 3.")
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            with connection:
                connection.execute("""
                    INSERT INTO path_levels (player, level, stars, attempts)
                    VALUES (?, ?, ?, 1)
                    ON CONFLICT(player, level) DO UPDATE SET
                        stars = MAX(path_levels.stars, excluded.stars),
                        attempts = path_levels.attempts + 1
                """, (self.player, level, stars))

    def earned(self) -> dict[str, int]:
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            rows = connection.execute(
                "SELECT level, stars FROM path_levels WHERE player=?",
                (self.player,),
            )
            return {level: stars for level, stars in rows}
