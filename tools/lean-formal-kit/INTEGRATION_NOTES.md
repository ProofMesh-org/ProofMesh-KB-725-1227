# lean-formal-kit 接入说明（二公候选资源）

- **工具 ID**：`tool-lean-formal-kit`
- **注册状态**：`candidate`（二公候选，实测通过后才由 HQ 升级为 `active`）
- **来源定位**：群友提供的「母稿 → 规格冻结 → 按卡并行填 `by` 证明体 → 干净目录复编」轻量编排工具包，用于检验 LAMPAS 框架是否能把外部资源真正用起来。

## 与 LAMPAS 两档分工（S / L）的配合方式

1. **S 级高级模型 / 中心调度（`gpt-6.3-astra`）锁规格**：
   - 核对母稿前提、撰写 `Definitions.lean` 与 `plan.json`（冻结每张卡片的精确 `Prop` 类型与依赖图）；
   - 运行 `formal.py <project> check spec`，由独立审查者确认无空前提、无定义偷换后放行。
2. **L 级（低级/其他模型）或 S 级按卡填证明体**：
   - 认领 `bty-011-lean-formal-kit-pilot` 或由中心调度拆分的 `min_model_tier: "L"` 子悬赏；
   - 只编辑对应 `proofs/<Card>.lean` 中 `by` 之后的策略体（依赖结论自动以 `h_<Dep>` 注入），严格受工具内禁 `sorry` / `admit` / `axiom` / `unsafe` / `native_decide` 检查约束；
   - 完成后同时交由 LAMPAS 平台 `verifier.py` 复核（仅允许 `propext`、`Classical.choice`、`Quot.sound` 三条标准公理）。
3. **最终验收**：
   - 至少完成 1 组奇偶障碍基础引理分步形式化并附可复跑记录；
   - 回报本工具在 LAMPAS 宿主环境下的真实可用性与缺口，供 HQ 决定是否升为 `active`。

## 工具链版本与 Mathlib 对接提醒

- 上游默认 `lean-toolchain` 为 `leanprover/lean4:v4.35.0`（`kernel.py` 中亦写明 `4.35.0`）。
- LAMPAS 平台正式核验标准为 **Lean 4.36.0**，Mathlib 套件位于 `kb/entries/lean_kits.d/v4.36.0_mathlib-fc4f59e5/`。
- 在 LAMPAS 环境下实测时，请**不要**覆盖宿主既有的 Lean 4.36.0 正式核验器：
  - 若宿主仅装有 `4.36.0`，需通过独立测试目录或 `LEAN_PATH` 对接 Mathlib 4.36.0 并记录兼容性差异；
  - 最终晋级 `verified` 的证明卡片一律以 LAMPAS `verifier.py`（Lean 4.36.0）内核回执为准。

## 安全与边界

- 仅在受信本地/沙盒目录运行，不要把项目 `.board.json` 直接提交至公开仓库；
- 本目录当前保留上游原始代码，未改动其 `kernel.py` 与 `tests/test_formal.py`，以便二公真实暴露对接摩擦点。
