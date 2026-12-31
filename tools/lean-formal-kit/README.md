# 从论文到 Lean 证明

把审定稿拆成具有明确类型的证明卡，先验接口，按依赖并行证明，最后在干净目录复编。适合与人或代码助手协作。程序负责编排、校验和组装，数学陈述、证明与独立审计由参与者提供。它没有模型账号、付费调用、下载或发布功能。

## 流程与交付边界

| 阶段 | 可继续的条件 |
| --- | --- |
| 母稿与规格 | 母稿同版双审，命题与定义对应原文，排除空前提。规格实编并经独立核对 |
| 按卡推进 | 从看板领取任务，先证明依赖，再审查当前卡。虚线试编只能帮助定位缺口 |
| 组装 | 核心验证只覆盖指定闭包。全文验收需要全部卡、干净复编和覆盖审查 |
| 交付 | 全文审查通过后导出最小候选包，接收方独立复编及复核 |

若稿件持续修订，中途只审增量与受影响的依赖。冻结时按统一版面核对页数，超过 120 页先分卷，独立检查卷间衔接再进入形式化。分页和母稿双审由提供方完成，本工具从审定稿开始。最终核查覆盖所承诺的整条证明链。

## 用示例跑一次

需要 Python 3.11 以上和已经安装的官方 Lean 4.35.0。示例只使用随 Lean 提供的库。确保终端的 `lean --version` 匹配，也可以通过环境变量 `LEAN` 指定原生可执行文件的完整路径。离线时直接指定原生程序，避免工具链管理器尝试安装新版本。

在本目录运行以下命令。示例选择自然数翻倍的两个引理和一个定理。每次初始化都使用新的项目目录。

```sh
python3 -B formal.py demo init
python3 -B formal.py demo queue
python3 -B formal.py demo check spec
```

第三步真实编译定义和所有目标类型，输出本模块的声明、公理和空白 `review` 对象。由独立审查者按 [审查表](REVIEW.md) 填写该对象，保存为项目外的 `spec-review.json`。保留生成的目标名和版本摘要。请单独保存对象本身，不要把外层结果一起写入。

```sh
python3 -B formal.py demo audit spec-review.json
python3 -B formal.py demo queue
python3 -B formal.py demo check Value --draft
python3 -B formal.py demo check Step
python3 -B formal.py demo check Base
```

`Step` 与 `Base` 可以并行编写。此时 `Value` 的虚线试编只说明在假定两条引理成立时能证明结论。各卡回执须逐份独立审查。下例中的 JSON 文件均由审查者根据对应的编译输出填写。

```sh
python3 -B formal.py demo audit step-review.json
python3 -B formal.py demo audit base-review.json
python3 -B formal.py demo check Value
python3 -B formal.py demo audit value-review.json
python3 -B formal.py demo check full
python3 -B formal.py demo audit full-review.json
python3 -B formal.py demo bundle candidate
cd candidate
lean Result.lean
```

若只做核心验证，完成 `Step` 后运行 `check core` 并独立审查。核心不覆盖全文，不能导出全文包。只想验证程序连通性时，直接运行下方的真实测试，测试回执仅存在于临时目录。

## 换成自己的论文

1. 复制示例到新目录，替换 `paper.md`、`Definitions.lean`、`plan.json` 及 `proofs/` 内的卡片。母稿须为同版审定稿。先做查新和前提复核，拟用外部材料的具体部分须在使用前独立审查。
2. 在 `authors` 登记所有作者和执行者的本地角色名。共享定义只写一次。每个 `cards` 元素对应一个精确主目标，包含唯一原文摘句 `anchor`、单行 Lean 命题 `type`、直接依赖 `uses` 和分组标签 `tags`。将非空性和边界见证设为 `witness` 卡，其余设为 `proof`。独立难点分开，相关的小辅助步骤写入同一卡。`core` 填核心卡号，自动纳入上游。全文包含全部卡，最终审查须逐项确认母稿没有遗漏。
3. 卡号以英文大写字母开头，只含英文字母和数字。每个 `proofs/<卡号>.lean` 仅写 `by` 后的策略。依赖卡 `A` 的结论以 `h_A` 使用。工具在 `Formal` 命名空间生成声明、精确类型检查及公理检查。禁止占位、新公理、原生判定、元编程、额外导入及注释。提交前消除所有警告。
4. `queue` 实时显示实线可领卡、虚线候选、依赖前沿与共享标签或共同依赖形成的超边。根据计划自动渲染卡面，优先显示能解锁较多后继的卡。只简化显示，不删正式依赖。按 `claim Step --by writer` 领取，虚线领取另加 `--draft`。持有人用 `release Step --by writer` 归还。合格审查自动释放该卡。领取记录跨中断保留，重启先运行 `queue`。同一工作目录的看板写入互斥，源码可按卡并行编辑。多台机器应指定唯一集成者维护看板。
5. 通过 `audit` 接收同版审查后才可沿实线前进。母稿、计划、定义或依赖锁改变后须重审规格。改动证明仅使该卡和依赖它的部分失去验收资格。每次组装都完整复编所选范围。工作记录仅保存在项目的 `.board.json`，定期私下备份全项目，切勿直接分享项目目录。

### 可选 Mathlib

只允许在 `imports` 中列出已安装的 `Mathlib` 或其子模块名。提供同目录 `lake-manifest.json`，其中所有包须锁定至完整 Git 提交。预先配置匹配的 `LEAN_PATH`，使用绝对路径。工具会绑定锁文件摘要，无法证明本地已安装库与锁文件一致。应在受信构建环境履行此项核验。交付时另行提供已审的公共依赖清单，导出包不附带库及原始锁文件。

## 验证与交付

```sh
python3 -B -m unittest discover -s tests -v
TEST_LEAN=1 python3 -B -m unittest discover -s tests -v
```

第一行只跑离线流程测试。第二行增加真实 Lean 编译、故意错误证明拦截、导出和重新编译验证。

`bundle` 只输出 `Result.lean`、`lean-toolchain` 和 `manifest.json`。公理上限为 `propext`、`Classical.choice` 和 `Quot.sound`。合格候选仍须人工检查声明名、定义、证明、许可及敏感信息，交付前应由独立环境重新编译。工具不会主动联网或上传任何文件。接收方可按[收件方独立复编](REVIEW.md#收件方独立复编)执行 `python3 -B formal.py candidate verify`。

**信任边界**　只运行已审源码和可信本地工具链。输入筛查不能替代操作系统沙箱。审查者身份与证据由团队确认，本地记录没有数字签名，角色名不能证明真实独立性。对外分享前确认有权分发自己的材料及所用依赖。
