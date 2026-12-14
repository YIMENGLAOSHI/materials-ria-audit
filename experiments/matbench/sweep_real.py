# -*- coding: utf-8 -*-
"""sweep_real.py — 跨多个 Matbench 历史提交产物, 汇总分类任务的 rocauc vs balanced_accuracy。

用法: python experiments/matbench/sweep_real.py DIR_OF_results.json.gz [--csv OUT.csv]
每行: submission, task, fold, accuracy, balanced_acc, rocauc, abs(rocauc-BA), equal
equal=True 表示该提交的"ROC-AUC"就是阈值化平衡准确率(硬标签替身指标)。
"""
import os, json, gzip, csv, sys

CLASS_TASKS = {"matbench_expt_is_metal", "matbench_mp_is_metal", "matbench_glass"}


def load(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    d = argv[1]
    files = [os.path.join(d, x) for x in sorted(os.listdir(d)) if x.endswith(".json.gz")]
    rows = []
    for fp in files:
        sub = os.path.basename(fp).replace(".results.json.gz", "").replace(".json.gz", "")
        try:
            data = load(fp)
        except Exception as e:
            print("skip", sub, type(e).__name__); continue
        for task, t in data.get("tasks", {}).items():
            if task not in CLASS_TASKS:
                continue
            for fold, fr in sorted((t.get("results") or {}).items()):
                s = fr.get("scores", {})
                ba, rc, acc = s.get("balanced_accuracy"), s.get("rocauc"), s.get("accuracy")
                if ba is None or rc is None:
                    continue
                rows.append({"submission": sub, "task": task, "fold": fold,
                             "accuracy": round(acc, 6) if acc is not None else "",
                             "balanced_acc": round(ba, 6), "rocauc": round(rc, 6),
                             "abs_rocauc_minus_BA": abs(rc - ba),
                             "equal": abs(rc - ba) < 1e-9})
    cols = ["submission", "task", "fold", "accuracy", "balanced_acc", "rocauc", "abs_rocauc_minus_BA", "equal"]
    print("\n".join("\t".join(str(r[c]) for c in cols) for r in [dict(zip(cols, cols))] + rows))
    n_eq = sum(1 for r in rows if r["equal"]); n = len(rows)
    print(f"\nSUMMARY: {n_eq}/{n} fold-rows 有 rocauc==balanced_accuracy (硬标签替身指标)")
    # 按 submission×task 汇总是否全等
    from collections import defaultdict
    agg = defaultdict(list)
    for r in rows:
        agg[(r["submission"], r["task"])].append(r["equal"])
    print("per (submission,task) all_equal:")
    for k, v in sorted(agg.items()):
        print(f"  {k[0]} | {k[1]} | all_equal={all(v)} ({sum(v)}/{len(v)})")
    if "--csv" in argv:
        out = argv[argv.index("--csv") + 1]
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
            for r in rows: w.writerow(r)
        print("CSV", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
