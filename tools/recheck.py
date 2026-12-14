#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""recheck.py — L0 锚点图谱漂移检测器（generate-don't-author）。

对 registry/anchors.json 中 kind=url/doi 的节点做实时存在性复验(忽略本地缓存),
并检查 recheck_after 是否过期(overdue)。仅对 url/doi 节点写 verified/http_status/
checked_at; kind=metric/axiom/commit/finding 节点由被审对象变更触发重算, 不在此处理。

模式:
  --check     只报告, 不写盘(默认)。存在 dead/overdue → 退出码 1; 仅 unreachable(网络抖动) → 退出码 0。
  --json PATH 额外把机器可读报告写入 PATH(recheck.yml 据此开/更新 issue)。
  --commit    就地把复验结果写回 anchors.json(维护者用, 走 PR), checked_at 由本工具填。
  --set-policy N   把每个缺 recheck_after 的 url/doi 节点设为 今天+N 天; 顶层 recheck_policy_days=N。

退出码: 0 无 dead/overdue(含仅 unreachable) / 1 存在 dead 或 overdue / 2 用法错误。
原则: 不手填 verified/http_status/checked_at; 网络失败标 unreachable 不算 drift。
"""
from __future__ import annotations
import json, os, sys, datetime, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import url_verify as uv  # 复用 probe(), 单一探测实现

GRAPH = os.path.join(HERE, "..", "registry", "anchors.json")
NETWORK = ("github.com", "huggingface.co", "arxiv.org", "doi.org",
           "materialsproject.org", "zenodo.org", "mrctcenter.org",
           "kairosmaterials.com", "unlearn.ai")


def _node_url(a):
    if a.get("url"):
        return a["url"]
    if a.get("doi"):
        return "https://doi.org/" + a["doi"]
    return None


def _host(url):
    try:
        return urllib.parse.urlparse(url).netloc
    except Exception:
        return ""


def _covered(url):
    """白名单以注册域匹配: 允许 www. 前缀与任意子域。"""
    h = _host(url)
    if h.startswith("www."):
        h = h[4:]
    return any(h == w or h.endswith("." + w) for w in NETWORK)


def _overdue(a, today):
    ra = a.get("recheck_after")
    return bool(ra) and ra < today


def _parse_dt(s):
    try:
        return datetime.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")
    except Exception:
        return None


def run(path=GRAPH, commit=False, set_policy=None, json_out=None,
        today=None, now=None, network_only=True):
    data = json.load(open(path, encoding="utf-8"))
    anchors = data.get("anchors", [])
    today = today or datetime.date.today().isoformat()
    now = now or datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    checked = []
    live = dead = unreachable = 0
    for a in anchors:
        if a.get("kind") not in ("url", "doi"):
            continue
        u = _node_url(a)
        if not u:
            continue
        if network_only and not _covered(u):
            continue  # 非白名单主机交给维护者, cron 不打未知域
        code, v = uv.probe(u)  # 忽略缓存, 实时
        od = _overdue(a, today)
        if v is True:
            live += 1; state = "live"
        elif v is False:
            dead += 1; state = "dead"
        else:
            unreachable += 1; state = "unreachable"
        entry = {"id": a.get("id"), "url": u, "http_status": code,
                 "verified": v, "overdue": od, "state": state,
                 "group": a.get("group")}
        checked.append(entry)
        if commit:
            a["http_status"] = code
            a["verified"] = v
            a["checked_at"] = now
            if not a.get("recheck_after") and set_policy:
                a["recheck_after"] = (datetime.date.fromisoformat(today)
                                      + datetime.timedelta(days=set_policy)).isoformat()

    if set_policy and commit:
        data["recheck_policy_days"] = set_policy
        for a in anchors:
            if a.get("kind") in ("url", "doi") and a.get("url") and not a.get("recheck_after"):
                a["recheck_after"] = (datetime.date.fromisoformat(today)
                                      + datetime.timedelta(days=set_policy)).isoformat()
        data["recheck_policy"] = (f"url/doi 节点每 {set_policy} 天由 tools/recheck.py 自动复验; "
                                  "dead/overdue 触发 GitHub issue; 详见 recheck.yml。")
        data["recheck_after"] = (datetime.date.fromisoformat(today)
                                 + datetime.timedelta(days=set_policy)).isoformat()

    overdue_ids = [c["id"] for c in checked if c["overdue"] and c["state"] == "live"]
    dead_ids = [c["id"] for c in checked if c["state"] == "dead"]
    unreach_ids = [c["id"] for c in checked if c["state"] == "unreachable"]
    drift = bool(dead_ids or overdue_ids)

    report = {
        "generated_at": now,
        "graph_version": data.get("version"),
        "schema_version": data.get("schema_version"),
        "network_hosts": list(NETWORK),
        "checked": checked,
        "summary": {"total": len(checked), "live": live, "dead": dead,
                    "overdue": len(overdue_ids), "unreachable": len(unreach_ids),
                    "drift": drift},
        "dead_ids": dead_ids,
        "overdue_ids": overdue_ids,
        "unreachable_ids": unreach_ids,
    }

    if json_out:
        json.dump(report, open(json_out, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)

    if commit:
        json.dump(data, open(path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)

    print(f"recheck: {len(checked)} url/doi nodes | live={live} dead={dead} "
          f"overdue={len(overdue_ids)} unreachable={len(unreach_ids)} "
          f"-> {'DRIFT' if drift else 'OK'}")
    for c in checked:
        if c["state"] != "live" or c["overdue"]:
            print(f"  {c['state']:12}{'OVERDUE ' if c['overdue'] and c['state']=='live' else ''}"
                  f" [{c['group']}] {c['id']} {c['http_status']} {c['url']}")
    return report


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__); return 2
    path = GRAPH
    commit = "--commit" in args
    set_policy = None
    json_out = None
    rest = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--set-policy" and i + 1 < len(args):
            set_policy = int(args[i + 1]); i += 2; continue
        if a == "--json" and i + 1 < len(args):
            json_out = args[i + 1]; i += 2; continue
        if a.startswith("--"):
            i += 1; continue
        rest.append(a); i += 1
    if rest:
        path = rest[0]
    report = run(path=path, commit=commit, set_policy=set_policy, json_out=json_out)
    if report["summary"]["drift"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
