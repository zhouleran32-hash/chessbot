"""Best mark per player for First board."""

from pathlib import Path
import tempfile
import unittest

from core.path_progress import PathProgress


class PathProgressTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "cache" / "primer.sqlite3"

    def test_best_mark_survives_and_stays_with_one_player(self):
        progress = PathProgress(self.path, "Alice")
        progress.record("square-name", 1)
        progress.record("square-name", 3)
        progress.record("square-name", 2)
        reopened = PathProgress(self.path, "alice")
        self.assertEqual(reopened.earned(), {"square-name": 3})
        self.assertEqual(PathProgress(self.path, "bob").earned(), {})

    def test_attempts_count_resolutions_and_reject_a_zero(self):
        from contextlib import closing
        import sqlite3

        progress = PathProgress(self.path, "local-learner")
        progress.record("rook-rank", 2)
        progress.record("rook-rank", 2)
        with closing(sqlite3.connect(self.path)) as connection:
            attempts = connection.execute(
                "SELECT attempts FROM path_levels WHERE player=? AND level=?",
                ("local-learner", "rook-rank"),
            ).fetchone()[0]
        self.assertEqual(attempts, 2)
        with self.assertRaises(ValueError):
            progress.record("rook-rank", 0)
