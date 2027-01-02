# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` **v0.8.3** 生成，扫描日 2027-01-02。
本次参数：`max_files=14, max_tables=20, schema=on`
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

> 版本行的用途：扫描规则变更会改变候选集合（v0.8.2 补量级信号时 13 仓 131 → 160）。
> 清单若由旧版生成，它列出的候选就不完整，而**未列出的数字无法被审阅**。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描范围

本次扫描 8 个 Markdown 文件、10 个表格/JSON 台账文件，共命中 27 条量化表述候选
（Markdown 26 条，台账 1 条）。

台账也算候选，是因为**宣称为不因换了文件格式就不算宣称**。把数字写进 `ledger/*.csv`
或 `registry/*.json` 不会让它消失，只会让只扫 Markdown 的工具漏掉它。

| 位置 | 来源 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|---|
| `experiments/prophet/KAIROS_PROPHET.md:3` | Markdown | stat_test | pct,magnitude | **主张**：Prophet-OAME-MBD 以 CPS 0.912 登顶 Matbench Discovery 综合榜第一；"2.1 亿构型 ELEMENTA"；近 200 万未见组... |
| `experiments/prophet/KAIROS_PROPHET.md:10` | Markdown | stat_test | magnitude | \| RIA-J-BENCHLEAK \| 以 CPS 0.912 公开基准综合分作"登顶第一"标题，未声明 ELEMENTA(2.1亿) 与 Matbench Discovery/WB... |
| `experiments/prophet/KAIROS_PROPHET.md:16` | Markdown | stat_test | pct | **诚实边界**：CPS 0.912 与次名 0.908 差 <0.5%，为持续更新的相对排名；"降 56.6%/62%"为厂商自报、同行评审状态未明。判据只判**披露/主张-证据一致性... |
| `results/CLUSTER_ROBUST.md:27` | Markdown | stat_test | pct | \| 随机样本 \| 37 \| 487 \| 7 \| 1.4374% \| 0.005394 \| 0.007326 \| ×1.358 \| 1.8448 \| 13.16 \| ... |
| `results/CLUSTER_ROBUST.md:28` | Markdown | stat_test | pct | \| 对照集（最高被引） \| 20 \| 1455 \| 81 \| 5.5670% \| 0.006011 \| 0.025758 \| ×4.285 \| 18.3622 \| 7... |
| `results/CLUSTER_ROBUST.md:29` | Markdown | stat_test | pct | \| 全文定标（过近似） \| 6 \| 783 \| 52 \| 6.6411% \| 0.008899 \| 0.011475 \| ×1.290 \| 1.6628 \| 130.... |
| `results/CLUSTER_ROBUST.md:31` | Markdown | stat_test | mult | 对照集的簇内相关是随机样本的 3.5 倍：每篇平均 72.75 条引用，且披露集中在少数几篇上。 |
| `results/CLUSTER_ROBUST.md:50` | Markdown | stat_test | pct | 因此 `RETRACTION_LAUNDERING_STUDY.md` 第 22 行「随机样本更高（98.6% > 94.4%），符合预期：大案关注度略高，故对照集**低估**了全领域程... |
| `results/CLUSTER_ROBUST.md:52` | Markdown | stat_test | pct | **没有变的部分**：两侧洗白率各自极高（98.6%、94.4%）是各自的单侧估计；「真实非披露 ≥93%」由上界 6.6%（783/52，过近似）承担。更正只涉及「对照集低估」这一句。 |
| `results/CLUSTER_ROBUST.md:56` | Markdown | agent_eval | pct | 57 篇合并算：g=57、n=1942、m̄=34.07、p=4.5314%，得 deff=16.64、rho=0.4729。这个数比两侧任何一个都大，因为组间差异（4.1296pp）被... |
| `results/RETRACTION_LAUNDERING_STUDY.md:7` | Markdown | stat_test | pct | 对撤稿论文的引用中，在撤稿**之后**发生、且**引用了撤稿通告**（即对读者披露撤稿）的比例，随机样本下仅 **1.4%**——即 **98.6% 的撤稿后引用“洗白”了该来源**。 |
| `results/RETRACTION_LAUNDERING_STUDY.md:17` | Markdown | stat_test | pct | \| 估计 \| 撤稿论文数 \| 撤稿后引用(抽样) \| 披露数 \| **洗白率** \| 披露 Wilson 95% CI \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:19` | Markdown | stat_test | pct | \| 全领域（seeded 随机样本） \| 37 \| 487 \| 7 \| **98.6%** \| 0.7% – 2.9% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:20` | Markdown | stat_test | pct | \| 最高被引（最受 scrutiny，对照） \| 20 \| 1455 \| 81 \| **94.4%** \| 4.5% – 6.9% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:22` | Markdown | stat_test | pct | - 两样本一致指向“极高洗白”；随机样本更高（98.6% > 94.4%），符合预期：大案关注度略高，故对照集**低估**了全领域程度。 |
| `results/RETRACTION_LAUNDERING_STUDY.md:23` | Markdown | stat_test | pct | - 学科分层（随机样本，跨域普遍）：微塑料、车辆路径优化、AI 癌症检测、肠道/正念干预、IoT、表观遗传等大量领域洗白率 = **100%**；少数（如 Hippo 通路、神经炎症）8... |
| `results/RETRACTION_LAUNDERING_STUDY.md:30` | Markdown | stat_test | pct | \| 10.1016/j.chphi.2023.100275 \| 4 \| 0 \| 0.0% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:31` | Markdown | stat_test | pct | \| 10.1007/s10965-019-1973-4 \| 174 \| 10 \| 5.7% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:32` | Markdown | stat_test | pct | \| 10.1016/j.tetlet.2013.07.018 \| 19 \| 0 \| 0.0% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:33` | Markdown | stat_test | pct | \| 10.1093/hmg/ddx226 \| 37 \| 5 \| 13.5% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:34` | Markdown | stat_test | pct | \| 10.3390/nu11030648 \| 217 \| 20 \| 9.2% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:35` | Markdown | stat_test | pct | \| 10.1016/j.canlet.2005.11.002 \| 332 \| 17 \| 5.1% \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:36` | Markdown | stat_test | pct | \| **合并** \| **783** \| **52** \| **6.6%**（过近似） \| |
| `results/RETRACTION_LAUNDERING_STUDY.md:38` | Markdown | stat_test | pct | **结论**：即便把任何“提及撤稿词”都算作致谢（高估），总披露也只有 **6.6%（上界）**，真实非披露 **≥ 93%** 稳健成立。引用层 1.4% 只是更严口径；两种口径同一结... |
| `results/RETRACTION_LAUNDERING_STUDY.md:41` | Markdown | stat_test | pct | 仪器能测到非零披露（最高被引集里地中海饮食撤稿披露率 40%、多例 20–24%），证明 N∈referenced_works 的连接在存在时能被检出。故低披露率是**测得值**，非结构... |
| `results/RETRACTION_LAUNDERING_STUDY.md:45` | Markdown | agent_eval | pct | 2. OpenAlex 参考文献召回 < 100%；通告须为可解析 work。 |
| `registry/claims/kairos-prophet.claim.json:claims/2` | 台账 | stat_test | pct,magnitude,field:text | 近200万训练集未见组成测试中能量误差较对照最优降 56.6%; 103 材料热导率误差降约 62% |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

**来自台账的候选**多一道工序：台账是自有权威记录，`protocols/claims.json` 只是门禁桥接。
桥接时不要复制台账全文，只登记那些**对外会被人引用**的行；台账其余行留在原地，
但它们同样受这条约束：未桥接 = 对外不构成结论。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **漏**：纯数值列（如 `energy_density_wh_kg=400`）没有百分号或倍数时抓不到，需人工看台账
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）
- **误**：`data/*.json` 类原始采集数据里的统计量，不是本仓宣称

清单里出现不等于有问题；清单里不出现也不等于没问题。

**位置带 ⚠ 前缀的**：该路径在仓库文件树里不存在。登记前必须换成仓库内真实路径，否则 `evidence` 会指向不存在的文件，门禁无法核对。

## 当前状态

27 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

