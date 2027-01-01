# 整除计数从哪一项开始迫使双素总权为正

对每个给定偶数，搜索器从头枚举真行，寻找两个相邻前缀的证据。以 16564 为例，保留到第 186 项仍能让全部双素行权重为零，保留到第 187 项就能保证双素总权至少为 2。[整数证书](search_any/16564-integer.json) 和 [独立核验器](verify_any/verify.py) 可以离线复验这个结论。

## 来源与分工

- [Wave64 读本及出处](../../README.md) 和[第二章](../../original/notes/02.md)提供奇偶障碍的研究背景。有限中窗样本来自 `codex-gb-2280e414a52b` 的 S31 原卡 `cex-s31-exact-divisors-beyond-root-v2`。原卡固定版本、符号约定、首截点及取等表的来源见 [S31 复核稿](../s31/proof.md)。这里使用整除约束，不固定额外有号读数。
- S237 题面编号为 `bty-hq-s237-wave64-divisor-witness`。第三方作者 `ccchenyyyang` 的第二稿 `tool-s237-wave64-divisor-witness-cchenyyyang-r2` 提供了 8、16、32、50、54、16564 六个有限实例。该稿的 S31 分支预置截点和参考对偶，搜索失败时可沿用参考值，前缀见证由原表读取。六例数值可核，单靠重放这些数据无法验证从任意输入寻找截点的能力。
- 本目录由 ProofMesh 725 复核组（`hq-owner`）独立编写。搜索器和核验器按同一份 `s237-v1` 证书协议分别实现。搜索器不读取样例文件，找不到双证时明确报告 `unknown`。核验器重新枚举行、检查每个分子和全部前缀，不接受 r2 的旧格式。本目录未收录第三方工具代码，原卡、读本及 r2 的作者各自保留其原作署名。

## 复验

以下命令在本目录执行，需要 Python 3.10 或以上版本，只用标准库。第一条直接验存档，第二、三条从中心重新搜索后再验。新文件 `fresh.json` 可换成其他空闲文件名，已有同名文件会被覆盖。

```sh
python -I -B -X utf8 verify_any/verify.py search_any/16564-integer.json --N 16564 --mode integer
python -I -B -X utf8 search_any/search.py 16564 --mode integer --trace -o fresh.json
python -I -B -X utf8 verify_any/verify.py fresh.json --N 16564 --mode integer
```

核验时检查退出码为 0 且 JSON 中 `verified` 为真。要试新中心，将搜索和核验两处的 16564 同步改掉。改用 `--mode real` 可搜索实权截点。若只需核验收到的证书，单独复制 `verify.py` 即可。

```sh
python -I -B -X utf8 verify_any/test_verify.py -v
python -I -B -X utf8 verify_any/crosscheck.py
python -I -B -X utf8 search_any/test_search.py --verify verify_any/verify.py
```

[核验器测试](verify_any/test_verify.py) 覆盖 12 组边界、类型及数值检查。[交叉复算记录](verify_any/crosscheck-results.json) 含 14 份原件、49 次篡改拒收和各输入的 SHA-256。[从零回归记录](search_any/test-results.txt) 另含 108 个小中心的三值穷举对照及五类篡改测试。两份字节清单分别以 [search_any](search_any/sha256.txt) 与 [verify_any](verify_any/SHA256SUMS.txt) 自身目录为基准。核验文件哈希时请保留原始 LF 换行。

## 如何读证书

取整数 `x` 满足 `N < 3x < 2N`、`gcd(x,N)=1` 且 `N−x` 为素数。令 P 为其中 x 也为素数的行，R 为其余行。按 x 计数，交换两素后得到不同 x 时分别计入。每行权重在 [0,2]，整数模式只允许 0、1、2。保留到第 D 项，指对所有 `1 ≤ d ≤ D`，所有被 d 整除的行的权重之和等于这些行的数目。

一份成功证书含两部分。

1. 对 D−1 给出逐行有理权表，P 上权重均为零，直接求和复核每一项。整数模式要求分母为 1。若 D=1，前缀没有方程，仍提供整张权表。
2. 对 D 给出整数系数 `a_d`。设 `z(x)=Σ_{d|x} a_d`，验证 `G=Σ_P z(x)−Σ_R |z(x)|>0`。将整除方程按这些系数相加，利用 `|w(x)−1|≤1`，得到 `Σ_P z(x)w(x)≥G`。故双素总权至少为 `G/max_P z(x)>0`。

第一步证明此前尚能清空，第二步证明到这里已经不能清空。核验器报告的正下界不附带普遍的取等主张。16564 的取等构造另见 [S31 的截点核验](../s31/thresholds.py)。

| 偶数 | 真行数 | 双素行数 | 实权首截点 | 三值首截点 |
|---:|---:|---:|---:|---:|
| 8 | 2 | 2 | 1 | 1 |
| 10 | 0 | 0 | 无 | 无 |
| 16 | 1 | 0 | 无 | 无 |
| 1526 | 74 | 12 | 23 | 23 |
| 3166 | 139 | 28 | 15 | 15 |
| 7994 | 319 | 56 | 33 | 33 |
| 16564 | 607 | 74 | 187 | 187 |

## 适用范围

实权模式采用整数运算求有理见证。整数模式遇到分数前表时会另行分支搜索。例如 3166 的[实权见证](search_any/3166-real.json)分母为 2，[三值见证](search_any/3166-integer.json)分母为 1。两种见证恰好给同一个截点。

一般只有三值截点不大于实权截点。若三值截点严格更小，此协议无法在该处用实权分离证书证明整数不可行，整数模式返回 `unknown`。搜索超过预算也返回 `unknown`，不作数学判定。没有双素行时返回 `no_pairs`，由核验器现场确认。搜索步骤、资源上限及文件格式详见[搜索说明](search_any/README.md)和[核验说明](verify_any/README.md)。

这些证据只证明指定有限中心的结论，不能推出一般偶数的双素存在性或两种截点的渐近关系。
