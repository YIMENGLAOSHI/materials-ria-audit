#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""claims_check.py — 材料科学主张确定性判据组（委托给 ria-lint 引擎，单一事实源）。

判据实现不在本仓重复维护，而是 `import ria_lint`（github.com/yimeng2026/ria-lint）；
ANCHOR 回查注入本仓权威图谱 registry/anchors.json。本仓保留：材料案例夹具、selftest、
CLI 与图谱/criteria 的权威维护。判据（见 registry/criteria.json）：
  RIA-J-ANCHOR         主张锚点(URL/DOI)须带存在性核验状态（verified=false⇒缺陷）
  RIA-J-HEADLINE       少数任务驱动的均值领先须并列分解
  RIA-J-BENCHLEAK      公开基准均分标题须声明泄漏筛查
  RIA-J-ENDPOINT       替代终点宣称"胜过人/达标"须声明终点类型
  RIA-J-LICENSE        宣称开源须有 license 登记
  RIA-J-COUNTERFACTUAL 合成/数字孪生充当对照须声明对照设计
  RIA-J-REGSTATUS      监管认可/对齐须区分 final/draft/厂商自述
  RIA-J-MODELTRANSPARENCY 影响决策的专有模型须可复算或第三方核查
  RIA-J-SHADOWDEF      结论关于替身对象/定义却未声明（TOE riemannZeta / LK-99 Cu2S）
  RIA-J-METRICFLIP     标称指标与实算指标不符且未声明（Matbench ROC-AUC=BA）

用法：
  pip install "ria-lint @ git+https://github.com/yimeng2026/ria-lint.git@v0.4.0"
  python tools/claims_check.py check FILE...
  python tools/claims_check.py selftest
退出码：0 无缺陷，1 存在缺陷，2 用法错误。
"""
from __future__ import annotations
import json, sys

import ria_lint as RL          # 判据引擎单一事实源: github.com/yimeng2026/ria-lint
from anchor_lookup import resolve as _graph_resolve   # 本仓 registry/anchors.json = 图谱权威源


def _graph_status(a):
    """ANCHOR 回查注入: 用本仓权威图谱(而非 ria-lint 的 bundled 镜像)。"""
    g = _graph_resolve(url=a.get("url"), doi=a.get("doi"))
    return g.get("verified") if g else None


def audit(record):
    """委托给 ria-lint 确定性引擎；ANCHOR 回查注入本仓权威图谱 → 判据代码单一事实源。

    返回缺陷 flag 列表（每条含 judgment/claim/detail/action）。只判披露/主张-证据一致性，
    不判科学效果真伪；引擎本身零网络。
    """
    return RL.audit(record, anchor_resolver=_graph_status)


# ------------------------------------------------ 锚点案例（回归用）
ANCHOR_MATBENCH = {  # 已披露的替身指标 → 正控，不误报
    "id": "MATBENCH-DECLARED", "product": "Matbench v0.1 classification (ROC-AUC=BA, disclosed)",
    "release": {"claims_open": True, "code_url": "https://github.com/materialsproject/matbench", "license": "BSD-3-Clause"},
    "evaluation": {"leakage_screening": {"declared": True}},
    "claims": [{"text": "分类榜以 ROC-AUC 排序", "headline": True}],
    "metric_flip": {"claimed_metric": "ROC-AUC", "actual_metric": "balanced_accuracy@0.5", "declared": True},
    "anchors": [{"kind": "url", "value": "matbench", "url": "https://github.com/materialsproject/matbench", "verified": True}],
}
ANCHOR_METRICFLIP_UNDECLARED = {  # 未声明的替身指标 → 必须触发
    "id": "MF-UNDECLARED", "product": "hypothetical-leaderboard",
    "release": {"claims_open": False},
    "claims": [{"text": "榜首按 ROC-AUC", "headline": True}],
    "metric_flip": {"claimed_metric": "ROC-AUC", "actual_metric": "balanced_accuracy@0.5", "declared": False},
}
ANCHOR_TOE_SHADOW = {  # 替身定义 → 必须触发
    "id": "TOE-SHADOW", "product": "TOE-SYLVA (riemannZeta shadow def)",
    "release": {"claims_open": False},
    "claims": [{"text": "已形式化证明 RH 相关结论", "headline": True}],
    "shadow_definition": {"present": True, "declared": False, "note": "自定义 riemannZeta 遮蔽 Mathlib 权威定义"},
}
ANCHOR_LK99 = {  # 替身对象（杂质相）冒充所声称主相 → SHADOWDEF 触发
    "id": "LK99", "product": "LK-99 room-temperature superconductor claim",
    "release": {"claims_open": False},
    "claims": [{"text": "首个室温常压超导体（Tc≥400K）", "headline": True}],
    "shadow_definition": {"present": True, "declared": False,
                          "note": "超导证据(电阻骤降/部分悬浮)可归因于 Cu2S 杂质相变, 结论只关于杂质替身而非所声称的 LK-99 主相"},
    "anchors": [{"kind": "url", "value": "arXiv claim", "url": "https://arxiv.org/abs/2307.12008", "verified": True}],
}


def selftest():
    ok = True
    def check(name, rec, want):
        nonlocal ok
        got = sorted({f["judgment"] for f in audit(rec)})
        if got != sorted(want):
            ok = False; print("FAIL", name, "want", sorted(want), "got", got)
        else:
            print("PASS", name, got or "(none)")
    check("matbench-disclosed (正控)", ANCHOR_MATBENCH, [])
    check("metricflip-undeclared", ANCHOR_METRICFLIP_UNDECLARED, ["RIA-J-METRICFLIP"])
    check("toe-shadow-def", ANCHOR_TOE_SHADOW, ["RIA-J-SHADOWDEF"])
    check("lk99-shadow-object", ANCHOR_LK99, ["RIA-J-SHADOWDEF"])
    return 0 if ok else 1


def _local_provenance():
    """回执固化"依据什么": 本仓权威图谱 anchors 数组 + criteria 的 sha256（与镜像同算法可比）。"""
    import os
    from ria_lint import receipt as RC
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "registry")
    anchors = json.load(open(os.path.join(root, "anchors.json"), encoding="utf-8"))["anchors"]
    crit = json.load(open(os.path.join(root, "criteria.json"), encoding="utf-8"))
    return {
        "anchors_sha256": RC.sha_array(anchors),
        "criteria_sha256": RC.sha_array(crit),
        "node_count": len(anchors),
        "judgment_count": len(crit.get("judgments", [])),
        "source": "materials-ria-audit authoritative registry",
    }


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 3 and argv[1] == "check":
        bad = 0
        for path in argv[2:]:
            rec = json.load(open(path, encoding="utf-8"))
            flags = audit(rec)
            print(f"[{rec.get('id', path)}] flags={len(flags)}")
            for x in flags:
                bad += 1
                print("  -", x["judgment"], "|", x["detail"], "|", x["action"])
        return 1 if bad else 0
    if len(argv) >= 3 and argv[1] == "receipt":
        from ria_lint import receipt as RC
        prov = _local_provenance()
        bad = 0
        for path in argv[2:]:
            rec = json.load(open(path, encoding="utf-8"))
            flags = audit(rec)
            bad += len(flags)
            r = RC.build_receipt(flags, record_id=rec.get("id"), product=rec.get("product"),
                                 provenance=prov, judgments_applied=[f["judgment"] for f in flags])
            print(json.dumps({path: {"id": rec.get("id"), "receipt": r}}, ensure_ascii=False, indent=1))
        return 1 if bad else 0
    print(__doc__); return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
