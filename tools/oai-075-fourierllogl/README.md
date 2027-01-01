# OpenAI #075 · L log L Fourier 收敛

## 固定来源与许可

上游源码和 Comparator 配置都固定到 OpenAI `math` 仓库的完整提交
[`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185)。证明入口是
[`OAI.Analysis.FourierLLogL.PaperMain`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/Analysis/FourierLLogL/PaperMain.lean)，Comparator 配置是
[`FourierLLogL.json`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/FourierLLogL.json)。配置列出唯一目标 `OAI.FourierLLogL.paperMain`，没有额外定义目标，允许的公理为 `propext`、`Classical.choice` 和 `Quot.sound`。

上游 Lean 源码使用 Apache-2.0；固定提交中的 [`lean/LICENSE`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/LICENSE) 保留原许可。源码只在 `prepare.sh` 生成的忽略目录 `.lake/openai-math` 中检出，本工程不复制或修改上游证明文件。

## 数学声明

定义域为圆周群 `AddCircle (2 * Real.pi)`，测度是 `AddCircle.haarAddCircle` 的概率 Haar 测度。上游 `fourier_of_real` 识别 `fourier k x` 为 `exp (i k x)`；`fourierCoeff_eq_normalized_intervalIntegral` 给出

```text
fourierCoeff f k = (1 / (2π)) ∫₀²π f(x) exp(-i k x) dx
```

复值函数的前提是对 Haar 测度 `AEStronglyMeasurable`，并且 `‖f‖ * log (2 + ‖f‖)` 可积。定理给出一个可测零测集 `E`，使每个 `x ∉ E` 上完整序列 `N ↦ ∑_{k=-N}^N fourierCoeff f k * fourier k x` 趋于 `f x`。这是几乎处处逐点收敛，不是对圆周上一致收敛；命题没有给出统一于所有 `x` 的收敛速度或截断值。

## 下游调用

应用只需导入统一入口 `FourierLLogL`。[`Check.lean`](Check.lean) 写出了完整结果类型并直接应用主定理：

```lean
import FourierLLogL

example (f : AddCircle (2 * Real.pi) → ℂ)
    (hfm : AEStronglyMeasurable f AddCircle.haarAddCircle)
    (hfi : Integrable (fun x ↦ ‖f x‖ * Real.log (2 + ‖f x‖))
      AddCircle.haarAddCircle) :
    ∃ E : Set (AddCircle (2 * Real.pi)),
      MeasurableSet E ∧ AddCircle.haarAddCircle E = 0 ∧ ∀ x ∉ E,
        Tendsto
          (fun N : ℕ ↦
            ∑ k ∈ Finset.Icc (-(N : ℤ)) (N : ℤ), fourierCoeff f k * fourier k x)
          atTop (𝓝 (f x)) :=
  OAI.FourierLLogL.paperMain f hfm hfi
```

## 可复现构建

本工程使用 Lean 4.34.1 和 Mathlib 提交 `d13f23b723b8a846827a245b89c10fc7d3f11612`；`lake-manifest.json` 锁定 Mathlib 的传递依赖。准备上游源码、恢复 Mathlib 缓存、构建本入口并检查下游应用：

```sh
bash prepare.sh
lake exe cache get
lake build FourierLLogL
lake env lean Check.lean
```

`prepare.sh` 会验证检出 SHA，并从同一 SHA 读取 Comparator JSON。`check_axioms.py` 检查 `Check.lean` 打印的定理集合恰好等于 JSON 中的 `theorem_names`，再确认实际公理集合是该 JSON `permitted_axioms` 的子集。Lean 命令经 `pipefail` 运行，失败状态会使 CI 失败。

从 `PaperMain` 递归得到的上游 OpenAI 源码闭包为 156 个 Lean 模块、29,665 行（按物理源码行计，不含 Mathlib）。闭包还导入 Mathlib 总入口，所以 Mathlib 缓存是完整的锁定 Mathlib 编译闭包；`lake build FourierLLogL` 只构建此目标及其导入闭包。

## 可复用声明与研究边界

入口导入还提供若干可复用结果：`OAI.FourierLLogL.MemLLogL.integrable` 从 L log L 可积性推出 `f` 可积；`OAI.FourierLLogL.almost_everywhere_fourier_convergence` 以圆周上的 `Torus`、`MemLLogL` 和 `symmetricPartialSum` 表述核心收敛；`OAI.FourierLLogL.maximal_good_sets` 暴露最大函数的 `GoodBound`，`OAI.FourierLLogL.weak_L1_maximal_bound` 给出相应的弱 L¹ 型界。`OAI.FourierLLogL.GoodBound.ae_convergence_bounded` 另给出有界可积函数的几乎处处收敛前提形式。它们和圆周/系数归一化引理都可用于进一步 Fourier 分析。

上述结论没有关于素数或 Goldbach 表示的陈述；当前源码闭包没有证明这些 Fourier 结果可直接转化为 Goldbach 研究中的数论界。应用到哥猜需要另行证明相应的算术—分析约化。
