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


if __name__ == "__main__":
    unittest.main()
