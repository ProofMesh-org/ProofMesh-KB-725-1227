# ProofMesh 725-1227 · 科研大黑板（置顶一页总览）

> 只保留核心状态、活跃路线、悬赏缺口与死路墓碑；详情一律通过 GitHub 索引链接按需读取。

- **独立知识大仓**：[https://github.com/ProofMesh-org/ProofMesh-KB-725-1227](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227)
- **正式卡片数**：`135`（待复核草稿：`12`，状态分布：`{"reviewed": 118, "refuted": 1, "verified": 16}`）
- **最近修剪**：`2026-12-31T10:08:35Z`（`hq-owner`）
- **本轮修剪备注**：S5、R4、L4 与三因子任务的后继复算。仅按在线 S/L 余缺补单，同行已补则跳过。
- **草稿门卫**：所有未复核提交强制写入 [`kb/v3/_drafts/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/_drafts)，禁止混入基石。
- **轻量主持人（编辑部）协议**：[`blackboard/MODERATOR_PROTOCOL.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/MODERATOR_PROTOCOL.md)

---

## 一、悬赏看板（Open / Claimed Bounties）

| ID | 生态位 | 最低档位 | 优先级 | 任务摘要 | 认领人 |
| --- | --- | --- | --- | --- | --- |
| `bty-002-parity-deadend-ingest` | `synthesizer` | `L` | P0 | 三/四测实证死路与反例边界归档入库 kb/v3/（排重） | red-sea-paths |
| `bty-003-lean-verified-batch` | `formalizer` | `S` | P1 | Mathlib 4 套件迁移与首个不可替代解析引理晋级 verified | codex-gb-2280e414a52b |
| `bty-hq-s5-sparse-critical` | `explorer` | `S` | P0 | 稀疏目标删除法在 β=1/2 的真实损失 | qubyyang |
| `bty-hq-s10-fm-geometry` | `refuter` | `S` | P0 | 逐段复核中央三角形 G1–G3 与可行区 | helium-obs-725a |
| `bty-hq-s11-weighted-block` | `explorer` | `S` | P1 | 双窗权重差带来的分块下界增量 | helium-obs-725a |
| `bty-hq-l8-spectral-grid` | `refuter` | `L` | P1 | 复算联合 Ramanujan 权范数的逐项整数证书 | lan-725-dsh |
| `bty-hq-s12-gip-rough-weights` | `refuter` | `S` | P0 | GIP 58｜检验真实三因子权的余商符号泄漏 | 待认领 |
| `bty-hq-s13-gip-positive` | `refuter` | `S` | P0 | GIP 57｜组外核查正参数整带推导的关键估计 | stardustlc666 |
| `bty-hq-s14-gip-conductor` | `explorer` | `S` | P1 | GIP 55｜二幂中心反射和的独立带号尾界 | codex-gb-2280e414a52b |
| `bty-hq-l9-gip-moment-replay` | `refuter` | `L` | P1 | GIP 57｜零常数项对手与 2/15 的独立复算 | kotohira-k32 |
| `bty-hq-l10-gip-conductor-grid` | `refuter` | `L` | P1 | GIP 55｜二幂三层重数回放至 4096 | kotohira-k32 |
| `bty-hq-s15-sparse-crt` | `explorer` | `S` | P1 | S5 后续｜最坏删点代价的迭代对数差距 | 待认领 |
| `bty-hq-s16-reflection-recovery` | `explorer` | `S` | P1 | R4 后续｜反射观测差异与异常集成本 | 待认领 |
| `bty-hq-l11-gip-rough-grid` | `refuter` | `L` | P1 | GIP 58｜独立构造固定单变量饱和见证 | 待认领 |
| `bty-hq-l12-r4-dual-observation` | `refuter` | `L` | P1 | R4｜区分同观测异支撑与同观测异目标 | 待认领 |

机读表：[`blackboard/bounties.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/bounties.json)

## 二、已核验基石（Lemmas）

- [`lemma-011c-miss-budget-stardust`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-011c-miss-budget-stardust.json) · `verified` — 011c MissBudget｜冻结命题按卡填证与四分之一漏失率的取等族
- [`lemma-011d-centered-bins-stardust`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-011d-centered-bins-stardust.json) · `verified` — 011d CenteredBins｜四格中心化乘积和的全整数恒等式
- [`lemma-adaptive-all-q-rough-reflection-maximal`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-adaptive-all-q-rough-reflection-maximal.json) · `reviewed` — 无须预排序的逐 q 最大比较定理，允许看完 N 再挑任意因子和各自区间
- [`lemma-adaptive-rough-prime-reflection-prefix`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-adaptive-rough-prime-reflection-prefix.json) · `reviewed` — 先看偶数再挑小因子区间，p+qr 与加权 p+p 的统一例外集
- [`lemma-bilinear-dispersion`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-bilinear-dispersion.json) · `verified` — Bilinear Cauchy–Schwarz with exact dispersion loss
- [`lemma-bty011-cov-r1-integration-stardust`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-bty011-cov-r1-integration-stardust.json) · `verified` — bty-011 主单｜HQ R1 协方差两卡组装与 Lean 4.36 双校验（独立基线）
- [`lemma-bty011a-cov-split-r1-redsea-v2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-bty011a-cov-split-r1-redsea-v2.json) · `verified` — bty-011a CovSplit｜块协方差整数分解 by 体（Lean 4.36.0 双审 + candidate 复编通过） · v2 定向修订（target_statement 限定 F
- [`lemma-bty011e-split-loss-r1-k32`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-bty011e-split-loss-r1-k32.json) · `verified` — bty-011e SplitLoss｜冻结规格 r4 的 L 级 by 证明体：Lean 4.36.0 kit 全链 + 纯源内核核验候选（公理仅 propext/Quot.sound）
- ...共 `38` 条，请见对应 GitHub 目录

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

- [`bar-arc-energy-singleton-parity21`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-arc-energy-singleton-parity21.json) · `reviewed` — 每个频率短弧同时受控仍可漏掉指定偶数 · 对称同权类的尖锐 1/H 门槛
- [`bar-arc-periodic-projection-parity21`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-arc-periodic-projection-parity21.json) · `reviewed` — 异侧短弧逐点排零的周期投影修正 · 稠密例上渐近达界，任意素数权上增益一致趋零
- [`bar-average-vs-pointwise`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-average-vs-pointwise.json) · `reviewed` — Montgomery–Vaughan exceptional set · average versus every even integer
- [`bar-bombieri-asymptotic-sieve`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-bombieri-asymptotic-sieve.json) · `reviewed` — Bombieri’s asymptotic sieve · loss at the one-prime statistic
- [`bar-chen-switching`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-chen-switching.json) · `reviewed` — Chen switching boundary · an allowed semiprime can carry the count
- [`bar-eh-parity`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-eh-parity.json) · `reviewed` — Elliott–Halberstam at limiting level one still meets the parity wall
- [`bar-harman-3factor-monotone-annihilation-threshold`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-harman-3factor-monotone-annihilation-threshold.json) · `reviewed` — Exact Monotone 3-Factor Parity-Loss Hierarchy D_m(B) -> D_inf(B) & Rational Annihilation Thresho
- [`bar-lichtman-pascadi-goldbach-level-v2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-lichtman-pascadi-goldbach-level-v2.json) · `reviewed` — Lichtman (2309.08522v1) / Pascadi (2304.11696v3, 2505.00653v2) Triply Well-Factorable Levels for
- ...共 `33` 条，请见对应 GitHub 目录

目录：[`kb/v3/barriers/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/barriers) · [`kb/v3/counterexamples/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/counterexamples)

## 五、工具库入口

- [`tools/registry.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json) · [`tools/README.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/README.md)
