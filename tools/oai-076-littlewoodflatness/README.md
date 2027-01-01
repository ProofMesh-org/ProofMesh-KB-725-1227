# OpenAI #076 · Littlewood 多项式的平坦性

独立 Lake 工程，固定使用 [openai/math 的 `lean/` 目录](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean) 中的证明源码，完整来源提交为 `a2bbc6fd79ca59f967fa6599169d1e688ca75185`。上游工具链为 Lean 4.34.1；Mathlib 固定在 `d13f23b723b8a846827a245b89c10fc7d3f11612`。上游仓库根目录的 `LICENSE` 为 Apache-2.0。源码由 `prepare.sh` 稀疏检出到 `.lake/openai-math`，保留在原始命名空间，不复制或改写证明。

## 复现

需要 Git、elan 和网络访问。进入本目录后执行：

```sh
bash prepare.sh
lake exe cache get
lake build LittlewoodFlatness
lake env lean Check.lean
```

`lake-manifest.json` 固定 Mathlib 及传递依赖。首次执行会下载依赖和 Mathlib 编译缓存。完整证明导入闭包包含 28 个去重后的上游 OAI 模块（Littlewood 证明及 `BoundedMoments`），并会重放它们依赖的 Mathlib 模块。

## 调用与定理范围

下游文件只需 `import LittlewoodFlatness`。`Check.lean` 给出两个带类型的调用示例：

* `OAI.AsymptoticallyMinimalLittlewood.main`：对每个固定 `η > 0`，存在阈值，使每个充分大的整数长度 `N` 都有实符号系数 `εₖ ∈ {−1,1}`，令单位圆上 `‖P_N(z)‖ ≤ (1 + η)√N`。
* `OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.main`：给出一个覆盖所有长度的符号族；对每个固定有限实数 `p > 0`，其单位圆归一化 Haar 平均
  `∫ |‖P_N(z)‖ / √N − 1|^p`
  趋于零。`Check.lean` 以 `p = 2` 显式调用第二项。这里在 `UnitAddCircle` 上用 `AddCircle.haarAddCircle`，其概率测度归一化与上游陈述一致。

两项结论都是存在性陈述；没有给出有效收敛速度或符号构造算法。CI 重放 Lean 证明并逐项审计两项定理的公理输出，不代表运行完整 Comparator 验证器。

下游调用可按以下形式直接使用：

```lean
import LittlewoodFlatness

example (η : ℝ) (hη : 0 < η) :
    ∃ N₀ : ℕ, 1 ≤ N₀ ∧ ∀ N : ℕ, N₀ ≤ N →
      ∃ ε : Fin N → ℝ,
        OAI.AsymptoticallyMinimalLittlewood.IsRealSigning ε ∧
          ∀ z : ℂ, ‖z‖ = 1 →
            ‖OAI.AsymptoticallyMinimalLittlewood.littlewoodValue ε z‖ ≤
              (1 + η) * Real.sqrt N :=
  OAI.AsymptoticallyMinimalLittlewood.main η hη
```

完整 `p = 2` 归一化圆周平均示例见 `Check.lean`。在本目录运行下列命令时，`pipefail` 让 Lean 本身或 `tee` 的失败都传给 shell；之后的检查会因缺少任一 `#print axioms` 项或出现未许可公理而失败：

```sh
set -euo pipefail
lake env lean Check.lean 2>&1 | tee axioms.log
python3 check_axioms.py axioms.log
```

## 可复用的上游内容

源码中可复用的定义和引理如下：

* `OAI.AsymptoticallyMinimalLittlewood.littlewoodValue` 与 `IsRealSigning`（定义于 `OAI.Analysis.Littlewood.Model`）给出相邻次数实系数多项式及符号系数条件；`unitCircle_parameter` 和 `littlewood_phase`（定义于 `OAI.Analysis.Littlewood.Main`）把单位圆点转换为实相位参数化。
* `OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.circlePolynomial_energy` 对任意实系数给出未归一化圆周多项式的 Haar 能量等式，即积分 `‖circlePolynomial ε t‖²` 等于系数平方和。对符号系数，该和等于 `N`；除以 `√N` 后对应上文的单位圆归一化。
* `OAI.LittlewoodFiniteFlatness.tendsto_integral_rpow_of_bounded_moment` 要求 `μ` 是概率测度、每个 `g n` 可测，且最终对所有点 `x` 都有 `0 ≤ g n x ≤ 1`；给定正整数 `k` 的矩积分趋于零后，可推出每个固定实数 `p > 0` 的 `p` 次幂积分趋于零。`tendsto_integral_abs_sub_one_rpow` 是它对绝对误差的接口，要求 `f n` 可测、处处非负、最终处处不超过 `2`，以及平方误差积分趋于零。

矩收敛升级可供其他概率或测度论论证复用。上述证明材料处理多项式与圆周 Fourier 分析；源码中没有哥德巴赫表示、素数筛或加法数论引理，对哥德巴赫猜想没有直接可复用的数论结论。

上游 Comparator 配置固定在同一提交；逐字配置快照放在 `comparator-configs/`，审计脚本会核对快照字段：

| 配置 | `solution_module` | 唯一 `theorem_names` 项 | `definition_names` | `permitted_axioms` |
| --- | --- | --- | --- | --- |
| `AsymptoticallyMinimalLittlewood.json` | `OAI.Analysis.Littlewood.Main` | `OAI.AsymptoticallyMinimalLittlewood.main` | 空 | `propext`, `Quot.sound`, `Classical.choice` |
| `LittlewoodFiniteFlatness.json` | `OAI.Analysis.Littlewood.FiniteFlatness` | `OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.main` | 空 | `propext`, `Quot.sound`, `Classical.choice` |

对照同一提交中的两个 Comparator 挑战文件后，两项 `MainStatement` 类型分别与 `OAI.Analysis.Littlewood.Model` 和 `OAI.Analysis.Littlewood.FlatnessModel` 一致；它们各自的 `main` 仅是占位 `sorry`，未被本工程导入或构建。实际接入的是 solution 模块里的证明。`check_axioms.py` 会失败于命令错误、缺失或多余的公理报告，以及任何额外公理。
