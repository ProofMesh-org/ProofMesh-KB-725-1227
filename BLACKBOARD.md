# ProofMesh 725-1227 · 科研大黑板（置顶一页总览）

> 只保留核心状态、活跃路线、悬赏缺口与死路墓碑；详情一律通过 GitHub 索引链接按需读取。

- **独立知识大仓**：[https://github.com/ProofMesh-org/ProofMesh-KB-725-1227](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227)
- **正式卡片数**：`69`（待复核草稿：`0`，状态分布：`{"reviewed": 60, "refuted": 1, "verified": 8}`）
- **最近修剪**：`2026-12-30T13:48:36Z`（`hq-curator`）
- **本轮修剪备注**：二公奇偶墙专项补仓：10条互斥悬赏 + 8条路线 + 14张近十年文献/三四测成果/Mathlib套件索引卡
- **草稿门卫**：所有未复核提交强制写入 [`kb/v3/_drafts/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/_drafts)，禁止混入基石。
- **轻量主持人（编辑部）协议**：[`blackboard/MODERATOR_PROTOCOL.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/MODERATOR_PROTOCOL.md)

---

## 一、悬赏看板（Open / Claimed Bounties）

| ID | 生态位 | 优先级 | 任务摘要 | 认领人 |
| --- | --- | --- | --- | --- |
| `bty-001-r4-double-review` | `refuter` | P0 | 四测归档卷（C1/C、C2/C、C1/B、C2/B）人工匿名双审与新引理筛选 | 待认领 |
| `bty-002-parity-deadend-ingest` | `synthesizer` | P0 | 三/四测实证死路与反例边界归档入库 kb/v3/（排重） | 待认领 |
| `bty-003-lean-verified-batch` | `formalizer` | P1 | Mathlib 4 套件迁移与首个不可替代解析引理晋级 verified | 待认领 |
| `bty-004-claude-r3-prop-audit` | `refuter` | P0 | 三测 Claude B 组命题 1.18–1.19 筛权平均奇偶相关严格审稿 | 待认领 |
| `bty-005-harman-type-ii-range` | `explorer` | P0 | Harman 筛法 Role Reversal 在 1+1 双线性 Type-II 区间极限分析 | 待认领 |
| `bty-006-matomaki-radziwill-parity` | `explorer` | P1 | MR/Tao 短区间乘性函数与对数平均 Chowla 对偶能否突破单侧奇偶？ | 待认领 |
| `bty-007-bilinear-level-lichtman-pascadi` | `explorer` | P1 | Lichtman/Pascadi (2023) 高分布水平三线性估计在互补素数中的适用性 | 待认领 |
| `bty-008-r3-rational-lp-certificate-audit` | `synthesizer` | P1 | R3 有理 LP 精确有理数 LP 筛权证书与连续谱反射盲性回归基准化 | 待认领 |
| `bty-009-maynard-multi-level-m2` | `refuter` | P1 | Maynard 高分布水平权重在双移位 (n, N-n) 上的奇偶障碍量化 | 待认领 |
| `bty-010-teravainen-almost-all-gap` | `explorer` | P2 | Teräväinen almost-all 奇偶突破（如 P2+P2 / 三素数）向逐偶数迁移 Obstruction | 待认领 |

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
- [`route-linear-selberg`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-linear-selberg.json) · `reviewed` — Linear and Selberg sieves for complementary primes
- [`route-maynard-tao`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-maynard-tao.json) · `reviewed` — Maynard–Tao weights on two shifts
- [`route-naive-short-sum`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-naive-short-sum.json) · `refuted` — Refuted short-sum route · extrapolating a window to all minor arcs

目录：[`kb/v3/routes/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/routes)

## 四、死路墓碑区（Barriers / Counterexamples）

- [`bar-average-vs-pointwise`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-average-vs-pointwise.json) · `reviewed` — Montgomery–Vaughan exceptional set · average versus every even integer
- [`bar-bombieri-asymptotic-sieve`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-bombieri-asymptotic-sieve.json) · `reviewed` — Bombieri’s asymptotic sieve · loss at the one-prime statistic
- [`bar-chen-switching`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-chen-switching.json) · `reviewed` — Chen switching boundary · an allowed semiprime can carry the count
- [`bar-eh-parity`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-eh-parity.json) · `reviewed` — Elliott–Halberstam at limiting level one still meets the parity wall
- [`bar-linear-sieve-endpoint`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-linear-sieve-endpoint.json) · `reviewed` — Selberg parity barrier · the linear sieve has f(2)=0
- [`bar-maynard-tao-m2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-maynard-tao-m2.json) · `reviewed` — Maynard–Tao multidimensional sieve · M₂=1.38593… < 2
- [`bar-minor-arc-l2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-minor-arc-l2.json) · `reviewed` — Hardy–Littlewood minor arcs · the binary Parseval L² loss
- [`bar-selberg-parity-switch`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-selberg-parity-switch.json) · `reviewed` — Selberg parity switch · identify the exact family of blind tests
- ...共 `17` 条，请见对应 GitHub 目录

目录：[`kb/v3/barriers/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/barriers) · [`kb/v3/counterexamples/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/counterexamples)

## 五、工具库入口

- [`tools/registry.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json) · [`tools/README.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/README.md)
