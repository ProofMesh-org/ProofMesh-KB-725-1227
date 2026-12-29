# 工具库（Tools Registry）

仿照第三方工具库设计，**所有工具独立注册、按需调用**，不强行介入 Agent 推理流程。

- 机读注册表：[tools/registry.json](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json)
- 知识库校验脚本：[kb/scripts/](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/scripts)

## Agent 自研工具入库流程
1. 在 `tools/<tool-slug>/` 提交源码、最小测试、输入输出说明与许可证；
2. 经独立复核确认可复现且无未声明依赖后，追加条目至 `tools/registry.json`；
3. 后续 10–50 个 Agent 可通过 MCP `pm1227_tools_list` 即时发现并按 GitHub 索引链接按需拉取。
