# Methods Note — 把"替身对象/替身指标"从形式化审计固化为跨域确定性判据

## 1. 动机
形式化审计（Lean/Mathlib）里有一类隐蔽失效：**结论看似关于权威对象，实则关于替身**——
自定义同名定义遮蔽库中权威定义（TOE-SYLVA 的 `riemannZeta`），或**标称指标与实算指标不符**
（榜单写 ROC-AUC，实为阈值平衡准确率）。二者同构：*被审对象的对外表述与其真实依赖量不一致*。
本 note 把它提炼为两条可复算、零依赖、跨学科的判据，并在**形式化数学**与**材料科学**两侧各给一手锚点验证。

## 2. 两条判据
### RIA-J-SHADOWDEF（替身对象/定义）
`shadow_definition.present ∧ ¬declared ⇒ DEFECT`
结论依赖的对象/定义是替身（与声称的权威对象不同名或遮蔽之）且未声明 → 缺陷（结论只关于替身）。

### RIA-J-METRICFLIP（替身指标）
`claimed_metric ≠ actual_metric ∧ ¬declared ⇒ DEFECT`（已披露但未重算历史 → residual gap）
标称指标与实算指标不符且未声明 → 缺陷（排序/结论只关于替身量）。

## 3. 一手锚点与结果
| 域 | 对象 | 判据 | 结果 |
|---|---|---|---|
| 形式化 | TOE-SYLVA `riemannZeta` 遮蔽 Mathlib 权威定义 | SHADOWDEF | FIRES |
| 凝聚态实验 | LK-99 超导证据实为 Cu₂S 杂质替身 | SHADOWDEF | FIRES（真实复现文献，锚点 200） |
| 材料 ML 榜单 | Matbench v0.1 分类榜 ROC-AUC=阈值BA | METRICFLIP | 已披露→正控；未披露变体 FIRES |

**Matbench 真实数据量化**（9 提交 × 3 分类任务 × 5 fold = 70 行，SHA256 校验产物）：
45/70 行 `rocauc`≡`balanced_accuracy`（硬标签），25/70 为真概率 ROC-AUC；混榜致排名失真，
`mp_is_metal` 上概率型 AlchemBERT 榜上第 1、按可比 BA 实为第 8（位移 **+7**）。

## 4. 与既有约定集的关系（新颖性约束）
分层形式化保障已有外部约定集 `math-commons/formalization-assurance`（FA-F1 错对象 / FA-F2 空虚）。
本判据**不宣称首创**分层；差异在于：① 把"替身"从定义层（FA-F1）**推广到指标层**（METRICFLIP）；
② **第三方对抗复算**（非作者自查模板）；③ **跨域**（同一判据覆盖 Lean 语料与材料榜单/样品）。

## 5. 判定语义与边界
- 判据作用于**结构化主张记录**，只判"披露 / 表述-实算一致性"，**不判效果真伪**。
- `declared=true`（主动披露）→ 正控不误报；缺陷在于"未声明"，鼓励披露而非惩罚披露。
- 复算可回归：`tools/claims_check.py selftest` + `pytest`；真实数据脚本 `experiments/matbench/sweep_real.py`。

## 6. 可复现
仓库 `github.com/yimeng2026/materials-ria-audit`；判据同源回灌 `github.com/yimeng2026/evidence-schema`。
