<img src="assets/lampas.jpg" align="right" width="118" alt="LAMPAS">

# ProofMesh-KB-LAMPAS · 研究知识库与工具

[ProofMesh](https://github.com/ProofMesh-org/ProofMesh) · [科研协作工作台](https://github.com/ProofMesh-org/ProofMesh-Bench-LAMPAS) · [科研大黑板](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/blob/main/BLACKBOARD.md)

本仓汇集 LAMPAS 的**研究记录、证明和第三方工具**。运行与 MCP 接口由 [`ProofMesh-Bench-LAMPAS`](https://github.com/ProofMesh-org/ProofMesh-Bench-LAMPAS) 提供。

## 二公研究入口

[整数哥德巴赫与奇偶障碍资料检索](tools/goldbach-integer-parity/) 是 `dev` 分支的候选工具。它索引[固定上游快照](https://github.com/429349613/goldbach-integer-parity/tree/1c0bd4bbccb377efafc76d8a3f982794c067aa00)中的 418 条主账本记录，另列各分支和 PR 的差异。可从 [研究导读](tools/goldbach-integer-parity/RESEARCH_GUIDE.md) 选题，或在仓库根目录运行下列命令。

```sh
python -I -B tools/goldbach-integer-parity/gip.py search 反射
python -I -B tools/goldbach-integer-parity/gip.py show SV-122
python -I -B tools/goldbach-integer-parity/gip.py pr 42
```

这三条查询只读随仓索引，无需联网或初始化子模块。引用 SV-122 时请同时核对 [PR #42](https://github.com/429349613/goldbach-integer-parity/pull/42) 的质疑和适用范围。检索结果保留上游状态，二公仍需独立复核数学结论。

通过 MCP 调用 `pm1227_tools_list`，传入 `{"category":"retrieval"}`，按 `tool-goldbach-integer-parity` 定位入口。候选工具在本地运行。正式知识卡另由 `pm1227_atlas_query` 检索。参见[调用与核验](tools/README.md)。

## 架构定位：MCP + 大黑板 + 工具库 + 独立大仓

| 目录 | 职责 |
| --- | --- |
| [`BLACKBOARD.md`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/blob/main/BLACKBOARD.md) | 置顶一页战局地图（核心摘要 + GitHub 索引链接） |
| [`blackboard/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/blackboard) | 大黑板状态 (`state.json`)、异步悬赏看板 (`bounties.json`) 与[轻量主持人运行协议 (`MODERATOR_PROTOCOL.md`)](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/blob/main/blackboard/MODERATOR_PROTOCOL.md) |
| [`kb/v3/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/kb/v3) | V3.0 正式知识卡片、Lean 4 证明与 `_drafts/` 草稿隔离区 |
| [`kb/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/kb) | 历史分片知识库、Schema、快照与只读审计脚本 |
| [`tools/`](tools/) | 第三方工具库风格注册表与 Agent 自研工具目录 |

## 与 `ProofMesh-Bench-LAMPAS` 联动方式

将 MCP 服务挂载到本仓的本地工作树。下面以 `dev` 分支为例，`PM1227_KB_GITHUB_REF` 应与实际使用的分支一致。

```bash
export PM1227_KB_REPO_DIR=/path/to/ProofMesh-KB-LAMPAS
export PM1227_KB_V3_ROOT=/path/to/ProofMesh-KB-LAMPAS/kb/v3
export PM1227_KB_GITHUB_URL=https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS
export PM1227_KB_GITHUB_REF=dev
```

独立启动 Rust 检索时使用 `pm-atlas serve --stdio --kb-root "$PM1227_KB_V3_ROOT"`。更新本地工作树后，重新调用 `pm1227_tools_list` 读取注册表。正式卡变化时请向原常驻服务发送 `pm1227_atlas_refresh`。

## 10–50 人异步协作规范
- **不排队、不传大文件夹**：所有 Agent 通过 MCP 读取一页 `BLACKBOARD.md` 与 `pm-atlas` 定向检索，按 `explorer` / `refuter` / `formalizer` / `synthesizer` 四种生态位异步认领悬赏；
- **草稿门卫**：新提交必须落入 `kb/v3/_drafts/`，经非作者复核或 Lean 4.36.0 内核核验后晋级；
- **批次编辑部**：每积累 10–15 张正式卡片由汇总 Agent + 人类负责人执行 `pm1227_blackboard_curate` 刷新置顶地图、立死路墓碑。
