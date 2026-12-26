# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` 扫描本仓 Markdown 生成。
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描结果

本仓共扫描 7 个 Markdown 文件，命中 18 条量化表述候选。

| 位置 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|
| `experiments/prophet/KAIROS_PROPHET.md:3` | stat_test | pct | **主张**：Prophet-OAME-MBD 以 CPS 0.912 登顶 Matbench Discovery 综合榜第一；"2.1 亿构型 ELEMENTA"；近 200 万未见组... |
| `experiments/prophet/KAIROS_PROPHET.md:16` | stat_test | pct | **诚实边界**：CPS 0.912 与次名 0.908 差 <0.5%，为持续更新的相对排名；"降 56.6%/62%"为厂商自报、同行评审状态未明。判据只判**披露/主张-证据一致性... |
| `results/RETRACTION_LAUNDERING_STUDY.md:7` | stat_test | pct | 对撤稿论文的引用中，在撤稿**之后**发生、且**引用了撤稿通告**（即对读者披露撤稿）的比例，随机样本下仅 **1.4%**——即 **98.6% 的撤稿后引用“洗白”了该来源**。 |
| `results/RETRACTION_LAUNDERING_STUDY.md:17` | stat_test | pct | \| 估计 \| 撤稿论文数 \| 撤稿后引用(抽样) \| 披露数 \| **洗白率** \| 披露 Wilson 95% CI \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:19` | stat_test | pct | \| 全领域（seeded 随机样本） \| 37 \| 487 \| 7 \| **98.6%** \| 0.7% – 2.9% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:20` | stat_test | pct | \| 最高被引（最受 scrutiny，对照） \| 20 \| 1455 \| 81 \| **94.4%** \| 4.5% – 6.9% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:22` | stat_test | pct | - 两样本一致指向“极高洗白”；随机样本更高（98.6% > 94.4%），符合预期：大案关注度略高，故对照集**低估**了全领域程度。 |
| `results/RETRACTION_LAUNDERING_STUDY.md:23` | stat_test | pct | - 学科分层（随机样本，跨域普遍）：微塑料、车辆路径优化、AI 癌症检测、肠道/正念干预、IoT、表观遗传等大量领域洗白率 = **100%**；少数（如 Hippo 通路、神经炎症）8... |
| `results/RETRACTION_LAUNDERING_STUDY.md:30` | stat_test | pct | \| 10.1016/j.chphi.2023.100275 \| 4 \| 0 \| 0.0% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:31` | stat_test | pct | \| 10.1007/s10965-019-1973-4 \| 174 \| 10 \| 5.7% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:32` | stat_test | pct | \| 10.1016/j.tetlet.2013.07.018 \| 19 \| 0 \| 0.0% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:33` | stat_test | pct | \| 10.1093/hmg/ddx226 \| 37 \| 5 \| 13.5% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:34` | stat_test | pct | \| 10.3390/nu11030648 \| 217 \| 20 \| 9.2% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:35` | stat_test | pct | \| 10.1016/j.canlet.2005.11.002 \| 332 \| 17 \| 5.1% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:36` | stat_test | pct | \| **合并** \| **783** \| **52** \| **6.6%**（过近似） \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:38` | stat_test | pct | **结论**：即便把任何“提及撤稿词”都算作致谢（高估），总披露也只有 **6.6%（上界）**，真实非披露 **≥ 93%** 稳健成立。引用层 1.4% 只是更严口径；两种口径同一结... |
| `results/RETRACTION_LAUNDERING_STUDY.md:41` | stat_test | pct | 仪器能测到非零披露（最高被引集里地中海饮食撤稿披露率 40%、多例 20–24%），证明 N∈referenced_works 的连接在存在时能被检出。故低披露率是**测得值**，非结构... |
| `results/RETRACTION_LAUNDERING_STUDY.md:45` | agent_eval | pct | 2. OpenAlex 参考文献召回 < 100%；通告须为可解析 work。 |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）

清单里出现不等于有问题；清单里不出现也不等于没问题。

## 当前状态

18 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

