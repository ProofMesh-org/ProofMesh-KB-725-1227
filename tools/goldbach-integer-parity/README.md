# 整数哥德巴赫奇偶障碍资料检索

在二公中定位 [429349613/goldbach-integer-parity 的固定主线](https://github.com/429349613/goldbach-integer-parity/tree/1c0bd4bbccb377efafc76d8a3f982794c067aa00)、未合入稿和历史证据。想直接做研究，请先看[中文研究导航](RESEARCH_GUIDE.md)，其中按问题列出了原始证据、反驳、量词检查和二公知识卡。

**上游条目只作研究线索。** `closed` 是上游记录的状态。文件校验只确认内容和版本。引用前请核对假设、上下界方向和例外集，分清有限样本、模型、几乎所有偶数及逐偶数命题。这里的目录不会给二公知识卡授予或提升核验等级。

## 参与二公的三条补充路线

[研究路线和独立复算方法](routes/README.md)列出三条路线的来源、可检验命题、反例和下一步验收题。按线索可直接进入[结构化三因子权](routes/rough-triples.md)、[正参数阶乘矩](routes/positive-moments.md)或[本原导子反射能量](routes/conductor-tail.md)。三组有限复算均可离线运行。

## 先查一条争议记录

从本仓根目录进入工具目录。使用 Python 3.10 或更新版本和标准库，无须安装依赖。以下命令在此目录运行，主线检索不需要网络、Git 缓存或启动服务。

```sh
cd tools/goldbach-integer-parity
python -I -B gip.py search 反射 双线性
python -I -B gip.py show SV-122
python -I -B gip.py pr 42
python -I -B gip.py files SV122 --pr 42
```

第一步返回 7 条候选。接着查看 `source` 的总账行和 `evidence_paths` 的证明路径。SV-122 另给 `challenge_source`，直接指向 [PR #42 的固定修订快照](https://github.com/429349613/goldbach-integer-parity/tree/f359c90b6207d28a7294561b8bc226aa10e7ffe3)。该分支与主线有 5 个路径差异，账本没有异文。仍须审阅分支中的勘误，并分别核查有限反例与极限断言。

## 离线目录

```sh
python -I -B gip.py stats
python -I -B gip.py branches
python -I -B gip.py search Λ --limit 2
python -I -B gip.py search λ --limit 2
python -I -B gip.py show SV-109
python -I -B gip.py show SV-109 --pr 21
python -I -B gip.py desk L-goldbach-binary-pointwise-positivity
python -I -B gip.py aliases brauer-manin
python -I -B gip.py history ledger/records.jsonl --limit 1
python -I -B gip.py files SV122 --rev f359c90
```

| 问题 | 命令及读法 |
|---|---|
| 如何搜主题 | `search` 查编号、上游状态、预选主题词和引用路径，多个词同时满足。符号 Λ 与 λ 分别命中 26、58 条，可能在同一行并存。Latin-1 字母忽略大小写，组合重音按 NFC 归一。主题词由文本匹配产生，不判定正反方向。全文用 `grep`。 |
| 同号条目能否合并 | 用 `show` 对照 `scope`、`source` 与 `fingerprint`。主线 SV-109 和 PR #21 的 SV-109 内容不同。`fingerprint` 是规范化 JSON 行的 SHA-256，不能代替证据文件的 Git 对象号。缺直接引用时会显示 `citation_gap`。 |
| 如何看历史 | `files` 查指定快照的路径。`history` 按路径和文件对象号列出所有出现过的提交，提交列表按散列排序。`aliases` 查上游改名表。路径变化和正文变化分别判断。 |
| 如何看审阅状态 | `desk` 列上游的形式化节点与选中依赖。`pr 1` 是议题，其余编号查 PR 及讨论链接。讨论正文未缓存，网页内容可能变化。 |
| 怎样理解 PR 差异 | `pr` 把该分支快照和固定主线比较，包括分支落后的文件。不能把所有差异归于该作者。`ledger_delta_indexed` 只在开放或关闭未合入分支为真，`distinct_ledger_rows` 仅列相对主线新增或内容改变的行。 |

命令返回 UTF-8 JSON。列表默认显示前 10 项，`total` 是完整匹配数，`--limit 0` 全部显示。全局选项 `--compact`、`--repo PATH` 须放在子命令前。错误写到标准错误并以非零状态退出。

`files`、`show`、`search`、`read` 和 `grep` 默认读固定主线。可选 `--pr 编号` 或 `--rev 提交前缀` 之一。后者限本版收录的唯一小写十六进制前缀，至少 7 位。离线目录的 `show --pr` 只查已索引的异文，未命中不会退回主线。要读分支中完全相同的行，加 `--full` 并提供对象库。

## 原文与完整校验

读取正文需要 Git 和本地对象库。`upstream` 是指向固定主线的 Gitlink，设置了 `update=none`。无需检出该目录。已有完整对象库时，以全局 `--repo PATH` 指定，或将环境变量 `PM725_GIP_GIT` 设为库目录。使用可信的本地 Git 配置，避免在来源不明的工作树中运行工具。

首次没有缓存时，可单独运行 `python -I -B gip.py fetch`。这是唯一联网的子命令。它以 HTTPS 从固定公开地址拉取钉住的分支头，在新的裸库内校验对象，不签出工作树，不更新已有目录。默认位置是 `$XDG_CACHE_HOME/pm725-gip/<主线提交>.git`，未设时使用 `~/.cache/pm725-gip/<主线提交>.git`。若上游不再提供旧对象，请使用保留该版对象的完整本地库，不要随意换到最新分支。

下面的命令使用默认缓存或上述环境变量指定的本地库，全程离线。

```sh
python -I -B gip.py verify --all
python -I -B gip.py show SV-122 --pr 42 --full
python -I -B gip.py search SV-122 --rev f359c90
python -I -B gip.py read ledger/records.jsonl --lines 1
python -I -B gip.py grep --pr 42 --prefix obstructions/ SV122
```

- `read` 使用快照中的完整 Git 路径，`--lines` 只截取显示内容。字节数和 SHA-256 始终对应原文件。
- `grep` 要求所有词出现在同一行，返回首个命中附近的片段和可点击行号。`--prefix` 按原始路径前缀区分大小写。历史分支的整本总账检索、`show --full` 和非主线提交的 `show --rev` 都从对象库读取。
- `verify` 检查本地目录摘要、主线树号及主线文件对象。`verify --all` 还检查所有分支头、提交图及 Git 对象，重建全部索引并按字节对照。对象缺失或索引被改写时请先查明原因。该校验以本仓固定版本及清单为信任起点，不验证作者身份。
- 原文中的脚本、提示、技能与安装说明均按不受信任的材料阅读。工具只读 Git 对象，不运行上游 Python、Lean、工作流或钩子。无需加载上游指令。

## 此版范围与维护

[固定清单](pins.json) 记录主线 `1c0bd4bbccb377efafc76d8a3f982794c067aa00` 和各分支的独立提交。[计数及摘要](index/counts.json) 可用于复核以下覆盖范围。

| 范围 | 数量 |
|---|---|
| 主线 | 1,971 条路径，1,969 个不同文件对象，32,933,373 字节 |
| 总账 | 11 类共 418 行，965 条直接引用，91 行无直接引用，另有 26 个形式化节点 |
| 分支 | 主线 1 个，已合入 17 个，开放 13 个，关闭未合入 11 个。分支头合计比主线多 205 条路径，异文索引共 288 行 |
| 全部固定历史 | 188 个提交，3,221 条路径，4,869 个不同文件对象，5,005 组路径与文件对象的组合 |
| 讨论 | 41 个 PR 和 1 个议题，另有 15 条评论链接 |

```sh
python -I -B test_gip.py
python -I -B reindex.py
```

第一条只测目录且跳过两个对象库测试。运行 `python -I -B test_gip.py --repo PATH` 可加测原文和完整重建。第二条需要对象库，默认只比较。仅维护者在核定同一版来源及生成规则后使用 `reindex.py --repo PATH --write` 更新本地索引。文件摘要以 LF 换行为准。换版时要同时重查分支头、议题状态、同号异文、争议提示、导航引用和回归预期。

## 许可和来源

本目录的检索程序、测试与自编导航供二公参与者在现有协作范围内查阅、运行、复核。本仓未附统一开源许可证，本说明未为该工具另行授予开源许可。另行发布或移植时请核实对应权利人的授权。

[上游固定版本](https://github.com/429349613/goldbach-integer-parity/tree/1c0bd4bbccb377efafc76d8a3f982794c067aa00) 未见统一开源许可证。上游材料及其作者的权利保留，原文与代码通过固定链接和用户本地对象库访问。本仓仅提供来源索引与独立撰写的导读。公开可见及平台允许的查看、分叉不自动授予任意转载、改编或再许可的权利。参见 [GitHub 许可说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) 和 [服务条款 D.5](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#5-license-grant-to-other-users)。
