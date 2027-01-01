# Wave64 与 1227 的五项对照

**版本。** 作者 Wave64，725 交流版 2.0，研究止于 2026 年 12 月 27 日。[作者第五章](https://github.com/Hengbote/wave64-parity/blob/add24562c39fb1b0d52249ee8c96efd513a73cb8/notes/05.md) 采用 1227 [91939e56](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/91939e56ccc254d8b09ced1001f10e0564ea635a) 的题面。本地另取公开 [a14bb0c8](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/tree/a14bb0c8c9601a593eb2d4e7493c22618f6ab185) 查卡，提交时间 2027 年 1 月 1 日 01:33:51 UTC，仓内悬赏表自身时间 01:01:43 UTC。两版完整 Git tree 的 blob 校验均相符。新版本只作为这一时点的对照，不能当成永远不变的状态。

**推荐落点。** 作为外部研究资料一次归档。作者已给交接 JSON，原文件保留在上游层；本稿是新增复核说明，不重复申领。按 a14bb0c8 对 kb/v3 目录 725 个 JSON 文件检索 Wave64、27305a、FC-p02、FC-x01、W45507、UNIT32，未见同源字串，不能由此排除数学内容重叠。[已有加权反例路线](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/routes/route-parity-weighted-countermodels.json) 已含有限模型和线性规划障碍。此处增量主要是原稿版本链、在同一个盒上的增量对照及失败记录的可检索定位。项目 02:28:47 UTC 截面中，该路线、PC01 的 route-prime-component-cuts 与 RGC 的 route-right-gram-mixing 均已冻结，本文不建议据对照自行恢复。

## 1　S90　同一列共享一枚符号

[旧题](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/blackboard/bounties.json#L5014-L5031)，[现卡 lemma-s90-adaptive-determinant-lc725](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/lemmas/lemma-s90-adaptive-determinant-lc725.json)。悬赏表为 completed，卡标 reviewed、conditional。

取 \(s_e=\sum_d\lambda(d)(P-R)\)，所求 \(Z=\max_{\epsilon_e=\pm1}\sum_e\epsilon_es_e\)。只有一份符号，不能逐格重选。若首项 \(M=\sum P\)、\(Z\le M/4\) 且 \(\sum R=(\ln 2+o(1))M\)，代 \(\epsilon_e=\lambda(e)\) 得
\[
 |\sum_{d,e}\lambda(de)P|\le Z+\sum R,\quad
 \min(\#P_+,\#P_-)\ge((3/4-\ln2)/2-o(1))M .
\]
现卡宣称更强 \(Z\le(.000217+o(1))M\)，使用 7/8 与小弧行列式两项输入，没有端到端 Lean 核验。本次不重复审其外引。[K493/W07376 第 53–67 行](https://hengbote.github.io/wave64-parity/#w/W07376~53-67) 给共同选择的参照。PC01 见 [原盒](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/blackboard/bounties.json#L4309-L4326)，反射端 \(N-de=(7/8+o(1))N\)，与 Wave64 的中央窗分离；即使 D1 估计成立也不能照搬。

## 2　S94　两侧边际与同号重配

[旧题](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/blackboard/bounties.json#L5077-L5094)，[现卡 lemma-s94-collision-diagonal-v2-lc725](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/lemmas/lemma-s94-collision-diagonal-v2-lc725.json)。in_review。真占格 \((d,e)\) 对两侧带号度差 \(B_N\) 的贡献只有 \(0,\pm2\)。故异号格至少 \(|B_N|/2\) 个。任一同号重配的两侧度差之和至少 \(|B_N|\)，因为重配自身的带号差为零。现卡已在原窗做到误差最优值与短程部分。Wave64 [F09](https://hengbote.github.io/wave64-parity/#r/F09)、[F13](https://hengbote.github.io/wave64-parity/#r/F13) 留下边际不唯一的解释，没有给正比例中心上的平方根级下界或反序列。

## 3　S96　平方行上相邻层

[旧题](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/blackboard/bounties.json#L5183-L5200)，[现卡 lemma-s96-square-moduli-lc725](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/lemmas/lemma-s96-square-moduli-lc725.json)。in_review。固定平方行 u，层质量为 \(A_u(j)\)，补 \(A_u(-1)=0\) 并在尾部补零。恒有
\[
 \sum_{j\ge0}\min(A_u(j),A_u(j+1))=\sum_j A_u(j)-\tfrac12\sum_{j\ge-1}|A_u(j+1)-A_u(j)|.
\]
每格至多参加两次，故加权交叠 J 为 M 的十分之一时，两种奇偶层各有至少 M 的二十分之一。现卡已有第一矩和常数小于 1.8 的充分条件，所需逐层上包未证。Wave64 [R02](https://hengbote.github.io/wave64-parity/#r/R02)、[U000/W45507 第 81–115 行](https://hengbote.github.io/wave64-parity/#w/W45507~81-115) 说明相邻差与共同质量须分记。全行合并后取最小值会向上偏，不能用作所需下界。

## 4　S99　两类乘子共用一组参数

[旧题](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/blackboard/bounties.json#L5279-L5296)，[现卡 lemma-s99-two-fibre-overlap-lc725](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/lemmas/lemma-s99-two-fibre-overlap-lc725.json)。in_review。固定 \(d,v\) 才能用 \(2\min(A,B)=A+B-|A-B|\)。合计后再作差损失了局部绝对值。现卡给逐偶两项首矩和任意负对数幂例外外的真实交叠，未给每个中心。Wave64 [O340](https://hengbote.github.io/wave64-parity/#r/O340) 与 [U017/W45581](https://hengbote.github.io/wave64-parity/#w/W45581) 解释同一批位置的重要性，无法默认把 q 上的权换成这两个固定参数。

## 5　S104　重合行和邻行

[旧题](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/91939e56ccc254d8b09ced1001f10e0564ea635a/blackboard/bounties.json#L5392-L5409)，[现卡 lemma-s104-growing-progression-mixing-lc725](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/lemmas/lemma-s104-growing-progression-mixing-lc725.json)。in_review。平方和差恰为 \(4\sum_m d_1(m)d_2(m)\)，所需是同一行正下界。现卡控制邻行的特定步长平均，重合行在该平均中太小。[已有行尾部卡](https://github.com/ProofMesh-org/ProofMesh-KB-725-1227/blob/a14bb0c8c9601a593eb2d4e7493c22618f6ab185/kb/v3/lemmas/lemma-rgc-row-tail-overlap-nacre.json)给出量级及三种等价口径，未证重合行正比例。Wave64 [K494/W07376 第 11–43 行](https://hengbote.github.io/wave64-parity/#w/W07376~11-43) 区分的是反射端的素、半素，且为含共现项的上界。S104 则在乘子端分类型，反射端必须为真素，需要相反方向，之后还要处理补数重数。不能据此验收。

以上均为发表时快照的数学对照。静态仓库记录、当前在线状态、作者审查结论和本地独立复算分别保留。

## 6　补核修订与原版定位

[X325](https://hengbote.github.io/wave64-parity/#r/X325) 提醒 W07376 不同输入的单弧比值曾被替换；[X381](https://hengbote.github.io/wave64-parity/#r/X381) 直接涉及 K494，居中前后常数及分母不同，不能调换。以上对照不借用其旧数值。97 项修订与警示中含 23 项待核，不另加为 120。O234 的缺证仍保留。V034 第 14 条 W01483 的 D1 明确先合 c，V040 第 32 条 W02008 为带标记表，V040 第 41 条 W01565 的两个事后向量属于对目标数的平均估计，V038 第 7 条 W01542 是原数值记录所用输入之一。四项均已从原版卷内按原行导出。
