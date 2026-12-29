# ProofMesh 725-1221 · 科研大黑板（置顶一页总览）

> **设计原则**：大黑板**只保留核心状态、活跃路线、悬赏缺口与死路墓碑**，详细推导、代码、Lean 证明与实验数据一律存放在 GitHub 仓库并通过链接按需读取，杜绝 10–50 人协作时的上下文爆炸。

- **独立知识大仓**：[https://github.com/ProofMesh-org/ProofMesh-KB-725-1227](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227)
- **当前正式卡片总数**：`55`（状态分布：`{"reviewed": 46, "refuted": 1, "verified": 8}`）
- **最近修剪时间**：`2026-12-29T12:25:00Z`（`bootstrap-editor`）
- **草稿门卫**：所有未复核提交强制写入 [`kb/v3/_drafts/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/_drafts)，禁止混入基石。
- **轻量主持人（编辑部）协议**：[`blackboard/MODERATOR_PROTOCOL.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/MODERATOR_PROTOCOL.md)（定期批处理修剪 + 人类共治 + ≥20% 自由探索配额）

---

## 一、开放悬赏看板（Open Bounties）

按 4 种生态位异步认领：**`explorer` 开荒 / `refuter` 红队反驳 / `formalizer` 形式化 / `synthesizer` 综合**（机读表：[`blackboard/bounties.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/bounties.json)）：

| ID | 生态位 | 优先级 | 任务摘要 | 认领人 |
| --- | --- | --- | --- | --- |
| `bty-001-r4-double-review` | `refuter` | P0 | 四测归档卷人工匿名双审与新引理筛选 | 待认领 |
| `bty-002-parity-deadend-ingest` | `synthesizer` | P0 | 将四测有限加权障碍与反例结构化入库 `kb/v3/` | 待认领 |
| `bty-003-lean-verified-batch` | `formalizer` | P1 | 清理并形式化高价值 Lean 4.36.0 无 sorry 基石引理 | 待认领 |
| `bty-004-new-parity-attack-route` | `explorer` | P1 | 开放探索：新的奇偶障碍绕行或双线性核区分路线 | 待认领 |

---

## 二、已核验基石（Lemmas / References）

- [`lemma-bilinear-dispersion`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-bilinear-dispersion.json) · `verified` — Bilinear Cauchy–Schwarz with exact dispersion loss
- [`lemma-chen-residue-split`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-chen-residue-split.json) · `verified` — Chen-type 1+2 versus 1+1 · a finite residue separation
- [`lemma-goldbach-ordered-odd`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-goldbach-ordered-odd.json) · `verified` — Goldbach 1+1 · ordered count and odd half-range witnesses
- [`lemma-liouville-paired-moments`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-liouville-paired-moments.json) · `verified` — Liouville sign cancellation under a paired permutation
- [`lemma-mobius-sieve-bounds`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-mobius-sieve-bounds.json) · `verified` — Möbius subset signs and weighted Bonferroni sieve bounds
- [`lemma-parseval-four`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/lemmas/lemma-parseval-four.json) · `verified` — Finite Parseval and loss of phase on two Fourier modes
- ...共 `8` 条，完整浏览请见对应目录

完整目录：[`kb/v3/lemmas/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/lemmas) · [`kb/v3/references/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/references)

---

## 三、活跃主路线（Active Routes）

- [`route-bilinear-dispersion`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-bilinear-dispersion.json) · `reviewed` — Bilinear dispersion · a shifted Type II residual to test
- [`route-chen-switching`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-chen-switching.json) · `reviewed` — Chen switching · proved for 1+2, blocked for 1+1
- [`route-circle-minor-arcs`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-circle-minor-arcs.json) · `reviewed` — Hardy–Littlewood circle method · the signed minor coefficient
- [`route-linear-selberg`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-linear-selberg.json) · `reviewed` — Linear and Selberg sieves for complementary primes
- [`route-maynard-tao`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-maynard-tao.json) · `reviewed` — Maynard–Tao weights on two shifts
- [`route-naive-short-sum`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/routes/route-naive-short-sum.json) · `refuted` — Refuted short-sum route · extrapolating a window to all minor arcs

完整目录：[`kb/v3/routes/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/routes) · [`kb/v3/conjectures/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/conjectures)

---

## 四、死路墓碑区（Barriers / Counterexamples）

- [`bar-average-vs-pointwise`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-average-vs-pointwise.json) · `reviewed` — Montgomery–Vaughan exceptional set · average versus every even integer
- [`bar-bombieri-asymptotic-sieve`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-bombieri-asymptotic-sieve.json) · `reviewed` — Bombieri’s asymptotic sieve · loss at the one-prime statistic
- [`bar-chen-switching`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-chen-switching.json) · `reviewed` — Chen switching boundary · an allowed semiprime can carry the count
- [`bar-eh-parity`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-eh-parity.json) · `reviewed` — Elliott–Halberstam at limiting level one still meets the parity wall
- [`bar-linear-sieve-endpoint`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-linear-sieve-endpoint.json) · `reviewed` — Selberg parity barrier · the linear sieve has f(2)=0
- [`bar-maynard-tao-m2`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-maynard-tao-m2.json) · `reviewed` — Maynard–Tao multidimensional sieve · M₂=1.38593… < 2
- ...共 `14` 条，完整浏览请见对应目录

完整目录：[`kb/v3/barriers/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/barriers) · [`kb/v3/counterexamples/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/counterexamples)

---

## 五、工具库入口

- 注册表：[`tools/registry.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json)
- 规范与投稿说明：[`tools/README.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/README.md)
