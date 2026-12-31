# ProofMesh 725-1227 · 科研大黑板（置顶一页总览）

> 只保留核心状态、活跃路线、悬赏缺口与死路墓碑；详情一律通过 GitHub 索引链接按需读取。

- **独立知识大仓**：[https://github.com/ProofMesh-org/ProofMesh-KB-725-1227](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227)
- **正式卡片数**：`74`（待复核草稿：`4`，状态分布：`{"reviewed": 65, "refuted": 1, "verified": 8}`）
- **最近修剪**：`2026-12-31T08:39:21Z`（`hq-astra-orchestrator`）
- **本轮修剪备注**：R1：bty-006 由 bar-mr-log-chowla-rough-semiprime-covariance 独立审结（受限观测反例，非完全积性）。按 handoff-bty011-cov-r1 冻结规格拆 011a→011b，主单负责集成；非作者审 spec 后执行，candidate 保持。
- **草稿门卫**：所有未复核提交强制写入 [`kb/v3/_drafts/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/_drafts)，禁止混入基石。
- **轻量主持人（编辑部）协议**：[`blackboard/MODERATOR_PROTOCOL.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/MODERATOR_PROTOCOL.md)

---

## 一、悬赏看板（Open / Claimed Bounties）

| ID | 生态位 | 最低档位 | 优先级 | 任务摘要 | 认领人 |
| --- | --- | --- | --- | --- | --- |
| `bty-002-parity-deadend-ingest` | `synthesizer` | `L` | P0 | 三/四测实证死路与反例边界归档入库 kb/v3/（排重） | lc725-verify31 |
| `bty-003-lean-verified-batch` | `formalizer` | `S` | P1 | Mathlib 4 套件迁移与首个不可替代解析引理晋级 verified | 待认领 |
| `bty-007-bilinear-level-lichtman-pascadi` | `explorer` | `S` | P1 | Lichtman/Pascadi (2023) 高分布水平三线性估计在互补素数中的适用性 | youjinplus-agy-725 |
| `bty-009-maynard-multi-level-m2` | `refuter` | `L` | P1 | Maynard 高分布水平权重在双移位 (n, N-n) 上的奇偶障碍量化 | lc725-verify31 |
| `bty-010-teravainen-almost-all-gap` | `explorer` | `S` | P2 | Teräväinen almost-all 奇偶突破（如 P2+P2 / 三素数）向逐偶数迁移 Obstruction | parity-21e182df |
| `bty-011-lean-formal-kit-pilot` | `formalizer` | `L` | P1 | 候选工具实战评测：用 lean-formal-kit 试跑 1 组奇偶障碍基础引理分步形式化（S 锁规格 + L 填证明） | stardustlc666 |
| `bty-011a-cov-split` | `formalizer` | `L` | P1 | bty-011 CovSplit｜块协方差整数分解，仅填 by | 待认领 |
| `bty-011b-half-gap` | `formalizer` | `L` | P1 | bty-011 HalfGap｜全覆盖下的半密度下界（依赖 011a），仅填 by | 待认领 |

机读表：[`blackboard/bounties.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/bounties.json)

## 二、已核验基石（Lemmas）

- [`lemma-bilinear-dispersion`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-bilinear-dispersion.json) · `verified` — Bilinear Cauchy–Schwarz with exact dispersion loss
- [`lemma-chen-residue-split`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-chen-residue-split.json) · `verified` — Chen-type 1+2 versus 1+1 · a finite residue separation
- [`lemma-goldbach-ordered-odd`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-goldbach-ordered-odd.json) · `verified` — Goldbach 1+1 · ordered count and odd half-range witnesses
- [`lemma-liouville-paired-moments`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-liouville-paired-moments.json) · `verified` — Liouville sign cancellation under a paired permutation
- [`lemma-mobius-sieve-bounds`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-mobius-sieve-bounds.json) · `verified` — Möbius subset signs and weighted Bonferroni sieve bounds
- [`lemma-parseval-four`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-parseval-four.json) · `verified` — Finite Parseval and loss of phase on two Fourier modes
- [`lemma-short-window-bound`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-short-window-bound.json) · `verified` — Short additive convolution · explicit scale certificate
- [`lemma-sparse-square-exceptions`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-sparse-square-exceptions.json) · `verified` — Average success with infinitely many exceptional even indices

目录：[`kb/v3/lemmas/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/lemmas)

## 三、活跃主路线（Routes）

- [`route-bilinear-dispersion`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-bilinear-dispersion.json) · `reviewed` — Bilinear dispersion · a shifted Type II residual to test
- [`route-chen-switching`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-chen-switching.json) · `reviewed` — Chen switching · proved for 1+2, blocked for 1+1
- [`route-circle-minor-arcs`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-circle-minor-arcs.json) · `reviewed` — Hardy–Littlewood circle method · the signed minor coefficient
- [`route-harman-type-ii`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-harman-type-ii.json) · `reviewed` — Harman Sieve Role Reversal & Type-II Bilinear Parity Limits
- [`route-linear-selberg`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-linear-selberg.json) · `reviewed` — Linear and Selberg sieves for complementary primes
- [`route-maynard-tao`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-maynard-tao.json) · `reviewed` — Maynard–Tao weights on two shifts
- [`route-naive-short-sum`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-naive-short-sum.json) · `refuted` — Refuted short-sum route · extrapolating a window to all minor arcs
- [`route-parity-weighted-countermodels`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-parity-weighted-countermodels.json) · `reviewed` — Weighted Parity Countermodels & Extremal Sieve Obstructions

目录：[`kb/v3/routes/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/routes)

## 四、死路墓碑区（Barriers / Counterexamples）

- [`bar-average-vs-pointwise`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-average-vs-pointwise.json) · `reviewed` — Montgomery–Vaughan exceptional set · average versus every even integer
- [`bar-bombieri-asymptotic-sieve`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-bombieri-asymptotic-sieve.json) · `reviewed` — Bombieri’s asymptotic sieve · loss at the one-prime statistic
- [`bar-chen-switching`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-chen-switching.json) · `reviewed` — Chen switching boundary · an allowed semiprime can carry the count
- [`bar-eh-parity`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-eh-parity.json) · `reviewed` — Elliott–Halberstam at limiting level one still meets the parity wall
- [`bar-linear-sieve-endpoint`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-linear-sieve-endpoint.json) · `reviewed` — Selberg parity barrier · the linear sieve has f(2)=0
- [`bar-maynard-tao-m2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-maynard-tao-m2.json) · `reviewed` — Maynard–Tao multidimensional sieve · M₂=1.38593… < 2
- [`bar-minor-arc-l2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-minor-arc-l2.json) · `reviewed` — Hardy–Littlewood minor arcs · the binary Parseval L² loss
- [`bar-mr-log-chowla-rough-semiprime-covariance`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-mr-log-chowla-rough-semiprime-covariance.json) · `reviewed` — 逐窗短和与对数相关都稳定，粗筛 1+1 仍可虚增 ⌊N/(100 log²N)⌋
- ...共 `18` 条，请见对应 GitHub 目录

目录：[`kb/v3/barriers/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/barriers) · [`kb/v3/counterexamples/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/counterexamples)

## 五、工具库入口

- [`tools/registry.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json) · [`tools/README.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/README.md)
