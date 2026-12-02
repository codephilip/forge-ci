"""Test-log fetching: a GitHub outage is retried later, a missing log is recorded once."""
import io
import json
import os
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

os.environ.setdefault("FORGE_DB", ":memory:")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forge"))
import server  # noqa: E402

T = "2099-01-01T00:00:00Z"


class TestLogs(unittest.TestCase):
    def setUp(self):
        server.db = server.DB(":memory:")
        server.db.x("INSERT INTO runs(id, repo, name) VALUES (1, 'acme/app', 'CI')")
        server.db.x("""INSERT INTO jobs(id, run_id, repo, name, status, conclusion, completed_at, steps)
                       VALUES (7, 1, 'acme/app', 'Unit tests', 'completed', 'success', ?, ?)""",
                    (T, json.dumps([{"name": "npm test"}])))

    def sync(self, exc):
        with mock.patch.object(server.gh, "raw", side_effect=exc), mock.patch.object(server.gh, "throttled", return_value=False):
            server.sync_test_results()
        return server.db.one("SELECT kind FROM test_results WHERE job_id=7")

    def test_storage_503_is_retried_later(self):
        e = urllib.error.HTTPError("https://blob", 503, "Egress is over the account limit.", {}, io.BytesIO())
        self.assertIsNone(self.sync(e))

    def test_api_502_is_retried_later(self):
        self.assertIsNone(self.sync(RuntimeError("GET /repos/acme/app/actions/jobs/7/logs -> 502")))

    def test_gone_log_is_recorded_once(self):
        self.assertEqual(self.sync(RuntimeError("GET /repos/acme/app/actions/jobs/7/logs -> 410"))["kind"], "unavailable")


if __name__ == "__main__":
    unittest.main()
