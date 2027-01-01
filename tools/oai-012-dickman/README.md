# OpenAI #012 · 连续整数最大素因子的联合 Dickman 定律

独立 Lake 工程，下游只需 `import JointDickman`。使用 Lean 4.34.1、Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`，源码固定为 OpenAI/math `a2bbc6fd79ca59f967fa6599169d1e688ca75185`。

- [上游范围说明](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/012.md) · [挑战配置](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/JointDickman.json) · [定理模块](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/JointDickman/PaperMain.lean)
- 上游 `lean/LICENSE` 为 Apache 2.0；稀疏检出保留许可证。来源标识为 OpenAI/math 及上述完整 SHA。

## 构建

安装 elan 和 Git，在本目录运行：

```sh
bash prepare.sh
lake exe cache get
lake build JointDickman
lake env lean Check.lean
```

`lake-manifest.json` 锁定 Mathlib 与 Lake 依赖 LeanArchitect `468e8f58fb4ad6e6ad672a08da6d0d0531e95a97`。另有两个**本地 Lake 库**：PrimeNumberTheoremAnd `c39a751132c88b6e8080b74c74023fd95b3d8be0`、StrongPNT `2f5835c322314f55f1026ec2f139d704b7c45c69`；它们位于 `.lake/PrimeNumberTheoremAnd` 和 `.lake/StrongPNT`，不是 Lake Git 依赖。`prepare.sh` 从固定上游检出两者，并应用 [PrimeNumberTheoremAnd 的 Lean 4.34.1 补丁](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/PrimeNumberTheoremAnd-lean4341.patch) 与 [StrongPNT 补丁](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/StrongPNT-lean4341.patch)。首次准备需联网并下载 Mathlib 缓存。

## 数学范围

写 `P⁺(n)=n.maxPrimeFac`（Mathlib 约定 `P⁺(1)=1`）。对每组固定参数 `0<a,b<1`，`joint_law` 证明普通自然密度

```text
realDensity (fun n => P⁺(n) ≤ n^a ∧ P⁺(n+1) ≤ n^b) X
  → ρ(1/a) · ρ(1/b)  as X → ∞.
```

两个阈值都以 `n` 为底数。`realDensity` 统计 `2 ≤ n ≤ ⌊X⌋` 并除以 `X`。另有 `increasing_order`、`decreasing_order`：两个严格大小事件各自密度为 `1/2`；`n≥2` 时相邻整数的最大素因子不相等。结论对固定 `a,b` 给出极限，没有显式收敛速率或一致误差界。

挑战配置的 `definition_names` 为空，要求三个定理 `joint_law`、`increasing_order`、`decreasing_order`，允许公理只有 `propext`、`Classical.choice`、`Quot.sound`。`Check.lean` 检查类型、公理并实际调用定理；这不等于运行完整 Comparator。

## 可复用引理

以下声明均在 `PaperMain` 的传递导入闭包中，具体前提以 Lean 类型为准。

- `OAI.JointDickman.normalizedPrimeFactor_le_iff`、`OAI.JointDickman.normalizedPrimeFactor_lt_iff`、`OAI.JointDickman.normalizedPrimeFactor_order_iff`、`OAI.JointDickman.maxPrimeFac_ne_succ`，`OAI/NumberTheory/JointDickman/Basic.lean`：在底数至少 2、相应整数至少 1（相邻不等式另需 `n≥2`）时，转换归一化最大素因子、幂阈值和严格次序。
- `OAI.JointDickman.maxPrimeFac_le_iff_avoids_excluded`、`OAI.JointDickman.smoothCount_eq_inclusion_exclusion`，`OAI/NumberTheory/JointDickman/Arithmetic/SmoothInclusionExclusion.lean`：`y≥1` 且 `1≤n≤N` 时，用避开 `N` 以下大于 `y` 的素数刻画 `y`-光滑性；给出有限范围内的精确容斥计数。
- `OAI.JointDickman.binCount_mul`、`OAI.JointDickman.binCount_eq_zero_of_no_factor`、`OAI.JointDickman.binLabel_mul_invariant`、`OAI.JointDickman.primeBin_eventually_no_factor`，`OAI/NumberTheory/JointDickman/Amplification/BinLabels.lean`：按重数计数素因子箱、对没有箱内因子的乘法不变性；渐近式还要求箱数 `J>0`、箱索引至少为 1、固定因子非零。
- `OAI.JointDickman.maxPrimeFac_le_iff_higher_counts_zero`，`OAI/NumberTheory/JointDickman/Amplification/BinCounts.lean`：在 `1≤x`、`J>0`、`r≤J`、`1≤n≤x` 下，最大素因子阈值等价于高箱计数全为零。
- `OAI.JointDickman.squarefree_log_eq_sum_primeFactors`、`OAI.JointDickman.multiplicative_squarefree_log_identity`、`OAI.JointDickman.squarefree_supported_log_error`，`OAI/NumberTheory/JointDickman/Arithmetic/SquarefreeLogarithmicIdentity.lean`：平方自由数上的素因子对数和式；加权版要求算术函数乘法，误差版要求绝对值至多 1 且函数仅支撑在平方自由数上。

闭包还使用 Mathlib 的 `Nat.maxPrimeFac_dvd`、`Nat.maxPrimeFac_le`、`Nat.prime_maxPrimeFac_of_one_lt`、`Nat.factorization` 和 `Nat.primeFactors`。

## 范围与组合

从 `PaperMain.lean` 递归得到的上游 OAI 导入闭包为 1,792 个模块、176,462 行，涵盖 `EgyptianFractions`、`Jacobsthal`、`JointDickman`、`PrimeGaps`、`TwoPointCorrelations`；这是传递闭包，不是整个上游库。该结果和哥德巴赫研究共享素因子分解、光滑数及筛法工具背景，但不证明哥德巴赫表示，也不推出偶数可写成两个素数之和。

`tools/oai-erh` 与本工程共享 Lean、Mathlib、OpenAI/math 固定版本和顶层 `OAI` 库名，但上游 OAI 源目录无交集；两者是独立 Lake 工程，联合导入未经验证。`tools/grh` 使用 Lean 4.35.0 和另一份上游源码，也不是本工程的联合导入目标。
