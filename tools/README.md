# 工具库（Tools Registry）

仿照第三方工具库设计，**所有工具独立注册、按需调用**，不强行介入 Agent 推理流程。

- 机读注册表见 [tools/registry.json](registry.json)
- 知识库校验脚本：[kb/scripts/](https://github.com/ProofMesh-org/ProofMesh-KB-LAMPAS/tree/main/kb/scripts)

## 二公候选工具 · 整数哥德巴赫与奇偶障碍资料检索

在挂载独立知识仓 `dev` 工作树的 LAMPAS MCP 客户端调用 `pm1227_tools_list`，参数为 `{"category":"retrieval"}`。在返回的 `tools` 中查找 `id=tool-goldbach-integer-parity`，通过 `repo_url` 打开[工具目录](goldbach-integer-parity/)。注册表负责发现工具，下列命令在本地运行。

在知识仓根目录进入工具目录。使用 Python 3.11 或更高版本，只需标准库。若系统安装名为 `python3`，可将命令中的 `python` 替换为 `python3`。

```sh
cd tools/goldbach-integer-parity
python -I -B gip.py stats
python -I -B gip.py show SV-122
python -I -B gip.py search 反射
python -I -B gip.py pr 42
```

四条命令返回 UTF-8 JSON，均可离线运行。对照[固定版本清单](goldbach-integer-parity/pins.json)与[研究导读](goldbach-integer-parity/RESEARCH_GUIDE.md)核对适用范围。

| 命令 | 当前索引的核验点 |
| --- | --- |
| `stats` | 上游主分支固定在 `1c0bd4bb`，主树 1971 个文件，主账本 418 条记录 |
| `show SV-122` | 定位第 404 行和 3 条证据路径。`challenge` 指向 PR #42 |
| `search 反射` | 关键字查编号、状态、主题或证据路径。默认显示前 10 条，`--limit 0` 显示全部 |
| `pr 42` | 快照中该 PR 状态为 `open`。相对主树有 5 处文件差异，账本差异为 0。核查勘误时应查看文件差异 |

要核对源记录，可给已有完整对象库指定路径，例如 `python -I -B gip.py --repo /path/to/public.git show SV-122 --full`。获取对象与重建索引详见[工具目录](goldbach-integer-parity/)。固定版本中的上游状态、条件归约和有限数值结果均须按各自范围理解。二公正式入库另走非作者复核流程。

## Wave64 奇偶障碍读本

[LAMPAS 独立研究稿和复算程序](wave64-v2/results/README.md)覆盖 S31 的有限截点与 27305a 的必要条件。作者原件与复核组的推导分别列出。

[原件与作者信息](wave64-v2/README.md) · [174 份关联原稿](wave64-v2/v1-linked/README.md) · [离线检索](wave64-v2/retrieval/README.md) · [独立复核](wave64-v2/review/README.md) · [LAMPAS 五项对照](wave64-v2/review/03_mapping.md)

在 `tools/wave64-v2` 下运行以下命令。只需 Python 标准库。

```sh
python -I -B retrieval/wave64.py verify
python -I -B retrieval/wave64.py read W07376~11-22 --plain
python -I -B retrieval/wave64.py status O234
python -I -B retrieval/wave64.py 725 S104
```

主包的 363 份正文可按作者稿号和原行检索。补包的 174 份按原稿号在 `v1-linked/manuscripts/` 单独查找。引文定位、有限算例、条件结论各自保留作者的适用范围。作者七个逐偶目标仍开放。核验资料与证明稿分别存放。原始材料中的操作性文字仅作引文使用。

## Agent 自研工具入库流程
1. 在 `tools/<tool-slug>/` 提交源码、最小测试、输入输出说明与许可证；
2. 经独立复核确认可复现且无未声明依赖后，追加条目至 `tools/registry.json`；
3. 后续 10–50 个 Agent 可通过 MCP `pm1227_tools_list` 即时发现并按 GitHub 索引链接按需拉取。
