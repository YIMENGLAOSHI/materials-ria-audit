# 开物纪 Kairos Prophet「登顶 Matbench Discovery」（入手点 B）

**主张**：Prophet-OAME-MBD 以 CPS 0.912 登顶 Matbench Discovery 综合榜第一；"2.1 亿构型 ELEMENTA"；近 200 万未见组成能量误差降 56.6%、103 材料热导率误差降约 62%（公众号 2026-09-20 / Tech Report / GitHub / HF）。

**锚点核验**：Tech Report PDF / GitHub / HuggingFace / Matbench Discovery 榜 全部 **HTTP 200 / verified=true**。

**判据结果**（`claims_check.py check kairos-prophet.claim.json` → **flags=3**）：
| 判据 | 命中点 |
|---|---|
| RIA-J-BENCHLEAK | 以 CPS 0.912 公开基准综合分作"登顶第一"标题，未声明 ELEMENTA(2.1亿) 与 Matbench Discovery/WBM 测试集的重叠筛查（"未见组成"OOD 测试是另一独立集，不等于榜单测试去污染） |
| RIA-J-LICENSE | 称代码+权重公开，但登记面 license 缺失 |
| RIA-J-MODELTRANSPARENCY | 仅"科研预览"权重 + Tech Report，完整可复算规格/训练数据未全量公开 |

**未触发（如实）**：HEADLINE（其给出 CPS/F₁/κSRME 多指标表，已并列分解）；REGSTATUS（无监管主张）。

**诚实边界**：CPS 0.912 与次名 0.908 差 <0.5%，为持续更新的相对排名；"降 56.6%/62%"为厂商自报、同行评审状态未明。判据只判**披露/主张-证据一致性**，不判模型优劣——Prophet 可能是强模型，问题在**可核验性披露**，非效果。
