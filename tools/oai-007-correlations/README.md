# OpenAI 成果 007：普通两点相关与修正 Elliott 猜想

## 来源与固定版本

本工程从 [openai/math 的固定提交 `a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean) 获取源码。上游 `lean/lean-toolchain` 为 Lean 4.34.1；本工程沿用该版本。`prepare.sh` 在 `.lake/openai-math` 中固定检出该提交，只取证明闭包涉及的 OAI 目录和两份 Comparator Challenge。上游 Lean 源码目录含 Apache-2.0 `LICENSE` 和说明其为本仓库 Lean formalizations 的 `README.md`；未发现单独的 NOTICE 文件。不要在该生成目录中编辑源码。

上游 Lean 工程的 Lake 清单还固定了两个被本证明闭包直接导入的包：StrongPNT `2f5835c322314f55f1026ec2f139d704b7c45c69` 与 PrimeNumberTheoremAnd `c39a751132c88b6e8080b74c74023fd95b3d8be0`。本工程把这两项和 Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612` 作为证明依赖；同时显式固定上游清单解析出的六个传递包版本：PrimeCert `0803c2f6bd289c09704c7d352bb8fcf770cbb9b2`、leancert `7f91b6eb3567437f6cfac03ed279706603ee22f4`、doc-gen4 `953c8992d174b4e56955e01e101d46668c68f2bb`、UnicodeBasic `0e569d08b6443ce0908d356884c765397253e2f0`、BibtexQuery `4d8616fd4870d0a3453d845770833eac7951fe1c`、MD4Lean `31907cc18f48a95384f99cee5582c00fb39e0f67`。其余上游包不在这两个证明根的递归 import 闭包中。构建前，本工程从同一固定提交读取 `lean/patches/StrongPNT-lean4341.patch` 与 `lean/patches/PrimeNumberTheoremAnd-lean4341.patch`，并将它们应用到上述精确版本和来源的依赖检出中。这两份上游兼容补丁恢复固定源码导入的 `Erdos970` 模块路径。

两份配置均声明空的 `definition_names`，合计四个验收定理：

- [`OrdinaryElliott.json`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/OrdinaryElliott.json)：`OAI.OrdinaryCorrelations.binary_corrected_elliott`，由 `OAI.NumberTheory.OrdinaryCorrelations.Elliott.Main` 提供。
- [`OrdinaryTwoPointCorrelations.json`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/OrdinaryTwoPointCorrelations.json)：`OAI.OrdinaryTwoPointCorrelations.liouville_log_saving`、`binary_corrected_elliott`、`affine_corrected_elliott`，由 `OAI.NumberTheory.TwoPointCorrelations.FinalMain` 提供。

从这两个 solution module 递归跟踪 OAI imports、去重后，共有 **2167 个上游 OAI 模块、224233 行 Lean 源码**。该计数不含 Mathlib、StrongPNT、PrimeNumberTheoremAnd 或标准库。六个直接外部模块是 StrongPNT 的 `Erdos970.PNT2_LogDerivative`、`PNT4_ZeroFreeRegion`、`PNT5_Strong`，以及 PrimeNumberTheoremAnd 的 `Erdos970.MertensClassical`、`ResidueCalcOnRectangles`、`ZetaBounds`。此闭包与本仓库 `tools/oai-erh` 的 OAI 闭包没有模块交集。

## 构建与导入

在安装 Git 和 elan 的干净环境中运行：

```sh
cd tools/oai-007-correlations
bash prepare.sh
MATHLIB_CACHE_DIR="${MATHLIB_CACHE_DIR:-$HOME/.cache/mathlib}" lake exe cache get
bash apply-upstream-patches.sh
lake build OrdinaryCorrelations
set -o pipefail
lake env lean Check.lean | tee .lake/axioms.log
python3 check_axioms.py
```

下游只需：

```lean
import OrdinaryCorrelations
```

[`Check.lean`](Check.lean) 对四个公开定理执行 `#check` 和 `#print axioms`，并包含有明确命题类型、实际调用各主定理的 Lean example。脚本按两份固定配置核对定理清单和公理；CI 使用 `pipefail` 保存 Lean 命令退出状态。允许的公理仅为 `propext`、`Classical.choice`、`Quot.sound`。

这些步骤验证的是 Lean 构建、陈述调用和公理依赖；它们不等同于运行完整 Comparator 验证器。本工程的工作流没有调用该验证器。

## 数学范围与限制

`liouville_log_saving` 是定量的 Liouville 仿射两点相关结论。对正系数 `a₁,a₂` 且 `a₁*b₂ ≠ a₂*b₁` 的非比例仿射形式，存在绝对常数 `c > 0`；对每一组固定形式，存在可能依赖 `a₁,a₂,b₁,b₂` 的 `C > 0`，使 `X ≥ 3` 时相关和的模不超过 `C * X / (log X)^c`。该定理的命题明确给出了 `c` 的存在性，但没有给形式相关的显式常数估计。

两个 corrected Elliott 定理提供的是一般有界乘法函数的定性消去：归一化的移位和或仿射和趋于零，没有显式收敛速率。函数须满足各自的 `Multiplicative` 和 `OneBounded` 定义，且至少一个函数满足 `UniformlyNonpretentious`。两份配置都要求乘法性仅对互素的正整数参数成立。OrdinaryElliott 的 `OneBounded` 要求所有自然数（包括 0）上的模不超过 1；TwoPointCorrelations 只要求正整数上的界。

这两个 Challenge 对 `UniformlyNonpretentious` 的形式化写法不同。OrdinaryElliott 对每个固定模数 `q > 0` 和 Dirichlet 特征 `χ`，要求素数距离
`Σ_{p≤N} (1 - Re(f(p) · overline(χ(p) p^{it})))/p`
在 `|t| ≤ N` 的下确界趋于无穷。TwoPointCorrelations 对每个固定 `q`、`χ` 和阈值 `K`，要求最终所有 `|t| ≤ N` 的平方距离都至少为 `K`。阈值起始点可依赖 `q`、`χ` 和 `K`。不要把两种写法当作同一 Lean 定义。

移位结论的量词为先固定 `h₁,h₂` 并要求 `h₁ ≠ h₂`，然后令 `N → ∞`。它没有给出对随 `N` 变化的 `h₁(N),h₂(N)` 的一致收敛。仿射版本要求 `a₁,a₂ > 0` 且行列式 `a₁*b₂-a₂*b₁` 非零；截距 `b₁,b₂` 是自然数。定性结果没有显式速率或统一起始阈值。

成果与 Chowla 研究直接相关：在 Liouville 定理中取固定形式 `(a₁,a₂,b₁,b₂)=(1,1,0,h)`（`h>0`），得到固定移位 Liouville 两点相关的定量平均消去。结论仍是对 `n` 的和；它不是逐项消去。

对偶数 `E` 的和 `Σ_{n≤E} μ(n) μ(E-n)`，第二个输入是斜率为负的 `E-n`，且截距随目标 `E` 改变；这超出本工程要求正斜率、固定形式的仿射结论。Liouville 也不能直接替换成 Möbius，因两函数在非平方自由数上不同。一般 Elliott 结论只给固定非相等平移或固定非比例仿射形式的平均消去，且须满足其乘法性、有界性和非伪装性前提；它没有声称每个因子或每个逐项乘积为零。

## 可复用源码

- `OAI.NumberTheory.OrdinaryCorrelations.Elliott.Main` 与 `OAI.NumberTheory.TwoPointCorrelations.FinalMain` 可由 `import OrdinaryCorrelations` 一次导入。前者提供两函数固定平移的 corrected Elliott 趋零；后者提供 Liouville 定量仿射结论，以及一般乘法函数的固定平移和非比例仿射趋零。
- `OAI.NumberTheory.TwoPoint.Basic` 中的 `liouville_mul` 对所有自然数 `m,n` 成立；`liouville_sq` 需要 `n ≠ 0`。同模块的 `liouville_affine_dilation` 要求两个斜率均非零，并给出 Liouville 仿射项的代数恒等式；`liouville_multiplicative` 和 `liouville_oneBounded` 分别给出主定理前提所需的结构性质。
- 闭包中的 `OAI.NumberTheory.EgyptianFractions.GoldbachSelbergBound` 提供 `OAI.Problem337.GoldbachSelberg.primePairs_le_primorial`。它要求偶数 `N`（`2 ∣ N`）和 `1 ≤ z`，给出有限 primorial 截断下有序 Goldbach 素数对数量的显式上界。该结论不提供正下界，也不是 Elliott 或 Chowla 结论；它是同一上游闭包中可单独导入的筛法工具。
- 闭包中还会导入 StrongPNT 与 PrimeNumberTheoremAnd 的零点和素数估计模块；本工程没有把它们的内容复制为新定义。

完整上游背景见固定提交的 [成果 007 说明](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/007.md)。
