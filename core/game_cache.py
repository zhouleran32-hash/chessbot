"""Persistent SQLite cache for analyzed games and Stockfish reports."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import time


class GameAnalysisCache:
    """Store completed game analyses in ``data/cache/games.sqlite3``."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS analysis_cache (
                    kind TEXT NOT NULL,
                    game_url TEXT NOT NULL,
                    signature TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    updated_at REAL NOT NULL,
                    PRIMARY KEY (kind, game_url, signature)
                )
            """)

    def get(self, kind: str, game_url: str, signature: str) -> dict | None:
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            row = connection.execute(
                "SELECT payload FROM analysis_cache WHERE kind=? AND game_url=? AND signature=?",
                (kind, game_url, signature),
            ).fetchone()
        if not row:
            return None
        try:
            data = json.loads(row[0])
        except ValueError:
            return None
        if not isinstance(data, dict) or data.get("signature") != signature:
            return None
        if data.get("error") or data.get("detailed_error"):
            return None
        return data

    def put(self, kind: str, game_url: str, signature: str, record: dict) -> None:
        if not isinstance(record, dict) or record.get("error") or record.get("detailed_error"):
            return
        if record.get("is_mock"):
            return
        payload = json.dumps(record, ensure_ascii=False)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO analysis_cache (kind, game_url, signature, payload, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(kind, game_url, signature) DO UPDATE SET
                        payload=excluded.payload,
                        updated_at=excluded.updated_at
                    """,
                    (kind, game_url, signature, payload, time.time()),
                )
