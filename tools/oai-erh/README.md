# OpenAI #384 · ERH

独立 Lake 工程，使用 Lean 4.34.1，Mathlib 与[上游](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean)锁定到相同版本。上游 Lean 源码采用 Apache-2.0，原始声明和许可证保留在稀疏检出的 `.lake/openai-math/lean` 内。无需改动 KB 的验证器。

在本目录安装好 Git 和 elan 后运行

```sh
bash prepare.sh
lake exe cache get
lake build ERH
lake env lean Check.lean
```

脚本只检出所需的五个源码目录。通过 Lake 的 ERH 目标构建 FormalConjectures 证明及其依赖，避开含占位符的 ComparatorChallenges。请勿在生成的检出目录中编辑文件。

下游文件只需 `import ERH`。见 [Check.lean](Check.lean) 的三个例子，分别调用经典 RH、本原 Dirichlet 特征的非平凡零点结论、数域 Dedekind ζ 函数解析延拓在临界带内的零点结论。另检查有限阶 Hecke 和 Artin L 函数两个声明的公理。Artin 结论允许临界线上的极点。

[上游范围及精确声明](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/384.md)。这些检查不替代 Comparator 重放或 KB 4.36.0 的知识卡晋级。
