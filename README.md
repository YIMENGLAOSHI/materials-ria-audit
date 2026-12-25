# materials-ria-audit

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃 · `Python` · 最近推送 2026-12-24 · 提交历史见 [commits](https://github.com/YIMENGLAOSHI/materials-ria-audit/commits/main) · **审计工具族**
> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

用**确定性、可复算、零依赖**的判据，审计材料科学里的公开主张与 GitHub 仓库——把 TOE-SYLVA 形式化审计中提炼的"替身对象 / 前提偷渡"教训，外推到材料榜单与超导主张。隶属 RIA（Research Integrity Assessment）研究线，与 `evidence-schema` 判据组同构并扩展。

## 判据（`tools/claims_check.py`）
继承自 evidence-schema 的 8 条（ANCHOR / HEADLINE / BENCHLEAK / ENDPOINT / LICENSE / COUNTERFACTUAL / REGSTATUS / MODELTRANSPARENCY），**新增 2 条面向材料**：

| 判据 | 形式化 | 一手锚点 |
|---|---|---|
| **RIA-J-SHADOWDEF** 替身对象/定义 | `present ∧ ¬declared ⇒ DEFECT` | TOE-SYLVA `riemannZeta`；LK-99 Cu₂S 杂质 |
| **RIA-J-METRICFLIP** 替身指标 | `claimed ≠ actual ∧ ¬declared ⇒ DEFECT` | Matbench 分类榜 ROC-AUC=阈值BA（已披露→正控） |

## 三个入手案例（均已核验锚点 + 跑判据）
| 案例 | 锚点 | 判据命中 |
|---|---|---|
| **A. Matbench 指标翻转** | 4/4 HTTP 200 | flags=0（已披露=正控）；**真实提交产物复算**：`matbench_mp_is_metal` 全 5 fold `rocauc`≡`balanced_accuracy`（Δ≤1e-16，SHA256 校验） |
| **B. Kairos Prophet「登顶」** | 4/4 HTTP 200 | flags=3：BENCHLEAK + LICENSE + MODELTRANSPARENCY |
| **C. LK-99 / Dias 超导** | 2/2 HTTP 200 | flags=1：SHADOWDEF（杂质替身） |

复算演示（`experiments/matbench/recompute.py --selfdemo`）：概率型 A 真 ROC-AUC=1.0 却因阈值 BA=0.5 被压到第 2 → **排名位移**。

## 运行
```
pip install "ria-lint==0.5.0"  # 判据引擎单一事实源
python tools/claims_check.py selftest
python tools/url_verify.py registry/claims/*.json
python tools/claims_check.py check registry/claims/*.json
python experiments/matbench/recompute.py --selfdemo
python tools/recheck.py --check            # 实时复验 url/doi, 报 dead/overdue (CI 安全, 不写盘)
python -m pytest tests -q
```
> `claims_check.py` 的判据逻辑已委托给 [ria-lint](https://github.com/YIMENGLAOSHI/ria-lint)（本仓保留材料案例夹具 / selftest / 权威图谱 / criteria 维护）。ANCHOR 回查注入本仓 `registry/anchors.json`。

## 新颖性与诚实边界
- **不宣称首创**分层形式化保障：外部已有约定集 `math-commons/formalization-assurance`（FA-F1 错对象 / FA-F2 空虚）。本仓差异在**第三方对抗复算 + 跨域 + 反证即重算 + 审计其自我审计**。
- 判据只判**披露 / 主张-证据一致性**，不判**效果真伪**。Matbench/Prophet 可能是优秀成果；本审计关注可核验性披露，非否定其价值。
- 全程只读 + 本地复算，**不修改任何第三方仓库、不合并任何外部 PR**。

## 目录
```
tools/         claims_check.py, url_verify.py, anchor_lookup.py, recheck.py
registry/      criteria.json, anchors.json (L0 已验证锚点图谱), claims/*.json
experiments/   matbench/ prophet/ lk99/
tests/         test_criteria.py, test_recheck.py
```

## L0 · 已验证锚点图谱（`registry/anchors.json`）
把每条已核验的 DOI/URL/指标/公理固化为可查询节点（`verified/http_status/checked_at/来源/结论`），
让后续任何主张都能对着这张图秒判真伪——这是"堆成果"变"长能力"的地基砖。当前 **46 节点 / 7 组**
（Matbench、Kairos Prophet、LK-99、PROCOVA、TOE-SYLVA）：15 个 url/doi 全 HTTP 200 机器核验，
8 个 metric/axiom/commit/finding 记录复算方法（SHA256/逐字源码/计数脚本）。
复现：`python tools/url_verify.py registry/anchors.json`。

**查询与版本化**：`python tools/anchor_lookup.py <子串>` 或 `--resolve <URL/DOI>` 返回节点状态与结论（含 `stale` 过期标记，默认 url/doi 180 天重验）。`claims_check.py` 的 **RIA-J-ANCHOR** 已接该图谱：记录自带 `verified` 为空时自动回查 L0 状态（单一事实源）。当前 **46 节点**（新增 Light-Induced SC 组 6 节点：Fausti/Mitrano/Budden/Sentef/LaH10 论文 DOI + 1 领域级核验 finding，各带 flags+回执哈希）。

**对外接口**：图谱已封装为独立 pip 包 [**ria-lint**](https://github.com/YIMENGLAOSHI/ria-lint)（DOI [10.5281/zenodo.25180762](https://doi.org/10.5281/zenodo.25180762)）（离线零依赖，含 CLI + Python API）。安装：`pip install ria-lint` (PyPI)；用法：`ria-lint resolve <URL|DOI>` / `ria-lint find <Q>` / `ria-lint list` / `ria-lint meta`。姊妹仓 `evidence-schema` 通过派生镜像消费同一图谱（`tools/sync_anchors.py`）。

## L0 · 自维护（`tools/recheck.py` + `.github/workflows/recheck.yml`）
地基不能只靠人工复验。**每月 1 日 GitHub Action** 对全部 url/doi 节点实时复探并核对 `recheck_after`：
- **dead（404/410）或 overdue（超期）** → 自动开/更新带 `anchor-drift` 标签的 issue，逐节点列出。
- **unreachable（网络抖动）** → 记 `unreachable` 不阻断、不误报（CI 无网时退出码仍 0）。
- **复检通过** → 自动关闭遗留 issue（自愈）。

`recheck.py` 与 `url_verify.py` 共用同一 `probe()` 实现（单一探测事实源）；写盘仅 `--commit` 走维护者 PR，cron 的 `--check` 不改图谱，杜绝自动提交回环。全部 `verified/http_status/checked_at` 由工具机器填写，遵守 generate-don't-author。
发现 dead/overdue 时，除开 `anchor-drift` issue 外，若配置了仓库 secret `ANCHOR_WEBHOOK_URL` 则同时推送 webhook（兼容钉钉自定义机器人与通用 `{text}`），未配置则自动跳过（inert）。

## L0 · 可复现审计回执（`claims_check.py receipt`）
把一条主张的判据结果连同**运行语境**（本仓权威图谱 anchors + criteria 的 sha256、引擎版本）固化成带 `core_sha256` 的回执。任何人拿同一主张记录 + 同一图谱/判据，可重算出**逐字节一致**的 core，从而核验"这些 flag 确由此套已验证锚点得出"。回执核心逻辑在 ria-lint（单一事实源），本仓注入自己的图谱 provenance。

```
pip install "ria-lint==0.5.0"
python tools/claims_check.py receipt registry/claims/*.json   # 输出含 core_sha256 的回执
```
实测：LK-99→SHADOWDEF，anchors_sha256/criteria_sha256 与下游镜像同值（982bef…/c7ef6f…），重复运行 core 一致。
