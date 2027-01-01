# OpenAI #182 · 无平方差集合的幂次节省

这是独立 Lake 工程，使用 Lean 4.34.1 和上游 `openai/math` 的固定提交 [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean)。Mathlib 固定为 `d13f23b723b8a846827a245b89c10fc7d3f11612`，与仓库现有 `tools/oai-erh` 工程相同。上游 Lean 源码为 Apache-2.0；其原始许可文件保留在 `prepare.sh` 生成的 `.lake/openai-math/lean/LICENSE` 中。上游来源及署名为 OpenAI `math` 仓库，提交和模块路径见上方链接。

## 复现

安装 Git、Python 3 和 elan 后，在本目录运行：

```sh
bash prepare.sh
lake exe cache get
lake build SquareDifference
lake env lean Check.lean
```

`prepare.sh` 按完整提交 SHA 稀疏检出实际证明模块目录，验证该提交中的 `SquareDifference.json` 配置，并确认 `solution_module`、唯一 theorem、空 `definition_names` 和允许公理集合与本接入契约一致。Lake manifest 固定 Mathlib 及传递依赖。源码检出和构建产物都位于本工程的 `.lake/` 下。

## 定理范围

唯一接入的声明是 `OAI.SquareDifference.power_saving`。其量词顺序为：存在实数常数 `c`、`C`，`0 < c`，并且对所有 `N ≥ 1`、所有 `A : Finset ℤ`，只要 `A ⊆ Finset.Icc 1 N` 且 `A` 中任意两项的有向差都不等于正整数平方，就有 `|A| ≤ C N^(1-c)`。因此指数节省量和常数在所有 `N`、`A` 上统一。因为条件量化所有有序对，交换两项也排除了反向正平方差。

`SquareDifference.lean` 提供统一入口 `import SquareDifference`。`Check.lean` 写出固定 `N` 的显式命题，并直接应用统一估计。上游配置不列任何额外定义，也只允许 `propext`、`Classical.choice` 和 `Quot.sound`；工作流会分别检查主定理与下游应用的公理，拒绝漏项或额外公理。

最小下游调用如下：

```lean
import SquareDifference

example :
    ∃ c C : ℝ, 0 < c ∧ ∀ N : ℕ, 1 ≤ N → ∀ A : Finset ℤ,
      A ⊆ Finset.Icc 1 (N : ℤ) → OAI.SquareDifference.IsSquareDifferenceFree A →
        (A.card : ℝ) ≤ C * (N : ℝ) ^ (1 - c) :=
  OAI.SquareDifference.power_saving

example (N : ℕ) (hN : 1 ≤ N) (A : Finset ℤ)
    (hA : A ⊆ Finset.Icc 1 (N : ℤ))
    (hfree : OAI.SquareDifference.IsSquareDifferenceFree A) :
    ∃ c C : ℝ, 0 < c ∧ (A.card : ℝ) ≤ C * (N : ℝ) ^ (1 - c) := by
  obtain ⟨c, C, hc, hbound⟩ := OAI.SquareDifference.power_saving
  exact ⟨c, C, hc, hbound N hN A hA hfree⟩
```

上游 `lean/docs/182.md` 还介绍了更广泛的研究背景，但本工程只接入 square-difference-free 集合的这一项结果；不接入一般多项式差或素数参数版本，也不声称完成完整 Comparator 验证。

## 可复用内容与研究边界

从 `Main.lean` 与其递归导入的 81 个唯一上游 OAI 模块中核对，源码共 24,221 行；闭包的外部 Lean 根导入为 Mathlib。与 `tools/oai-erh` 的 Lake manifest 完全一致，共共享 9 个固定包（Mathlib、plausible、LeanSearchClient、importGraph、proofwidgets、aesop、Qq、batteries、Cli）；两项接入的 OAI 源模块没有重叠。可复用声明包括：

- `OAI.SquareDifference.nat_power_saving`：对 `Finset ℕ ⊆ range N` 上的 `NatSquareFree` 版本给出统一幂次节省。
- `OAI.SquareDifference.natTranslate` 及 `natTranslate_sub`、`natTranslate_card`、`natTranslate_free`：把正整数区间中的无平方差集合平移到自然数区间，并保留基数和禁差性质。
- `OAI.SquareDifference.uniform_functional_decay` 与 `induction_error_absorb`：在 `UniformInduction.lean` 中给出集合泛函的统一衰减及归纳误差吸收步骤。前者的源素数族 `ps : S → ℕ` 需有有限、可判等索引类型、素数值和单射性，并满足 `2 ≤ smallModulus ps`；对每个 `N ≥ 1`，下游有限、可判等索引的素数族 `p : J → ℕ` 还需满足 `SourcePrimeHyp ps p N`。该结构要求扩展素数映射单射、每个 `p j ≥ 64`、`max tupleMassThreshold tupleConditionalThreshold ≤ (p j : ℝ)`、`tupleReflectionThreshold ≤ (p j : ℝ)`、`(smallModulus ps).Coprime (p j)`、`tupleEta (p j) ≤ 1/(p j : ℝ)^4`，并且每个不超过 `N` 的素数 `r` 都能写成 `extendedPrime ps p i = r`。被估计的自然数集需包含于 `range N` 并满足 `NatSquareFree`。后者要求 `N > 0`、`κ ≥ 0`、`D ≥ 1`，并假设 `E (N:ℝ)^(a-σ) ≤ κ`，再推出 `E (N:ℝ)^(-σ) ≤ κ * (D * (N:ℝ)^(-a))`。
- `OAI.SquareDifference.NatSquareFree`（`Endpoint.lean`）和 `OAI.SquareDifference.IsSquareDifferenceFree`（`GaussSum.lean`）：分别表达自然数上的正平方差禁配及整数上的有向正平方差禁配。

这些结果可用于研究平方差禁配集的稀疏性以及相应有限集合的归约。它们不直接给出素数分布、Goldbach 表示或哥德巴赫猜想结论；若用于 Goldbach 研究，仍需另行建立相关对象与平方差禁配集合之间的数学桥梁。

本工程按需构建，不能与仓库主验证器的 Lean 4.36.0 环境混为一谈，也不改变公共索引、验证器或 V3 卡片。
