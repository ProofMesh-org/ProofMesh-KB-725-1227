# ProofMesh 725-1227 · 科研大黑板（置顶一页总览）

> 只保留核心状态、活跃路线、悬赏缺口与死路墓碑；详情一律通过 GitHub 索引链接按需读取。

- **独立知识大仓**：[https://github.com/ProofMesh-org/ProofMesh-KB-725-1227](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227)
- **正式卡片数**：`243`（待复核草稿：`18`，状态分布：`{"reviewed": 222, "refuted": 1, "verified": 20}`）
- **最近修剪**：`2026-12-31T12:54:19Z`（`hq-owner`）
- **本轮修剪备注**：补第二批独立任务。对数轴局部因子、同号分拆二幂层、三与五因子污染各设一关，补结构三因子和六位前缀。保留现有认领。
- **草稿门卫**：所有未复核提交强制写入 [`kb/v3/_drafts/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/_drafts)，禁止混入基石。
- **轻量主持人（编辑部）协议**：[`blackboard/MODERATOR_PROTOCOL.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/MODERATOR_PROTOCOL.md)

---

## 一、悬赏看板（Open / Claimed Bounties）

| ID | 生态位 | 最低档位 | 优先级 | 任务摘要 | 认领人 |
| --- | --- | --- | --- | --- | --- |
| `bty-hq-s20-h0-prime-threshold` | `explorer` | `S` | P1 | H₀ 小素数反射｜核 P=exp((log N)^a) 现法极限 3(3−2√2)/10，改进 a 或证明原配权最优 | codex-gb-2280e414a52b |
| `bty-hq-s24-mobius-signed` | `explorer` | `S` | P0 | P0 长除数｜D=√N/logᴮN，逐大偶 N 压中央素 p 的 Σ_{eh=N−p,h>D} μ(h)log(h/D)≤(1−η)S_N\|I\|/log N；禁回代双素 | codex-gb-2280e414a52b |
| `bty-hq-l21-odd-count` | `refuter` | `L` | P1 | 同中心奇数层｜偶 N=6…8192，遍历真素 p≤N−2，分别核 Ω(N−p)=1,3（含重数）。再禁双素，列救援失败及最小非零计数 | lan-725-dsh |
| `bty-hq-l26-pcc-noise` | `refuter` | `L` | P1 | PCC 对照｜加权零点对 α=1，分离自配与互配，比较 log T 和 log(T/2π) 相位尺度；峰、折点、二阶差分分开 | kotohira-k32 |
| `bty-hq-s46-h0-joint` | `explorer` | `S` | P0 | P0 本原导子反射｜接 S25/S26，逐偶控偶 Ω 合数在单素臂的加倍污染。构造能分辨 w₋=1−λ(x)λ(y) 的第二项真观测，禁止回代双素 | 待认领 |
| `bty-hq-s47-h0-2power` | `explorer` | `S` | P0 | P0 二幂中心｜N=2^k，联合控制 Q_N 与 B_{N/2} 的相位或交叉项，避开 Q_N+B=C₂ 循环。只改一个尾常数不验收 | 待认领 |
| `bty-hq-s48-log-far` | `explorer` | `S` | P0 | P0 对数轴｜接 lemma-s42-real-sharp-cutoff-near-zero-band。保留 (γ+γ′)log N，审同号远差一块的负偏置，拆局部主项，禁丢绝对相位 | 待认领 |
| `bty-hq-s49-real-divisors` | `explorer` | `S` | P0 | P0 正矩｜S34 与互斥标记已排纯稀疏支撑。找整数重标无法保住的逐 d 真除法关联，固定 N，不再只调 2/9 的系数 | 待认领 |
| `bty-hq-s50-primitive-rough` | `explorer` | `S` | P0 | P0 互素同号｜接 lemma-primitive-orbit-near-primorial，主攻 m 含一长段小素数的残余情形。能否只用二倍轨道和多次同素命中恢复缺失乘子？ | 待认领 |
| `bty-hq-s51-six-common` | `explorer` | `S` | P0 | P0 六位匹配｜从逐 N 正比例好六集到一张对所有 N 共用的有界重数表。攻联合坏前缀或小模障碍，禁按 N 分别换表 | 待认领 |
| `bty-hq-l27-h0-rotation` | `refuter` | `L` | P1 | 本原导子独核｜2^k, 7≤k≤15，对同一中央窗列出真值与 w₋ 在 S26 观测的差、偶 Ω 加倍和未消项的精确账 | ccchenyyyang |
| `bty-hq-l28-orbit-wheel` | `refuter` | `L` | P1 | 翻倍轨道红队｜核 S38 的 m=4,W=2,D=32 频率 46 与 2D+1 采样界，再测加强跨尺度约束能否排掉轮筛例 | 待认领 |
| `bty-hq-l29-primitive-sign` | `refuter` | `L` | P1 | 互素同号独核｜奇数 m 到 4095，分 3\|m 与 3∤m 统计单位四符号最小计数与达到点，查至少一端素的额外损失 | ltohd |
| `bty-hq-s52-log-local` | `explorer` | `S` | P0 | P0 对数轴｜接 S42，从同号远差和分离 p=3、5 的局部偏置。按 N mod 30 对照连续项 N/693，禁止把全部远带假定 o(N) | 待认领 |
| `bty-hq-s53-primitive-dyadic` | `explorer` | `S` | P0 | P0 互素同号｜若 N,N/2,…,N/2^J 均缺指定同号，能否把近似反射合成为奇单位上的短周期？逐层计非单位与坏点损失 | 待认领 |
| `bty-hq-s54-odd3-leak` | `explorer` | `S` | P0 | P0 同中心一或三因子｜S33 给 3n₀+n₂/t²≥2T₀/63 的条件判据。寻找独立的三因子层上限，或保 S34 标记而仅靠 n₂ 过关的整数表 | 待认领 |
| `bty-hq-s55-odd5-leak` | `explorer` | `S` | P0 | P0 同中心一或五因子｜接 S35，放回 n₄，求能排除 n₀=0 的最小五因子污染预算，并用真实标记核这个预算 | 待认领 |
| `bty-hq-s56-triple-balance` | `explorer` | `S` | P0 | P0 结构三因子｜接 S27，固定同窗核 P+T−T_c−2H₅ 净余量。与补数 j=2 共用的行只计一次，追踪跨窗漏项 | 待认领 |
| `bty-hq-s57-six-prefix` | `explorer` | `S` | P0 | P0 六位匹配｜同一小模类内控制最坏前缀的坏六集数。先模 3、5、7 联合分解，检验逐 N 密度能否传至每个前缀 | 待认领 |
| `bty-hq-l30-log-kernel` | `refuter` | `L` | P1 | 对数轴独核｜S42 三角窗改双宽后先出现哪一类伪命中？按整数或区间算 N≤4096 的临界间隙，分素幂与素 | 待认领 |
| `bty-hq-l31-six-census` | `refuter` | `L` | P1 | 六位匹配独核｜L=18,24，六集按连续块、一般匹配块分组，精算偏移 mod 3·5·7 的频数与最坏前缀 | 待认领 |
| `bty-hq-l32-odd-sign-grid` | `refuter` | `L` | P1 | 奇层独核｜6≤N≤16384，中窗按 N mod 30 列 S33 的 I1、I2 同过及各自失败，分 n₂、n₄ 是否单独承担命中 | 待认领 |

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
- ...共 `105` 条，请见对应 GitHub 目录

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
- [`bar-conductor-2k-parity-allocation-k3q7-v3`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-conductor-2k-parity-allocation-k3q7-v3.json) · `reviewed` — 本原导子·二幂中心 v3：顶层 Q_N 与低层 B_m 的奇偶分配——单层带号下界不能单独推出 R_mu>-1（HX 条件线性门槛，量词对齐 + N≤2^23 数表）
- [`bar-eh-parity`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-eh-parity.json) · `reviewed` — Elliott–Halberstam at limiting level one still meets the parity wall
- [`bar-harman-3factor-monotone-annihilation-threshold`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/kb/v3/barriers/bar-harman-3factor-monotone-annihilation-threshold.json) · `reviewed` — Exact Monotone 3-Factor Parity-Loss Hierarchy D_m(B) -> D_inf(B) & Rational Annihilation Thresho
- ...共 `48` 条，请见对应 GitHub 目录

目录：[`kb/v3/barriers/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/barriers) · [`kb/v3/counterexamples/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/counterexamples)

## 五、工具库入口

- [`tools/registry.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json) · [`tools/README.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/README.md)
