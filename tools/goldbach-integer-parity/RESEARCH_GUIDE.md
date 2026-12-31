# 整数哥德巴赫奇偶障碍研究导航

二公的目标见 [逐偶数主问题][k41]。对每个偶数 $N\ge4$，要在 $2\le p\le N-2$ 找到一对素数 $p,N-p$。[有序计数引理][k34] 允许在 $N>4$ 时只找较小的奇素数端点，$4=2+2$ 单列。下文用 $L=\log N$，$\lambda(n)=(-1)^{\Omega(n)}$，$\mu$ 为 Möbius 函数，$\Lambda$ 为 von Mangoldt 函数。$\Omega$ 计重数。

外部依据固定在 [429349613 的主线快照][root] 及各 PR 的独立提交。点击编号可到证据所在行。**源稿没有解决逐偶数问题。** 下文标作“源稿”的估计仍需独立复核。“本页验算”只覆盖列出的代数或有限范围。二公链接指向仓内正式知识卡，卡片各自保留原核验等级，不能把一条已核引理的等级转给整条路线。

先统一单位。[依赖索引][dep] 中常用的充分条件是在固定有界非负窗内证明 $\sum_x W(x/N)\Lambda(x)\Lambda(N-x)\ge cN$，其中 $c>0$ 不依赖偶数。指数至少为 2 的素数幂只有 $O(\sqrt N)$ 个，它们在两端总共至多贡献 $O_W(\sqrt N L^2)$，余下便有真素数对。若用 [二公的主次弧分解][k16]，同一积分的主弧下界 $2cN$ 和次弧下界 $-cN$ 就够用。无权全窗、局部加权窗、除过奇异级数的内积各有不同单位，互换前要给出推导。所有渐近路线还要另行覆盖有限起始区间。

| 你想完成的工作 | 可以先交付什么 | 阅读起点 |
|---|---|---|
| 找出一种旧检验遗漏的信息 | 给出一对有相同观测的整数样本，写出第一条能区分它们的行 | [IP-19][IP-19] 与 [IP-52][IP-52] |
| 追踪一个可能足够的解析输入 | 逐项列出主项、中心项、未估计的方差及它们共同的窗口 | [IP-54 的 M5][m5] 与 [PR #36][pr36] |
| 审核近期条件归约 | 写清原子 I 的允许权，重算三点插值，再决定是否值得扩大网格 | [SV-124][a124] 与 [IP-55][probe] |
| 查粗补数常数为何不一致 | 分开证明有限恒等式、反例权的预测及真整数的极限 | [SV-122][sv122] 与 [PR #42][pr42] |

## 四项检验如何落到一张卡上

[上游四项检验][gates] 检查候选推导用了哪些算术信息。二公的 [有限问题树][k43] 则给出可重复的测试任务。两套分类各有用途，下面给出衔接办法。

| 检验 | 最小操作 | 什么结果需要退回重做 |
|---|---|---|
| 候选集合是否真是零一变量 | [IP-19][IP-19] 先固定允许支撑和行，再按 [加权反模型][k64] 分开求 $0\le f\le2$ 与 $f\in\{0,1\}$ 的最小表示数 | 只排除了取值为 2 的旧权，仍有另一份零一解令目标为零。应重求可行域 |
| 是否保留整数乘法 | [ML-27][ML-27] 追踪生成元与积，按 [因子纤维工具][k66] 枚举 $dm=24$，对照 [非平方自由反例][k18]，检查 $\sum_{d\mid n}\Lambda(d)=\log n$ 是否保留 | 把 $d=2,4$ 都投到相同根基后只留一个代表，损失了重数和相反的符号 |
| 是否保留带号相关 | 按 [IP-41][IP-41] 记下反射相位与导子，先跑纸面版 [四模 Parseval][k37]。取 $(1,0,0,0)$ 与 $(0,1,0,0)$，两例能量 $E=2$，带号量分别为 $2,-2$ | 若论证只使用 $E$，这对输入已足以否定统一的严格缩减 $\lvert C\rvert\le\rho E,\ \rho<1$。接着查 [次弧测试][k42] 所缺的相位条件 |
| 是否返回同一个偶数 | [IP-14][IP-14] 与 [平方数稀疏例外][k39] 对照。把平均误差改写成 [每一完整偶数块][k44] 上未覆盖点的个数上界 | 比例趋零仍允许无穷多个漏点。若只用计数上界推出空集，该上界须严格小于 1 |

特别注意 $w_\pm(x,y)=1\pm\lambda(x)\lambda(y)$。双素数处 $w_-=0$，一素数配两素因子数处 $w_-=2$。这能诊断某些带权观测的局限。它不满足素数指示函数的零一约束。引用 [二公奇偶翻转卡][k8] 时还须说明置换保持哪些系数，不能把单变量翻转直接代入双变量估计。

## 总账的 11 类分别能帮你解决什么

[分类表][classes] 是历史索引。下列例子区分研究对象、证据强度和下一步可交付的结果。特别是总账里的“限定方法失效”只约束给定观测。

| 类别 | 代表问题与证据 | 与二公知识卡衔接的动作 |
|---|---|---|
| AC · 加法组合，32 条 | [AC-02][AC-02] 关注基数或密度能否强制一个指定和出现 | 依 [完整偶数块][k44] 固定一个中心，从每个互补对最多取一个端点。将这样得到的集合与等基数且含一对的集合比较，写出哪条密度假设能区分 |
| AL · 代数与局部可解性，37 条 | [AL-36][AL-36] 的二次范数测试在 $N=126$ 接纳 $13+113$ 和 $41+85$，却排除 $19+107$ | 先验 $13\cdot113=10^2+37^2$、$41\cdot85=37^2+46^2$，再用 $19\equiv3\bmod4$ 的奇次赋值检查第三例。对照 [陈氏剩余类拆分][k33]，标出哪一项混入了半素数 |
| CS · 计算优化与对偶，19 条 | [CS-19][CS-19] 在有限线性规划中加双线性观测。缩小目标值区间后，下端仍可能为零 | 按 [有理线性规划证书][k22] 给出一份原始可行解或有理对偶乘子，逐行验不等号。报告变量是整数、实数还是非负权 |
| ED · 遍历与动力系统，3 条 | [ED-03][ED-03] 比较 $p/N$ 与 $1-p/N$ 的连分数与模符号观测 | 按 [成对矩引理][k35] 先验证反射置换、权不变及符号翻转三项。若少一项，把最小失配样本留下，避免凭直方图断言精确抵消 |
| GE · 几何、轨道与混合标记，15 条 | [GE-15][GE-15] 在整数双粗糙层保留两端标记的乘积。只看两边各自的总量可能漏掉相关 | 用 [加权筛不等式][k36] 的逐行方法复算下文九格表，再列出混合整除条件所需的模数 |
| IP · 信息量、反射与反例，60 条 | [IP-19][IP-19] 的有限整除行会混淆一素因子和三素因子，[IP-52][IP-52] 复核了改变截点的影响 | 将 [双线性区分问题][k40] 中的十点测试替换为原样本，分别求普通行、带号行的最早差异。两套支撑的答案各自登记 |
| ML · 乘法函数和覆盖，27 条 | [ML-27][ML-27] 用候选集合乘法生成的合数遗漏数测试对素数的删除。单个目标和无穷目标族的结论不同 | 对固定素数 $q$，枚举每个 $qp$ 的两种来源，即自身为生成元或由 $q,p$ 组成。按 [平均与逐点][k1] 分别统计漏点总数与指定中心 |
| OT · 其他方法与模型校验，25 条 | [OT-25][OT-25] 提醒某些粗糙替代权已能被一型行检测 | 按 [配对素数幂试验][k25] 的思路列出允许模数，另测 $N^{1/3}<q\le\sqrt N$ 的素模。先定位模型在哪一行失配，再判断是否新增了二型信息 |
| SP · 谱方法与矩阵，35 条 | [SP-35][SP-35] 在假定中央半素数质量的前提下考察低秩扣除后的谱尾 | 用 [双线性 Cauchy–Schwarz 引理][k32] 逐块记录原范数和扣除后的余量，不把谱尾下界解释成半素数总量上界 |
| SV · 筛法及分解，124 条 | [SV-12][SV-12] 比较 Type I 与 Type II 的覆盖窗口。抽象系数条件移到真反射还要核验 | 画出指数窗口，并按 [线性筛端点][k5] 和 [筛权正性问题][k45] 核对 $s=\log D/\log z$、逐点小权不等式及总余量。特别单列 $s=2$ |
| ZL · 零点、特征和与解析窗口，41 条 | [ZL-40][ZL-40] 研究有限修改生成元后仍可能保留的奇性信息 | 按 [短窗覆盖工具][k72] 先列完全未观测的区间，再查 [漏掉中央块的反例][k20]。补出从解析信息恢复某一指定系数的误差估计 |

## 可以立即复核的两个有限问题

**IP-19 的第 281 行。** 取 [原表两列][IP-19] 的互异部分，公共十项在差分中消去。对每列逐数试除，分别累加 $C_d=\sum_{d\mid m}1$ 和 $H_d=\sum_{d\mid m}\mu(m)$。本页验算在 $N=60666$ 得到两列互异部分的素数个数为 0 与 1，而 $1\le d\le280$ 的两个统计逐项相同。$d=281$ 时两列的 $(C_d,H_d)$ 是 $(1,-1)$ 和 $(0,0)$，第一列中 $40183=11\cdot13\cdot281$。这说明这一组行没有识别一枚素数，不能拿它判定 $60666$ 无素数对。

下一步在 [IP-52 的九例][IP-52] 上同时比较 $\lfloor\sqrt N\rfloor$、$\lfloor N^{0.507}\rfloor$ 与 $\lceil N^{0.507}\rceil$。原稿记载九个旧见证的失配数为 0、8、9。逐个记录首次冲突的行，尤其是 $N=194$ 的第 15 行。固定旧表失败后，再允许重选全部变量，报告是否仍能令目标为零。可用 [二公加权前缀案例][k11] 对比加入一条观测和改变可行域这两种操作。

**GE-15 的九格校验。** 只在 [GE-15][GE-15] 的双侧平方自由、粗糙且两端素因子数为奇数的支撑上考虑 $1/4\le\theta<1/3$，每个素因子均大于 $N^\theta$。每一端只能是素数或三个不同素数的积。令 $j$ 为左端 $m$ 中满足 $q^3\le m$ 的不同素因子数，右端同理为 $k$。素数对应 0，三素因子对应 1 或 2。本页逐格算出 $4-4j-4k+3jk$。

| 左端 $j$ 与右端 $k$ | 0 | 1 | 2 |
|---|---:|---:|---:|
| 0 | 4 | 0 | −4 |
| 1 | 0 | −1 | −2 |
| 2 | −4 | −2 | 0 |

除以 4 后得到双素指示函数的逐点下界。固定两个线性项时，$(2,2)$ 说明乘积项系数至多为 $3/4$。下一步要对同一 $N$ 的真实整数求混合项，列明 $q_1\mid m,\ q_2\mid N-m$，单列 $q_1=q_2$ 的局部情形。$q_1q_2\le (N/2)^{2/3}$ 只给出模数上界。[移动余类猜想卡][k12] 中的假设和模数权须另核，不可直接套用。

## 三条优先复核路线

### 一、IP-54 的 M5 要省掉哪一项

[M5 定义][m5] 和未合入的 [PR #36][pr36] 采用对称非负窗 $W$。令 $G_W(f,h)=\sum_{1\le x<N}W(x/N)f(x)h(N-x)$，$W_0=\int_0^1W(t)\,dt$。设 $U=\lfloor N^\eta\rfloor$、$Y=N^{1/2+\nu}$，$a_U(m)=\sum_{d\mid m,d\le U}\mu(d)$。写 $T(x)=-\sum_{mn=x,m>U,n>Y}a_U(m)\Lambda(n)$、$C=\Lambda-T$、$g=\Lambda+C$。

对 $Y<n\le(N-1)/(U+1)$，记

$$
I_g(n)=\sum_{m>U,\ mn<N} a_U(m)W(mn/N)g(N-mn),\qquad
B(n)=2NW_0\,\mathbf 1_{(n,N)=1}\sum_{\substack{d\le U\\(d,N)=1}}\frac{\mu(d)}{\varphi(dn)}.
$$

对称性给出 $G_W(\Lambda,\Lambda)=G_W(C,C)-\sum_n\Lambda(n)B(n)-\sum_n\Lambda(n)(I_g(n)-B(n))$。要从这里拿到正性，必须在相同截断与支撑上同时控制两件事。

1. 证 $G_W(C,C)-\sum_n\Lambda(n)B(n)\ge cN$，其中 $c>0$ 与偶数无关。[PR #36 的主项计算][p36main] 提出具体方法。先核其光滑窗、参数范围 $\eta+\nu<1/66$、大移位与互素要求，不把上游自报的完成状态直接写入二公。
2. 证 $\sum_n n|I_g(n)-B(n)|^2=o(N^2/L^2)$ 或更直接的带号余项界。因为 $\sum_{n\le N}\Lambda(n)^2/n\ll L^2$，前一估计足以给出 $o(N)$。展开平方会同时出现 $N-m_1n,N-m_2n$。[PR #36 的余项拆分][p36var] 仍留有双合数部分，需交出不同斜率下的逐偶数估计。

**先做一个局部算例。** 取 $N=4096,U=7$，可用的 $d$ 为 $1,3,5,7$。本页算得 $\varphi(n)B(n)/(2NW_0)$ 在 $n=73,81,72$ 依次为 $1/12,1/4,0$。第二例中 $\varphi(81)/\varphi(243)=1/3$。误拆 $\varphi(3\cdot81)$ 会得到错误的 $1/12$。另查 $m>U$，因为 $a_U(1)=1$。漏掉这个限制会把整条素数幂贡献带回来。

二公 [双线性色散路线][k57] 的截断和这里不同。可用 [Vaughan 恒等式工具卡][k70] 先核代数，把变量替换和差异项列成表，再按 [双线性引理][k32] 逐项计算损失。对称窗与 $m>U$ 固定时，删去 $g$ 里两端均为素数的位置，$I_g$ 不变，因为 $mn$ 为合数。这一事实只涉及 $I_g$，不能同时改写真实的 $C$ 与 $\Lambda$。

### 二、SV-124 先查允许的权，再查数值

[SV-124 第 18–19 行][a124] 依赖两个未证输入。原子 I 要求一族带 $\mu(C)$ 的行平均发生相消，允许一端为空。原子 II 作用于另一块有标记的双线性偏差。二者都排除 $(u,v)=(0,0)$。删去一项额外假设并未产生这两条输入。源稿用 $\kappa$ 控制粗糙阈值 $y=N^\kappa$，要先固定 $\kappa$ 和网格，让偶数 $N$ 趋于无穷，再令 $\kappa$ 趋于零。

**本页的量词压力测试。** [原子 I][a124] 把 $EA+JC=N$ 的内层和乘以 $EJ/H$，其中 $H=N/3$，再对外层 $(E,J)$ 按 $1/(EJ)$ 加权取行绝对值。先核 $u=0$ 是否允许 $E=1$，以及 $b_1(A,J)$ 除了有界、与 $E$ 无关以外，还受哪些限制。若允许只取 $E=1$ 的箱，在 $EA+JC=N$ 上令

$$
b_1(A,J)=
\begin{cases}
\mu((N-A)/J),& A<N,\ J\mid N-A,\\
0,&\text{其他情形}.
\end{cases}
$$

它不读 $E$，但在这个箱中会把 $b_1(A,J)\mu(C)$ 变为 $\mu(C)^2$。即便要求一个事先固定的函数，也可先设 $N_k=2^{14k}$，把 $4^k<J\le 2\cdot4^k$ 与 $N_k$ 配对。各段不交，$J$ 唯一决定模板中的 $N_k$，而 $\log_{N_k}J$ 趋近 $1/7$。在段外取零即可。若定理限定结构化权或排除这类箱，应写出排除它的确切条款。

这给出可验证的分岔。对上述子列，取奇素数 $J$，令 $A=N_k-JC$ 落在中央窗。对 $s\le y$ 的素数，$C(N_k-JC)$ 在模 2 下有一根，在奇素数下有两根，前提是 $J>y$。若该箱只需两端粗糙和平方自由，可用二维筛基本引理检验质量下界，区间长 $X=N_k/(3J)$，例如取水平 $D=N_k^{1/3}$，平方自由模的根数至多 $2^{\omega(d)}$。剔除大素数平方倍数的额外损失至多 $O(X/y+\sqrt{N_k})$。一旦上述整箱的归一化行平均与 $V_y(N_k)=\tfrac12\prod_{2<s\le y,\ s\ {\rm prime}}(1-2/s)$ 同阶，所写的全体有界权小量估计便不能成立。还须说明原命题是否允许单独取这样的外层箱。此检验针对这组量词，**没有否定更窄的权类、插值恒等式或原始猜想**。

**能独立留下的代数。** [SV-124 式 (2.1)–(2.4)][alg124] 在同一经验测度、同一截断和同一剩余区上写成 $G=A-c(B-2T/3)+c^2(C-T)+\eta_c$。对 $c=1,2,3$ 分别用系数 $(3,-3,1)$、$(-5/2,4,-3/2)$、$(1/2,-1,1/2)$，得到常数项、一次项、二次项，误差放大至多 $7,8,2$ 倍。若三个误差在所述次序下趋零，便有 $G=A+o^*(1)$、$B=2T/3+o^*(1)$、$C=T+o^*(1)$。最后一条只把两个未知量联系起来。重新优化时不能置 $T=0$ 或让 $C$ 与 $T$ 各自自由变化。

下一步在 [IP-55 的七次根样本][probe] 独立建表。取素数 $E\in(N^{1/7},2N^{1/7}]$、$N/3<EA<N/2$、$C=N-EA$，按原文筛去不满足最小因子和平方自由条件的项，分别输出 $C$ 为素数的行数及 $\sum\mu(E)\mu(A)\mu(C)$。这里是 $E$ 在变化，须先写出它与原子 I 中 $E,J$ 的对应关系。一个窗口的试算不能代替全部权和全部箱的估计。对照二公 [Harman 二型路线][k60] 和 [权重正性检查][k45]，先检验换元有没有扩大允许系数类。

### 三、SV-122 与 PR #42 究竟在哪一项冲突

[SV-122 的定义和原表][sv122] 用 $Z=N^{1/2+\varepsilon}$、$w(d)=(\log(d/Z)/L)_+$、标记素数集 $\mathcal A=(N^{1/3},N^{1/2-\delta}]\cap\mathbb P$、$h_r=(1-\log r/L)^{-1}$。为简写，令

$$
H_\alpha(x)=-\sum_{d\mid x}\mu(d)w(d)
\left(1+\alpha\sum_{\substack{r\mid d\\r\in\mathcal A}}h_r\right).
$$

在同一互素窗按同一权 $W(x,N-x)$ 取反射内积，归一化因子记作 $M=\mathfrak S(N)N/L^2$。无标记量为 $R_\mu=[H_0,H_0]_W$，带标记量为 $R_{\delta,\varepsilon}=[H_0,H_1]_W$。$R_g$ 的第二个因子用复权实部。

**有限恒等式。** 由于 $d\le N$，严格大于 $N^{1/3}$ 的不同标记至多两个。展开 $\prod_r(1-(1-i)h_r/2)$，二次项实部为零，因此 $H_g=H_{-1/2}$，$R_{\delta,\varepsilon}=3R_\mu-2R_g$。该恒等式可逐点核对。[PR #42 第 43–47 行][p42id] 也以此为起点。它不能单独判定三个量的极限。

**争议是标记项是否消失。** 主线 [SV-122 第 50–52 行][old122] 在 $w_\pm$ 下把三列极限写成相同的正负 1，[IP-49 第 17 行][old49] 沿用了正号的 $R_g$。未合入的 [PR #42 勘误表][pr42] 提出一个不同的预测。令 $b=\int_{1/3}^{1/2-\delta}dt/(t(1-t))$。在该稿所列的素数对与素数配标记半素数渐近、以及对偶大余项可消等条件下，先令 $N\to\infty$，再令 $\varepsilon\downarrow0$，最后令 $\delta\downarrow0$，此时 $b\to\log2$。

| 权 | $R_\mu$ | $R_{\delta,\varepsilon}$ | $R_g$ |
|---|---:|---:|---:|
| $w_-$，PR #42 条件预测 | $-1$ | $-(1+b)$ | $-(1-b/2)$ |
| $w_+$，PR #42 条件预测 | $1$ | $1+b$ | $1-b/2$ |

检验符号的方法是分别计算双素项和素数配标记半素数项。前者在 $w_-$ 下消失，后者变为两倍。PR 的两列新值满足 $3R_\mu-2R_g$，旧表也满足它。因此要直接检验 $[H_0,H_1-H_0]_W$，并分清 [条件算术极限][p42lim] 与有限表。对另一种权 $w_{\rm evil}=1+1_{\mathbb P}\otimes\lambda+\lambda\otimes1_{\mathbb P}+1_{\mathbb P}\otimes1_{\mathbb P}$，争议还涉及 $-3/4-b/2$ 与目标阈值的距离。代入 $b=\log2$ 得约 $-1.09657$，低于 $-0.2311067$。这是该权的模型值，不能代回真实素数对。

**本页验算与两条适用边界。**

1. 取 $N=34,\ \delta=0.04,\ \varepsilon=0.0005$。标记只有 5，$Z\approx5.84124$。在 $2\le x\le32$ 且 $(x,34)=1$ 的点上，仅 $x=15$ 有 $\Delta H(x)=H_1(x)-H_0(x)\ne0$，因为 5 未过截断，25 的 Möbius 值为零。反射点是 19，故 $M(R_{\delta,\varepsilon}-R_\mu)^{(w_-)}=-2h_5 w(15)w(19)\approx-0.3291212$。这证明有限表必须分列。一个小中心无法裁决极限。
2. [PR #42 的有限“当且仅当”][p42id] 在扩展到负 $\delta$ 时需要修正。保持 $N,\varepsilon$，改取 $\delta=-0.01$，则 $N^{0.51}\approx6.04024$，标记仍仅为 5。尽管 $\delta+\varepsilon<0$，区间 $(Z,N^{0.51}]$ 中没有素数，故 $\Delta H$ 在素数上仍为零，$[\Delta H,\Delta H]_{w_{\rm evil}}=[\Delta H,\Delta H]_1$。原定的正 $\delta$ 范围不受这一反例影响。
3. [PR #42 的一般剖面][p42profile] 写作 $L^2$ 函数，同时在 $\log r/\log N$ 上取点值。所有整数 $N$ 与素数 $r$ 产生的采样点是可数集。其指示函数与零函数在 $L^2$ 中相等，离散标记却可完全不同。应补连续性、指定取值规范并另证离散到连续的误差，或直接改用格平均。补齐前应保留“变分最优”为待核结论。

最后分别对照 [PR #42 留出表][p42test] 和 [主线依赖索引][dep]。PR 自报一项预测超出原定区间。对真整数，带标记需核原有迭代下极限门槛，无标记需在 $-1$ 以上留严格余量。二公可沿 [统一正余量卡][k16] 逐一填主项、误差和量词，再沿 [陈氏拆分边界][k3] 核半素数项的方向。更正对抗权表格本身没有给出缺失的真整数下界。

## 判断其余候选估计是否值得继续

**谱方法。** [IP-54 的 M1、M2][m1] 对应两种不同分解。M1 在每个二进块研究由 $m_1r_1+m_2r_2=N$ 产生的实际系数矩阵 $A$，待证量为 $\operatorname{tr}((AA^*)^4)=o((M_1M_2)^4/L^{24})$。先取八次根得到范数所需的 $L^{-3}$ 节省，再支付两侧 $\Lambda$ 向量和全部块数的成本。M2 用平滑截断的 Möbius 卷积，需检查尾项自配中的非对角项。按 [PR #37][pr37] 分别打印对角和非对角贡献，再与 [SV-123][SV-123] 的粗糙核算子比较定义域。只比较迹的次数无法证明相互蕴涵。二公 [Heath-Brown 工具卡][k69] 介绍的是 $K=3$，移植到 M2 的 $K=2$ 时须重证替换公式。

**双二型和 B22。** 先把 [SV-72][SV-72] 的单端分离、[SV-76][SV-76] 的双二型指数模型、[SV-77][SV-77] 的光滑系数、[SV-78][SV-78] 的短支限制放在同一张表，逐列填入支撑、平滑度、模数权、坏模、主项和余项。对照 [IP-37 的修订][IP-37] 与 [PR #38][pr38] 复算每段归一化因子。$233/192,5/4,13/8$ 属于不同配置。若三段系数和支撑无法衔接，不应取最大值充当分布水平。用 [GEH 假设卡][k14] 区别卷积的假设与实际证明。

**近期的反例与边界。** 下面是适合交给另一名参与者独立复查的问题。每项都应同时保存一个能触发失败的输入和一个满足前提的对照。

| 来源 | 可执行的检查 |
|---|---|
| [IP-56][IP-56] 与 [大模数分布参考卡][k50] | 把路径插值和总模数预算写成 $\rho>\beta+j$ 及 $\rho<1-\beta-j$。当 $\beta=0.51,\ j\ge0$ 时区间为空。要继续就指出新估计具体替换哪条限制 |
| [IP-57][IP-57] 与 [次弧路线][k59] | 用 $N=2q$、$q$ 奇素数逐次扩大窗口，标出何时纳入中点 $q+q$。将该有序解计一次，另测非对角和 |
| [IP-58][IP-58] 与 [因子纤维工具][k66] | 检查平方缩放前后曲线参数，单列互素和平方自由条件，避免把不本原的重复模型当作新导子 |
| [IP-59][IP-59]、[IP-60][IP-60] 与 [加权反模型][k64] | 增加一条乘法约束后重新寻找零一解。把“所有候选都接近素数集”的差集上界与“足以删掉全部互补对”的成本下界相比较。没有严格差距就仍缺正性 |

## 分支材料如何进入研究

以下链接固定在 PR 提交本身，均按未合并材料对待。二公内部引用时建议写成“PR 号、提交、原编号”，避免不同作者的同号记录混用。

| 候选材料 | 复查动作 |
|---|---|
| 已关闭的 #21，[PR21/SV-109][p21a]、[110][p21b]、[111][p21c] | 三项依次涉及带号短除数、分裂变量色散和 V9。与 [主线的同号记录][main109] 逐一比对对象，再核各自的 Lean 声明。不要按编号覆盖 |
| 已关闭的 #26，[反射替换][p26a]、[乘法覆盖][p26b] | 按 [IP-52][IP-52] 单独复核截点和九例。再按 [ML-27][ML-27] 比较逐中心覆盖与正密度覆盖。主线的七组代表性审查只支持其列明范围 |
| [#29][pr29]、[#30][pr30]、[#31][pr31] | 依次检查整表重选、非对角上界、互补行自配。固定同一中心，逐次加入观测，报告每次是否仍存在目标为零的整数表 |
| [#32][pr32]、[#33][pr33]、[#35][pr35] | 对平移四点、余类预测和乘法能量，分别锁定窗口、可见余类及公因子条件。用相同输入复算原权与翻转权，找出第一次发生差异的统计 |
| [#36][pr36]、[#37][pr37]、[#38][pr38] | 用上文 M5、M1/M2、B22 的清单复核。先交代尚缺的估计，再评估已算出的子项能省多少 |
| [#39][pr39]、[#40][pr40]、[#41][pr41] | 分别核对跨归约的方向、顶导子相位、M3/M4/M6 的极点与阈值。写出从原假设到目标的误差单位转换，区分正向蕴涵、逆向猜测和同一量的改写 |
| [#42][pr42] | 在原正参数域分开重建三列和各权，再做负参数扩展。先过 $N=34$ 手算，最后说明剩余的条件算术输入 |

## 交付一条可复用结论

建议把结果写成四句话。第一句给固定来源、原编号和实际用到的命题。第二句固定量词、窗口、允许的权、互素条件和极限顺序。第三句给可独立核对的等式、证书或最小反例，并说明本次检查未涉及什么。第四句写出从该结果到 [二公主问题][k41] 还缺的第一个估计。若只修正了模型表格，就把新的适用范围写在对应反例旁，保留原有争议记录。

<!-- pinned-locations -->

[k41]: ../../kb/v3/problems/prob-goldbach-1plus1.json
[k34]: ../../kb/v3/lemmas/lemma-goldbach-ordered-odd.json
[root]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/README.md#L1-L5
[IP-19]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/20261212-429349613-%E5%AE%8C%E6%95%B4%E5%B8%A6%E5%8F%B7%E7%9F%AD%E9%99%A4%E6%95%B0%E8%A7%82%E6%B5%8B%E9%81%97%E6%BC%8F%E7%B4%A0%E6%95%B0%E7%9A%84%E6%9C%89%E9%99%90%E5%8F%8D%E4%BE%8B.md#L9-L26
[IP-52]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261230-lXiaoSel1-IP19%E4%B8%83%E5%B1%82%E8%A7%82%E6%B5%8B%E7%9A%84%E8%BF%9E%E7%BB%AD%E6%A8%A1%E5%9E%8B%E4%B8%8E%E6%9C%89%E9%99%90%E8%A1%8C%E5%A4%8D%E6%A0%B8.md#L25-L33
[m5]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261230-429349613-%E5%9B%BA%E5%AE%9A%E5%81%B6%E6%95%B0%E5%B1%80%E9%83%A8%E8%A7%82%E6%B5%8B%E8%BE%B9%E7%95%8C%E4%B8%8E%E5%8F%8C%E7%BA%BF%E6%80%A7%E4%BC%B0%E8%AE%A1.md#L97-L112
[pr36]: https://github.com/429349613/goldbach-integer-parity/blob/d6c8f5fc83b250d057d7021923a5a1f02e6c045d/obstructions/20261231-mars102574-max-M5%E5%B9%B3%E8%A1%A1%E4%B8%BB%E9%A1%B9%E6%97%A0%E6%9D%A1%E4%BB%B6%E9%97%AD%E5%90%88%E4%B8%8E%E5%8F%8C%E5%90%88%E6%95%B0%E6%96%B9%E5%B7%AE%E5%A5%87%E5%81%B6%E8%BE%B9%E7%95%8C.md#L9-L40
[a124]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261231-429349613-%E6%97%A0%E5%8E%9F%E5%AD%90%E4%B8%89%E4%B8%8E%E6%97%A0RH%E5%88%86%E5%B1%82%E9%9D%9E%E8%B4%9F%E5%B9%B3%E6%96%B9%E5%BD%92%E7%BA%A6%E5%8F%8A%E5%8D%95%E5%B0%96%E7%82%B9PGL2%E5%AE%9A%E7%90%86/README.md#L12-L37
[probe]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261231-429349613-%E9%A2%84%E5%B9%B3%E6%96%B9%E5%9B%9B%E7%82%B9%E8%A1%8C%E5%88%97%E5%BC%8F%E4%B8%8E%E4%BA%94%E7%B1%BB%E9%AB%98%E7%A7%A9%E8%B0%B1%E4%BA%92%E5%8F%8D%E5%8F%8A%E5%B8%A6%E5%8F%B7%E8%A1%8C%E5%88%97%E5%BC%8FGRH%E7%B4%A7%E8%87%B4%E5%9F%BA%E5%87%86.md#L55-L59
[sv122]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261227-429349613-%E7%B2%97%E8%A1%A5%E6%95%B0%E4%BB%BF%E5%B0%84%E8%81%94%E5%90%88%E5%BD%92%E7%BA%A6%E8%A7%A3%E5%89%96%E4%B8%8E%E6%97%A0%E6%A0%87%E8%AE%B0%E7%AE%80%E5%8C%96%E5%8F%8AGL1%E9%A1%B6%E5%AF%BC%E5%AD%90%E5%9D%8D%E7%BC%A9/README.md#L13-L52
[pr42]: https://github.com/429349613/goldbach-integer-parity/blob/f359c90b6207d28a7294561b8bc226aa10e7ffe3/obstructions/20261231-mars102574-max-SV122%E5%B8%A6%E6%A0%87%E8%AE%B0%E9%A1%BA%E5%BA%8F%E6%9E%81%E9%99%90%E5%8B%98%E8%AF%AF%E4%B8%8E%E5%A5%87%E5%81%B6%E7%9B%B2%E5%9C%B0%E6%9D%BF%E5%8F%8A%E5%85%A8%E5%B1%80%E5%8F%98%E5%88%86%E5%A3%81%E5%9E%92.md#L22-L35
[gates]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/README.md#L7-L16
[k43]: ../../kb/v3/problems/prob-parity-wall-dag.json
[k64]: ../../kb/v3/routes/route-parity-weighted-countermodels.json
[ML-27]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261212-429349613-%E5%90%88%E6%95%B0%E7%9A%84%E4%B9%98%E6%B3%95%E8%A6%86%E7%9B%96%E4%B8%8E%E7%B4%A0%E6%95%B0%E5%AF%B9%E7%BC%BA%E5%A4%B1/README.md#L3-L22
[k66]: ../../kb/v3/tools/tool-divisor-fibres.json
[k18]: ../../kb/v3/counterexamples/cex-nonsquarefree-split.json
[IP-41]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261226-429349613-%E5%90%8CL%E5%87%BD%E6%95%B0%E5%8F%8C%E7%94%9F%E4%B8%8E%E8%BF%9E%E7%BB%AD%E9%9D%9E%E7%BA%BF%E6%80%A7%E9%A2%84%E6%B5%8B%E5%9C%B0%E6%9D%BF%E5%8F%8A%E8%BF%87%E6%B8%A1%E5%A3%B3%E5%A5%87%E5%81%B6%E5%AE%88%E6%81%92%E5%A3%81%E5%9E%92.md
[k37]: ../../kb/v3/lemmas/lemma-parseval-four.json
[k42]: ../../kb/v3/problems/prob-minor-arc-l2-obstruction.json
[IP-14]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261212-429349613-%E9%9D%9E%E7%9B%AE%E6%A0%87%E5%81%B6%E6%95%B0%E7%9A%84%E4%B8%BB%E9%A1%B9%E4%B8%8E%E7%A8%80%E7%96%8F%E4%BE%8B%E5%A4%96/README.md
[k39]: ../../kb/v3/lemmas/lemma-sparse-square-exceptions.json
[k44]: ../../kb/v3/problems/prob-pointwise-vs-average-gap.json
[k8]: ../../kb/v3/barriers/bar-selberg-parity-switch.json
[classes]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/ledger/README.md#L23-L33
[AC-02]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/ledger/records.jsonl#L2
[AL-36]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/algebra/20261212-429349613-%E5%B8%83%E5%8A%B3%E5%B0%94%E9%A9%AC%E5%AE%81%E4%BA%92%E5%8F%8D%E4%B8%8E%E5%9B%BA%E5%AE%9A%E5%81%B6%E6%95%B0%E7%9A%84%E5%8F%8C%E7%B4%A0%E6%95%B0%E6%94%AF%E6%92%91.md#L21-L31
[k33]: ../../kb/v3/lemmas/lemma-chen-residue-split.json
[CS-19]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/ledger/records.jsonl#L86
[k22]: ../../kb/v3/counterexamples/r3-rational-lp-spectral-blindness.json
[ED-03]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/methods/20261207-429349613-%E8%BF%9E%E5%88%86%E6%95%B0%E4%B8%8E%E6%A8%A1%E7%AC%A6%E5%8F%B7%E6%A3%80%E9%AA%8C%E5%8F%8A%E4%BA%8C%E7%BB%B4%E7%A7%AF%E5%88%86%E6%9D%A1%E4%BB%B6%E5%BD%92%E7%BA%A6.md#L8-L17
[k35]: ../../kb/v3/lemmas/lemma-liouville-paired-moments.json
[GE-15]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/sieve/20261213-429349613-%E6%95%B4%E6%95%B0%E7%B2%97%E7%AD%9B%E7%9A%84%E5%A5%87%E5%81%B6%E6%81%92%E7%AD%89%E5%BC%8F%E4%B8%8E%E7%AB%8B%E6%96%B9%E6%A0%B9%E5%8F%8C%E6%A0%87%E8%AE%B0%E5%8F%8D%E6%A8%A1%E5%9E%8B.md#L39-L56
[k36]: ../../kb/v3/lemmas/lemma-mobius-sieve-bounds.json
[k40]: ../../kb/v3/problems/prob-bilinear-type-i-ii-parity-break.json
[k1]: ../../kb/v3/barriers/bar-average-vs-pointwise.json
[OT-25]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/sieve/20261208-429349613-%E9%80%90%E5%81%B6%E6%95%B0%E7%B2%97%E7%AD%9B%E5%A5%87%E5%81%B6%E6%A8%A1%E5%9E%8B%E4%B8%8E%E5%88%98%E7%BB%B4%E5%B0%94%E6%89%AD%E6%9B%B2%E5%88%86%E5%B8%83%E7%9A%84%E7%BC%BA%E5%8F%A3.md#L5-L10
[k25]: ../../kb/v3/experiments/exp-selberg-parity-moments.json
[SP-35]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/sieve/20261224-429349613-%E7%9C%9F%E5%8D%8A%E7%B4%A0%E5%9B%A0%E5%AD%90%E7%9F%A9%E9%98%B5%E5%B1%80%E9%83%A8%E7%9B%B8%E5%85%B3%E7%9A%84%E4%BD%8E%E7%A7%A9%E9%80%BC%E8%BF%91%E9%9A%9C%E7%A2%8D.md#L5-L23
[k32]: ../../kb/v3/lemmas/lemma-bilinear-dispersion.json
[SV-12]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/sieve/20261212-429349613-%E4%B8%80%E5%9E%8B%E5%88%86%E5%B8%83%E8%BE%BE%E5%8D%8A%E6%B0%B4%E5%B9%B3%E6%97%B6%E9%80%90%E5%81%B6%E6%95%B0%E4%B8%8B%E7%AD%9B%E6%89%80%E9%9C%80%E7%9A%84%E6%9C%80%E5%B0%8F%E5%8F%8C%E7%BA%BF%E6%80%A7%E7%AA%97%E5%8F%A3.md#L5-L12
[k5]: ../../kb/v3/barriers/bar-linear-sieve-endpoint.json
[k45]: ../../kb/v3/problems/prob-sieve-weight-positivity-boundary.json
[ZL-40]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/notes/spectral/20261212-429349613-%E5%B9%82%E7%AD%89%E6%80%A7%E4%B8%8E%E5%93%A5%E5%BE%B7%E5%B7%B4%E8%B5%AB%E7%8B%84%E5%88%A9%E5%85%8B%E9%9B%B7%E7%BA%A7%E6%95%B0%E7%9A%84%E5%A5%87%E6%80%A7.md#L3-L14
[k72]: ../../kb/v3/tools/tool-window-coverage.json
[k20]: ../../kb/v3/counterexamples/cex-short-window-minor-arc.json
[k11]: ../../kb/v3/barriers/r4-weighted-double-prefix-supremum.json
[k12]: ../../kb/v3/conjectures/conj-bfi-moving-residue.json
[p36main]: https://github.com/429349613/goldbach-integer-parity/blob/d6c8f5fc83b250d057d7021923a5a1f02e6c045d/obstructions/20261231-mars102574-max-M5%E5%B9%B3%E8%A1%A1%E4%B8%BB%E9%A1%B9%E6%97%A0%E6%9D%A1%E4%BB%B6%E9%97%AD%E5%90%88%E4%B8%8E%E5%8F%8C%E5%90%88%E6%95%B0%E6%96%B9%E5%B7%AE%E5%A5%87%E5%81%B6%E8%BE%B9%E7%95%8C.md#L89-L132
[p36var]: https://github.com/429349613/goldbach-integer-parity/blob/d6c8f5fc83b250d057d7021923a5a1f02e6c045d/obstructions/20261231-mars102574-max-M5%E5%B9%B3%E8%A1%A1%E4%B8%BB%E9%A1%B9%E6%97%A0%E6%9D%A1%E4%BB%B6%E9%97%AD%E5%90%88%E4%B8%8E%E5%8F%8C%E5%90%88%E6%95%B0%E6%96%B9%E5%B7%AE%E5%A5%87%E5%81%B6%E8%BE%B9%E7%95%8C.md#L133-L158
[k57]: ../../kb/v3/routes/route-bilinear-dispersion.json
[k70]: ../../kb/v3/tools/tool-kit-vaughan-consumer.json
[alg124]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261231-429349613-%E6%97%A0%E5%8E%9F%E5%AD%90%E4%B8%89%E4%B8%8E%E6%97%A0RH%E5%88%86%E5%B1%82%E9%9D%9E%E8%B4%9F%E5%B9%B3%E6%96%B9%E5%BD%92%E7%BA%A6%E5%8F%8A%E5%8D%95%E5%B0%96%E7%82%B9PGL2%E5%AE%9A%E7%90%86/README.md#L48-L60
[k60]: ../../kb/v3/routes/route-harman-type-ii.json
[p42id]: https://github.com/429349613/goldbach-integer-parity/blob/f359c90b6207d28a7294561b8bc226aa10e7ffe3/obstructions/20261231-mars102574-max-SV122%E5%B8%A6%E6%A0%87%E8%AE%B0%E9%A1%BA%E5%BA%8F%E6%9E%81%E9%99%90%E5%8B%98%E8%AF%AF%E4%B8%8E%E5%A5%87%E5%81%B6%E7%9B%B2%E5%9C%B0%E6%9D%BF%E5%8F%8A%E5%85%A8%E5%B1%80%E5%8F%98%E5%88%86%E5%A3%81%E5%9E%92.md#L41-L47
[old122]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261227-429349613-%E7%B2%97%E8%A1%A5%E6%95%B0%E4%BB%BF%E5%B0%84%E8%81%94%E5%90%88%E5%BD%92%E7%BA%A6%E8%A7%A3%E5%89%96%E4%B8%8E%E6%97%A0%E6%A0%87%E8%AE%B0%E7%AE%80%E5%8C%96%E5%8F%8AGL1%E9%A1%B6%E5%AF%BC%E5%AD%90%E5%9D%8D%E7%BC%A9/README.md#L45-L56
[old49]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261227-429349613-%E7%B2%97%E8%A1%A5%E6%95%B0%E8%81%94%E5%90%88%E5%BD%92%E7%BA%A6%E9%9A%9C%E7%A2%8D%E4%B8%8E%E5%8F%8C%E6%95%8C%E5%AF%B9%E5%8F%8D%E5%AE%A1%E5%9B%9B%E9%A1%B9%E8%AF%81%E4%BC%AA%E5%A3%81%E5%9E%92.md#L16-L19
[p42lim]: https://github.com/429349613/goldbach-integer-parity/blob/f359c90b6207d28a7294561b8bc226aa10e7ffe3/obstructions/20261231-mars102574-max-SV122%E5%B8%A6%E6%A0%87%E8%AE%B0%E9%A1%BA%E5%BA%8F%E6%9E%81%E9%99%90%E5%8B%98%E8%AF%AF%E4%B8%8E%E5%A5%87%E5%81%B6%E7%9B%B2%E5%9C%B0%E6%9D%BF%E5%8F%8A%E5%85%A8%E5%B1%80%E5%8F%98%E5%88%86%E5%A3%81%E5%9E%92.md#L48-L55
[p42profile]: https://github.com/429349613/goldbach-integer-parity/blob/f359c90b6207d28a7294561b8bc226aa10e7ffe3/obstructions/20261231-mars102574-max-SV122%E5%B8%A6%E6%A0%87%E8%AE%B0%E9%A1%BA%E5%BA%8F%E6%9E%81%E9%99%90%E5%8B%98%E8%AF%AF%E4%B8%8E%E5%A5%87%E5%81%B6%E7%9B%B2%E5%9C%B0%E6%9D%BF%E5%8F%8A%E5%85%A8%E5%B1%80%E5%8F%98%E5%88%86%E5%A3%81%E5%9E%92.md#L16-L22
[p42test]: https://github.com/429349613/goldbach-integer-parity/blob/f359c90b6207d28a7294561b8bc226aa10e7ffe3/obstructions/20261231-mars102574-max-SV122%E5%B8%A6%E6%A0%87%E8%AE%B0%E9%A1%BA%E5%BA%8F%E6%9E%81%E9%99%90%E5%8B%98%E8%AF%AF%E4%B8%8E%E5%A5%87%E5%81%B6%E7%9B%B2%E5%9C%B0%E6%9D%BF%E5%8F%8A%E5%85%A8%E5%B1%80%E5%8F%98%E5%88%86%E5%A3%81%E5%9E%92.md#L84-L107
[dep]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/ledger/20261230-429349613-%E9%80%90%E5%81%B6%E6%95%B0%E6%AD%A3%E6%80%A7%E4%B8%8E%E5%80%99%E9%80%89%E4%BC%B0%E8%AE%A1%E4%BE%9D%E8%B5%96%E7%B4%A2%E5%BC%95.md#L7-L20
[k16]: ../../kb/v3/conjectures/conj-pointwise-even-reduction.json
[k3]: ../../kb/v3/barriers/bar-chen-switching.json
[m1]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261230-429349613-%E5%9B%BA%E5%AE%9A%E5%81%B6%E6%95%B0%E5%B1%80%E9%83%A8%E8%A7%82%E6%B5%8B%E8%BE%B9%E7%95%8C%E4%B8%8E%E5%8F%8C%E7%BA%BF%E6%80%A7%E4%BC%B0%E8%AE%A1.md#L114-L126
[pr37]: https://github.com/429349613/goldbach-integer-parity/blob/bc02a1fa4333601dbc33d5471fef21f1e0c193cf/obstructions/20261231-mars102574-max-M1%E5%85%AB%E5%9C%88%E8%BF%B9%E4%B8%8EM2%E5%B0%BE%E5%85%89%E6%BB%91%E5%9B%9B%E6%AC%A1%E7%9F%A9%E7%B2%BE%E7%A1%AE%E8%BE%B9%E7%95%8C.md
[SV-123]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261227-429349613-%E5%9B%BA%E5%AE%9A%E5%81%B6%E6%95%B0%E7%B2%97%E7%B3%99%E6%A0%B8%E5%95%86%E7%AE%97%E5%AD%90%E4%B8%8ESchatten%E8%BF%B9%E7%BA%A6%E5%8C%96%E5%8F%8A%E9%9D%9E%E9%98%BF%E8%B4%9D%E5%B0%94%E5%8D%8A%E6%A0%BC%E4%B8%8E%E6%A4%AD%E5%9C%86%E5%B1%80%E9%83%A8%E7%AC%A6%E5%8F%B7/README.md
[k69]: ../../kb/v3/tools/tool-kit-heath-brown-algebraic.json
[SV-72]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261225-429349613-B22%E5%88%86%E7%A6%BB%E7%9F%AD%E5%9B%A0%E5%AD%90%E7%9A%84%E6%97%A0%E6%9D%A1%E4%BB%B6%E4%B8%80%E7%B1%BB%E7%AA%81%E7%A0%B4/README.md
[SV-76]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261225-429349613-B22%E5%8F%8CTypeII%E6%97%A0%E6%9D%A1%E4%BB%B6%E7%AA%81%E7%A0%B4233%E6%AF%94192%E4%B8%8E%E5%8F%8C%E9%97%A8%E8%B0%B1%E5%BE%AA%E7%8E%AF%E5%B0%81%E5%A0%B5/README.md
[SV-77]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261225-429349613-B22%E6%97%A0%E6%9D%A1%E4%BB%B6%E6%8E%A8%E8%BF%9B%E8%87%B35%E6%AF%944%E4%B8%8E%E9%9B%B6GL2%E5%85%89%E6%BB%91Lambda2%E5%8F%8ARH%E5%8E%8B%E7%BC%A9/README.md
[SV-78]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/studies/20261225-429349613-CaseC2%E6%8E%A8%E8%87%B313%E6%AF%948%E4%B8%8E%E9%9B%B6GL2%E8%B6%85%E4%B8%B4%E7%95%8C5%E6%AF%949%E8%87%AA%E6%97%8B%E5%8F%8A%E6%B7%B7%E5%90%88MR/README.md
[IP-37]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261225-lXiaoSel1-%E5%9F%BA%E7%BA%BF5702ae6%E5%85%AD%E5%8D%81%E5%9B%9B%E9%A1%B9%E5%AE%9E%E6%B5%8B%E5%8B%98%E8%AF%AF%E4%B8%8E%E5%9B%9E%E5%BD%92%E9%AA%8C%E8%AF%81.md
[pr38]: https://github.com/429349613/goldbach-integer-parity/blob/30f6a5385ba26dc467ddf4a4922adef668e5dd27/obstructions/20261231-mars102574-max-B22%E5%90%8C%E6%94%AF%E6%92%91%E5%8F%8CTypeII%E5%BD%92%E4%B8%80%E5%8C%96%E4%B8%8E%E8%B0%B1%E6%A1%A5%E8%BE%B9%E7%95%8C.md
[k14]: ../../kb/v3/conjectures/conj-generalized-elliott-halberstam.json
[IP-56]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261231-429349613-%E6%A0%87%E8%AE%B0%E7%B4%A0%E6%95%B0%E5%8F%8C%E5%B1%82%E7%87%83%E6%96%99%E5%A3%81%E5%9E%92%E4%B8%8E%E5%8F%8C%E5%BC%82%E5%B8%B8%E5%92%8C%E9%98%BB%E6%96%AD%E5%8F%8A%E5%8D%B3%E8%BF%94%E8%B7%AF%E5%BE%84%E4%B8%8B%E7%95%8C.md
[k50]: ../../kb/v3/references/ref-lichtman-pascadi-2023-levels.json
[IP-57]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261231-429349613-%E9%A1%B6%E5%AF%BC%E5%AD%90%E8%B4%9FHilbert%E6%A0%B8%E5%AE%9A%E7%90%86%E4%B8%8E%E6%AC%A1%E5%BC%A7%E4%B8%89%E7%9B%B8%E5%B4%A9%E5%A1%8C%E5%8F%8A%E5%8D%95%E4%BE%A7%E9%9D%9E%E5%AF%B9%E8%A7%92%E9%97%A8%E6%A7%9B.md
[k59]: ../../kb/v3/routes/route-circle-minor-arcs.json
[IP-58]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261231-429349613-Frey%E5%AF%BC%E5%AD%90%E7%BB%B4%E6%95%B0%E5%A3%81%E5%9E%92%E4%B8%8E%E8%99%9A%E6%8B%9F%E8%BF%B9%E5%88%86%E6%AF%8DL%E5%87%BD%E6%95%B0%E5%8F%8AKatoLusztig%E5%AE%9A%E7%90%86.md
[IP-59]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261231-429349613-%E5%8F%8C%E7%B2%97%E7%B3%99%E6%A0%B8%E5%92%8C%E7%A7%AF%E5%9B%9B%E5%9C%88%E5%A3%81%E5%9E%92%E4%B8%8E%E9%87%8D%E4%BC%98%E5%8C%96%E5%B8%83%E5%B0%94%E6%B4%9EReopt%E5%9B%BA%E4%BB%B6.md
[IP-60]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/obstructions/20261231-429349613-%E5%B8%83%E5%B0%94%E4%B9%98%E6%B3%95%E7%8B%AC%E7%AB%8B%E7%9B%B8%E5%8F%98%E9%98%88%E5%80%BC%E4%B8%8EIP14%E4%BF%AE%E8%A1%A5%E5%8F%8D%E4%BE%8B%E5%8F%8A%E9%92%89%E6%AD%BB%E9%9D%9E%E6%AD%A3%E6%80%A7%E4%BA%8C%E5%88%86%E6%B3%95.md
[p21a]: https://github.com/429349613/goldbach-integer-parity/blob/68265ad56ad636d2e040c69fd46771c34facf387/studies/20261227-mars102574-max-%E5%B8%A6%E5%8F%B7%E7%9F%AD%E9%99%A4%E6%95%B0%E7%A0%B4%E5%9B%9B%E5%88%86%E4%B9%8B%E4%B8%80%E4%B8%8E%E6%8E%A8%E7%BF%BB%E4%B8%89%E5%88%86%E4%B9%8B%E4%B8%80%E5%A4%A9%E8%8A%B1%E6%9D%BF%E8%87%B3%E5%8D%81%E5%88%86%E4%B9%8B%E4%B8%89/README.md
[p21b]: https://github.com/429349613/goldbach-integer-parity/blob/68265ad56ad636d2e040c69fd46771c34facf387/studies/20261227-mars102574-max-%E5%88%86%E8%A3%82Y%E8%89%B2%E6%95%A3%E7%A0%B4%E5%8D%95%E4%BE%A7%E9%94%A5%E4%B8%8E%E5%8F%8D%E5%90%91Poisson%E5%8D%8F%E5%9B%A0%E5%AD%90%E6%96%B0%E7%BA%AA%E5%BD%95%E5%8F%8A%E9%A1%B6%E5%A3%B3%E6%9A%97%E7%89%A9%E8%B4%A8/README.md
[p21c]: https://github.com/429349613/goldbach-integer-parity/blob/68265ad56ad636d2e040c69fd46771c34facf387/studies/20261227-mars102574-max-%E6%97%A0%E9%A2%84%E5%8D%B0%E6%9C%ACGL2%E9%97%AD%E5%90%88V9%E4%B8%8ECoreI%E5%85%A8%E7%9B%B8%E5%9B%BE%E7%A0%B4%E5%8D%81%E6%88%90%E5%8F%8A%E4%BA%92%E7%B4%A0%E6%A2%B3%E5%B8%B8%E6%95%B0%E4%BA%8C/README.md
[main109]: https://github.com/429349613/goldbach-integer-parity/blob/1c0bd4bbccb377efafc76d8a3f982794c067aa00/ledger/records.jsonl#L384-L387
[p26a]: https://github.com/429349613/goldbach-integer-parity/blob/0062d6cc990c8bad3b85d0fbd5b946c0f6445623/notes/sieve/20261230-mars102574-max-%E5%8F%8C%E5%90%88%E6%95%B0%E7%9A%84%E5%8F%8D%E5%B0%84%E5%AE%9A%E5%90%91%E4%B8%8E%E9%9B%B6%E4%B8%80%E6%BA%90%E6%9B%BF%E6%8D%A2.md
[p26b]: https://github.com/429349613/goldbach-integer-parity/blob/0062d6cc990c8bad3b85d0fbd5b946c0f6445623/notes/sieve/20261230-mars102574-max-%E5%81%B6%E6%95%B0%E4%B9%98%E6%B3%95%E8%A6%86%E7%9B%96%E7%9A%84%E6%AD%A3%E5%AF%86%E5%BA%A6%E7%BC%BA%E5%8F%A3%E4%B8%8E%E5%8E%9F%E5%A7%8B%E6%80%A7.md
[pr29]: https://github.com/429349613/goldbach-integer-parity/blob/0d95a4bd70b6d5a32ff5d8b5708268df08452595/obstructions/20261230-mars102574-max-%E5%85%A8%E6%AE%B5%E5%8F%8C%E4%BE%A7%E7%9F%AD%E9%99%A4%E6%95%B0%E4%B8%8E%E6%95%B4%E6%95%B0%E7%9F%A9%E7%9A%84%E9%87%8D%E9%80%89%E8%BE%B9%E7%95%8C.md
[pr30]: https://github.com/429349613/goldbach-integer-parity/blob/19dcba1522a9b076aa5d64e5a855525a2bb1b448/obstructions/20261230-mars102574-max-%E7%9C%9F%E7%B4%A0%E6%BA%90%E4%B8%8A%E9%9D%9E%E5%AF%B9%E8%A7%92%E8%AF%A2%E9%97%AE%E7%9A%84%E6%9C%80%E4%BC%98%E4%BB%A3%E4%BB%B7%E4%B8%8E%E5%90%88%E6%95%B0%E5%9B%9E%E5%A1%AB.md
[pr31]: https://github.com/429349613/goldbach-integer-parity/blob/73344f21c85d4f597dd0cfe40f0882f1a97a652e/obstructions/20261230-mars102574-max-%E5%A4%9A%E6%A8%A1%E4%BA%92%E8%A1%A5%E5%86%85%E7%A7%AF%E7%9A%84%E8%87%AA%E4%B9%98%E7%A8%B3%E5%AE%9A%E6%80%A7%E4%B8%8E%E6%95%B4%E6%95%B0%E6%B8%85%E9%9B%B6.md
[pr32]: https://github.com/429349613/goldbach-integer-parity/blob/5a3f626815308afce61096816906dbcece6adf2f/obstructions/20261230-mars102574-max-%E5%8D%95%E4%BE%A7%E7%B4%A0%E6%95%B0%E5%B9%B3%E7%A7%BB%E5%9B%9B%E7%82%B9%E7%BB%84%E7%9A%84%E5%B8%A6%E5%8F%B7%E8%83%BD%E9%87%8F%E4%B8%8E%E6%B8%85%E9%9B%B6%E4%BB%A3%E4%BB%B7.md
[pr33]: https://github.com/429349613/goldbach-integer-parity/blob/b5c5357cde77c13647209c55690b90056065984f/obstructions/20261230-mars102574-max-%E5%9B%BA%E5%AE%9A%E4%BD%99%E7%B1%BB%E5%A4%9A%E6%A1%A3%E9%A2%84%E6%B5%8B%E7%9A%84%E6%9C%80%E4%BC%98%E8%A6%86%E7%9B%96%E7%8E%87%E4%B8%8E%E5%AF%8C%E4%B8%AD%E5%BF%83%E9%9A%9C%E7%A2%8D.md
[pr35]: https://github.com/429349613/goldbach-integer-parity/blob/ea522bccbe50d2a660cf10f770494cb9e9b335fc/obstructions/20261230-mars102574-max-%E7%9C%9F%E7%B4%A0%E6%BA%90%E4%B8%AD%E5%A4%AE%E7%AA%97%E4%B9%98%E6%B3%95%E8%83%BD%E9%87%8F%E4%B8%8E%E5%B0%BA%E5%BA%A6%E4%B8%8D%E5%8F%98%E5%85%AC%E5%9B%A0%E5%AD%90%E5%AF%B9%E5%81%B6%E8%BE%B9%E7%95%8C.md
[pr39]: https://github.com/429349613/goldbach-integer-parity/blob/93a2ac5ce013306c10bde53f50967f8cbaccd15a/obstructions/20261231-mars102574-max-%E8%B7%A8%E5%BD%92%E7%BA%A6%E7%AE%97%E5%AD%90%E6%A1%A5%E4%B8%8E%E6%97%A0%E6%A0%87%E8%AE%B0%E7%B2%97%E8%A1%A5%E6%95%B0%E5%8F%8A%E9%A1%B6%E5%AF%BC%E5%AD%90%E5%A3%81%E5%9E%92.md
[pr40]: https://github.com/429349613/goldbach-integer-parity/blob/41ea945b513bc29a48db71b769cdd73cc4d7976a/obstructions/20261231-mars102574-max-%E9%A1%B6%E5%AF%BC%E5%AD%90%E9%9B%86%E4%BD%93%E7%9B%B8%E4%BD%8D%E5%9B%9B%E6%97%8F%E6%B3%95%E5%88%99%E4%B8%8EL1%E5%8F%8AM1%E8%B0%B1%E6%A1%A5%E6%96%AD%E5%B1%82.md
[pr41]: https://github.com/429349613/goldbach-integer-parity/blob/1f1cf1efe3a964742f9651166bbc7075a96fa46d/obstructions/20261231-mars102574-max-IP54%E4%BD%99%E9%A1%B9M3%E9%9D%9E%E6%9C%AC%E5%8E%9F%E6%9E%81%E7%82%B9%E5%A2%99%E4%B8%8EM4%E9%A2%86%E5%9C%88%E5%8F%98%E5%88%86%E5%8F%91%E6%95%A3%E5%8F%8AM6%E9%98%88%E5%80%BC%E5%A3%81%E5%9E%92.md
