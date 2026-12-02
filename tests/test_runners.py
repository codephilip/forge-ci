"""Runner sync: deregistered runners leave the board, whatever scope they were in."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("FORGE_DB", ":memory:")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forge"))
import server  # noqa: E402


def runner(rid, name):
    return {"id": rid, "name": name, "status": "online", "busy": False, "labels": [{"name": "self-hosted"}]}


class SyncRunners(unittest.TestCase):
    def setUp(self):
        server.db = server.DB(":memory:")
        self.cfg = mock.patch.dict(server.CFG, {"orgs": ["acme"], "runner_repos": ["acme/app"]})
        self.cfg.start()
        self.addCleanup(self.cfg.stop)

    def sync(self, listings):
        def get(path, params=None):
            if path not in listings:
                raise RuntimeError(f"GET {path} -> 404 Not Found")
            return {"runners": listings[path]}
        with mock.patch.object(server.gh, "get", side_effect=get):
            server.sync_runners()
        return sorted(r["name"] for r in server.db.q("SELECT name FROM runners"))

    def test_deregistered_repo_runner_is_dropped(self):
        self.sync({"/orgs/acme/actions/runners": [], "/repos/acme/app/actions/runners": [runner(1, "old"), runner(2, "perf")]})
        names = self.sync({"/orgs/acme/actions/runners": [], "/repos/acme/app/actions/runners": [runner(2, "perf")]})
        self.assertEqual(names, ["perf"])

    def test_scope_with_no_runners_left_is_emptied(self):
        self.sync({"/orgs/acme/actions/runners": [runner(5, "org-1")], "/repos/acme/app/actions/runners": []})
        names = self.sync({"/orgs/acme/actions/runners": [], "/repos/acme/app/actions/runners": []})
        self.assertEqual(names, [])

    def test_runners_of_an_unwatched_repo_are_dropped(self):
        server.db.x("INSERT INTO runners(key, scope, name, status) VALUES (?,?,?,?)",
                    ("repo:gone/repo/9", "repo:gone/repo", "ghost", "online"))
        names = self.sync({"/orgs/acme/actions/runners": [runner(5, "org-1")], "/repos/acme/app/actions/runners": []})
        self.assertEqual(names, ["org-1"])

    def test_failed_listing_keeps_what_was_known(self):
        self.sync({"/orgs/acme/actions/runners": [runner(5, "org-1")], "/repos/acme/app/actions/runners": []})
        def boom(path, params=None):
            raise RuntimeError(f"GET {path} -> 401 Bad credentials")
        with mock.patch.object(server.gh, "get", side_effect=boom):
            server.sync_runners()
        self.assertEqual([r["name"] for r in server.db.q("SELECT name FROM runners")], ["org-1"])


if __name__ == "__main__":
    unittest.main()
