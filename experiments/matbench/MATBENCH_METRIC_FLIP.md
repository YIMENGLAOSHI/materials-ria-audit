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

## 真实数据复算（A 深做，非合成）
从 matbench 仓库 `scripts/historical_classification_submissions.json` 清单取一条历史提交产物（2026-11-10 "概率门" 之前、硬标签提交）：
- 产物：`benchmarks/matbench_v0.1_alignn_v2.0/results.json.gz`，**SHA256 校验通过**（`dcd7f541…c4fce`，与清单一致），PR #370，datestamp 2026.09.21。
- 清单 metric_policy 原文："*Verify legacy cached rocauc against BA; probability ROC AUC remains unavailable.*"

`recompute_real.py` 对 `matbench_mp_is_metal` 逐 fold 比较缓存 `rocauc` 与 `balanced_accuracy`：

| fold | accuracy | balanced_acc | rocauc | \|rocauc−BA\| |
|---|---|---|---|---|
| 0 | 0.911134 | 0.907031 | 0.907031 | 0 |
| 1 | 0.904538 | 0.901444 | 0.901444 | 0 |
| 2 | 0.909768 | 0.907235 | 0.907235 | 0 |
| 3 | 0.906936 | 0.901633 | 0.901633 | 1e-16 |
| 4 | 0.905617 | 0.903785 | 0.903785 | 0 |

→ **全 5 fold `rocauc` 与 `balanced_accuracy` 逐位相等**（Δ≤1e-16）：榜上"ROC-AUC"就是阈值化平衡准确率，真概率 ROC-AUC 因提交为硬标签而不可得。这是**真实 Matbench 数据**上的指标翻转实证，非合成演示。

**复现**：
```
python tools/url_verify.py registry/claims/matbench-metricflip.claim.json
python experiments/matbench/recompute_real.py <alignn_results.json.gz>
```
（产物需从 matbench 仓库按清单 SHA256 取回；本仓不镜像大文件。）

## 跨提交系统验证（非单例）
`sweep_real.py` 覆盖 **9 个提交 × 3 个分类任务（mp_is_metal / expt_is_metal / glass）× 5 fold = 70 行**：
- **45/70** 行 `rocauc` == `balanced_accuracy`（硬标签提交：alignn、alignn_v2.0、cgcnn、MegNet、DimeNetPP、SchNet、automatminer）→ 榜上"ROC-AUC"就是阈值 BA。
- **25/70** 行 `rocauc` ≠ `BA`（概率型提交：AlchemBERT、XStack）→ 报的是真概率 ROC-AUC，明显高于其 BA。

**同一榜混用两种口径 → 排名失真**（`matbench_metricflip_displacement.csv`，5-fold 均值）：

| task | submission | 榜上 mean_rocauc | mean_BA | rank_rocauc | rank_BA | 位移 |
|---|---|---|---|---|---|---|
| mp_is_metal | AlchemBERT（概率型） | 0.9551 | 0.8860 | **1** | **8** | **+7** |
| mp_is_metal | cgcnnv2019（硬标签） | 0.9520 | 0.9520 | 2 | 1 | −1 |
| expt_is_metal | automatminer（硬标签） | 0.9209 | 0.9209 | 3 | 2 | −1 |
| glass | AlchemBERT（概率型） | 0.8833 | 0.7702 | 2 | 3 | +1 |

→ 最极端：`mp_is_metal` 上概率型 AlchemBERT 凭"ROC-AUC"高居第 1，但按可比口径 BA 实为**垫底（第 8）**，位移 **+7**。这正是 Matbench 维护者加"概率门"并承认历史未重算的实质风险——**替身指标直接改变榜单名次**。

诚实边界：位移以"榜上报告 rocauc"vs"全体可比的 BA"两口径排名之差衡量；硬标签提交的真概率 ROC-AUC 不可得，故未把所有人放到真 ROC-AUC 上比（那会需要重训取概率）。数据与脚本见 `matbench_metricflip_real.csv` / `matbench_metricflip_displacement.csv` / `sweep_real.py`。
