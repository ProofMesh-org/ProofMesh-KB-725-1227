# OAI-023 · Patterson 三次高斯和一阶矩

这是固定来源的独立 Lean 工程，下游入口为 `import Patterson`。例如：

```lean
import Patterson

#check OAI.CubicFirstMoment.patterson_firstMoment
example : OAI.CubicFirstMoment.FirstMomentStatement :=
  OAI.CubicFirstMoment.patterson_firstMoment
```

## 干净构建

需要 elan、Git、Python 3 和 Bash。工程固定 Lean `leanprover/lean4:v4.34.1`。在本目录运行：

```bash
bash prepare.sh
lake exe cache get
lake build Patterson
lake env lean Check.lean
```

`prepare.sh` 从固定提交恢复上游证明闭包，按已提交的 Lake 清单恢复依赖，并校验后应用上游随附的 Lean 4.34.1 兼容补丁。CI 日志作为 artifact 保存，任何缓存、构建或检查命令失败都会使 CI 失败。

## 固定来源、许可和署名

证明源来自 [openai/math](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185)，完整提交为 `a2bbc6fd79ca59f967fa6599169d1e688ca75185`。入口是 [`CubicThetaMains.lean`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/CubicMoment/Theta/CubicThetaMains.lean)。验收配置 [`PattersonFirstMoment.json`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/PattersonFirstMoment.json) 和 Challenge 陈述只用于核对；本工程不导入 Challenge 文件。固定工具链与项目配置见上游 [`lean-toolchain`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/lean-toolchain) 和 [`lakefile.lean`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/lakefile.lean)。

直接依赖及修订：Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`；StrongPNT `2f5835c322314f55f1026ec2f139d704b7c45c69`；PrimeNumberTheoremAnd `c39a751132c88b6e8080b74c74023fd95b3d8be0`；rellich-kondrachov `70f85d4c1bf99c6e7d61e8be4daa6f3664d08d23`；LeanArchitect `468e8f58fb4ad6e6ad672a08da6d0d0531e95a97`；doc-gen4 `953c8992d174b4e56955e01e101d46668c68f2bb`；checkdecls `3d425859e73fcfbef85b9638c2a91708ef4a22d4`；PrimeCert `0803c2f6bd289c09704c7d352bb8fcf770cbb9b2`；leancert `7f91b6eb3567437f6cfac03ed279706603ee22f4`。各 Git URL 和解析后的传递修订完整记录在 `lakefile.toml`、`lake-manifest.json`。StrongPNT、PrimeNumberTheoremAnd、rellich-kondrachov 的 `*-lean4341.patch` 按固定上游的 [`lean/patches`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/patches) 原样应用；这些兼容改动没有改变 Patterson 的验收定理。

上游许可文件确认 openai/math、PrimeNumberTheoremAnd、rellich-kondrachov、LeanArchitect、doc-gen4、checkdecls 和 leancert 为 Apache-2.0，PrimeCert 为 MIT。固定版本的 StrongPNT 没有根目录 `LICENSE` 文件。上游的许可及逐文件版权/作者头保留在其固定来源中；Lean 源码留在忽略的 `.lake` 检出目录，没有复制到本仓库。

## 数学陈述和边界

上游把 Eisenstein 环定义为 `ℤ[ω]`，其中 `ω = exp(2πi/3)`，范数是复数 `normSq`。`primary p` 表示 `3 ∣ p - 1`，`primaryPrime p` 再要求 `p` 在 Eisenstein 环中为素。截断求和只计 `primaryPrime p ∧ norm p ≤ X`，并非对所有有理素数求和。对剩余类代表 `v`，加法相位取 `z = v/p` 后用 `exp(2πi(z + star z))`；Gauss 和除以 `sqrt(norm p)` 归一化。

锐截断主项常数为 `(6/5) * cStar`，其中 `cStar = (2π)^(2/3) / (3 Γ(2/3))`；增长尺度为 `X^(5/6) / log X`。角向权是 `theta ℓ p = (p / ‖p‖)^ℓ`，角向比较减去模型 `cStar * norm(p)^(-1/6)`。`patterson_angularComparison` 和 `patterson_angularCancellation` 对每个给定整数 Fourier 模式陈述 little-o；它们不提供对 ℓ 一致的误差常数或所有模式的 supremum。Cancellation 另要求 `ℓ ≠ 0`。零模式给出 `patterson_firstMoment`。

可复用的上游引理和估计（声明位于 `OAI.CubicFirstMoment` 命名空间）包括：

- 模块 `OAI/NumberTheory/CubicGram/FrequencyGauss.lean` 的 `mixedFrequencyGauss_zero`：`a,b` 均 primary 且 squarefree、互素且不等时，`mixedFrequencyGauss a b 0 = 0`。该引理要求全部这些条件。
- 模块 `OAI/NumberTheory/CubicGram/GramPoisson.lean` 的 `CharacterGramStatement` 定义，以及 `OAI/NumberTheory/CubicGram/CharacterGram.lean` 的 `characterGram` 定理：权 `W` 光滑且紧支撑，另要求 `tsupport W ⊆ Ioi 0` 和 `ε > 0`。当 `P,Z ≥ 1`、`gramDyad P p` 时，对所有同 dyad 且异于 `p` 的非对角 `p'`，平方和上界为 `C (P Z)^ε Z (P + (P^3/Z)^(2/3))`，其中正数 `C` 可依赖 `W, ε`。`gramDyad P p` 要求 `p` primary、squarefree 且 `P ≤ norm p < 2P`。

此证明将 primary Eisenstein 素数的解析估计与固定角向 Fourier 模式用于三次高斯和平均；主定理链使用已证明的 primary prime number theorem、原始 Hecke-character 估计和加法大筛输入。它与哥德巴赫猜想只有解析数论工具层面的间接联系；本工程没有哥德巴赫表示或猜想结论。

## 验收范围与依赖边界

从 `CubicThetaMains` 按上游 import 递归计数，实际 OAI 闭包为 3,594 个去重模块、306,361 行，分布在 `CubicGram`、`CubicMoment` 和 `DirichletL`。非 Mathlib 的直接导入闭包另含 RellichKondrachov 15 个模块、PrimeNumberTheoremAnd 4 个模块、StrongPNT 2 个模块。LeanArchitect 是 PrimeNumberTheoremAnd 的 Lake 包依赖；固定补丁后的 `PrimeNumberTheoremAnd.Wiener` 已移除 `Architect` import，因此它不在上述模块闭包计数中。其他包是固定 Lake 解析图所需的依赖。

`tools/oai-erh` 也固定使用同一个 openai/math 提交、Mathlib 修订和 Lean 工具链；两个工程分别管理自己的源码检出和 Lake 构建目录。本入口可独立 `import Patterson`，没有与 ERH 工程的跨项目联合导入或共同构建保证。

`Check.lean` 在下游环境重放三个定理、检查各自命题类型，并在模式 `ℓ = 1` 下实际应用角向比较定理。CI 按 Challenge JSON 检查 theorem 清单、`#check` 类型及每项 `#print axioms`；公理允许集是 `propext`、`Classical.choice`、`Quot.sound`。这验证 Lean 重放和公理列表，不等同于运行 openai/math 的完整 Comparator。
