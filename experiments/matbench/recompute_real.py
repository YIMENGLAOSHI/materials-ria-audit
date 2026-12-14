# -*- coding: utf-8 -*-
"""recompute_real.py — 在真实 Matbench 提交产物上验证指标翻转。

对分类任务的每个 fold, 比较缓存的 scores['rocauc'] 与 scores['balanced_accuracy']:
若二者逐位相等 → 该 'ROC-AUC' 实为阈值化平衡准确率(硬标签), 真概率 ROC-AUC 不可得。

用法: python experiments/matbench/recompute_real.py RESULTS.json.gz [task]
"""
import gzip, json, sys

CLASS_TASKS = {"matbench_expt_is_metal", "matbench_mp_is_metal", "matbench_glass"}


def load(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    d = load(argv[1])
    only = argv[2] if len(argv) > 2 else None
    print("model/benchmark:", d.get("benchmark_name"), "| datestamp:", d.get("datestamp"))
    any_row = False
    for task, t in d.get("tasks", {}).items():
        if only and task != only:
            continue
        if task not in CLASS_TASKS:
            continue
        any_row = True
        print("\n[task]", task)
        print("fold\taccuracy\tbalanced_acc\trocauc\t|rocauc-BA|\tequal")
        eq_all = True
        for fold, fr in sorted(t["results"].items()):
            s = fr.get("scores", {})
            ba = s.get("balanced_accuracy"); rc = s.get("rocauc"); acc = s.get("accuracy")
            if ba is None or rc is None:
                print(f"{fold}\tNA"); continue
            diff = abs(rc - ba); eq = diff < 1e-12
            eq_all = eq_all and eq
            print(f"{fold}\t{acc:.6f}\t{ba:.6f}\t{rc:.6f}\t{diff:.2e}\t{eq}")
        print(f"=> 全 fold rocauc==balanced_accuracy: {eq_all}  (真概率 ROC-AUC 不可得)")
    if not any_row:
        print("no classification task rows found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
