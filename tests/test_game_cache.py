"""Persistent analysis cache isolates errors/mocks and honors signatures."""

from pathlib import Path
import tempfile
import unittest

from core.game_cache import GameAnalysisCache


class GameAnalysisCacheTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = GameAnalysisCache(Path(temp.name) / "cache" / "games.sqlite3")

    def test_persists_valid_records_and_invalidates_on_signature_change(self):
        record = {"signature": "sig-1", "blunders": [{"played_move": "Qh5"}], "is_mock": False, "player_moves": 10}
        self.cache.put("quick", "https://chess.com/game/1", "sig-1", record)
        reopened = GameAnalysisCache(self.cache.path)
        self.assertEqual(reopened.get("quick", "https://chess.com/game/1", "sig-1"), record)
        self.assertIsNone(reopened.get("quick", "https://chess.com/game/1", "sig-2"))
        self.assertIsNone(reopened.get("every_move", "https://chess.com/game/1", "sig-1"))

    def test_skips_mock_and_error_records(self):
        self.cache.put("quick", "url-mock", "sig", {"signature": "sig", "is_mock": True, "blunders": []})
        self.cache.put("quick", "url-err", "sig", {"signature": "sig", "error": "failed"})
        self.cache.put("quick", "url-det", "sig", {"signature": "sig", "detailed_error": "failed"})
        for url in ("url-mock", "url-err", "url-det"):
            self.assertIsNone(self.cache.get("quick", url, "sig"))


if __name__ == "__main__":
    unittest.main()
