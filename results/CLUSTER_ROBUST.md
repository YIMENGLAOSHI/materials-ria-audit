# 逐簇复算：撤稿洗白的簇稳健标准误

> 2027-01-01 · 对应 `frontier-watch` protocols v0.5.26 / tool v0.4.13（IC6–IC11）
> 数据：`results/launder_random.json`（37 篇）、`results/launder_pilot.json`（20 篇）、`results/launder_calib.json`（6 篇）

## 1. 为什么补这一节

`results/RETRACTION_LAUNDERING_STUDY.md` 的 §3 给的是点估计与 Wilson 区间，两者都按 i.i.d. 计算。但引用按撤稿论文聚簇：487 条引用落在 37 篇下，1455 条落在 20 篇下。逐篇计数此前是存在的（三个 json 的 `rows` 数组），只是没有被用来算方差。

从 v0.4.13 起，台账可以在 `independence.empirical` 里声明这些 rows，门禁自己复算设计效应。本文件记录该仓的复算结果。

## 2. 口径

对合并比例 p̂ = Σk_i/Σn_i：

```
Var_cl = g/(g-1) · Σ(k_i - p̂·n_i)² / n²
se_srs = sqrt(p̂(1-p̂)/n)
deff   = (se_cl/se_srs)²
rho    = (deff-1)/(m̄-1),   m̄ = n/g
```

## 3. 结果

| 组 | g | n | k | p̂ | se_srs | se_cluster | 倍数 | deff | m̄ | rho |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 随机样本 | 37 | 487 | 7 | 1.4374% | 0.005394 | 0.007326 | ×1.358 | 1.8448 | 13.16 | 0.0695 |
| 对照集（最高被引） | 20 | 1455 | 81 | 5.5670% | 0.006011 | 0.025758 | ×4.285 | 18.3622 | 72.75 | 0.2420 |
| 全文定标（过近似） | 6 | 783 | 52 | 6.6411% | 0.008899 | 0.011475 | ×1.290 | 1.6628 | 130.50 | 0.0051 |

对照集的簇内相关是随机样本的 3.5 倍：每篇平均 72.75 条引用，且披露集中在少数几篇上。

## 4. 哪条结论变了

`laundering-random-vs-control-gap` 原按 i.i.d. 登记：

```
差值 4.1296pp, z=3.7926, p=1.49e-4
```

用两侧各自的簇稳健标准误重算差值：

```
se_diff(cluster) = sqrt(0.007326² + 0.025758²) = 0.026779
z = -1.5421,  p = 0.1230
```

i.i.d. 口径 z=-5.1135（p=3.16e-7），簇稳健口径不显著。两个口径都算对，差别在方差。

因此 `RETRACTION_LAUNDERING_STUDY.md` 第 22 行「随机样本更高（98.6% > 94.4%），符合预期：大案关注度略高，故对照集**低估**了全领域程度」这一解读**不成立**，已登记为 `laundering-control-underestimates-refuted`（`unaccepted`，不可引用）。两点估计之差在簇稳健口径下不可区分。

**没有变的部分**：两侧洗白率各自极高（98.6%、94.4%）是各自的单侧估计；「真实非披露 ≥93%」由上界 6.6%（783/52，过近似）承担。更正只涉及「对照集低估」这一句。

## 5. 一个不能用的量

57 篇合并算：g=57、n=1942、m̄=34.07、p=4.5314%，得 deff=16.64、rho=0.4729。这个数比两侧任何一个都大，因为组间差异（4.1296pp）被当成簇效应吸收了。**合计量只描述整体离散，不能用于组间比较**；组间对比必须两侧各自入方差。

## 6. 边界

1. 全文定标组只有 6 个簇，低于门禁的 10 簇下限，rho=0.0051 只作指示。
2. 随机样本的簇稳健 Wald 下界为 0.000015，贴近 0，小 p 下区间不宜当精确覆盖率引用。
3. 抽样上限 `PER_CITE=60/80`，`sampled` 可能小于 `post_cites_total`。
4. 未做 cluster bootstrap 对照，线性化与 bootstrap 的差异未验证。
5. 不是全量普查。

## 7. 复现

```
python tools/launder_study.py 20261215 37 60      # 随机样本，seed 固定
python tools/launder_pilot.py                     # 最高被引对照集
```

门禁复算：

```
python tools/protocol_check.py --claims protocols/claims.json --repo . --json
```

`independence.empirical` 会在每次运行时重算 `se_cluster`/`deff`/`rho_obs`，与声明值不符即 blocker。