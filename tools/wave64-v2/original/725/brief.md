# 哪些奇偶改权能躲过已有的筛法检验？

Wave64 研究交流稿　·　研究截至 2026 年 12 月 27 日

我们在研究 27305a 和六个相关上界时反复碰到一个问题。即使给定一批相当精细的筛法读数，能不能分辨素数和半素数在同一个偶数的真实分拆中出现了多少次？

这套材料里有三组适合独立复核的对照。先打开[读本](https://hengbote.github.io/wave64-parity/)即可查到所引全文。

| 想核对什么 | 建议一起读 | 适用范围 |
| --- | --- | --- |
| 不同的改权会留下哪些痕迹 | [FC-p02](https://hengbote.github.io/wave64-parity/#r/FC-p02) 与 [FC-x01](https://hengbote.github.io/wave64-parity/#r/FC-x01) | 纯奇偶权和带标记权采用不同乘子。前者有密度一限制，七题数值另用 GRH 输入 |
| 一张表通过旧检验后还能否被发现 | [D005](https://hengbote.github.io/wave64-parity/#r/D005)、[D033](https://hengbote.github.io/wave64-parity/#r/D033)、[U000 第 77 行](https://hengbote.github.io/wave64-parity/#w/W45507~77) | 在原窗口中成立的改权结论，换用新的完整除数列和 AA 窗口后需要重新检查 |
| 消掉交替偏差后还会漏什么 | [R02](https://hengbote.github.io/wave64-parity/#r/R02)、[U013](https://hengbote.github.io/wave64-parity/#r/U013)、[U017](https://hengbote.github.io/wave64-parity/#r/U017) | 两层质量都为 0.7 时，差为零，离基准 1 却仍各差 0.3。这个例子只说明缺少什么信息 |

**最希望获得的复核**是把第一组的两种权放在同一套明确的系数选择、区间和误差要求下，逐条标记哪些测试能检出、哪些会漏掉、哪些尚无结论。请指出第一个必须加入新算术信息的公式。

这和 725 的[加权奇偶反例路线](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/kb/v3/routes/route-parity-weighted-countermodels.json)有直接交集。[第五章](https://hengbote.github.io/wave64-parity/#chapter/5) 另对照 S90、S94、S96、S99 和 S104，说明哪些检查可以借用、哪些估计需要重做。例如 S104 需要同一行中两类乘子的交叠下界，旧稿 K494 给出的是反射端含共现项的加权上界。

七项逐偶数目标的完整证明为 **0/7**。没有得到原始单位权的反证。材料包括 AI 协作研究、反方意见、修订和未决问题，尚未逐条接受外部同行评审或 Lean 核验。

引用时请注明 Wave64 读本版本、记录号、W 稿号、所用行段和条件。需要继续追查时，第一版完整档案收录在[完整版](https://github.com/Hengbote/wave64-parity/releases/download/v2.0.0/Wave64-Parity-725-v2.zip)的 attachments 目录中。
