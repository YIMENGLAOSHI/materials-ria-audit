# 协议引用（PROTOCOLS）

本仓是 `frontier-watch` 协议体系的**被审计方**，不是协议定义方。协议正文与版本历史在
[frontier-watch](https://github.com/YIMENGLAOSHI/frontier-watch)，本文件只做两件事：声明本仓适用哪些协议、声明本仓对外数字在哪里。

## 1. 适用协议

| 协议 | 名称 | 对本仓的约束力 |
|---|---|---|
| [REPRO-004](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/40-repro-audit.md) | 复现双门 | **强制**。任何"复现/重现"结论须 `reproduced = numeric_match AND execution_audit_passed`；只对数字不对执行，记 `numeric_only`，不得称复现 |
| [STAT-006](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/60-stat-integrity.md) | 统计完整性 | **强制**。多指标对比须报校正方法（Bonferroni/Holm/FDR）；阴性结论须给 MDE；合并结果须报 `I²`；置信度须报 ECE 与分箱 |
| [EVAL-005](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/50-agent-eval.md) | Agent 评估 | **条件强制**。本仓若使用 LLM/Agent 做抽取、判定、评级，须同时报 `pass@k` 与 `pass^k` 及 95% CI |
| [FA-001](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/10-formal-acceptance.md) | 形式化接受 | **条件强制**。本仓若出现形式化验证/机器证明宣称，须给三证与 `trust_anchor` |
| [DATA-003](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/30-synthetic-data-admission.md) | 合成数据准入 | **条件强制**。本仓若引入合成数据，须过六件套准入，禁止未声明用途的合成样本混入评测 |
| [SIM-002](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/20-residual-attribution.md) | 残差三分解 | **条件强制**。本仓若做仿真/外推，须把误差拆为模型形式、参数、状态漂移三层 |

「条件强制」= 触发即强制，未触发须在 `protocols/claims.json` 里显式写 `not_applicable` 及理由；不写视为未声明。

## 2. 对外数字的声明入口

本仓所有对外宣称的量化结论登记在 [protocols/claims.json](protocols/claims.json)。未登记的数字按描述性信息处理，不构成结论。

字段定义见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)。

## 3. CI 门禁

`.github/workflows/protocols.yml` 在每次 push / PR 时调用 `frontier-watch/tools/protocol_check.py`
校验声明文件。退出码 0 通过、1 有警告、2 存在 unsupported。

本地复现：

```bash
python .frontier-watch/tools/protocol_check.py --claims protocols/claims.json --docs .
```

## 4. 反面证据

本仓若产出了被推翻的宣称，须同时登记到 [counter-evidence](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/70-counter-evidence.md) 的格式中：具体数字、可追溯来源、明确失效机制。三者缺一不入库。

## 5. 本仓专属条款

本仓权威台账在 `registry/`，`protocols/claims.json` 只是门禁桥接副本。3 条 claim 涉及「同一现象的两个界」与「排名类数字可对账但不可引用」两种易混情形，故单列。

**5.1 桥接副本不得反客为主。** 数字以 `registry/` 下 `.claim.json` 与 `results/` 原文为准。本文件与 registry 不一致时，以 registry 为准，并须同步修正本文件；禁止只改桥接副本使其看起来一致。

**5.2 1.4% 与 6.6% 是同一现象的两个界，不是两次测量。** `laundering-random-98.6`（未披露率 98.6%，即披露率 1.4%）为严格口径：只有明确致谢撤稿才计入。`laundering-upper-6.6`（6.6%）为上界近似：把任何提及撤稿词的表述都算作致谢。禁止把 6.6% 当作独立估计，禁止对二者取平均，禁止互换引用；任何引用必须标明是严格口径值还是上界值。

**5.3 分母必须随比例出现。** 1.4% 的分母是 487 条撤稿后引用（37 篇撤稿论文），6.6% 的分母是 783 条引用。两者样本范围不同，其差值不得解释为时间趋势、也不得用于扩大或收窄结论。缺分母的比例不得登记。

**5.4 点估计必须带区间。** 1.4% 须附 Wilson 95% CI 0.7–2.9%。6.6% 属上界近似，不得给或暗示置信区间，也不得表述为「披露率约 6.6%」。

**5.5 `reconciled=true` 不等于可引用。** `cps-0.912-leaderboard` 口径已对账（`reconciled=true`）但 `can_be_quoted=false`：榜单为持续更新的自评/相对排名、非独立复现，且与次名 0.908 相差 0.44%，小于 0.5% 的噪声界。本仓明确：排名类数字即使满足口径核对，也不得作为性能主张引用；引用 CPS 时必须说明其来源为自评榜单且差值在噪声内。
