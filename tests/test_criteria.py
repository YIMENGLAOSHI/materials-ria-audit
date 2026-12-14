# -*- coding: utf-8 -*-
import unittest, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import claims_check as C


class CriteriaRegression(unittest.TestCase):
    def test_matbench_disclosed_passes(self):
        self.assertEqual(C.audit(C.ANCHOR_MATBENCH), [])

    def test_metricflip_undeclared_fires(self):
        got = [f["judgment"] for f in C.audit(C.ANCHOR_METRICFLIP_UNDECLARED)]
        self.assertEqual(got, ["RIA-J-METRICFLIP"])

    def test_shadowdef_fires(self):
        got = [f["judgment"] for f in C.audit(C.ANCHOR_TOE_SHADOW)]
        self.assertEqual(got, ["RIA-J-SHADOWDEF"])

    def test_lk99_shadow_object_fires(self):
        got = [f["judgment"] for f in C.audit(C.ANCHOR_LK99)]
        self.assertEqual(got, ["RIA-J-SHADOWDEF"])

    def test_shadowdef_declared_suppresses(self):
        rec = {"id": "x", "product": "p", "release": {"claims_open": False},
               "claims": [{"text": "t", "headline": True}],
               "shadow_definition": {"present": True, "declared": True}}
        self.assertNotIn("RIA-J-SHADOWDEF", [f["judgment"] for f in C.audit(rec)])

    def test_metricflip_equal_metrics_no_fire(self):
        rec = {"id": "x", "product": "p", "release": {"claims_open": False}, "claims": [],
               "metric_flip": {"claimed_metric": "ROC-AUC", "actual_metric": "ROC-AUC", "declared": False}}
        self.assertNotIn("RIA-J-METRICFLIP", [f["judgment"] for f in C.audit(rec)])

    def test_anchor_verified_false_fires(self):
        rec = {"id": "x", "product": "p", "release": {"claims_open": False}, "claims": [],
               "anchors": [{"kind": "url", "value": "bad", "url": "http://x", "verified": False}]}
        self.assertIn("RIA-J-ANCHOR", [f["judgment"] for f in C.audit(rec)])

    def test_anchor_graph_fallback_confirms_ok(self):
        # verified 缺省 -> 回查 L0 图谱; 图谱里该 url 为 200/verified=true -> 不报缺陷
        import anchor_lookup as AL
        node = AL.find("matbench-repo")[0]
        rec = {"id": "x", "product": "p", "release": {"claims_open": False}, "claims": [],
               "anchors": [{"kind": "url", "value": node["url"], "url": node["url"], "verified": None}]}
        self.assertNotIn("RIA-J-ANCHOR", [f["judgment"] for f in C.audit(rec)])

    def test_resolve_known(self):
        import anchor_lookup as AL
        self.assertIsNotNone(AL.resolve(url="https://github.com/materialsproject/matbench"))
        self.assertIsNone(AL.resolve(url="https://nonexistent.example/zzz"))

    def test_find_and_stale(self):
        import anchor_lookup as AL
        self.assertTrue(len(AL.find("LK-99")) >= 1)
        self.assertTrue(AL._is_stale({"kind": "url", "checked_at": "2025-01-01T00:00:00", "recheck_after": "2025-07-01"}))
        self.assertFalse(AL._is_stale({"kind": "url", "checked_at": "2026-12-14T00:00:00", "recheck_after": "2027-06-12"}))


if __name__ == "__main__":
    unittest.main()
