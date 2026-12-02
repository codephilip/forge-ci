"""AI cost guards: the daily ceiling holds across calls and resets by day."""
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

os.environ.setdefault("FORGE_DB", ":memory:")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forge"))
import server  # noqa: E402


class DailyCap(unittest.TestCase):
    def setUp(self):
        server.db = server.DB(":memory:")
        p = mock.patch.dict(server.CFG, {"ai_daily_max": 3})
        p.start()
        self.addCleanup(p.stop)

    def test_stops_at_the_ceiling(self):
        self.assertEqual([server.ai_daily_ok() for _ in range(5)], [True, True, True, False, False])

    def test_a_new_day_starts_over(self):
        with mock.patch.object(server, "ai_day", return_value="2026-12-01"):
            for _ in range(3):
                server.ai_daily_ok()
            self.assertFalse(server.ai_daily_ok())
        with mock.patch.object(server, "ai_day", return_value="2026-12-02"):
            self.assertTrue(server.ai_daily_ok())

    def test_tokens_are_added_to_the_day(self):
        server.ai_daily_ok()
        server.ai_record_tokens(SimpleNamespace(input_tokens=1200, output_tokens=300))
        server.ai_record_tokens(SimpleNamespace(input_tokens=800, output_tokens=200))
        row = server.db.one("SELECT calls, input_tokens, output_tokens FROM ai_usage WHERE day=?", (server.ai_day(),))
        self.assertEqual((row["calls"], row["input_tokens"], row["output_tokens"]), (1, 2000, 500))


if __name__ == "__main__":
    unittest.main()
