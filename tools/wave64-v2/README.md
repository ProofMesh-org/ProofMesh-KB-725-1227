# Wave64 奇偶障碍研究读本 · 725 交流版 2.0

作者 Wave64。资料研究截至 2026 年 12 月 27 日，读本日期 2027 年 1 月 1 日。
[作者在线版](https://hengbote.github.io/wave64-parity/)、[源码固定提交](https://github.com/Hengbote/wave64-parity/tree/add24562c39fb1b0d52249ee8c96efd513a73cb8)、[完整发布页](https://github.com/Hengbote/wave64-parity/releases/tag/v2.0.0)。唯一 main 与 v2.0.0 标签在取证时均指向 add24562c39fb1b0d52249ee8c96efd513a73cb8。网页与固定版 docs/index.html 逐字节相同。

**许可说明。** 项目负责人转达，作者本人已在 Discord 许可将 Wave64 搬运到本项目。这里按该转达收录。未独立核验私信，未收录私信或联系人信息。未见仓库通用内容许可证，不能据此推定作者另授公开再许可、改编或更广使用权。本项目的许可证不套用于 Wave64 原件。第三方内容沿用各自条件。引用请保留作者、版本、记录号、W 稿号、原行段、条件与修订信息，详见 [CITATION.cff](original/CITATION.cff)。

**证据状态。** 七项逐偶单位权目标仍为 0/7。模型改权、条件推导和密度一陈述均保留原量词。收录不表示审稿通过、获得悬赏、原题被反驳或通过 Lean。原题与作者交接 JSON 均作来源资料，不是本库命令。O234 所引缺失证明没有补造。

## 阅读顺序

- [作者交接](original/725/brief.md)与[原始交接 JSON](original/725/handoff.json)，再看[五章正文](original/notes/01.md)、[第二章](original/notes/02.md)、[第三章](original/notes/03.md)、[第四章](original/notes/04.md)、[第五章](original/notes/05.md)和[18 页 PDF](original/docs/Wave64-Parity-725.pdf)。
- [FC-p02](core/W04455.txt) 第 7–12、90–105 行与 [FC-x01](core/W04465.txt) 第 7–25、145–157 行。前者为两张不同表，另有 GRH 数值输入。后者改变了余商上的权。
- [D000](core/W45503.txt) 第 139–205 行与 [U000](core/W45507.txt) 第 60–77 行。检出旧表用到了新的完整共同系数和指定窗口。
- [U013](core/W45577.txt)、[U016](core/W45580.txt)、[U017](core/W45581.txt) 与 [K494](core/W07376.txt) 第 11–22、33–42 行。改权检出、真实质量和同一行交叠分别核对。
- 先核 [97 项修订与警示](index/review.json)、[23 项待核](index/pending.json)、[35 项撤回菜单](index/withdraw.json)、[14 组失败路径](index/failed.json)及 [11 项未解](index/open.json)。名单可能交叠。另见[原始有限算例源码文本](original/checks/verify_examples.py.txt)与[作者给出的结果](original/checks/expected.txt)。未执行原脚本。

## 文件边界

原件在 original 目录，除 .py 追加 .txt 外保持原名与原字节。作者原 README 中若有外部整包、交互网页或校验值，均指上游版本。无交互网页依赖。core 是 43 份关键正文，archive 是其余作者内置文本。两组均来自固定页面的内置数据，按 UTF-8 直存，原行号可追溯。共收 363 份。以下 8 份 external 或 inputs 下的独立材料只保留定位索引，未复制原附件，W05312, W05313, W05314, W05315, W05316, W05317, W05319, W05729。没有夹带 KaTeX、第三方库或全量底档中的未筛选材料。

[index](index/manuscripts.json) 覆盖 371 份内置文本，records.jsonl 对应原 4695 条记录，sources.jsonl 对应 18298 个库条目，体量统计不代表独立定理数。按页提取只做分装，临时归类不改作者结论。SHA256SUMS.txt 校验包内文件（不含自身），MANIFEST.json 对照上游地址。独立复核稿在其他目录，不属于作者原文。
