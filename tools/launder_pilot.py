# -*- coding: utf-8 -*-
"""Retraction-citation laundering — bounded real pilot (v0.1).

Research question: among works that cite a retracted paper AFTER its retraction,
what fraction acknowledge the retraction by citing the retraction notice?
laundering_rate = 1 - disclosure_rate.

Instrument: OpenAlex reference graph (machine-only, reproducible). Limitations:
 - counts notice-citation as the ONLY detected disclosure -> disclosure is a LOWER bound.
 - only post-retraction citations are eligible (a citing work predating the notice
   could not have cited it).

Everything is deterministic given the recorded query params + a run manifest.
"""
import urllib.request, urllib.parse, json, time, math, sys, os, hashlib

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/143.0.0.0 Safari/537.37"}
MAILTO = "research@example.org"
N_RETRACT = int(sys.argv[1]) if len(sys.argv) > 1 else 25   # retracted works with notices
PER_CITE = int(sys.argv[2]) if len(sys.argv) > 2 else 80     # post-retraction citing works sampled
SLEEP = 0.6                                                  # polite

def get(url, tries=3):
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503) and a < tries - 1:
                time.sleep(2 * (a + 1)); continue
            raise
        except Exception:
            if a < tries - 1:
                time.sleep(1.5); continue
            raise

def wid(u): return u.rsplit("/", 1)[-1]

def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (c - h, c + h)

# 1) candidate pool: heavily-cited retracted works, pull notice linkage in select
pool_url = ("https://api.openalex.org/works?filter=is_retracted:true"
            "&sort=cited_by_count:desc&per-page=200"
            f"&select=id,cited_by_count,publication_year,pull_notice_works&mailto={MAILTO}")
pool = get(pool_url)["results"]
# keep those WITH a retraction notice and enough citations
cands = []
for w in pool:
    notices = [x for x in (w.get("pull_notice_works") or []) if x.get("link_type") == "retraction"]
    if notices and w.get("cited_by_count", 0) >= 50:
        cands.append((wid(w["id"]), notices[0]["id"]))
    if len(cands) >= N_RETRACT:
        break
print(f"eligible retracted works WITH notice: {len(cands)} (of {len(pool)} scanned)")

rows = []
tot_after = tot_disc = 0
for W, notice in cands:
    # notice date = earliest possible acknowledgement
    nd = get(f"https://api.openalex.org/works/{wid(notice)}?select=publication_date,publication_year&mailto={MAILTO}")
    rdate = nd.get("publication_date") or f"{nd.get('publication_year')}-01-01"
    from_date = rdate  # citing works on/after retraction notice date
    q = ("https://api.openalex.org/works?filter=" +
         urllib.parse.quote(f"cites:{W},from_publication_date:{from_date}") +
         f"&per-page={PER_CITE}&select=id,referenced_works&mailto={MAILTO}")
    cw = get(q)
    n_after = cw["meta"]["count"]
    sampled = cw["results"]
    nid = wid(notice)
    disc = 0
    for c in sampled:
        refs = {wid(x) for x in (c.get("referenced_works") or [])}
        if nid in refs:
            disc += 1
    n_s = len(sampled)
    lr = 1 - (disc / n_s if n_s else float("nan"))
    rows.append({"W": W, "notice": nid, "retraction_date": rdate,
                 "citing_after_total": n_after, "sampled": n_s, "disclosed": disc,
                 "laundering_rate": lr})
    tot_after += n_s
    tot_disc += disc
    print(f"  {W} retr@{rdate[:10]} post-cites={n_after} sampled={n_s} disclosed={disc} laundering={lr:.1%}")
    time.sleep(SLEEP)

# pooled estimate (sample-based; conservative — one notice per work)
lo, hi = wilson(tot_disc, tot_after)
print("\n==== PILOT SUMMARY ====")
print(f"retracted works analyzed : {len(rows)}")
print(f"post-retraction citations sampled : {tot_after}")
print(f"disclosed (cite notice) : {tot_disc}")
print(f"POOLED laundering rate : {1 - tot_disc/tot_after:.1%}  (Wilson 95% CI on disclosure {lo:.3f}–{hi:.3f})")

out = {"version": "0.1", "source": "OpenAlex reference graph", "N_retract": len(rows),
       "sampled_citations": tot_after, "disclosed": tot_disc,
       "pooled_laundering_rate": (1 - tot_disc/tot_after) if tot_after else None,
       "rows": rows, "run_ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
os.makedirs(r"C:\Users\一梦\AppData\Local\Temp\qwenwork", exist_ok=True)
op = r"C:\Users\一梦\AppData\Local\Temp\qwenwork\launder_pilot.json"
json.dump(out, open(op, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
h = hashlib.sha256(json.dumps(out["rows"], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
print("core_sha256(rows)=", h[:16], "| saved", op)
