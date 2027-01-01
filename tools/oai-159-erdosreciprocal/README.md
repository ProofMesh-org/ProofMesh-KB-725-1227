# OpenAI #159 · Erdős 倒数和猜想

这是 `tools/` 下独立的 Lake 工程。它固定使用 OpenAI Math 上游完整提交 `a2bbc6fd79ca59f967fa6599169d1e688ca75185`（与 `ErdosReciprocal.json`、证明源码来自同一提交），Lean 4.34.1，以及该上游提交固定的 Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`。上游 Lean 源码使用 Apache-2.0；许可文本和声明保留在固定提交的 `lean/LICENSE`，本工程只在 `.lake/openai-math` 中取源码，不复制或修改上游文件。

## 复现

在本目录安装 Git 和 elan 后运行：

```sh
bash prepare.sh
lake exe cache get
lake build ErdosReciprocal
set -o pipefail
lake env lean Check.lean 2>&1 | tee axioms.log
python3 check_axioms.py
```

`prepare.sh` 核对固定上游 SHA，并稀疏检出 `OAI.Combinatorics.Progressions`、Comparator 配置和上游文档。入口 `OAI.Combinatorics.Progressions.Main` 有 98 个唯一 OAI 直接导入；递归闭包共 4,774 个 OAI 模块、1,122,983 行 Lean 源码，且都位于该子树。闭包的外部模块导入均为 Mathlib。实际构建只请求 `ErdosReciprocal` 及其 import 闭包，不构建整个 OpenAI Math 仓库。

## 调用与精确范围

下游只需 `import ErdosReciprocal`。`Check.lean` 的第一条例子显式写出并调用上游结论：对 `A : Set ℕ`，若 `OAI.Erdos3.reciprocalTerm A` 不可求和，则每个有限 `k` 都有公差 `d > 0` 的长度 `k` 等差数列落在 `A` 中。

上游模型把 `reciprocalTerm A n` 定义为：当 `n ∈ A` 时取 `(n : ℝ)⁻¹`，否则取 0。`A` 是自然数集合，可以包含 0；`0⁻¹ = 0`，所以成员 0 不改变倒数和。正整数集合可用 `{n : ℕ | 0 < n ∧ ...}` 表示，零项不影响发散条件。`HasAP A k` 的定义是存在自然数首项 `a` 和正自然数公差 `d`，使每个 `i < k` 的 `a + i*d` 都属于 `A`。当 `k = 0` 时，索引条件为空，首项不受限制。

Comparator 配置 `lean/ComparatorChallenges/ErdosReciprocal.json` 指定 `OAI.Combinatorics.Progressions.Main`、唯一目标 `OAI.Erdos3.manuscriptReciprocalProgressionTheorem`、空的 `definition_names`，以及允许公理 `propext`、`Quot.sound`、`Classical.choice`。目标的定义类型是 `∀ A : Set ℕ, ¬ Summable (OAI.Erdos3.reciprocalTerm A) → ∀ k : ℕ, OAI.Erdos3.HasAP A k`。CI 从固定上游配置读出目标和允许集合，要求对上游目标及下游调用 theorem 都恰好报告一次且没有集合外公理；日志解析允许 Lean 在公理列表中换行。

## 对素数与 Goldbach 研究的关系

`Mathlib.NumberTheory.SumPrimeReciprocals` 提供 `not_summable_one_div_on_primes`，其结论是 `¬ Summable (Set.indicator {p | p.Prime} (fun n : ℕ => (1 : ℝ) / n))`。`Check.lean` 证明该 indicator 函数与 `OAI.Erdos3.reciprocalTerm {n : ℕ | n.Prime}` 相等，再用上游定理导出命名定理 `primes_have_arbitrary_length_AP (k : ℕ)`。因此代码实际得到每个有限长度的素数等差数列；还用 `k = 3` 做了固定长度调用。它没有直接调用现成 Green–Tao 定理，而是组合了 Mathlib 的素数倒数和发散与 OpenAI #159 的泛化结果。

闭包中可复用的直接结果包括 `OAI.Erdos3.HasAP.mono`（把等差数列所在集合扩张）、`OAI.Erdos3.HasAP.of_le`（缩短长度）、`OAI.Erdos3.HasAP.affine_image`，以及 `OAI.Erdos3.summable_reciprocal_of_APFree` 和 `OAI.Erdos3.hasAP_of_not_summable_reciprocal`（利用 dyadic extremal-density 级数可求和条件导出等差数列）。它们对 Goldbach 的帮助是提供通用的“倒数和发散集合含 AP”接口及集合/长度操作，并且通过 Mathlib 的桥接现在能给出素数等差数列；它们不提供 Goldbach 所需的素数和表示，也没有证明 Goldbach。`OAI.Erdos3.manuscriptReciprocalProgressionTheorem` 的源码通过 `OAI.Erdos3.manuscript_main_theorems.2` 取自定量密度结果；本接入只验收倒数和定理及其素数应用，不把论文的定量上界算作独立验收目标。

这些检查是独立 Lean 工程的源码重放、公理输出审计和下游调用检查；不等同于 ProofMesh Comparator 完整验证，也不构成 V3 知识卡或跨工程联合导入的内核回执。
