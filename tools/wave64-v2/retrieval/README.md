# Wave64 2.0 离线检索器

只需 Python 3.9 或更高版本的标准库。本工具在本地读取资料，不联网，不写缓存，不执行资料内的命令、交接 JSON 或算例源码。检索结果用于定位作者的原话和适用条件。资料的七项逐偶单位权目标仍为 **0/7**。

## 快速使用

在 `tools/wave64-v2/retrieval/` 内运行。Windows 若使用 Python 启动器，可将 `python` 换成 `py -3`。在部分系统上命令为 `python3`。

```sh
python -I -B wave64.py verify
python -I -B wave64.py stats
python -I -B wave64.py 725 S104
python -I -B wave64.py read W07376~11-22 --plain
python -I -B wave64.py status K494
python -I -B wave64.py status O234
python -I -B wave64.py search 同一行 --scope text --limit 5
```

`-I` 隔离环境和用户模块，`-B` 禁止生成字节码文件。入口默认读取脚本所在目录的上级，要求该目录含 `core/`、`archive/`、`original/`、`index/`、`MANIFEST.json`、`SHA256SUMS.txt` 和根说明。也可只复制脚本，在别处用 `python -I -B wave64.py --root "/本地路径/wave64-v2" verify`。在打包前的工作区中，若上级没有 `index/`，脚本也可自动找到并列的 `source_review/deliver/wave64-v2/`。

默认输出 UTF-8 JSON，`--compact` 压成单行。除 `read --plain` 外，成功时读取 `result` 字段。查询失败写入标准错误，退出码为 1，命令行语法错误为 2。关键词没有结果时返回成功且 `total=0`。各子命令可加 `--help`。

## 从一个题号回到原文

1. `725` 列出五题，`725 104` 或 `725 S104` 仅列一题。取自作者第五章，对应 **2026-12-31** 公开题面。每项保留原章节、原行段、题目链接、关联记录、引文和警示。链接只输出文字，不请求网站。
2. `show K494` 读取原记录的状态、摘要、限制、补注及指向原稿的 `pointers`。记录的 `summary`、`limit`、`notes`、`links`、`extra` 分别对应原始字段 `b,l,n,k,x`。有缺稿补注时另给 `note`，例如 O234 所指的 `09-rank.md` 缺失。
3. `read W07376 --lines 11-22 --plain` 取出带原行号的原文。行号从 1 算起，首尾均计入。也可用 `read W07376:11`、`read W07376~11-22` 或 `read W07376` 读单行、区间或全文。空行也占一行。JSON 中的 `text` 是若干组 `[行号, 原文]`，可避免把 JSON 的转义反斜线当作公式原文。
4. `show W07376` 只查题名、路径、行数、版本和关联。W 号固定五位数字，记录号和 W 号允许 ASCII 大小写变化。`show W05312` 可查来源，`read W05312` 会明确提示本地没有正文。
5. 若需要引用，保留 Wave64、版本、记录号、W 号、原行段、条件与修订。作者和使用范围见上级 [说明](../README.md) 及 [引用信息](../original/CITATION.cff)。

| 725 编号 | 第五章原行号 | 章内记录号 |
|---|---|---|
| S90 | 9–21 | K493、U003、Q04 |
| S94 | 40 | F09、F13 |
| S96 | 41 | R02、U000 |
| S99 | 42 | O340、U017 |
| S104 | 22–36 | K494，另指 W07376 第 11–22、33–42 行 |

## 识别修订和关联

`status` 和 `show` 等效。返回的 `status` 沿用作者原记录。菜单可重叠，例如 O234 同时列在修订警示、待核和精选中。

- `menus` 是该记录直接所在的清单。`review`、`pending`、`withdraw`、`failed` 或带原始 `note` 的记录会提示复核。
- `records` 按 W 稿的来源索引、原记录的 `p` 和 `document` 建立直接联系。`labels` 保留原引文标签。`alerts` 只列整份 W 稿关联的需复核记录号。
- `linked_alerts` 来自 `k` 字段中明确出现的记录号，双向查一层。`comparisons` 为该层的 X 对照记录。`same_source_alerts` 列出引用同一 W 稿的其他记录提示。
- `overlapping_numeric_pointers` 仅计算纯数字单行或单区间与所选行段的交集。复合说明、原件标签和未给出行号的引文请查看完整 `labels`。同稿其他段的警示不自动套用到本段。空数组也不能证明已经排除勘误。

## 浏览和查词

```sh
python -I -B wave64.py index core
python -I -B wave64.py index review --offset 20 --limit 10
python -I -B wave64.py index original
python -I -B wave64.py search Liouville 乘法 --scope core
python -I -B wave64.py search 09-rank.md --scope records --menu pending
python -I -B wave64.py search S104 --scope notes
```

`index` 默认列出 `manuscripts` 的 371 个稿件条目，其中 `core` 43 篇、`archive` 320 篇，8 件外部题面或输入附件仅有索引。`sources` 列出 18,298 个来源，含上述 371 件。`records` 有 4,695 条。`original` 列出 13 件原件及其哈希、长度和来源。

菜单可选 `review` 97 条、`pending` 23 条、`withdraw` 35 条、`failed` 14 条、`goals` 7 条、`open` 11 条、`recent` 264 条和 `selected` 95 条。可用于 `index 菜单名` 或 `search 关键词 --menu 菜单名`。筛选菜单时只搜索对应记录和直接关联的 W 稿。

`search` 默认在以下四类资料中逐类查询，返回的命中总数按类别和行分别计数。同一个 W 号可能多次出现。

| 范围 | 匹配单位 |
|---|---|
| `records` | 单条记录，含摘要、限制、补注和原稿指针 |
| `sources` | 单个 W 号、题名、来源路径和记录号 |
| `text`，可限 `core` 或 `archive` | 已收录 W 稿的一行正文 |
| `notes` | 五章与作者 725 交接简报的一行，不能按菜单筛选 |

按字面查词，多个词须在同一匹配单位同时出现。仅忽略 ASCII 英文字母大小写，保留数学符号 Λ 和 λ 的区别。摘要会截短，精确引文请用 `read`。不索引 PDF 二进制内容、外部压缩包和脚本文本。目录和查询均默认取前 20 项，`--offset` 从 0 起，`--limit` 为正数，并返回完整命中数。

## 原件校验及复测

```sh
python -I -B wave64.py verify
python -I -B test_wave64.py -v
```

固定作者提交为 `add24562c39fb1b0d52249ee8c96efd513a73cb8`，题面 KB 提交为 `91939e56ccc254d8b09ced1001f10e0564ea635a`。启动时，工具按路径排序拼接四个资料目录内清单各行的 `路径<TAB>字节数<TAB>SHA256<LF>`，以 UTF-8 计算 SHA-256，比对脚本内固定值。每次读入索引或正文时另核字节数与哈希。

`verify` 对照 394 项 `MANIFEST.json` 和 395 项根 `SHA256SUMS.txt`，检查四个资料目录共 393 件的增删、哈希和字节数，核对 W 稿件实际行数、菜单、五题引文、作者发布校验表及 PDF。根说明另受根清单检查。检索器目录独立，未写入原件清单。作者发布清单列出的两个外部 ZIP 未收录，输出 `external_zip_not_checked`，仅核对其登记哈希，不声称校验 ZIP 字节。

固定值用于发现数据错配或意外改动，不能替代独立验证来源、作者许可或数学结论。复制和 Git 检出时应保持资料树字节不变，包括换行。工具拒绝受检路径中的链接、重解析点、非普通文件和目录跳转。负测用内存模拟缺件、篡改、哈希错误和路径异常，不写测试样本。测试也可带 `--root` 参数。
