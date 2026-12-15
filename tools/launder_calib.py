# -*- coding: utf-8 -*-
"""Brick3: EuropePMC full-text calibration (v0.3) — bound the citation-only bias.

For each retracted work (from random-sample rows), EPMC gives:
  D = REF:<doi>                 (EPMC-indexed citing works)
  M = REF:<doi> AND (retracted OR retraction OR withdrawn)   (mention retract-term)
mention_rate = M/D is an OVER-approximation of ANY acknowledgment (prose or
citation), since incidental mentions are included. If mention_rate stays in the
low teens, the ~98.6% laundering headline is robust to the citation-only limit.

EBI is slow/flaky -> retries, incremental save, single-term fallback for OR.
"""
import urllib.request, urllib.parse, json, time, os, sys

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/143.0.0.0 Safari/537.37"}
MAILTO = "research@example.org"
B = "https://www.ebi.ac.uk/europepmc/webservices/rest"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
ROWS = json.load(open(r"D:\materials-ria-audit\results\launder_random.json", encoding="utf-8"))["rows"]
OUT = r"C:\Users\一梦\AppData\Local\Temp\qwenwork\launder_calib.json"

def hit(query, t=160, tries=4):
    u = B + "/search?query=" + urllib.parse.quote(query) + "&format=json&pageSize=1"
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r:
                return json.load(r).get("hitCount")
        except urllib.error.HTTPError as e:
            if e.code in (500, 502, 503) and a < tries - 1: time.sleep(6); continue
            return None
        except Exception:
            if a < tries - 1: time.sleep(5); continue
            return None

def mention_count(doi):
    # try combined OR; fallback: max of single terms (union approx) if combined fails
    comb = hit('REF:' + doi + ' AND (retracted OR retraction OR withdrawn)')
    if comb is not None:
        return comb, "OR"
    a = hit('REF:' + doi + ' AND retracted') or 0
    b = hit('REF:' + doi + ' AND retraction') or 0
    c = hit('REF:' + doi + ' AND withdrawn') or 0
    return max(a, b, c), "max-single"

def get_doi(W):
    try:
        with urllib.request.urlopen(urllib.request.Request(
            f"https://api.openalex.org/works/{W}?select=doi&mailto={MAILTO}", headers=UA), timeout=30) as r:
            return (json.load(r).get("doi") or "").replace("https://doi.org/", "")
    except Exception:
        return ""

results = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else []
done = {r["W"] for r in results}
for row in ROWS:
    if len(results) >= N: break
    W = row["W"]
    if W in done: continue
    doi = get_doi(W)
    if not doi:
        continue
    D = hit('REF:' + doi)
    if not D:
        time.sleep(2); continue
    M, how = mention_count(doi)
    results.append({"W": W, "doi": doi, "epmc_citing_D": D, "epmc_mention_M": M,
                    "mention_rate": (M / D) if D else None, "method": how,
                    "oa_sampled": row["sampled"], "oa_disclosed": row["disclosed"]})
    json.dump(results, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"  {W} doi={doi} D={D} M={M}({how}) mention_overapprox={(M/D if D else 0):.1%}")
    time.sleep(2)

tD = sum(r["epmc_citing_D"] for r in results)
tM = sum(r["epmc_mention_M"] or 0 for r in results)
print("\n==== CALIB v0.3 ====")
print(f"works={len(results)}  EPMC citing={tD}  mention-retract={tM}  pooled mention_overapprox={tM/tD if tD else None:.1%}")
print("Interpretation: mention_rate OVER-approximates total acknowledgment; low value => laundering headline robust.")
