# -*- coding: utf-8 -*-
"""recompute.py — Matbench 分类榜指标复算 harness。

输入: 一个 JSON, 形如
  {"task": "matbench_expt_is_metal",
   "labels": [0,1,0,...],                       # 真值 (test split)
   "submissions": {"ModelX": [0.7,0.2,...], ...}}  # 各提交的概率预测 (与 labels 同序)
计算每个提交的: 真 ROC-AUC(Mann-Whitney) vs 榜上口径 BA@0.5(=硬标签平衡准确率),
并按两种口径分别排名, 输出排名位移 CSV/表。

用法:
  python experiments/matbench/recompute.py IN.json [--csv OUT.csv]
  python experiments/matbench/recompute.py --selfdemo   # 内置合成例(复现排序翻转)
"""
import json, sys, csv


def balanced_acc_at_half(y, p):
    tp = tn = fp = fn = 0
    for a, b in zip(y, p):
        hard = 1 if b >= 0.5 else 0
        if a == 1 and hard == 1: tp += 1
        elif a == 1 and hard == 0: fn += 1
        elif a == 0 and hard == 1: fp += 1
        else: tn += 1
    sens = tp / (tp + fn) if (tp + fn) else float("nan")
    spec = tn / (tn + fp) if (tn + fp) else float("nan")
    return (sens + spec) / 2


def roc_auc(y, p):
    pos = [s for a, s in zip(y, p) if a == 1]
    neg = [s for a, s in zip(y, p) if a == 0]
    if not pos or not neg: return float("nan")
    wins = 0.0
    for a in pos:
        wins += sum(1 for b in neg if a > b) + 0.5 * sum(1 for b in neg if a == b)
    return wins / (len(pos) * len(neg))


def rank_metrics(rows, key):
    order = sorted(rows, key=lambda r: (-r[key], r["model"]))
    return {r["model"]: i + 1 for i, r in enumerate(order)}


def run(labels, submissions):
    rows = []
    for name, probs in submissions.items():
        rows.append({"model": name,
                     "roc_auc": round(roc_auc(labels, probs), 4),
                     "ba_at_0.5": round(balanced_acc_at_half(labels, probs), 4)})
    r_auc = rank_metrics(rows, "roc_auc")
    r_ba = rank_metrics(rows, "ba_at_0.5")
    for r in rows:
        r["rank_true_auc"] = r_auc[r["model"]]
        r["rank_leaderboard_ba"] = r_ba[r["model"]]
        r["rank_shift"] = r["rank_leaderboard_ba"] - r["rank_true_auc"]
    return rows


def selfdemo():
    labels = [1, 1, 1, 0, 0, 0]
    subs = {"A_prob": [0.20, 0.15, 0.10, 0.05, 0.04, 0.03],
            "B_hardish": [0.80, 0.30, 0.70, 0.40, 0.10, 0.20]}
    return run(labels, subs)


def main(argv):
    if len(argv) >= 2 and argv[1] == "--selfdemo":
        rows = selfdemo()
    elif len(argv) >= 2:
        d = json.load(open(argv[1], encoding="utf-8"))
        rows = run(d["labels"], d["submissions"])
    else:
        print(__doc__); return 2
    cols = ["model", "roc_auc", "ba_at_0.5", "rank_true_auc", "rank_leaderboard_ba", "rank_shift"]
    print("\t".join(cols))
    for r in rows:
        print("\t".join(str(r[c]) for c in cols))
    if any(r["rank_shift"] != 0 for r in rows):
        print("RANK_SHIFT_DETECTED: 榜上口径(BA)与真 ROC-AUC 排名不一致")
    out = None
    if "--csv" in argv:
        out = argv[argv.index("--csv") + 1]
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
            for r in rows: w.writerow({c: r[c] for c in cols})
        print("CSV", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
