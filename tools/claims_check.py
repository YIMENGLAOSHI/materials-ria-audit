#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""claims_check.py — 材料科学主张确定性判据组（零依赖，Python 3.9+ 标准库）。

自包含、可回归。判据：
  RIA-J-ANCHOR         anchor_existence_check      主张锚点(URL/DOI)须带存在性核验状态
  RIA-J-HEADLINE       headline_decomposition      少数任务驱动的均值领先须并列分解
  RIA-J-BENCHLEAK      benchmark_leakage_check     公开基准均分标题须声明泄漏筛查
  RIA-J-ENDPOINT       endpoint_surrogate          以替代终点宣称"胜过人/达标"须声明终点类型
  RIA-J-LICENSE        license_completeness        宣称开源须有 license 登记
  RIA-J-COUNTERFACTUAL counterfactual_control_disclosure 合成/数字孪生充当对照须声明对照设计
  RIA-J-REGSTATUS      regulatory_status_precision 监管认可/对齐须区分 final/draft/厂商自述
  RIA-J-MODELTRANSPARENCY model_transparency       影响决策的专有模型须可复算或有第三方核查
  RIA-J-SHADOWDEF      shadow_definition           结论关于替身对象/定义却未声明（TOE riemannZeta / 材料替身量）
  RIA-J-METRICFLIP     metric_flip                 标称指标与实算指标不符且未声明（Matbench ROC-AUC=BA）

用法：
  python tools/claims_check.py check FILE...
  python tools/claims_check.py selftest
退出码：0 无缺陷，1 存在缺陷，2 用法错误。
"""
from __future__ import annotations
import json, re, sys

HEADLINE_SHARE_THRESHOLD = 0.5


def _iter(obj, key):
    cur = obj
    for k in key.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


def _graph_status(a):
    """L0 锚点图谱回查: 记录自带 verified 为空时, 用 registry/anchors.json 的核验状态。"""
    try:
        import anchor_lookup as AL
        g = AL.resolve(url=a.get("url"), doi=a.get("doi"))
        return g.get("verified") if g else None
    except Exception:
        return None


def anchor_existence_check(r):
    out = []
    for a in r.get("anchors", []):
        v = a.get("verified")
        via_graph = False
        if v is None:
            v = _graph_status(a)
            via_graph = v is not None
        if v is False:
            out.append({"judgment": "RIA-J-ANCHOR", "claim": a.get("kind", "anchor"),
                        "detail": "锚点不存在或核验失败：%s%s"
                                  % (a.get("value"), "（据 L0 图谱）" if via_graph else ""),
                        "action": "修正引用或降级主张"})
    return out


def headline_decomposition(r):
    out = []
    for c in r.get("claims", []):
        ma = c.get("margin_ablation")
        if not ma or not ma.get("avg_margin"):
            continue
        base = ma["avg_margin"]
        for ab in ma.get("ablations", []):
            m2 = ab.get("margin")
            if m2 is None:
                continue
            share = 1.0 - (m2 / base)
            if share > HEADLINE_SHARE_THRESHOLD and not ma.get("decomposition_declared_in_headline", False):
                out.append({"judgment": "RIA-J-HEADLINE", "claim": c.get("text", "")[:80],
                            "detail": "剔除[%s]后领先 %s→%s（单任务组贡献 %.0f%%），标题仅报均值未分解"
                                      % (ab.get("remove"), base, m2, share * 100),
                            "action": "headline 必须并列分解数字"})
            break
    return out


def benchmark_leakage_check(r):
    out = []
    declared = _iter(r, "evaluation.leakage_screening.declared")
    for c in r.get("claims", []):
        avg = c.get("public_benchmark_avg")
        if c.get("headline") and avg and declared is not True:
            out.append({"judgment": "RIA-J-BENCHLEAK", "claim": c.get("text", "")[:80],
                        "detail": "公开基准均分 %s（%s 项）作标题，未声明训练×测试重叠筛查"
                                  % (avg.get("score"), avg.get("n_benchmarks")),
                        "action": "headline 标注 overlap-screening-undeclared；或补筛查证据"})
    return out


def endpoint_surrogate(r):
    out = []
    for c in r.get("claims", []):
        if not c.get("headline") or not c.get("superior_to_humans"):
            continue
        ep = c.get("endpoint") or {}
        if ep.get("type") == "surrogate" and not ep.get("surrogate_declared", False):
            out.append({"judgment": "RIA-J-ENDPOINT", "claim": c.get("text", "")[:80],
                        "detail": "标题主张达标/胜人，测量终点为替代终点（%s）而非确证结局，未声明"
                                  % (ep.get("measure") or "未注明"),
                        "action": "标题并列声明终点为替代测量（surrogate），补确证证据后升级"})
    return out


def license_completeness(r):
    rel = r.get("release") or {}
    claims_open = rel.get("claims_open", bool(rel.get("weights_url") or rel.get("code_url")))
    if claims_open and not str(rel.get("license") or "").strip():
        return [{"judgment": "RIA-J-LICENSE", "claim": r.get("product", ""),
                 "detail": "宣称开源但 license 缺失", "action": "补 license 登记与文件"}]
    return []


def counterfactual_control_disclosure(r):
    out = []
    for c in r.get("claims", []):
        if c.get("synthetic_or_twin_control") and not c.get("control_design_declared", False):
            out.append({"judgment": "RIA-J-COUNTERFACTUAL", "claim": c.get("text", "")[:80],
                        "detail": "以数字孪生/合成对照充当或缩减对照臂，未声明是否保留随机对照/是否仅协变量校正",
                        "action": "并列声明对照设计与可比性依据；否则降级 counterfactual-control-undeclared"})
    return out


def regulatory_status_precision(r):
    reg = r.get("regulatory") or {}
    if reg.get("claims_qualified") and not reg.get("status_declared", False):
        return [{"judgment": "RIA-J-REGSTATUS", "claim": r.get("product", ""),
                 "detail": "宣称监管认可/对齐但未标注精确状态（实际：%s）" % (reg.get("actual_status") or "未注明"),
                 "action": "区分 final/draft/self-reported-covered 逐条标注"}]
    return []


def model_transparency(r):
    mt = r.get("model_transparency") or {}
    if mt.get("model_drives_claim") and not (mt.get("spec_reproducible") or mt.get("third_party_check")):
        return [{"judgment": "RIA-J-MODELTRANSPARENCY", "claim": r.get("product", ""),
                 "detail": "专有模型驱动有效性/监管主张，但无可独立复算规格、亦无第三方核查路径",
                 "action": "公开规格/权重或提供第三方重算；否则不得升级为 machine_checked"}]
    return []


def shadow_definition(r):
    """RIA-J-SHADOWDEF：结论所依赖的对象/定义是替身（与声称的权威对象不同名/遮蔽），且未声明。
    一手锚点：TOE-SYLVA 自定义 riemannZeta 遮蔽 Mathlib 权威定义，RH 结论只关于替身对象。"""
    sd = r.get("shadow_definition") or {}
    if sd.get("present") and not sd.get("declared", False):
        return [{"judgment": "RIA-J-SHADOWDEF", "claim": r.get("product", ""),
                 "detail": "结论关于替身对象/定义（%s），与声称对象不同但未声明 → 结论只关于替身"
                           % (sd.get("note") or "未注明"),
                 "action": "改用权威定义/对象，或在标题显式声明'关于替身对象'"}]
    return []


def metric_flip(r):
    """RIA-J-METRICFLIP：标称指标与实算指标不符且未声明。
    一手锚点：Matbench v0.1 分类榜标称 ROC-AUC，实为 0.5 阈值平衡准确率（已声明 → 正控不误报）。"""
    mf = r.get("metric_flip") or {}
    claimed, actual = mf.get("claimed_metric"), mf.get("actual_metric")
    if claimed and actual and claimed != actual and not mf.get("declared", False):
        return [{"judgment": "RIA-J-METRICFLIP", "claim": r.get("product", ""),
                 "detail": "标称指标 '%s' 实算为 '%s'（替身指标），未声明 → 排序/结论只关于替身量"
                           % (claimed, actual),
                 "action": "改用真指标或显式声明口径；已披露但未重算历史 → 记 residual gap"}]
    return []


JUDGMENTS = (anchor_existence_check, headline_decomposition, benchmark_leakage_check,
             endpoint_surrogate, license_completeness, counterfactual_control_disclosure,
             regulatory_status_precision, model_transparency, shadow_definition, metric_flip)


def audit(record):
    out = []
    for fn in JUDGMENTS:
        out.extend(fn(record))
    return out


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
    print(__doc__); return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
