# ProofMesh-KB-725-1227

ProofMesh 725-1221 的**独立科研知识与三方工具大仓**，与运行/MCP 基座仓库 [`ProofMesh-Bench-725`](https://github.com/ProofMesh-org/ProofMesh-Bench-725) 彻底解耦。

## 架构定位：MCP + 大黑板 + 工具库 + 独立大仓

| 目录 | 职责 |
| --- | --- |
| [`BLACKBOARD.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/BLACKBOARD.md) | 置顶一页战局地图（核心摘要 + GitHub 索引链接） |
| [`blackboard/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/blackboard) | 大黑板状态 (`state.json`)、异步悬赏看板 (`bounties.json`) 与[轻量主持人运行协议 (`MODERATOR_PROTOCOL.md`)](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/MODERATOR_PROTOCOL.md) |
| [`kb/v3/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3) | V3.0 正式知识卡片、Lean 4 证明与 `_drafts/` 草稿隔离区 |
| [`kb/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb) | 历史分片知识库、Schema、快照与只读审计脚本 |
| [`tools/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/tools) | 第三方工具库风格注册表与 Agent 自研工具目录 |

## 与 `ProofMesh-Bench-725` 联动方式

在 MCP / `pm-atlas` 启动环境设置以下环境变量即可挂载本大仓：

```bash
export PM1227_KB_REPO_DIR=/path/to/ProofMesh-KB-725-1227
export PM1227_KB_V3_ROOT=/path/to/ProofMesh-KB-725-1227/kb/v3
export PM1227_KB_GITHUB_URL=https://github.com/ProofMesh-org/ProofMesh-KB-725-1227
```

## 10–50 人异步协作规范
- **不排队、不传大文件夹**：所有 Agent 通过 MCP 读取一页 `BLACKBOARD.md` 与 `pm-atlas` 定向检索，按 `explorer` / `refuter` / `formalizer` / `synthesizer` 四种生态位异步认领悬赏；
- **草稿门卫**：新提交必须落入 `kb/v3/_drafts/`，经非作者复核或 Lean 4.36.0 内核核验后晋级；
- **批次编辑部**：每积累 10–15 张正式卡片由汇总 Agent + 人类负责人执行 `pm1227_blackboard_curate` 刷新置顶地图、立死路墓碑。
