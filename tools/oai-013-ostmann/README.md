# OpenAI OAI-013 · Ostmann

本目录是一个独立 Lake 工程。下游只需 `import Ostmann`，即可使用
`OAI.Ostmann.inverseGoldbach`、`OAI.Ostmann.twoInfiniteSummandsImpossible` 与
`OAI.Ostmann.main`。

## 来源与构建

上游固定到完整提交 `a2bbc6fd79ca59f967fa6599169d1e688ca75185`，使用 Lean
`leanprover/lean4:v4.34.1` 和 Mathlib 提交
`d13f23b723b8a846827a245b89c10fc7d3f11612`。上游源码按 Apache-2.0 许可发布；
`prepare.sh` 将所需上游源码稀疏检出到忽略提交的 `.lake/openai-math`，并检查
检出 SHA 和工作树。源码及许可声明见固定版本的
[上游 lean/LICENSE](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/LICENSE)。

证明闭包还依赖三个固定的上游 Lake 包：

- [PrimeNumberTheoremAnd](https://github.com/AlexKontorovich/PrimeNumberTheoremAnd/tree/c39a751132c88b6e8080b74c74023fd95b3d8be0)
- [StrongPNT](https://github.com/math-inc/strongpnt/tree/2f5835c322314f55f1026ec2f139d704b7c45c69)
- [AINTLIB](https://github.com/CBirkbeck/AINTLIB/tree/160e446617a2168c34c95bbe7a76c4105b392434)

`prepare.sh` 从 pinned upstream
`lean/patches` 应用对应的 Lean 4.34.1 兼容补丁：AINTLIB 调整新工具链下的 Mathlib
API 用法；PrimeNumberTheoremAnd 和 StrongPNT 修补不兼容的证明代码。补丁仅作用于
`.lake/packages` 中的依赖 checkout，不修改本工程或上游 Ostmann 源码、定理陈述。
具体补丁为 [AINTLIB-lean4341.patch](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/AINTLIB-lean4341.patch)、
[PrimeNumberTheoremAnd-lean4341.patch](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/PrimeNumberTheoremAnd-lean4341.patch)
和 [StrongPNT-lean4341.patch](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches/StrongPNT-lean4341.patch)。
上游补丁统计显示 AINTLIB 涉及 158 个文件（+3,375/-7,058 行）、
PrimeNumberTheoremAnd 涉及 55 个文件（+34,322/-3,459 行）、StrongPNT 涉及
10 个文件（+26,205/-13 行）；其中包含依赖自身的 Lake/toolchain 配置和 Lean
源码兼容改动，实际范围可由上述固定补丁链接审查。

按固定版本递归解析两个 `solution_module` 的 `OAI.*` import，Complete 闭包为
3,207 个模块、286,925 行，Main 闭包为 4,358 个模块、364,516 行；并集为
7,518 个模块、630,964 行，两条闭包共有 47 个模块。该规模是上游完整 Lean 源文件
的统计，不代表本工程复制或提交了这些文件：源码按需从固定提交 sparse checkout，
编译目标仍限定为本工程入口及其必要依赖。

干净环境中运行：

```sh
cd tools/oai-013-ostmann
set -euo pipefail
bash prepare.sh
lake exe cache get
lake build Ostmann
lake env lean Check.lean | tee axioms.log
python3 check_axioms.py axioms.log
```

`Check.lean` 从下游入口导入，核对两种完整声明类型并实际应用三个定理；
`check_axioms.py` 要求日志恰有三项 `#print axioms` 结果，并拒绝允许集
`propext`、`Classical.choice`、`Quot.sound` 之外的公理。此流程验证 Lean 构建、
声明类型和公理，不等同于完整 Comparator 重放。提交时，本地 `lake build Ostmann`
仍在进行，`Check.lean` 与公理审计尚待该构建完成后执行；本工程没有声称运行过完整
Comparator 重放。

上游配置及证明文件固定链接：

- [OstmannComplete.json](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/OstmannComplete.json)
- [OstmannPrimes.json](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/OstmannPrimes.json)
- [Complete.lean](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/Ostmann/Complete.lean)
- [Main.lean](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/Ostmann/Main.lean)
- [Result.lean](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/Ostmann/Result.lean)
- [上游文档 013](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/013.md)

两份 Challenge 的 `solution_module` 分别为
`OAI.NumberTheory.Ostmann.Complete` 与 `OAI.NumberTheory.Ostmann.Main`；三项
`theorem_names` 正是本工程检查的两个完整定理和 `main`，两份配置的
`definition_names` 均为空，允许公理均为 `propext`、`Classical.choice`、
`Quot.sound`。Challenge 文件只用于核对目标，不被导入。
Challenge 名称 `OAI.Ostmann.main` 定义在 `Result.lean`，由 solution module
`Main` 的 import 闭包提供；`Corollaries.lean` 里的
`OAI.NumberTheory.Ostmann.main` 是同一完整结论的 wrapper。

下游调用示例：

```lean
import Ostmann

open scoped Pointwise symmDiff

example (A B : Set ℕ) (hA : A.Nontrivial) (hB : B.Nontrivial) :
    Set.Infinite ((A + B) ∆ {n : ℕ | Nat.Prime n}) :=
  OAI.Ostmann.main A B hA hB
```

## 数学范围

上游以 `ℕ`（含零）作为非负整数。`A.Nontrivial` 与 `B.Nontrivial` 要求各集至少含
两个不同元素。`OAI.Ostmann.InverseGoldbach` 断言任意这样的 `A`、`B`，其和集
`A + B` 与素数集的对称差都是无限集。因此差异点可能是没有表示到的素数，也可能是
落在和集中的非素数；定理并未声称哪一类必然无限，更没有把“素数集不能如此分解”
偷换成“每个偶数是两个素数之和”或其否定。

三条目标声明中，`OAI.Ostmann.twoInfiniteSummandsImpossible` 是较窄的无限加数情形：若 `A`、`B`
都无限，则不存在阈值 `N`，使每个 `n ≥ N` 满足
`n ∈ A + B ↔ Nat.Prime n`。`OAI.Ostmann.inverseGoldbach` 与 `OAI.Ostmann.main`
是分别由两个 Challenge 核对的两条完整结论，类型都要求任意两个非平凡加数集与
素数集的对称差无限；完整结论也排除对素数集作有限修改后成为非平凡和集。

源码中可复用的接口包括：

- `OAI.Ostmann.finite_symmDiff_iff`，位于
  `OAI/NumberTheory/Ostmann/Basic.lean`：对任意 `A B : Set ℕ`，有限的
  `(A + B) ∆ primes` 等价于存在阈值，之后和集成员资格与素数性完全一致。
- `OAI.Ostmann.EventuallyPrimeSumset.prime_add`，同在 `Basic.lean`：给定上述阈值
  等价条件，任何 `a ∈ A`、`b ∈ B` 且其和 `a+b` 达到阈值时，`a+b` 是素数；阈值
  约束只施加在和上。
- `OAI.Ostmann.eventual_sumset_iff`，位于
  `OAI/NumberTheory/Ostmann/Endpoint.lean`：等价地把最终一致写成两向条件：所有
  足够大的加数和是素数，且每个足够大的素数都能写成一个 `A` 元素与 `B` 元素之和。
- `OAI.Ostmann.EventuallyPrimeSumset.full_residue_avoidance`，位于
  `OAI/NumberTheory/Ostmann/Preliminaries/FullSummandResidues.lean`：若最终一致，则
  存在 `N`，每个素数 `p`、每个 `a ∈ A` 且 `N + p < a` 都避开
  `negativeOccupiedResidues B p`，即不落在任何 `-b mod p`（`b ∈ B`）的禁用剩余类。
- `OAI.Ostmann.finiteShiftAllowed_mem_of_prime` 与
  `OAI.Ostmann.fixed_shift_sieve_bound`，位于
  `Preliminaries/FixedShiftResidues.lean` 和 `Preliminaries/FixedShiftSieveBound.lean`：
  前者要求 `p` 为素数、`p < a`，且对有限集 `B` 的每个 `b` 都有 `a+b` 为素数，
  从而 `a mod p` 可用。固定 `B` 时，条件“对每个 `b ∈ B` 都有 `a+b` 为素数”
  正是平移素数集的交集 `⋂ b ∈ B, {a | Nat.Prime (a+b)}`。后者要求 `M,Q ≥ 1`，
  有限集合 `P` 中全是素数且 `p ≤ Q`，`B` 的元素小于每个 `p` 且 `B.card < p`，
  并要求测试集合 `A ⊆ Fin M` 非空、其元素大于 `Q`，且对所有 `a ∈ A` 与 `b ∈ B`
  都有 `a+b` 为素数，进而给出筛和上界。它们是定量证明中可组合的局部筛引理，
  不单独推出整个 Ostmann 定理。
- `OAI.NumberTheory.Ostmann.finite_modification_indecomposable` 与
  `OAI.NumberTheory.Ostmann.infinitely_many_composite_sums`，位于 `Corollaries.lean`：前者排除
  任何有限修改素数集的非平凡和集表示；后者还需加数非平凡并且所有足够大的素数都
  被 `A+B` 覆盖，结论才是有无限多个大于 1 的非素数和。

以上是源码中数学接口的概述；其中的平移禁用剩余类与固定平移筛有明确的有限性、
阈值和模数条件，使用时需保留这些前提。该工程只接入 OAI-013 的 Lean 证明闭包，
不导入 Challenge 声明，也不提供更强的经典 Goldbach 猜想结论。

## 与其他独立工程

本工程与 `tools/oai-erh` 共享 Lean 4.34.1、Mathlib SHA 以及两份 Lake 清单中
版本一致的公共依赖；本工程另加上面列出的三个直接包及其传递依赖。两者递归导入的
`OAI.*` 源模块交集为 0，仍是两个独立 Lake 工程，没有通过 `import` 互相依赖。
`tools/grh`
使用 Lean 4.35.0 和另一 Mathlib SHA `56a005855ea17e0b0958f73ec801ae140b0a1679`，
所以不能把 GRH 工程的 `.olean` 当作当前工具链下可直接联合导入的产物。以上只说明
版本锁定关系，不代表已做跨工程联合构建。
