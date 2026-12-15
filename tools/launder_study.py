# -*- coding: utf-8 -*-
"""Retraction-citation laundering — random-sample study (v0.2).

Headline estimator uses a SEEDED RANDOM sample of retracted works (OpenAlex
`sample`/`seed`) -> unbiased field-wide laundering rate, contrasted with the
top-cited (over-scrutinized) tail. Deterministic given seed.

Metric: among post-retraction citing works, disclosure = references the
retraction notice. laundering = 1 - disclosure. Instrument: OpenAlex reference
graph (machine-only). Limitations carried into analysis notes:
 - notice-citation is the only detected disclosure -> disclosure is a LOWER bound.
 - eligible citations are those on/after the notice date.
"""
import urllib.request, urllib.parse, json, time, math, sys, os, hashlib, collections

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/143.0.0.0 Safari/537.37"}
MAILTO = "research@example.org"
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 20261215
TARGET = int(sys.argv[2]) if len(sys.argv) > 2 else 60     # retracted works WITH notice
PER_CITE = int(sys.argv[3]) if len(sys.argv) > 3 else 60
SLEEP = 0.5

def get(url, tries=3):
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503) and a < tries - 1:
                time.sleep(2.5 * (a + 1)); continue
            raise
        except Exception:
            if a < tries - 1:
                time.sleep(1.5); continue
            raise

def wid(u): return u.rsplit("/", 1)[-1]
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return (c-h, c+h)

# random sample of retracted works WITH notice + at least 20 citations
cands = []
pages_done = 0
while len(cands) < TARGET and pages_done < 8:
    off = pages_done * 100
    u = ("https://api.openalex.org/works?filter=is_retracted:true"
         f"&sample=200&seed={SEED}&per-page=200"
         f"&select=id,cited_by_count,publication_year,primary_topic,pull_notice_works&mailto={MAILTO}")
    res = get(u)["results"]; pages_done += 1
    for w in res:
        nts = [x for x in (w.get("pull_notice_works") or []) if x.get("link_type") == "retraction"]
        if nts and w.get("cited_by_count", 0) >= 20:
            pt = w.get("primary_topic") or {}
            doms = pt.get("domains") or []
            sfs = pt.get("subfields") or []
            dom = (doms[0].get("display_name") if doms else None) or \
                  (sfs[0].get("display_name") if sfs else None) or pt.get("display_name") or "unknown"
            cands.append({"W": wid(w["id"]), "notice": wid(nts[0]["id"]),
                          "cited": w.get("cited_by_count"), "year": w.get("publication_year"),
                          "domain": dom})
        if len(cands) >= TARGET:
            break
    time.sleep(SLEEP)
# de-dup by W
seen = set(); uniq = []
for c in cands:
    if c["W"] not in seen:
        seen.add(c["W"]); uniq.append(c)
cands = uniq[:TARGET]
print(f"random-sample eligible retracted works WITH notice: {len(cands)} (seed={SEED})")

rows = []; tot_after = tot_disc = 0
by_dom = collections.defaultdict(lambda: [0, 0])  # domain -> [disc, n]
for c in cands:
    W, notice = c["W"], c["notice"]
    nd = get(f"https://api.openalex.org/works/{notice}?select=publication_date,publication_year&mailto={MAILTO}")
    rdate = nd.get("publication_date") or f"{nd.get('publication_year') or 2000}-01-01"
    q = ("https://api.openalex.org/works?filter=" +
         urllib.parse.quote(f"cites:{W},from_publication_date:{rdate}") +
         f"&per-page={PER_CITE}&select=id,referenced_works&mailto={MAILTO}")
    cw = get(q)
    sampled = cw["results"]; n_after = cw["meta"]["count"]; nid = notice
    disc = sum(1 for x in sampled if nid in {wid(r) for r in (x.get("referenced_works") or [])})
    n_s = len(sampled)
    dom = c.get("domain") or "unknown"
    by_dom[dom][0] += disc; by_dom[dom][1] += n_s
    rows.append({"W": W, "notice": nid, "retraction_date": rdate, "cited_total": c["cited"],
                 "domain": dom, "post_cites_total": n_after, "sampled": n_s, "disclosed": disc,
                 "laundering_rate": (1 - disc/n_s) if n_s else None})
    tot_after += n_s; tot_disc += disc
    print(f"  {W} [{dom}] retr@{rdate[:10]} post={n_after} samp={n_s} disc={disc}")
    time.sleep(SLEEP)

lo, hi = wilson(tot_disc, tot_after)
print("\n==== v0.2 RANDOM-SAMPLE SUMMARY ====")
print(f"works={len(rows)}  post-retraction citations sampled={tot_after}  disclosed={tot_disc}")
disc = tot_disc / tot_after
print(f"FIELD-WIDE laundering rate = {1-disc:.1%}  (disclosure Wilson95 {lo:.3f}-{hi:.3f})")
print("\nby domain (top by n):")
for dom, (d, n) in sorted(by_dom.items(), key=lambda kv: -kv[1][1])[:12]:
    print(f"  {dom:38s} n={n:4d} disc={d:3d} laundering={1-d/n:.1%}")

out = {"version": "0.2", "seed": SEED, "instrument": "OpenAlex reference graph",
       "N_works": len(rows), "sampled_citations": tot_after, "disclosed": tot_disc,
       "fieldwide_laundering_rate": 1 - disc if tot_after else None,
       "disclosure_wilson95": [lo, hi], "by_domain": {k: {"disc": v[0], "n": v[1]} for k, v in by_dom.items()},
       "rows": rows, "run_ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
op = r"C:\Users\一梦\AppData\Local\Temp\qwenwork\launder_random.json"
json.dump(out, open(op, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
h = hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
print("core_sha256(rows)=", h[:16], "| saved", op)
