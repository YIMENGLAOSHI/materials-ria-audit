#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""url_verify.py — 锚点存在性核验器（stdlib，带缓存，网络失败=unverifiable）。
HEAD→GET 降级：2xx/3xx/401/403→verified=true；404/410→false；网络错→null。
就地写回 anchors[].verified/.http_status/.checked_at，缓存 tools/.url_cache.json。
用法: python tools/url_verify.py FILE...
"""
from __future__ import annotations
import json, os, sys, time, urllib.request, urllib.error

CACHE = os.path.join(os.path.dirname(__file__), ".url_cache.json")
UA = "Mozilla/5.0 (materials-ria-audit; +research-integrity-audit)"


def _load():
    try: return json.load(open(CACHE, encoding="utf-8"))
    except Exception: return {}


def _save(c):
    try: json.dump(c, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception: pass


def probe(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="HEAD")
    for method in ("HEAD", "GET"):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.status < 400 or r.status in (401, 403)
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (405, 501):
                req = urllib.request.Request(url, headers={"User-Agent": UA}); continue
            return e.code, e.code not in (404, 410)
        except Exception:
            if method == "HEAD":
                req = urllib.request.Request(url, headers={"User-Agent": UA}); continue
            return None, None
    return None, None


def verify_record(path):
    rec = json.load(open(path, encoding="utf-8"))
    cache = _load(); changed = False
    for a in rec.get("anchors", []):
        url = a.get("url") or ("https://doi.org/" + a["doi"] if a.get("doi") else None)
        if not url: continue
        if url in cache:
            code, v, ts = cache[url]
        else:
            code, v = probe(url); ts = time.strftime("%Y-%m-%dT%H:%M:%S")
            if code is not None:
                cache[url] = [code, v, ts]; _save(cache)
        a["http_status"] = code; a["verified"] = v; a["checked_at"] = ts; changed = True
    if changed:
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


def main(argv):
    if len(argv) >= 2:
        for p in argv[1:]:
            rec = verify_record(p)
            print(rec.get("id"), [(a.get("value"), a.get("http_status"), a.get("verified")) for a in rec.get("anchors", [])])
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
