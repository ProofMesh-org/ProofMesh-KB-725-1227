# OpenAI #389 · Grand RH

在本目录使用 Git、elan 和 Lean 4.34.1。脚本将 [OpenAI 数学库](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean) 的 Langlands 目录按固定提交检出至 .lake/openai-math，保留 lean/LICENSE（Apache-2.0）和源码署名。Mathlib 版本与上游一致。

```sh
bash prepare.sh
lake exe cache get
lake build GrandRH
lake env lean Check.lean
```

下游通过 `import GrandRH` 调用以下三个声明，具体范围见[上游说明](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/389.md)。

- `grandRiemannHypothesis` 涵盖标准与 Rankin–Selberg 不完全 L 函数。[独立样例](Check.lean) 提取标准情形，保留上游的图册、尖点性与 Satake 匹配条件。
- `generalizedRamanujan` 给出广义 Ramanujan 结论。
- `heckeRiemannHypothesis` 涵盖酉 Hecke 特征。

构建涉及数万模块。保留 .lake 目录可增量编译。分支 CI 若达到 315 分钟的编译时限会尝试保存中间产物，重跑同一提交即可恢复。验收包括下游样例和三项公理清单，不涉及独立 Comparator 回放、V3 知识卡晋级或全局工具链更改。
