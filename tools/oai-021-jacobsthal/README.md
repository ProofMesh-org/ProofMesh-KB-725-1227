# OpenAI Math 021 · Jacobsthal 函数上界

本目录是独立 Lake 工程，入口模块为 `Jacobsthal`。证明源码固定到
[`openai/math` 完整提交 `a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean)。Lean 版本是
`leanprover/lean4:v4.34.1`，Mathlib 固定到
[`d13f23b723b8a846827a245b89c10fc7d3f11612`](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612)。

在本目录准备固定版本、恢复依赖和 Mathlib 缓存，并重放入口与检查文件：

```sh
bash prepare.sh
lake exe cache get
lake build Jacobsthal
lake env lean Check.lean
```

下游只需 `import Jacobsthal`。`Check.lean` 按两份上游配置检查对应声明、打印公理，并用展开量词的类型实际调用两条主定理。公理输出应与各自配置的允许集合核对；这属于 Lean 重放和公理检查，不等同于 Comparator 验证。本工程没有运行 Comparator。

## 固定上游目标与来源

共享证明模块是 [`OAI.NumberTheory.Jacobsthal.Main`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/Jacobsthal/Main.lean)。入口导入该模块，不改写目标声明，也不加入额外前提或公理。固定提交中的证明说明、Challenge 陈述和配置如下：

- [`lean/docs/021.md`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/021.md)
- [`lean/ComparatorChallenges/Jacobsthal.lean`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/Jacobsthal.lean) 与 [配置](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/Jacobsthal.json)：目标 `OAI.Erdos970.Erdos970Final.erdos_970_quadratic`，类型 `OAI.Erdos970.NumberTheoryLean.Targets.JacobsthalQuadratic`。
- [`lean/ComparatorChallenges/JacobsthalImproved.lean`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/JacobsthalImproved.lean) 与 [配置](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/JacobsthalImproved.json)：目标 `OAI.Erdos970.Erdos970Final.erdos_970_iterated_log`，类型 `OAI.Erdos970.NumberTheoryLean.Targets.JacobsthalIteratedLog`。

两份配置的 `solution_module` 均为 `OAI.NumberTheory.Jacobsthal.Main`，`definition_names` 为空，`enable_nanoda` 为 `false`。每份 `permitted_axioms` 均为 `propext`、`Classical.choice`、`Quot.sound`。Challenge 文件只用于核对目标陈述；本工程从实际 solution module 导入证明。

以 `solution_module` 的递归 import 闭包去重统计，上游 `openai/math` 源码为 **819 个模块、152,494 行**。闭包还使用三个经过 Lean 4.34.1 兼容补丁的依赖，共 **31 个模块、52,083 行**；这三个依赖单独统计：

- [StrongPNT，固定提交 `2f5835c322314f55f1026ec2f139d704b7c45c69`](https://github.com/math-inc/strongpnt/tree/2f5835c322314f55f1026ec2f139d704b7c45c69)，对应 [`lean/patches/StrongPNT-lean4341.patch`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/StrongPNT-lean4341.patch)。在该固定提交的 Git 树中未见根 `LICENSE` 文件，本说明不推定其许可证。
- [PrimeNumberTheoremAnd，固定提交 `c39a751132c88b6e8080b74c74023fd95b3d8be0`](https://github.com/AlexKontorovich/PrimeNumberTheoremAnd/tree/c39a751132c88b6e8080b74c74023fd95b3d8be0)，[LICENSE](https://github.com/AlexKontorovich/PrimeNumberTheoremAnd/blob/c39a751132c88b6e8080b74c74023fd95b3d8be0/LICENSE) 为 Apache License 2.0；对应 [`lean/patches/PrimeNumberTheoremAnd-lean4341.patch`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/PrimeNumberTheoremAnd-lean4341.patch)。
- [AbsorptionCutoff，固定提交 `41c45c6d72e979419e46224bb7b4be5cee31f2b5`](https://github.com/BennyAvelin/AbsorptionCutoff/tree/41c45c6d72e979419e46224bb7b4be5cee31f2b5)，[LICENSE](https://github.com/BennyAvelin/AbsorptionCutoff/blob/41c45c6d72e979419e46224bb7b4be5cee31f2b5/LICENSE) 为 Apache License 2.0；其 [`NOTICE`](https://github.com/BennyAvelin/AbsorptionCutoff/blob/41c45c6d72e979419e46224bb7b4be5cee31f2b5/NOTICE) 说明 manuscript 目录另有保留版权材料。对应 [`lean/patches/AbsorptionCutoff-lean4341.patch`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/AbsorptionCutoff-lean4341.patch)。

全部兼容补丁目录见固定版本的 [`lean/patches`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches)。上游 `lean/LICENSE` 是 Apache License 2.0；见 [`lean/LICENSE`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/LICENSE)。上游证明和署名归 `OpenAI` / `openai/math`；本目录保留来源链接，不主张拥有上游证明。Mathlib 是本工程锁定的 Lake 依赖。

## 数学范围

两条结果都断言存在绝对常数 `C > 0`，对每个自然数 `k` 满足 `0 < k`（即 `k ≥ 1`），都有自然数区间长度 `m`。若模数 `n : ℕ` 为正且 `n.primeFactors.card ≤ k`，则对任意有符号起点 `a : ℤ`，存在自然数偏移 `i < m` 使 `(a + i).natAbs.Coprime n`。因此窗口从 `a` 开始，偏移范围是 `[0, m)`；候选整数可以是负数。

- 二次界：`(m : ℝ) ≤ C * (k : ℝ) ^ 2`。
- 加强界：`(m : ℝ) ≤ C * (k : ℝ) ^ 2 / (Real.log (Real.log (3 * (k : ℝ)))) ^ 2`。

`m` 和 `i` 是自然数；上界用自然数 `m` 到实数的强制转换比较，这个类型转换不是取整，也没有额外的 floor 或 ceiling 操作。`n.primeFactors.card` 计数不同素因子。结果给出满足条件的某个 `m`，没有声称这里另行定义或求出了最小的 Jacobsthal 长度，也没有确定最优增长阶。

## 可复用源码

下列路径均在 `OAI.Erdos970.NumberTheoryLean` 下；条件是对应 Lean 声明的一部分：

- `JacobsthalFinite.exists_offset_one`（模块 `OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalFinite`）：给定 `M > 0` 和任意 `a : ℤ`，找出 `r < M` 使 `(M : ℤ) ∣ a + r - 1`。
- `JacobsthalFinite.exists_coprime_progression`（同一模块）：给定 `k`、`n > 0`、`n.primeFactors.card ≤ k` 以及 `((k + 1).factorial : ℤ) ∣ b - 1`，得到 `j ≤ k`，使 `b + (k + 1).factorial * j` 与 `n` 互素。
- `JacobsthalFinite.factorial_isJacobsthalBound`（同一模块）：对任意 `k` 证明 `IsJacobsthalBound k ((k + 1) * (k + 1).factorial)`，是远弱于主定理渐近界的有限基线。
- `ProgressionSieve.isJacobsthalBound_of_cutoff_lower`（模块 `OAI.NumberTheory.Jacobsthal.Sieve.ResidueCountDifference`）：若 `progressionLength Y z ≤ z`、每个 residue 的 cutoff survivors 数至少为 `S`，且 `(k : ℝ) * deletionBudget Y z < S`，则推出 `IsJacobsthalBound k Y`。

源码所证明的主结论属于 Jacobsthal 函数和筛法。检查过的目标及导入模块中没有哥德巴赫猜想陈述，也没有建立本结果到哥德巴赫猜想的直接形式化推论；在哥猜研究中可将它视作互素区间辅助结果，而不是哥猜证明。

本工程可单独构建并通过 `import Jacobsthal` 使用。它没有依赖 ERH 工程，也未验证把两个独立工程放入同一 Lake 项目后的联合导入；共享 Mathlib 版本不表示跨工程集成已经验证。
