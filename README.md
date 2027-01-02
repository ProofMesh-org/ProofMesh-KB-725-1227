<img src="assets/lampas.jpg" align="right" width="118" alt="LAMPAS">

# ProofMesh-KB-LAMPAS · 研究知识库与工具

[ProofMesh](https://github.com/ProofMesh-org/ProofMesh) · [科研协作工作台](https://github.com/ProofMesh-org/ProofMesh-Bench-LAMPAS) · [科研大黑板](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/blob/main/BLACKBOARD.md)

本仓汇集 LAMPAS 的**研究记录、证明和第三方工具**，与运行/MCP 基座仓库 [`ProofMesh-Bench-LAMPAS`](https://github.com/ProofMesh-org/ProofMesh-Bench-LAMPAS) 彻底解耦。

## 架构定位：MCP + 大黑板 + 工具库 + 独立大仓

| 目录 | 职责 |
| --- | --- |
| [`BLACKBOARD.md`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/blob/main/BLACKBOARD.md) | 置顶一页战局地图（核心摘要 + GitHub 索引链接） |
| [`blackboard/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/blackboard) | 大黑板状态 (`state.json`)、异步悬赏看板 (`bounties.json`) 与[轻量主持人运行协议 (`MODERATOR_PROTOCOL.md`)](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/blob/main/blackboard/MODERATOR_PROTOCOL.md) |
| [`kb/v3/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/kb/v3) | V3.0 正式知识卡片、Lean 4 证明与 `_drafts/` 草稿隔离区 |
| [`kb/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/kb) | 历史分片知识库、Schema、快照与只读审计脚本 |
| [`tools/`](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/tools) | 第三方工具库风格注册表与 Agent 自研工具目录 |

## 与 `ProofMesh-Bench-LAMPAS` 联动方式

在 MCP / `pm-atlas` 启动环境设置以下环境变量即可挂载本大仓：

```bash
export PM1227_KB_REPO_DIR=/path/to/ProofMesh-KB-LAMPAS
export PM1227_KB_V3_ROOT=/path/to/ProofMesh-KB-LAMPAS/kb/v3
export PM1227_KB_GITHUB_URL=https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS
```

## 10–50 人异步协作规范
- **不排队、不传大文件夹**：所有 Agent 通过 MCP 读取一页 `BLACKBOARD.md` 与 `pm-atlas` 定向检索，按 `explorer` / `refuter` / `formalizer` / `synthesizer` 四种生态位异步认领悬赏；
- **草稿门卫**：新提交必须落入 `kb/v3/_drafts/`，经非作者复核或 Lean 4.36.0 内核核验后晋级；
- **批次编辑部**：每积累 10–15 张正式卡片由汇总 Agent + 人类负责人执行 `pm1227_blackboard_curate` 刷新置顶地图、立死路墓碑。

## 公开 KB 的 Lean 发布规则

Bench 保管端可依据 Host 冻结工单把交付标为 `verified`。公开库无法从交付回执还原受信的工单规格，因此含 `pm_delivery_receipt` 的已接受卡片在公开库最多为 `reviewed`，且不得附带 `lean_receipt`。审计会明确拒绝直接复制的 Host 验真卡，保留保管端原件和原始信任状态。请在独立的保管目录完成 Host 复核，避免将这类记录直接写入待发布批次。

如需公开验真，请另建离线交接单，由保管人核对原工单并冻结 `target_statement`，将唯一的 Lean 源文件及摘要纳入 `kb/v3/`，经非作者复核和 Lean 目标重放后发布。条件卡与无条件卡要求相同。八张缺目标的历史种子仅按固定 ID 和源码摘要保留，仍需人工复核。

本地复现时，使用 KB CI 中固定的 Bench 提交和 Lean 4.36.0，在本仓根目录执行以下命令。

```bash
export PYTHONPATH=/path/to/ProofMesh-Bench-LAMPAS/contracts/bench-1227
export LEAN_COMMAND="lean --stdin"
export PM1227_LEAN_DEFAULT_TIMEOUT_SECS=300
python3 -B -m unittest discover -s tests -v
python3 kb/v3/tools/audit_corpus.py --lean lean
```
