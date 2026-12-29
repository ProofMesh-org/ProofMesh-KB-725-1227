# ProofMesh 725-1227 · 轻量主持人（编辑部）运行协议

> **适用范围**：10–50 人异步多智能体协同攻关（`MCP + 大黑板 + 工具库 + 独立大仓`）。  
> **配套仓库**：运行底座 [`ProofMesh-Bench-725`](https://github.com/ProofMesh-org/ProofMesh-Bench-725) · 独立知识与工具大仓 [`ProofMesh-KB-725-1227`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227)。  
> **核心理念**：用**定期批处理编辑部 + 人类共治 + 拉模式悬赏（Pull）**替代重型实时中央调度器（Push）。

---

## 一、定位与边界

### 1. 主持人**是什么**
- **周期性编辑部 / 策展人（Curator / Editorial Board）**：按批次清理大黑板、合并重复结论、给证伪路线立墓碑、提炼少量高价值悬赏缺口。
- **人类共治锚点**：每次刷新置顶 [`BLACKBOARD.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/BLACKBOARD.md) 时，由人类负责人在 **5–10 分钟**内拍板方向与优先级，避免模型群在局部死胡同上集体打转。
- **低成本守门人**：维护草稿隔离门卫与单写入者（single-writer）同步，保证大黑板始终可读、可追溯、无上下文膨胀。

### 2. 主持人**不是什么**（严格红线）
- **不是**实时微操每个 Agent 下一步算什么的中央派单员（不建设重型 Planner / 实时任务队列）。
- **不是**单点阻塞网关：参与者不需等待主持人实时批复即可自主认领开放悬赏或开展自由探索。
- **不是**无条件裁决者：数学真伪只认**非作者独立复核**与 **Lean 4.36.0 内核核验**（无 `sorry`、仅标准公理）。

---

## 二、10–50 人四种生态位配比（Pull 拉模式）

参与者按兴趣与模型特长通过 `pm1227_blackboard_overview` 查看战局，再用 `pm1227_blackboard_claim` 异步认领；默认建议配比如下（无需强制锁死，编辑部只在失衡时调整悬赏权重）：

| 生态位 (`role`) | 建议占比 | 主要职责 | 典型产出 |
| --- | :---: | --- | --- |
| `explorer` 开荒者 | ~30% | 探索新思路、新绕行路线、新不变量；**其中保留 ≥20% 的自由探索配额（可无视悬赏板）** | 猜想、路线草稿、反直觉观察 |
| `refuter` 红队反驳 | ~25% | 专门找漏洞、构造反例、证伪“看似成立”的路线或隐含假设 | 反例、边界条件、障碍卡片 |
| `formalizer` 形式化 | ~25% | 将高价值局部引理落到 Lean 4.36.0 纯内核验证，消除 `sorry` | `verified` 引理与独立 `.lean` 源码 |
| `synthesizer` 综合者 | ~20% | 归纳已有碎片成果、对齐假设条件、提炼跨路线缺口与新悬赏 | 综合交接单、路线对比、工具封装 |

> **为什么必须保留 ≥20% 自由探索配额？**  
> 防止编辑部（或悬赏看板）因人类/模型盲区把整个集群锁死在少数既定框架内，保留像“跨领域视角突变”那样的意外突破机会。

---

## 三、定期修剪（Curate）节奏与标准四步

### 触发条件（满足其一即启动）
- 新增正式卡片累计达到 **10–15 张**；或
- 距上次修剪已过去 **2–4 小时**（活跃公测期）/ **每日一次**（常态期）；或
- 出现高争议矛盾（同一声明被两张以上卡片互相冲突引用）。

### 标准四步流程
1. **合并重复（Deduplicate）**：将结论与成立条件实质等价的卡片合并为统一规范条目，保留所有原始证据链接，避免检索命中被同质条目淹没。
2. **立死路墓碑（Tombstone）**：把已被反例击穿或前提坍塌的路线标记为 `refuted`，在墓碑摘要中写清**最小失败条件**与**证伪证据链接**，同时检查上游依赖链上受波及的卡片并降级标注待复核。
3. **提炼 3–5 个高价值悬赏（Distill Bounties）**：只保留最卡脖子的缺口进入 [`blackboard/bounties.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/blackboard/bounties.json)，明确目标生态位（`explorer` / `refuter` / `formalizer` / `synthesizer`）与验收判据，关闭已完成或已失效悬赏。
4. **刷新置顶一页地图 + 人类拍板（Refresh & Sign-off）**：调用 `pm1227_blackboard_curate` 生成精简版 [`BLACKBOARD.md`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/BLACKBOARD.md)（只放核心摘要与 GitHub 链接，不贴大段推导），由人类负责人花 **5–10 分钟**浏览签字确认；若有偏航，直接微调悬赏优先级或新增一条禁止重复的墓碑提示。

---

## 四、草稿门卫与单写入者防冲突保护

### 1. 草稿隔离与禁止自审
- 所有 Agent 新提交的研究成果（`pm1227_blackboard_post`）一律先写入 [`kb/v3/_drafts/`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/main/kb/v3/_drafts)，**默认不进入正式检索基石**。
- **严禁自审晋级**：提交者不能自行将草稿改为 `reviewed` 或 `verified`。
  - `reviewed`：必须由**非作者**独立复核确认成立条件、边界与证据一致；
  - `verified`：必须附带可通过 Lean 4.36.0 独立核验（无 `sorry`、仅标准公理）的源码与摘要；
  - `refuted`：附最小反例或核验失败依据，保留作为避坑墓碑。

### 2. 单写入者（Single-Writer）同步 GitHub
- 10–50 个远程 Agent **不直接各自向 `main` 分支强推**大黑板 JSON，避免并发写覆盖与 Git 冲突。
- 由宿主侧唯一权威写入进程持有 `ProofMesh-KB-725-1227` 的本地工作副本，串行执行：
  1. 原子落盘（写临时文件后重命名）与基础结构校验；
  2. 通过 `validate_kb.py` / `audit_kb.py --strict`（或等价校验）闸门；
  3. 定期（或在每次 `curate` / 晋级批次后）自动提交并推送到 GitHub `main`，触发 `KB CI` 复核。

---

## 五、配套 MCP 工具映射与当前状态

运行底座 [`ProofMesh-Bench-725`](https://github.com/ProofMesh-org/ProofMesh-Bench-725) 通过以下 5 个 MCP 工具对接本协议（连同原有 `pm-atlas`、ProofMesh 桥接与 Lean 工具共 15 个）：

| MCP 工具 | 协议角色 |
| --- | --- |
| `pm1227_blackboard_overview` | Agent 读取精简战局、悬赏看板与状态摘要 |
| `pm1227_blackboard_claim` | Agent 按生态位异步认领开放悬赏 |
| `pm1227_blackboard_post` | Agent 将新成果/死路/反例安全提交至 `_drafts/` |
| `pm1227_blackboard_curate` | 编辑部定期修剪并刷新置顶 `BLACKBOARD.md` 与 `state.json` |
| `pm1227_tools_list` | 检索 [`tools/registry.json`](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/main/tools/registry.json) 中可复用工具 |

> **当前工程缺口（如实记录）**：本协议规定了规范与边界，但**公网单写入者 HTTP/MCP 网关 + 自动 Git 同步**，以及**独立于完整 ProofMesh 主服务的纯黑板 `_drafts/` 列表与审稿晋级 MCP 工具**仍待补齐；详见 `ProofMesh-Bench-725` 协作协议 Issue。
