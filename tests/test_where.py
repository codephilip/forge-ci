"""Where a run ran: skipped jobs never reach a runner, so they are neither self-hosted nor GitHub."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("FORGE_DB", ":memory:")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forge"))
import server  # noqa: E402

T = "2026-12-02T17:00:00Z"


class Where(unittest.TestCase):
    def setUp(self):
        server.db = server.DB(":memory:")
        p = mock.patch.dict(server.CFG, {"repos": ["acme/app"], "orgs": [], "runner_repos": [], "prom_url": ""})
        p.start()
        self.addCleanup(p.stop)
        server.db.x("""INSERT INTO runs(id, repo, name, title, branch, status, conclusion, attempt, created_at, started_at, updated_at)
                       VALUES (1, 'acme/app', 'CI', 't', 'staging', 'completed', 'failure', 1, ?, ?, ?)""", (T, T, T))

    def job(self, jid, labels, conclusion, runner):
        server.db.x("""INSERT INTO jobs(id, run_id, repo, name, status, conclusion, created_at, started_at, completed_at, runner, labels)
                       VALUES (?, 1, 'acme/app', ?, 'completed', ?, ?, ?, ?, ?, ?)""",
                    (jid, f"job{jid}", conclusion, T, T if runner else None, T, runner, json.dumps(labels)))

    def run_view(self):
        with mock.patch.object(server.S, "watched", ["acme/app"]):
            snap = server.build_snapshot()
        return next(r for r in snap["runs"] if r["id"] == 1)

    def test_skipped_github_jobs_dont_make_a_run_mixed(self):
        self.job(1, ["self-hosted", "ci-org"], "success", "ci1-1")
        self.job(2, ["self-hosted", "ci-org"], "failure", "ci1-2")
        self.job(3, ["ubuntu-latest"], "skipped", None)
        self.job(4, [], "skipped", None)
        r = self.run_view()
        self.assertEqual((r["self_hosted"], r["counted"]), (2, 2))

    def test_a_github_job_that_ran_still_counts(self):
        self.job(1, ["self-hosted", "ci-org"], "success", "ci1-1")
        self.job(2, ["ubuntu-latest"], "success", "GitHub Actions 1")
        r = self.run_view()
        self.assertEqual((r["self_hosted"], r["counted"]), (1, 2))


if __name__ == "__main__":
    unittest.main()
