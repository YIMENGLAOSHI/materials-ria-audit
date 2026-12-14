# -*- coding: utf-8 -*-
import unittest, os, sys, json, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import recheck as R


def _fixture():
    return {
        "version": "0.1", "schema_version": "0.2", "anchors": [
            {"id": "ok", "group": "G", "kind": "url", "url": "https://github.com/live",
             "verified": True, "http_status": 200, "checked_at": "2026-12-01T00:00:00",
             "recheck_after": "2027-06-01"},
            {"id": "dead", "group": "G", "kind": "url", "url": "https://github.com/gone",
             "verified": True, "http_status": 200, "checked_at": "2026-12-01T00:00:00",
             "recheck_after": "2027-06-01"},
            {"id": "overdue", "group": "G", "kind": "doi", "doi": "10.1/old",
             "verified": True, "http_status": 200, "checked_at": "2026-12-01T00:00:00",
             "recheck_after": "2026-01-01"},
            {"id": "flaky", "group": "G", "kind": "url", "url": "https://github.com/timeout",
             "verified": True, "http_status": 200, "checked_at": "2026-12-01T00:00:00",
             "recheck_after": "2027-06-01"},
            {"id": "metric", "group": "G", "kind": "metric", "value": "x"},
        ]
    }


ROUTER = {
    "https://github.com/live": (200, True),
    "https://github.com/gone": (404, False),
    "https://doi.org/10.1/old": (200, True),
    "https://github.com/timeout": (None, None),
}


class RecheckRegression(unittest.TestCase):
    def setUp(self):
        self._orig = R.uv.probe
        R.uv.probe = lambda url, timeout=20: ROUTER.get(url, (None, None))
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "anchors.json")
        json.dump(_fixture(), open(self.path, "w", encoding="utf-8"), ensure_ascii=False)

    def tearDown(self):
        R.uv.probe = self._orig

    def _run(self, **kw):
        return R.run(path=self.path, **kw)

    def test_classifies_live_dead_overdue_unreachable(self):
        rep = self._run()
        s = rep["summary"]
        # state ∈ {live, dead, unreachable}; overdue 是正交标记(live+过期同时成立)
        self.assertEqual(s["live"], 2)        # ok + overdue 均为 v=True
        self.assertEqual(s["dead"], 1)
        self.assertEqual(s["overdue"], 1)     # overdue 节点也计入 overdue
        self.assertEqual(s["unreachable"], 1)
        self.assertIn("dead", rep["dead_ids"])
        self.assertIn("overdue", rep["overdue_ids"])
        self.assertTrue(s["drift"])

    def test_only_unreachable_is_not_drift(self):
        # all urls time out -> no dead/overdue-live -> no drift
        R.uv.probe = lambda url, timeout=20: (None, None)
        rep = self._run()
        self.assertEqual(rep["summary"]["drift"], False)
        self.assertEqual(rep["summary"]["dead"], 0)

    def test_check_does_not_write_file(self):
        before = open(self.path, encoding="utf-8").read()
        self._run()  # commit defaults False
        after = open(self.path, encoding="utf-8").read()
        self.assertEqual(before, after)

    def test_commit_writes_back_verified(self):
        self._run(commit=True)
        data = json.load(open(self.path, encoding="utf-8"))
        by_id = {a["id"]: a for a in data["anchors"]}
        self.assertFalse(by_id["dead"]["verified"])
        self.assertEqual(by_id["dead"]["http_status"], 404)
        self.assertTrue(by_id["ok"]["verified"])

    def test_metric_node_skipped(self):
        rep = self._run()
        self.assertNotIn("metric", [c["id"] for c in rep["checked"]])
        self.assertEqual(rep["summary"]["total"], 4)  # 只统计 url/doi


if __name__ == "__main__":
    unittest.main()
