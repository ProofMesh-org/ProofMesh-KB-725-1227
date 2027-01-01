# Wave64 · 奇偶障碍研究读本

**[在线阅读](https://hengbote.github.io/wave64-parity/)　·　[给 725 的一页说明](725/brief.md)　·　[18 页 PDF](docs/Wave64-Parity-725.pdf)　·　[完整档案](https://github.com/Hengbote/wave64-parity/releases/download/v2.0.0/Wave64-Parity-725-v2.zip)**

同一轮筛选留下了两种表示。$1000=443+557$ 的两端都是素数，$1000=437+563$ 中却有 $437=19\times 23$。如果只看筛后总数，还需要哪些信息才能分清这两类？

Wave64 是一套由多个 AI 分工推导、交叉复核的数学研究流程。这份读本从哥德巴赫问题 27305a 和六个相关上界出发，整理了筛法中关于**素因子个数奇偶性**的研究、失败路线与修订记录。

> **研究进度**　七个原始目标仍然开放。改权模型用来检验一组前提能推出什么。它们没有给出原始单位权命题的反例。历史稿含条件性结果与待核判断，尚未逐条通过外部同行评审或 Lean 验证。

## 从哪里开始

| 想核对的问题 | 建议先看 |
| --- | --- |
| 纯奇偶权与带标记权能通过同样的检验吗？ | [FC-p02](https://hengbote.github.io/wave64-parity/#r/FC-p02) 与 [FC-x01](https://hengbote.github.io/wave64-parity/#r/FC-x01)，对照系数、区间和误差条件 |
| 一张表通过旧检验后，换一组除数列还能识别它吗？ | [D000](https://hengbote.github.io/wave64-parity/#r/D000) 及 [U000 第 77 行](https://hengbote.github.io/wave64-parity/#w/W45507~77) 的补充检验 |
| 两层之差已经为零，平均值为什么还能低于基准？ | [交互算例](https://hengbote.github.io/wave64-parity/#demo/layers) 与 [U017](https://hengbote.github.io/wave64-parity/#r/U017) |
| 对 725 有什么用？ | [第五章](https://hengbote.github.io/wave64-parity/#chapter/5) 对照 S90、S94、S96、S99、S104，列出可用的检验和需要重做的估计 |

**一个适合先复核的问题**　把 FC-p02 和 FC-x01 放在同一套 D1 定义下，固定允许的系数、求和范围、误差和例外集，找出第一个能区分两种权的读数。欢迎在 [Issues](https://github.com/Hengbote/wave64-parity/issues) 里附上公式和原稿行号。

### 五章正文

[一　筛法的局限](notes/01.md)　·　[二　改权与反例](notes/02.md)　·　[三　识别改权](notes/03.md)　·　[四　真实计数](notes/04.md)　·　[五　接续研究](notes/05.md)

## 阅读和下载

| 版本 | 内容 |
| --- | --- |
| [在线读本](https://hengbote.github.io/wave64-parity/) | 五章正文、六个交互算例、4,695 条记录索引和 371 份内置全文 |
| [PDF · 1.4 MB](https://hengbote.github.io/wave64-parity/Wave64-Parity-725.pdf) | 18 页，针对 725 的讨论在第 14–16 页 |
| [轻量离线版 · 5.7 MB](https://github.com/Hengbote/wave64-parity/releases/download/v2.0.0/Wave64-Parity-Reader-v2.zip) | 解压后打开 `START.html`，也可直接看 PDF |
| [完整版 · 404 MB](https://github.com/Hengbote/wave64-parity/releases/download/v2.0.0/Wave64-Parity-725-v2.zip) | 读本、第一版 147 卷研究档案、程序文本、计算数据、失败路线和修订记录 |

需要全文检索时，解压完整版，打开 `Wave64-Parity/START.html`。在“附件”页选择 `attachments/Wave64-27305a-725-v1.zip`，内层 ZIP 保持压缩即可。附件在本机读取。

完整数据随 [v2.0.0 发布附件](https://github.com/Hengbote/wave64-parity/releases/tag/v2.0.0) 提供。GitHub 自动生成的 Source code 压缩包仅含仓库文件。[下载文件校验值](SHA256SUMS.txt)可供核对。

## 复算与引用

在仓库根目录使用 Python 3.11 或更新版本运行以下命令，只需要标准库。

```sh
python -I -B -X utf8 checks/verify_examples.py
```

[参考输出](checks/expected.txt)覆盖有限枚举、模型关系和参数算术。其余算术估计仍需独立验证。阅读历史结论时请同时查看[修订清单](https://hengbote.github.io/wave64-parity/#review)、[待核项](https://hengbote.github.io/wave64-parity/#pending)和[未解问题](https://hengbote.github.io/wave64-parity/#open)。O234 引用的一份秩证明未随档案保存。

建议引用格式为「Wave64，《奇偶障碍研究读本》，725 交流版 2.0，第二章，FC-p02，[W04455 第 90–105 行](https://hengbote.github.io/wave64-parity/#w/W04455~90-105)」。请保留结论所用条件和相关修订。

研究截至 2026 年 12 月 27 日。725 对照采用 2026 年 12 月 31 日核对的[公开材料固定版本](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/91939e56ccc254d8b09ced1001f10e0564ea635a)。本仓库是独立研究交流资料，未向 725 认领或提交题目。第三方资料保留各自的使用条件。公式排版使用 [KaTeX](docs/KaTeX-LICENSE.txt)。
