# -*- coding: utf-8 -*-
import unittest, os, sys, json, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import receipt_check as RC


class ReceiptCheck(unittest.TestCase):
    def test_live_graph_clean(self):
        r = RC.check()
        self.assertTrue(r["audited"] >= 10, r)
        self.assertEqual(r["corrupted"], [])
        self.assertEqual(r["stale"], [])
        self.assertTrue(r["ok"])

    def _write(self, nodes):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "anchors.json")
        json.dump({"anchors": nodes}, open(p, "w", encoding="utf-8"))
        return p

    def test_dead_anchor_flags_dependent_finding_stale(self):
        nodes = [
            {"id": "paperA", "kind": "doi", "doi": "10.1/x", "verified": False},
            {"id": "findingA", "kind": "finding", "value": "cites 10.1/x",
             "audit_core_sha256": "a" * 64, "audit_flags": ["RIA-J-SHADOWDEF"]},
        ]
        r = RC.check(self._write(nodes))
        self.assertFalse(r["ok"])
        self.assertTrue(any(s["id"] == "findingA" for s in r["stale"]))

    def test_dead_self_doi_node_stale(self):
        nodes = [{"id": "paperB", "kind": "doi", "doi": "10.1/y", "verified": False,
                  "audit_core_sha256": "b" * 64, "audit_flags": []}]
        r = RC.check(self._write(nodes))
        self.assertTrue(any(s["id"] == "paperB" for s in r["stale"]))

    def test_corrupted_hash_detected(self):
        nodes = [{"id": "findingC", "kind": "finding", "audit_core_sha256": "notahex"}]
        r = RC.check(self._write(nodes))
        self.assertIn("findingC", r["corrupted"])

    def test_growth_alone_not_stale(self):
        # 仅新增无关节点不应触发失效
        nodes = [
            {"id": "paperD", "kind": "doi", "doi": "10.1/d", "verified": True,
             "audit_core_sha256": "d" * 64},
            {"id": "unrelated", "kind": "url", "url": "https://x", "verified": True},
        ]
        r = RC.check(self._write(nodes))
        self.assertTrue(r["ok"])

    def test_depends_on_field_propagates_staleness(self):
        # 显式 depends_on: finding 依赖的 doi 死掉 → finding 标 stale（即使 finding 文本无该 doi）
        nodes = [
            {"id": "paperE", "kind": "doi", "doi": "10.1/e", "verified": False},
            {"id": "findingE", "kind": "finding", "value": "无 doi 字样的结论",
             "depends_on": ["10.1/e"], "audit_core_sha256": "e" * 64,
             "audit_flags": ["RIA-J-SHADOWDEF"]},
        ]
        r = RC.check(self._write(nodes))
        self.assertFalse(r["ok"])
        self.assertTrue(any(s["id"] == "findingE" for s in r["stale"]))


if __name__ == "__main__":
    unittest.main()
