# GRH compact 外部项目接入

这是独立 Lake 项目，通过固定 Git 提交引用 [lsernau/grh-lean 的 grh-compact](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207/grh-compact)，不复制上游证明。上游按 Apache-2.0 发布，版权及归属见上游 LICENSE、NOTICE 和 ATTRIBUTION.md。

## 使用

安装 elan 后，在本目录执行

```sh
lake exe cache get
lake build
lake env lean Check.lean
```

工具链固定为 Lean 4.35.0，Mathlib 及传递依赖锁定在 `lake-manifest.json`。上游建议为完整编译预留 24 GB 内存和一至两小时。首次执行需要访问 GitHub 和 Mathlib 缓存。

`Check.lean` 用 Mathlib 的原始定义陈述并使用黎曼假设和 Dirichlet L 函数临界带零点结论。输入是满足相应条件的 Lean 项，输出是对应结论的证明。导入 `GRH` 后可使用上游五个定理。完整陈述见上游 `src/Statements.lean` 和 Mathlib 的 `RiemannHypothesis`。

`Check.lean` 输出五个定理的公理依赖。验收时逐项检查仅出现 `propext`、`Classical.choice`、`Quot.sound`。上游声明已通过其机器检查，证明尚无数学家通读。此项目使用独立工具链，不能作为 ProofMesh 725 的 Lean 4.36.0 内核验真回执。

在本目录的 Lake 环境中，新建文件并写入 `import GRH` 即可使用。上游占用模块名 `Main`，请用其他文件名作为下游入口。此项目按需构建，不加入 V3 的 Std 审计。
