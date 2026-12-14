# Matbench 分类榜指标翻转（入手点 A）

**主张**：`materialsproject/matbench` v0.1 分类榜标称 "ROC-AUC"，实为 **0.5 阈值后的 balanced accuracy**，二者可致排序翻转并低估概率型提交（官方 README + issue #137/#181 自述，历史分数未重算）。

**锚点核验**（`tools/url_verify.py`）：matbench 仓库 / issue #137 / issue #181 / 榜单 全部 **HTTP 200 / verified=true**。

**复算演示**（`experiments/matbench/recompute.py --selfdemo`，无 sklearn）：
| model | 真 ROC-AUC | 榜上 BA@0.5 | 真AUC排名 | 榜上排名 | 位移 |
|---|---|---|---|---|---|
| A_prob（概率完美判别，整体偏置<0.5） | **1.000** | 0.500 | 1 | 2 | +1 |
| B_hardish（阈值友好，排序稍差） | 0.889 | 0.833 | 2 | 1 | −1 |
→ **RANK_SHIFT_DETECTED**：榜上口径把 A 压到第 2，真 ROC-AUC 应为第 1。

**判据结果**：`claims_check.py check matbench-metricflip.claim.json` → **flags=0**。因维护者**已披露**（`metric_flip.declared=true`）→ `RIA-J-METRICFLIP` 作为**正控不误报**；这恰是"正面披露"范例。

**residual gap**：披露≠修复历史——v0.1 三个分类任务历史榜未重算。下一步可拉各提交原始概率，用 `recompute.py IN.json --csv OUT.csv` 逐模型量化真实排名位移。

**与 TOE 连接**：标称 ROC-AUC、实为 BA = **替身指标**，同构于 TOE-SYLVA 的替身定义（结论只关于替身对象）→ 固化为本仓 `RIA-J-METRICFLIP` / `RIA-J-SHADOWDEF`。
