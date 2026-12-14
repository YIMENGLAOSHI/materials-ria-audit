#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""receipt_check.py — 回执失效检测（offline, 单一事实源的一致性守卫）。

对 registry/anchors.json 里带 audit_core_sha256 的节点做两类检查：
1) 完整性: 该 sha 是否仍为合法 64-hex（防损坏/被手改截断）。
2) 失效: 该结论所依赖的 url/doi 锚点是否已 dead（verified=false），
   或该 doi/url 节点自身（其内嵌了 audit_flags+core）是否已 dead。
   —— 只在语义相关锚点判死时报警, 不因图谱新增节点而误报。

用法: python tools/receipt_check.py [anchors.json]
退出码: 0 无失效; 1 存在失效/损坏。
"""
from __future__ import annotations
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GRAPH = os.path.join(HERE, "..", "registry", "anchors.json")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _live_dead_ids(nodes, report_path=None):
    """从 recheck_report.json 读取本次实时判死的节点 id（若有）。"""
    rp = report_path or os.path.join(HERE, "..", "recheck_report.json")
    if not os.path.exists(rp):
        return set()
    try:
        rep = json.load(open(rp, encoding="utf-8"))
    except Exception:
        return set()
    return set(rep.get("dead_ids", []) or [])


def check(path=GRAPH, report_path=None):
    nodes = json.load(open(path, encoding="utf-8")).get("anchors", [])
    live_dead = _live_dead_ids(nodes, report_path)  # ids judged dead by the latest recheck
    # dead anchors by doi/url: committed state OR live-probe dead
    dead_doi = {n["doi"] for n in nodes if n.get("kind") == "doi" and n.get("doi")
                and (n.get("verified") is False or n.get("id") in live_dead)}
    dead_url = {n["url"] for n in nodes if n.get("kind") == "url" and n.get("url")
                and (n.get("verified") is False or n.get("id") in live_dead)}
    all_doi = [n["doi"] for n in nodes if n.get("kind") == "doi" and n.get("doi")]

    corrupted = []
    stale = []
    audited = 0
    for n in nodes:
        core = n.get("audit_core_sha256")
        if not core:
            continue
        audited += 1
        if not HEX64.match(core):
            corrupted.append(n["id"]); continue
        # self dead?
        if n.get("kind") in ("url", "doi") and (n.get("verified") is False or n.get("id") in live_dead):
            stale.append({"id": n["id"], "reason": "anchor itself dead (verified=false)"})
            continue
        # dependency dead: any doi substring in text that is dead, or explicit depends_on
        text = " ".join(str(n.get(k, "")) for k in ("value", "url", "doi", "source", "conclusion"))
        deps = set(n.get("depends_on", []) or [])
        for d in all_doi:
            if d in text:
                deps.add(d)
        hit = sorted(dd for dd in deps if dd in dead_doi)
        if n.get("url") in dead_url:
            hit.append(n["url"])
        if hit:
            stale.append({"id": n["id"], "reason": "depends on dead anchor(s): " + ", ".join(hit)})

    ok = not corrupted and not stale
    return {"audited": audited, "corrupted": corrupted, "stale": stale, "ok": ok}


def main(argv):
    path = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else GRAPH
    r = check(path)
    print("receipt_check: %d audited | corrupted=%d stale=%d -> %s"
          % (r["audited"], len(r["corrupted"]), len(r["stale"]), "OK" if r["ok"] else "STALE/CORRUPT"))
    for c in r["corrupted"]:
        print("  CORRUPT", c)
    for s in r["stale"]:
        print("  STALE", s["id"], "::", s["reason"])
    if "--json" in argv:
        print(json.dumps(r, ensure_ascii=False))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
