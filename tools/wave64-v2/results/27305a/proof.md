# 27305a 的逐偶必要条件与过半素因子积分

**来源和署名。** 本文由项目复核方 hq-owner 独立推导与复算，未由 Wave64 署名。原题、符号分组和既有合账出自 Wave64《奇偶障碍研究读本 · 27305a 及六个相关上界》[第四章](https://github.com/Hengbote/wave64-parity/blob/add24562c39fb1b0d52249ee8c96efd513a73cb8/notes/04.md#L68-L71)。可在同一固定提交的 [原始资料](https://github.com/Hengbote/wave64-parity/blob/add24562c39fb1b0d52249ee8c96efd513a73cb8/docs/index.html) 内按 full 对象的键查阅 W90001 的题面、W45507 第 206–218 行的原读数、W12343 §§1–4 的两素短模均值、W12578 §§2、8.2、10 的原传递、W45525 §2 的两支合账、W45640 §2 的截面归一和 W45681 §§1–2 的过半支计算。

本文针对下式 (2) 定义的独立读数重证整数传递，并在过半支保留实际分母。所需两素短模估计、差分平方的截面及尾项复算一并给出。标准输入为 Mertens 定理、具有任意固定对数精度的素数定理、Siegel–Walfisz 定理、乘法大筛和经典分析恒等式。未引入猜想性分布假设。

## 1. 题面、结论和读数

取充分大偶数 \(N\)，\(I=[N/3,2N/3]\cap\mathbb Z,\ L=\log N,\ t(u)=\log u/L,\ U=\lfloor\sqrt N\exp(-2L^{2/3})\rfloor\)。计有序 \(m,N-m\in I\)，两者均为两枚素数之积，四枚因子均 \(>N^{1/3}\)，两端较小因子均 \(\le U\) 且至少一枚 \(>N^{.4}\)。所得 \(C_N\) 的待证上界是 \(.378V\)，其中
\[
 V=|I|\frac{\varphi(N)}{N}\!\!\prod_{p\le\sqrt N,\ p\nmid N}(1-2/p),\quad
 \Sigma=\frac N{\varphi(N)}\prod_{p\nmid N}\left(1-\frac1{(p-1)^2}\right),
 \qquad M=\frac{N\Sigma}{3L^2}.
\]
乘积变量为素数。由 \(1-2/p=(1-1/p)^2(1-1/(p-1)^2)\)、Mertens 素积定理及超过 \(\sqrt N\) 的素因子在 \(N\) 中至多一枚，\(V/M=v+o(1)\)，\(v=4e^{-2\gamma}\)。这里 \(\Sigma\) 有绝对正下界。

**结论。** 沿任何 \(C_N>.378V\) 的无穷序列，下文真实读数均满足
\[
 \liminf H_N^\star\ge .00898231182.
\]
因此若独立证明 \(\limsup H_N^\star\le .00898231\)，则原目标对每个充分大偶数成立。这里没有证明该上极限。为避免把不同有限筛权视作完全相同，单列读数定义。

写 \(N=pk+aq\)，\(p,a,q\) 真素，\(pk,aq\in I,\ N^{1/3}<p<a\le U,\ a>N^{.4},\ (paq,N)=1\)。\(q>a\) 自动成立。AB 限 \(t(p)\le.4\)，BB 限 \(t(p)>.4\)。每件计原始 \((p,k,a,q)\) 四元组一次，同一 \(k\) 可以有多个 \(p\)。记各支 \(k\) 也为素时的总数为 \(Z_{AB},Z_{BB}\)。不互素的原题表示有共同素因子整除 \(N\) 且 \(>N^{1/3}\)，至多两种，故共 \(O(N^{2/3})\) 个。其余短标不能相等，且 \(U^2<N/3\) 保证同侧较大素数必大于 \(U\)，所以
\[
 C_N=2(Z_{AB}+Z_{BB})+O(N^{2/3}).                                   \tag{1}
\]

置 \(e_0=10^{-10},\sigma=10^{-16}\)。AB 与 BB 的原支区间为 \((1/3,.4),(.4,.5)\)，各自向内去掉两端 \(e_0\) 得开区间 \(J\)。在对应支取
\[
 x=1-t(k)\in J,\qquad r=r(x)=(.5-x)/2,\qquad
 s(x)=\begin{cases}\log(3/2)&AB,\\\log((1-x)/x)&BB.\end{cases}
\]
对平方自由 \(k\)，令 \(y_i=t(p_i)\) 遍历其素因子，\(j\) 是枚数，\(\sum y_i=1-x\)。写
\[
 G_r(\mathbf y)=\left|\prod_i\Delta_{y_i/r}b(0)\right|^2,\quad
 \Delta_vb(t)=b(t)-b(t+v),\quad b(t)=(1-t)_+^2.
\]
先作差分再取值。保留条件 \(\mathcal R_j(x,\mathbf y)\) 为所有 \(y_i>\sigma\)，还要求

- AB 取 \(2\le j\le7\)，去掉 \(j=2\) 且两枚 \(y_i\le1/3\) 的位置。
- BB 若 \(\max y_i>1/2\)，取 \(2\le j\le3\)，其余取 \(2\le j\le11\)。

各支实际量 \(T\) 为这些保留四元组的 \(\sum G_r/M\)。中心和读数定义为
\[
 C_{\rm ret}=\int_J\!\frac{s(x)}x
 \sum_{j\ge2}\frac1{j!}\int_{\sum y_i=1-x}
      1_{\mathcal R_j}G_r(\mathbf y)\frac{dy_1\cdots dy_{j-1}}{\prod_i y_i}\,dx,
 \qquad H_N^\star=\sum_{\rm AB,BB}(C_{\rm ret}-T).                   \tag{2}
\]
连续轴均为正数。所有实际和都是原始单位权真素数表上的加权观测，不使用改权反模型。若以 Wave64 的有限 \(g_f\) 或仅取完整倍段替换 (2)，需另核有限权与极限权的统一逼近及边界。本稿定理只使用 (2)。

## 2. 短模输入按所需范围复证

设 \(X=N\)，\(A,C,\eta>0\) 任固定。取两素 \(l_1,l_2\ge X^\eta\)，各自有独立的区间，乘积落在 \([X/4,3X/4]\) 的一个区间。在模 \(m\) 的任意单位类计两素有序积，以同窗 \(\iint du\,dv/(\log u\log v)\) 除 \(\varphi(m)\) 作主项。每个模数上对三窗及单位类取最大绝对误差 \(E_m\)，则对足够大的 \(B=B(A,C,\eta)\)
\[
 \sum_{m\le\sqrt X/L^B}\tau(m)^C E_m\ll X/L^A.                    \tag{3}
\]
只需常规的 Siegel–Walfisz、乘法大筛和素数定理。精确使用的是固定 \(D,F\) 时本原非主 \(\chi\bmod r,\ r\le(\log U)^D\)，\(p\asymp U\) 任意子区间的 \(\sum\chi(p)\ll_{D,F}U/\log^F U\)，以及长度 \(U\) 序列的本原特征二矩带 \(r/\varphi(r)\) 权和至 \(R\)，上界 \(\ll(U+R^2)\Vert a\Vert_2^2\)。

一个整数的有序双素分解至多两种，故 \(E_m\ll X\tau(m)/m\)。由 \(\sum_{m\le X}\tau(m)^u/m\ll_u L^{O_u(1)}\)，先按任意高对数精度删 \(\tau(m)>L^{F_1}\) 的模，余下只需证明无权版本且加足 \(CF_1\) 精度。以 \(1+L^{-G}\) 的公比分格，两轴合计 \(O(L^{2G+2})\) 个矩形。非负内外覆盖的连续差仅在两轴或乘积端点的相对宽度 \(O(L^{-G})\) 处，故总费用 \(\ll XL^{1-G}\sum_m1/\varphi(m)\ll XL^{2-G}\)。这一步容许事后逐模选窗。

固定矩形 \(l_i\asymp U_i,\ U_1U_2\asymp X\)。主特征删每轴至多 \(O(L)\) 枚非单位素，求和费用 \(\ll(U_1+U_2)L^2\)，余下按普通素数定理。非主写 \(m=hr\)，导子为 \(r>1\)，固定 \(h\) 将 \((l_i,h)=1\) 各吸入本轴。因 \(\varphi(hr)\ge\varphi(h)\varphi(r)\)，小导子 \(r\le L^{F_2}\) 用上段 Siegel–Walfisz，删 \(l_i\mid h\) 损失 \(O(L)\)。大导子 \(r\asymp R\) 用两次乘法大筛和 Cauchy，其 \(1/\varphi(r)\) 内和为
\[
 \ll R^{-1}\sqrt{(U_1+R^2)U_1(U_2+R^2)U_2}
 \ll X(1/R+U_1^{-1/2}+U_2^{-1/2}+R/\sqrt X).
\]
再付 \(O(L^2)\) 的 \(h\) 权和与导子倍段。依次选 \(F_1,G,F_2,B\)，最后选素数定理精度，得到 (3)。

## 3. 直接构造两种对角平方权

固定任意正幂下限，取 \(D\le N^{1/4},\ \log D\gg L\)。仅在与偶数 N 互素的平方自由数上定义乘性函数
\[
 \rho(p)=1/(p-1),\qquad g(p)=\rho(p)/(1-\rho(p))=1/(p-2).
\]
以下除数均满足该限制。取 \(F(d)=1-\log d/\log D\) 或 \(F(d)=1\)，用于 \(d\le D\)。令
\[
 S=\sum_{d\le D}g(d)F(d),\quad
 \lambda_d=\mu(d)\frac{g(d)}{\rho(d)S}
       \sum_{\substack{l\le D/d\\(l,d)=1}}g(l)F(dl),\qquad
 W(k)=\left(\sum_{d\mid k,\ d\le D}\lambda_d\right)^2 .
\]
于是 \(\lambda_1=1,\ |\lambda_d|\le \tau(d)\)。记 \(z_r=\sum_{r\mid d}\lambda_d\rho(d)\)。由 \(\lambda_d\rho(d)=\mu(d)\sum_{d\mid h,\,h\le D}g(h)F(h)/S\) 对 \(r\mid d\mid h\) 求和，反演给 \(z_r=\mu(r)g(r)F(r)/S\)。由 \(1/\rho((d,e))=\sum_{r\mid(d,e)}1/g(r)\)，有
\[
 Q_D=\sum_{d,e}\lambda_d\lambda_e\rho([d,e])=\sum_r z_r^2/g(r)
     =\frac{\sum_r g(r)F(r)^2}{S^2}.                              \tag{4}
\]

给定偶整数 \(m\le N^2\)，一致有
\[
 \sum_{d\le T,(d,m)=1}\mu^2(d)\!\prod_{p\mid d}\frac1{p-2}
   =\frac{\log T}{\Sigma(m)}+O((\log\log(3N))^3),\quad 1\le T\le N.
\]
这里求和从一开始就排除 2。证法为将其被加数写成 \(1/n\) 与乘性 \(h\) 的卷积。\(p\mid m\) 时 \(h(p)=-1/p\)，\(p\nmid m\) 时 \(h(p)=2/(p(p-2)),\ h(p^2)=-1/(p(p-2))\)，其余正幂系数为零。故 \(\sum h=1/\Sigma(m)\)，并有 \(\sum|h(d)|(1+\log d)\ll(\log\log(3N))^3\)。后式由分割 \(p\mid m\) 于 \(p=(\log N)^2\)，低段用 Mertens 和 \(\sum_{p\le y}\log p/p=O(\log y)\)，高段用 \(\sum_{p\mid m}\log p\le2L\)。再作调和求和即得。此处 \(\Sigma(m)\ll\log\log(3N)\) 同理。

分部求和给线性 \(F\) 的 \(S\sim\log D/(2\Sigma)\)，分子 \(\sum gF^2\sim\log D/(3\Sigma)\)。常数 \(F\) 两者均 \(\sim\log D/\Sigma\)。相应
\[
 Q_D=\frac{\Sigma}{\log D}
 \begin{cases}4/3+o(1)&F\text{ 线性},\\1+o(1)&F=1.\end{cases}           \tag{5}
\]
线性 \(F\) 在 \(m=Nd,T=D/d\) 处的内和为
\((\log(D/d))^2/(2\Sigma(Nd)\log D)+O((\log\log(3N))^3)\)。
\(\Sigma(Nd)/\Sigma(N)=g(d)/\rho(d)\)。故对任意固定 \(\omega(d)\) 上限，一致有
\[
 \lambda_d=\mu(d)b(\log d/\log D)+o(1).                            \tag{6}
\]
用 \(b\) 的零延拓可把 (6) 用于所有平方自由 \(d\mid k\) 超出 \(D\) 的项，约定该时 \(\lambda_d=0\)。

## 4. 逐偶校准和两端支出

先覆盖每支的所有短标合法而 \(x=1-t(k)\notin J\) 的真素商记录。因 \(x-t(p)=-\log(pk/N)/L=O(1/L)\)，用短标 \(t(p)\) 在该支两端各取宽 \(e_0+O(1/L)\) 的带即可，包括 \(x\) 刚越出原支的情形。交换两端，以真素 \(p,k\) 为源，对 \(N-pk=aq\) 取常数 \(F\) 的平方权，\(D=N^{1/4}\exp(-\sqrt L)\)。所有实际表示上 \(W(N-pk)=1\)，且给定 \(p,k\) 后 \(a<q\) 唯一。放宽为全部两素源得到上界。展开 (4)，模数为 \([d,e]\le D^2\)，同一模的绝对系数和 \(\le 8^{\omega([d,e])}\)（每素有三种非空指派，分别付 2、2、4），故可用 (3)。主积分按 \(p=N^u,\ pk\in I\) 换元，再由 (5) 除 M 得
\[
 \frac1M\#\{\text{本支真素商边缘记录}\}
 \le 4\int_{\rm 两端带}\frac{du}{u(1-u)}+o(1)
 \le4\cdot2e_0\cdot4.5+o(1).                                    \tag{7}
\]
这里 \(k\) 是真素，长短关系不再需要，未用额外不等式缩小积分。端带的 \(O(1/L)\) 增宽在 (7) 中归入 \(o(1)\)。\(N-pk\) 与 N 不互素的新增位置也无妨，因平方非负。

对内域 J 作固定有限分割，网格宽度至多 \(\xi\)。以下以 \([l,b_1]\) 记子区间的两端，分割点只归右格，原开区间的端点均不取。每格取线性 \(F\)，\(D=N^{r(b_1)}\exp(-\sqrt L)\)。对所有 \((p,k,a,q)\) 求和 \(W(k)\)，放宽 \(a,q\) 对 N 的单位限制，仍限制 \((p,N)=1\)。同一 \(k\) 的不同 \(p\) 始终计重。展开后
\[
 aq\equiv N\bmod p[d,e],\quad p[d,e]\le \tfrac23\sqrt N\exp(-2\sqrt L).
\]
因为 \(p>N^{1/3}\) 且 \([d,e]\le N^{1/6}\)，\(p\) 从模数唯一恢复。固定 \(p\) 后 \(a\) 的标签区间与 \(aq\) 的乘积区间分别确定，\(q\ge N^{1/4}\) 自动。由 (3)，全体付 \(o(M)\) 后主项恰为
\[
 Q_D\!\sum_p\frac1{p-1}\iint\frac{da\,dq}{\log a\log q}
\]
配相应真支窗口。换元 \(|dq|=p\,dk/a\)，固定实 \(k\)，有 \(N/(3k)\le p\le2N/(3k)\)。因 x 在固定内域，充分大时这些 \(p\) 已在合法支且小于 \(U\)。在 AB 上积分 \(a\in(N^{.4},U]\)，在 BB 上积分 \(a\in(p,U]\)。由于 \(t(q)=1-t(a)+O(1/L)\)，两者的 \(\int da/(a\log a\log q)\) 均为 \((s(x)+o(1))/L\)，一致于本域。素数定理给相应 \(\sum_p p/(p-1)=(1+o(1))N/(3kxL)\)，去 \(p\mid N\) 的费用可忽略。以 \(|dk|/k=L\,dx\) 和 (5)，得子区间全部平方质量除 M 为
\[
 (4/3+o(1))\int_l^{b_1}\frac{s(x)}{x r(b_1)}dx+o(1).
\]
同法在整支内域取常数 \(F,\ D=N^{\sigma/2}\)。此时 \(p[d,e]\ll N^{.5-e_0+\sigma}\)，仍在 (3) 中。故全部 \(P^-(k)>N^\sigma\) 的真实指派数为 \(O_\sigma(M)\)，因为平方在这些位置恰为 1。

原素商在每个子区间内也有 \(W(k)=1\)。同一个平方的剩余非负项中仅保留 (2) 的合数商即可。在这些位置每个 \(k\) 最多有 11 枚素因子，且与 N 互素，因而 (6) 及 \(b\) 的 Lipschitz 性给
\(W(k)=G_{r(x)}(\mathbf y)+O_{e_0}(\xi)+o(1)\) 一致成立。用前段真实指派数上界，先令 \(N\to\infty\)，再取 \(\xi\downarrow0\)，结合 (7)，证明每支
\[
 \limsup (Z/M+T)\le C_{\rm all}+4\cdot2e_0\cdot4.5,\qquad
 C_{\rm all}=\frac43\int_J\frac{s(x)}{x r(x)}dx.                    \tag{8}
\]
不在证明前提中假定 T 已有下界。

## 5. 基于全截面的直接付费

附录甲 §1  自证 \(F_j\) 完整截面恒等式。令 \(R=(1-x)/r=2+1/(.5-x)\)，变元 \(y_i=r v_i\) 给固定 \(x\) 各层总和 \(\sum_jF_j(R)/r=4/(3r)\)，即 (8) 的 \(C_{\rm all}\)。这些积分没有整数实测的极限交换。按层截去 \(C_{\rm ret}\) 时全部费用都来自非负积分。

**第一层。** 极限权为 1，满支上盖 \(\int s(x)dx/[x(1-x)]\) （第 1 层的 \(1/(1-x)\) 来自唯一素轴）在 AB 和 BB 依次为 \(AB,B^2/2\)，其中 \(A=\log(4/3), B=\log(3/2)\)。

**小轴。** 标记一枚 \(v_i=v\le\sigma/r\)，对所有这样的标记求和，允许重复计算。对剩余轴在 \(R-v>2\) 施用附录甲 (A1)，取核 \(\Delta_v b\)，其导数平方积分为
\[
 \int_0^\infty|b'(t)-b'(t+v)|^2dt=4v^2-\tfrac83 v^3\le4v^2 .
\]
指定任一枚使 \(1/j!\) 化为 \(1/(j-1)!\)。忽略无余轴的空情形，逐 \(x\) 相对完整截面成本至多
\[
 \frac34\int_0^{2\sigma/e_0}4v^2\,dv/v=6(\sigma/e_0)^2 .
\]
几乎处处的截面恒等式足够，因为固定 \(v\) 时 \(x\mapsto R-v\) 在开区间内光滑严格递增且导数不为零，可用 Tonelli。两支分别有 \(C_{\rm all}<29\)，例如放到满域，依次为 \(16B\log2/3\) 与 \((16/3)\sum_{l\ge1} H_l/(l3^l)\)，其中 \(H_l\le l\)。连同 (7) 每支损失小于 \(4.296\cdot10^{-9}\)，此处采用较松的统一上界。

**AB 和 BB 的其余删除。** \(dx/(x r)=4\,dR/(R-4)\)，所以 AB 保至第 7 层和 BB 保至第 11 层的满域尾分别为附录乙 §2 的 \(T_7,U_{11}\)。AB 的第 2 层平衡支两枚都大于 \(r\)，权为 1，按较小轴从 \(1-x-1/3\) 至 \((1-x)/2\) 积分即
\[
 E_{AB}=B\int_{1/3}^{.4}\frac{\log((1/3)/(2/3-x))}{x(1-x)}dx.
\]
BB 在过半支再删第 4 至 11 层，以附录甲 (A3) 的 \(E_{\rm BB}^*\) 付第 4 层起全部，允许重付交集。合并 (8) 两支，若沿原题越线的无穷序列，则由 (1)
\[
 \liminf H_N^\star\ge
 .189v-AB-B^2/2-T_7-U_{11}-E_{AB}-E_{\rm BB}^*-2(4.296\cdot10^{-9})
 >.00898231182 .
\]
最后数值由文末程序在 \(10^{-220}\) 向外定点和有理区间下核算。

## 6. 结论的使用范围

只有 \(C_N\) 的合题越线假设。式 (1) 给两支总和至少为 \(.189v+o(1)\) 倍的 \(M\)，并不要求各支分别越线。式 (8) 给 \(C_{\rm ret}-T\ge Z/M-(C_{\rm all}-C_{\rm ret})-4\cdot2e_0\cdot4.5+o(1)\)。两式使用同一真表，不能把裸 SS 计数换入 (2)。

本稿没有证明 \(H_N^\star\) 的所需上界。改用原作者的有限筛权 \(g_f\) 或只计完整倍段，需要另证足够精确的权差与端点比较。这里不对原 \(H_N\) 声明新常数，不据此判定七道上界或双素数存在性。

## 附录甲 §1　差分平方的完整截面可以独立求出

令 \(b(t)=(1-t)_+^2\)（\(t\ge0\)），\(\Delta_y b(t)=b(t)-b(t+y)\)，定义非负截面
\[
 F_j(w)=\frac1{j!}\int_{\sum y_i=w,\ y_i>0}
 \frac{(\Delta_{y_1}\cdots\Delta_{y_j} b(0))^2}{\prod y_i}\,dy_1\ldots dy_{j-1}.
\]
使用上述截面定义，无需再乘 \(w\)。

对所有 \(s>0\)，含空轴的平方和
\[
 b(0)^2+\sum_{j\ge1}\int_0^\infty e^{-sw}F_j(w)dw
 = b(0)^2+\frac1s\int_0^\infty e^{-st} b'(t)^2dt. \tag{A1}
\]
证明先极化为指数函数 \(e^{-xt},e^{-yt}\)，取 \(x,y\) 非负整数。左边为
\[
 \exp\!\int_0^\infty e^{-sv}(1-e^{-xv})(1-e^{-yv})\,dv/v
 =\frac{(s+x)(s+y)}{s(s+x+y)}
 =1+\frac{xy}{s(s+x+y)}.
\]
对 \(e^{-t}\) 的实多项式再用双线性。把 \(b(-\log z)\) 在 \(z=0\) 定为零，可得 \([0,1]\) 的 \(C^1\) 函数。用多项式一致逼近其一阶导，再积分并匹配初值，得多项式在函数与一阶导数上都一致收敛。把 (A1) 用于两次逼近之差，左侧各层组成的 \(L^2\) 直和中得到 Cauchy 列。每个固定层差分逐点收敛，直和极限逐层为原差分，故可取极限。Tonelli 和 Laplace 变换唯一性给出几乎处处
\[
 \sum_{j\ge1}F_j(w)=\int_0^w b'(t)^2dt
 =\frac43[1-(1-w)_+^3].
\]

只需余量 \(G(w)=\sum_{j\ge3}F_j(w)\)。对 \(w\le1\) 三阶差分恒为零。对 \(w=1+u\), \(0<u<1\)，\(F_1=1/w\)。两轴同小的区间是 \(u<y<1\)，另一轴为 \(w-y\)，差分为 \(2y(w-y)-u^2\)。一大一小有两个方向，归并后
\[
 F_2=\int_u^1\frac{(2y(w-y)-u^2)^2}{2y(w-y)}dy
       +\int_0^u\frac{y(2-y)^2}{w-y}dy.
\]
逐项积分得
\[
 G(1+u)=\frac u{1+u}-\frac{u^2}2+\frac{u^3}6
 -(1+u)(1-u)^2\log(1+u)+\frac{u^4\log u}{1+u}. \tag{A2}
\]
这里直接用完整截面减两层，避免分别估计第三层及其余各层的总价。

## 附录甲 §2　把过半素轴原分母留在积分中

写 \(x=1-t(k)\in(.4,.5),\ h=.5-x,\ r=h/2,\ s_0=1-x\)，短标权 \(\ell(x)=\log((1-x)/x)\)。在 BB 真表校准的连续中心中，商第 \(j\) 层来自
\[
 \frac{\ell(x)}x\,dx\;\frac1{j!}
 \int_{\sum t_i=s_0}\frac{(\prod_i\Delta_{t_i/r} b(0))^2}{\prod_i t_i}
 dt_1\ldots dt_{j-1}.
\]
此处 \(\prod_i\Delta_{t_i/r}\) 先作用于函数再在零处求值。过半轴唯一，\(j\) 种指定抵消 \(j!\) 中一因子。该轴的平移超出支撑，差分作用等于恒等。余下 \(n=j-1\) 枚自由变量取 \(t_i=r y_i\)，其总长 \(rw\) 须小于 \(h\)，即 \(w<2\)。被消去的大轴带来 \(1/(s_0-rw)\)，这一项依赖 \(x,w\)。由非负性，放宽内距和短轴限后 \(j\ge4\) 全部应扣的中心至多为
\[
 E_{\rm BB}^*=\int_{.4}^{.5}\frac{\ell(x)}x dx
 \int_0^2 \frac{G(w)}{s_0-rw}\,dw
 =2\int_{.4}^{.5}\frac{\ell(x)}x dx
 \int_0^1\frac{G(1+u)}{1+h(1-u)}du. \tag{A3}
\]
已在全层尾 \(U_{11}\) 付过的交集仍容许再付一次。这里在连续非负中心上放宽，实际整数仍用原内缩和重数。若直接用 2 代替 \(1/(s_0-rw)\)，就回到原删价上盖。

设 \(m_j=\int_0^1(1-u)^jG(1+u)du,\ C_j=2\int_{.4}^{.5}h^j\ell(x)\,dx/x\)。因 \(0\le h(1-u)\le.1\)，(A3) 夹在 \(\sum_{j=0}^J(-1)^jm_jC_j\) 的 \(J=19,20\) 两个值之间。

## 附录甲 §3　仅用有理数的核验

令
\[
 a_n=\int_0^1\frac{u^n}{1+u}du,\quad b_n=\int_0^1\frac{u^n\log u}{1+u}du,\quad
 c_n=\int_0^1u^n\log(1+u)du.
\]
则 \(a_0=\log2,\ b_0=-\pi^2/12\)，且 \(a_n=1/n-a_{n-1},\ b_n=-1/n^2-b_{n-1},\ c_n=(\log2-a_{n+1})/(n+1)\)。式 (A2) 的 \(u^i\) 矩为
\[
 a_{i+1}-\frac1{2(i+3)}+\frac1{6(i+4)}
       -c_i+c_{i+1}+c_{i+2}-c_{i+3}+b_{i+4}.
\]
用二项式得 \(m_j\)。\(\log2=2\operatorname{atanh}(1/3)\) 和 Machin 公式各取 60 项，尾部用几何级数或首个遗漏项。若对数和 \(\pi\) 的误差各不超过 \(l,p\)，则 \(m_j\) 误差不超过 \(2^j(9l+p)\)。另取 \(y=1-2x\) 展开
\[
 C_j=2^{2-j}\sum_{k\ge1}
 \frac{\sum_{1\le t\le k,\ t\ {\rm odd}}1/t}{(k+j+1)5^{k+j+1}}.
\]
在 \(k=45\) 截止后尾小于 \(5^{-46}\)，这里用分子至多 \(k\)。程序还用
\[
 H_n-\log n-\frac1{2n}+\frac1{12n^2}-\frac1{120n^4}
 <\gamma<
 H_n-\log n-\frac1{2n}+\frac1{12n^2}
\]
在 \(n=512\) 处夹逼欧拉常数。该不等式可用 Euler–Maclaurin 交错余项，或对两边各自作相邻差并以 \(1/(2n+1)\) 展开对数。指数用交错尾。文末复算程序给出以下区间。

| 连续中心或辅助量 | 向外舍入 |
|---|---|
| \(e^{-2\gamma}\) | [0.3152367516871169, 0.3152367516871934] |
| 全部改用 2 的旧几何上盖 | [0.0056109047661186, 0.0056109047661187] |
| 保留分母的 (A3) | [0.00551676962642973425, 0.00551676962642973426] |


表中第二行是把 (A3) 的分母倒数直接上界成 2 后，本次对相应连续积分的重新计算。它与原稿公布的保守向上截短常数有别，最终数值只用第三行。

## 附录乙 §1　截面生成式

记 \((a)_n\) 为上升阶乘。为 \(F_j\) 加权 \(z^j\) 后，附录甲 §1 的极化给出 Laplace 乘子 \(((s+x)(s+y)/(s(s+x+y)))^z\)。对实 \(0<z<1\)，用
\[
 (s+x)^z=(s+x)\int_0^\infty\frac{t^{-z}e^{-(s+x)t}}{\Gamma(1-z)}dt
\]
并对 \((s+x+y)^{-z}\) 用相应的 Gamma 积分。对指数多项式，求和后得到
\[
 \frac{s^{-z}}{\Gamma(z)}
 \int_0^1 u^{z-1}e^{-su}
 \left[\int_0^{1-u}
 \frac{t^{-z}e^{-st}}{\Gamma(1-z)}
 (s b(u+t)-b'(u+t))\,dt\right]^2du.
\]
严格说指数多项式阶段两个上限都是无穷，按附录甲 §1 通过一致 \(C^1\) 逼近取极限时用指数衰减控制，才可以依 \(b\) 支撑写成上述有限区间。左侧的平方和因 \(0<z<1\) 直接受 (A1) 的 \(z=1\) 范数控制。

对 \(R>2\) 逆变换，\(s^{-z}\) 对应 \(R^{z-1}/\Gamma(z)\)，乘 \(s^j\) 对应其分布导数。总位移 \(u+t+t'\le 2\)，在开域 \(R>2\) 中只是通常微分。把位移核先绕 \(R-u\) 展开，再绕 \(R\) 展开，先后半径比分别不超过 \(2/R,1/R\)。一次 \(t\) 积分按 Beta 公式给第 \(a\) 阶导数系数
\[
 \frac{2(1-u)^{a+2-z}(-1)^a}{\Gamma(a+3-z)}
 \left(\frac{(1-z)_a}{a!}
 -1_{a\ge1}\frac{(1-z)_{a-1}}{(a-1)!}\right)
 =\frac{2(1-u)^{a+2-z}(-1)^a(-z)_a}{\Gamma(a+3-z)a!}.
\]
另一个 \(t'\) 积分同理。最后 \(u\) 积分为 \(\mathrm B(z+c,5-2z+a+b)\)。合并即
\[
 \sum_{j\ge1}z^jF_j(R)=\frac zR K_D(z)(R/D)^z\sum_{n=0}^\infty\frac{q_n(z)}{R^n},
\quad K_D(z)=\frac{4D^z\Gamma(5-2z)}{\Gamma(3-z)^2\Gamma(5-z)\Gamma(1+z)},
\]
\[
 q_n(z)=\frac{(1-z)_n}{(5-z)_n}\!
 \sum_{a+b+c=n}
 \frac{(5-2z)_{a+b}(-z)_a(-z)_b(z)_c}
 {(3-z)_a(3-z)_b a!b!c!}.
\]
等式只需几乎处处，亦可先在实有理 \(z\in(0,1)\) 取共同满测集，再由收敛幂级数取系数。程序按 \(a+b\) 做一次卷积，再合 \(c\)。对 \(K_D\) 先算对数，常数项 0、一次项 \(\log D+11/12\)，第 \(j\ge2\) 项为
\[
 ((2^j-3-(-1)^j)\zeta(j)+2H_2^{(j)}+(1-2^j)H_4^{(j)})/j,\qquad
 H_m^{(j)}=\sum_{u=1}^m u^{-j}.
\]
\(\zeta(j)\) 由交错级数 Euler 变换取 104 项。第 \(k\) 阶带交替号的前向差分是 \(\int_0^1(1-x)^k(-\log x)^{j-1}dx/(j-1)!\in[0,1]\)，故尾不超过 \(2^{-104}/(1-2^{1-j})\)。

## 附录乙 §2　积分和截尾

令 \(A=\log(4/3), B=\log(3/2)\)。AB 的 \(T_7\) 是 \(16B\log2/3\) 减去下式的 \(z^1,\ldots,z^7\) 系数和，变量取 \(v=1-8/R\)：
\[
 z B K_8(z)\int_0^{1/3}\frac{(1-v)^{-z}}{1+v}
           \sum_{n\ge0}q_n(z)((1-v)/8)^n\,dv .
\]
BB 的 \(U_{11}\) 是 \((16/3)\sum_{l\ge1}H_l/(l3^l)\) 减去下式的 \(z^1,\ldots,z^{11}\) 系数和，\(H_l=H_l^{(1)}\)，变量取 \(y=12/R\)：
\[
 z K_{12}(z)\sum_{n\ge0}\frac{q_n(z)}{12^n}
        \sum_{l\ge1}\frac{H_l}{3^{l+1}(n+l+1-z)}.
\]
三种截断 \(n,l,v\) 都留到 \(D_0=76\)。在 \(|z|\le1\) 上，
\(\sum|q_n|t^n\le(1-t)^{-1}(1-2t)^{-7}\)，因为 \((5-2z)_m\) 取模至多 \((7)_m\)，其它升阶乘比值逐项至多 1。取 \(t=1/4\) 得上界 171，故 AB 的 \(n\) 尾至多 \(171/2^{D_0+1}\)。在 \(|v|=2/3\) 上，被积式至多 \(9(1-5/24)^{-1}(1-10/24)^{-7}<600\)，其中 \(|(1-v)^{-z}|\le\exp(\sum_{j\ge1}|v|^j/j)=3\)，Taylor 后积分尾至多 \(200/2^{D_0}\)。BB 的 \(n\) 尾以 \(171/3^{D_0+1}\) 上盖，\(l\) 尾用 \(H_l\le l,\ |n+l+1-z|\ge l\)，故两式在乘 \(K_D\) 前每个系数的误差都不超过 \(1000/2^{D_0}\)。常数积分中 \(l\) 尾另付 \(2000/2^{D_0}\)。\(K_D\) 前 11 项的模和逐项核算小于 1000。内部用 \(10^{-220}\) 定点向外舍入，所有整数卷积保留 \(z^0,\ldots,z^{10}\)。因外面已有 \(z\)，截去更高次项不影响目标系数。

AB 另一删价令 \(v=3x-1\)，写成
\[
 E_{AB}=B\int_0^{1/5}-\log(1-v)\left(\frac1{1+v}+\frac1{2-v}\right)dv .
\]
两因子均展开至 39 次，几何尾相加在乘 \(B\) 前小于 \(4/5^{40}\)。

| 复算量 | 有理区间向外舍入 |
|---|---|
| \(T_7\) | [0.0049650244322224, 0.0049650244322226] |
| \(U_{11}\) | [0.0076442931357800, 0.0076442931357804] |
| \(E_{AB}\) | [0.0123645570942619, 0.0123645570942620] |

两段第一层分别应等于 \(AB\) 与 \(B^2/2\)，供检测反射、除以 \(R\) 及有序性误差。最终合并以式 (8) 后的统一界直接扣款，不使用原读数下的门槛常数。

### 复算代码 1/4

按顺序将全部 Python 代码块以一个空行连接，末尾加一个换行，存为 UTF-8、LF 格式的 check.py。以 Python 3.10 或更新版执行 `python -I -B check.py`，不加优化选项。只需标准库，无外部数据。代码全文 SHA256 为 937bcea2a8c469b09d576c6c641fb0ec3a1fb44bd13763a5dd49db470725a68c。

```python
"""Independent rational certificate for Wave64 V2 BB cap.
Python stdlib only; no network or external inputs. All displayed intervals are outward.
"""
from fractions import Fraction as Q
from math import comb, factorial

def atanh2(x, n=60):
    assert 0 < x < 1
    return 2*sum(x**(2*j+1)/(2*j+1) for j in range(n)), 2*x**(2*n+1)/(2*n+1)/(1-x*x)

def atan(x, n=60):
    assert 0 < x < 1 and n%2 == 0
    return sum((-1)**j*x**(2*j+1)/(2*j+1) for j in range(n)), x**(2*n+1)/(2*n+1)

def out(x, y, k=16):
    v = 10**k
    a, b = (x*v)//1, -((-y*v)//1)
    def f(t):
        return f"{t//v}.{t%v:0{k}d}"
    assert 0 < a <= b
    return "[" + f(a) + ", " + f(b) + "]"

log2, le = atanh2(Q(1,3))
a,ae = atan(Q(1,5))
b,be = atan(Q(1,239))
pi = 16*a-4*(b+be)
pie = 16*ae+4*be
assert 3 < pi < pi+pie < 4
assert le < Q(1,10**53) and pie < Q(1,10**73)

def gamma_factor():
    n=512
    high=sum(Q(1,j) for j in range(1,n+1))-9*log2-Q(1,2*n)+Q(1,12*n*n)
    low=high-9*le-Q(1,120*n**4)
    assert Q(1,2) < low < high < 1
    lo=sum((-2*high)**j/factorial(j) for j in range(30))
    hi=sum((-2*low)**j/factorial(j) for j in range(31))
    assert lo > Q(".315236751686")
    return lo,hi

def coefficients(N):
    a,b = [log2],[-pi*pi/12]
    for n in range(1,N+5):
        a.append(Q(1,n)-a[-1])
        b.append(-Q(1,n*n)-b[-1])
    c=[(log2-a[n+1])/(n+1) for n in range(N+4)]
    return [a[n+1]-Q(1,2*n+6)+Q(1,6*n+24)-c[n]+c[n+1]+c[n+2]-c[n+3]+b[n+4] for n in range(N+1)]

def certificate(N=20,K=45):
    assert N%2==0
    D=coefficients(N)
    st, err=Q(0),Q(0)
    tail_c=Q(1,5**(K+1)) # from inner Hodd(k)<=k
    for j in range(N+1):
        m=sum((-1)**i*comb(j,i)*D[i] for i in range(j+1))
        dm=2**j*(9*le+pie)
        C=sum(sum(Q(1,k) for k in range(1,i+1,2))/((j+i+1)*5**(j+i+1)) for i in range(1,K+1))*Q(4,2**j)
        assert 0 < m-dm < m+dm < 1 and 0 < C < 1
        st+=(-1)**j*m*C
        err+=dm+tail_c
        if j==0:
            print("old simplified geometric cap",out(st-err,st+err))
        if j==N-1:
            low=st-err
    print("retained denominator BB cost",out(low,st+err,20))
    assert Q("0.00551676962642973425") < low <= st+err < Q("0.00551676962642973426")
    return low,st+err
```

### 复算代码 2/4

```python
SCALE=10**220
N=76
K=10
class I:
    __slots__=('lo','hi')
    def __init__(self,a,b=None):
        if b is None: b=a
        self.lo=(a*SCALE)//1
        self.hi=-((-b*SCALE)//1)
        assert self.lo<=self.hi
    @staticmethod
    def raw(a,b):
        z=object.__new__(I)
        z.lo,z.hi=a,b
        return z
    def __add__(x,y):
        y=to(y)
        return I.raw(x.lo+y.lo,x.hi+y.hi)
    __radd__=__add__
    def __neg__(x):
        return I.raw(-x.hi,-x.lo)
    def __sub__(x,y):return x+(-to(y))
    def __rsub__(x,y):return (-x)+y
    def __mul__(x,y):
        if isinstance(y,int):
            return I.raw(x.lo*y,x.hi*y) if y>=0 else I.raw(x.hi*y,x.lo*y)
        y=to(y)
        c=x.lo*y.lo,x.lo*y.hi,x.hi*y.lo,x.hi*y.hi
        return I.raw(min(c)//SCALE,-(-max(c)//SCALE))
    __rmul__=__mul__
    def __truediv__(x,k):
        assert isinstance(k,int) and k>0
        return I.raw(x.lo//k,-(-x.hi//k))
    def __repr__(x):return out(Q(x.lo,SCALE),Q(x.hi,SCALE),16)
    def inside(x,lo,hi):
        assert Q(lo)*SCALE < x.lo <= x.hi < Q(hi)*SCALE
    def mag(x):return Q(max(abs(x.lo),abs(x.hi)),SCALE)
def to(x):return x if isinstance(x,I) else I(x)
def zero():return [I(0)]*(K+1)
def one():return [I(1)]+[I(0)]*K
def add(a,b):return [x+y for x,y in zip(a,b)]
def mul(a,b):return [sum((a[i]*b[j-i] for i in range(j+1)),I(0)) for j in range(K+1)]
def scale(a,k):return [x*k for x in a]
def div(a,k):return [x/k for x in a]
def timeslin(p,a,b):
    return [p[0]*a]+[p[j]*a+p[j-1]*b for j in range(1,K+1)]
def divlin(p,a,b):
    q=[p[0]/a]
    for j in range(1,K+1):q.append((p[j]-q[-1]*b)/a)
    return q
def harmonic(t,r=1):return sum(Q(1,i**r) for i in range(1,t+1))
def zeta(r):
    z=Q(0)
    m=104
    for k in range(m):
        z+=sum(Q((-1)**j*comb(k,j),(j+1)**r) for j in range(k+1))/2**(k+1)
    d=Q(1)-Q(1,2**(r-1))
    return I(z/d,(z+Q(1,2**m))/d)
def logratio(t):
    a,b=atanh2(t)
    return I(a,a+b)
A,B,ln2I=logratio(Q(1,7)),logratio(Q(1,5)),logratio(Q(1,3))
def Kcoeff(logD):
    a=[I(0),logD+Q(11,12)]
    for n in range(2,K+1):
        a.append((zeta(n)*(2**n-3-(-1)**n)+2*harmonic(2,n)+(1-2**n)*harmonic(4,n))/n)
    k=[I(1)]
    for n in range(1,K+1):
        k.append(sum((i*a[i]*k[n-i] for i in range(1,n+1)),I(0))/n)
    assert sum(y.mag() for y in k)<1000
    return k
```

### 复算代码 3/4

```python
def qcoeff():
    # Coefficients are maintained as polynomials in z to degree K.
    # n indexes the inverse-R expansion.
    ax=[one()]
    cx=[one()]
    dbase,gbase=one(),one()
    D=[]
    q=[]
    for n in range(N+1):
        if n:
            ax.append(div(divlin(timeslin(ax[-1],n-1,-1),n+2,-1),n))
            cx.append(div(timeslin(cx[-1],n-1,1),n))
            dbase=timeslin(dbase,n+4,-2)
            gbase=divlin(timeslin(gbase,n,-1),n+4,-1)
        v=zero()
        for i in range(n+1):v=add(v,mul(ax[i],ax[n-i]))
        D.append(mul(dbase,v))
        v=zero()
        for i in range(n+1):v=add(v,mul(D[i],cx[n-i]))
        q.append(mul(gbase,v))
    return q

def ABtail(q):
    # Integrate (1-w)^(-z)/(1+w) sum q_n ((1-w)/8)^n on [0,1/3].
    cut=[div(x,8**n) for n,x in enumerate(q)]
    poly=[]
    base=[one()]
    kernel=[]
    v=zero()
    for j in range(N+1):
        if j:base.append(div(timeslin(base[-1],j-1,1),j))
        kernel.append(base[j] if j==0 else add(base[j],scale(kernel[j-1],-1)))
        p=zero()
        for n in range(j,N+1):
            p=add(p,scale(cut[n],(-1)**j*comb(n,j)))
        poly.append(p)
        col=zero()
        for i in range(j+1):
            col=add(col,mul(poly[i],kernel[j-i]))
        v=add(v,div(col,(j+1)*3**(j+1)))
    val=mul(Kcoeff(ln2I*3),scale(v,B))
    tail=Q(1000,2**N)
    err=tail*1000*7
    print("AB first layer",val[0])
    assert (val[0]-A*B).mag() < Q(1,10**24)
    return 16*B*ln2I/3-sum(val[:7])+I(-err,err)
```

### 复算代码 4/4

```python
def BBtail(q):
    # Integral of q(R) and its product with the first 11 sections.
    coeff=[I(harmonic(j)/3**(j+1)) for j in range(1,N+1)]
    total=4*sum(v*3/(j+1) for j,v in enumerate(coeff))
    v=zero()
    for n in range(N+1):
        a=zero()
        for l,h in enumerate(coeff,1):
            a=add(a,[h/((n+l+1)**(j+1)) for j in range(K+1)])
        v=add(v,div(mul(q[n],a),12**n))
    val=mul(Kcoeff(ln2I*3+B),v)
    tail=Q(1000,2**N)
    err=tail*(1000*11+2)
    print("BB first layer",val[0])
    assert (val[0]-B*B/2).mag()<Q(1,10**24)
    return 4*total/3-sum(val)+I(-err,err)
def Eab():
    # B int_0^.2 -log(1-u) [(1+u)^-1+(2-u)^-1] du.
    val=sum(Q(1,n)*(Q((-1)**k)+Q(1,2**(k+1)))*Q(1,(n+k+1)*5**(n+k+1)) for n in range(1,40) for k in range(40))
    err=Q(4,5**40)
    return B*I(val-err,val+err)
if __name__=="__main__":
    q=qcoeff()
    t=ABtail(q)
    u=BBtail(q)
    eab=Eab()
    print("T_7",t)
    print("U_11",u)
    print("E_AB",eab)
    t.inside(".0049650244322224",".0049650244322226")
    u.inside(".0076442931357800",".0076442931357804")
    eab.inside(".0123645570942619",".0123645570942620")
    el,eh=certificate()
    lo,hi=gamma_factor()
    print("exp(-2 gamma)",out(lo,hi))
    v=I(lo,hi)*4
    e=Q(".000000004296")
    assert 8*Q(1,10**10)*Q(9,2)+174*Q(1,10**6)**2 < e
    res=v*Q(".189")-A*B-B*B/2-t-u-eab-I(el,eh)-2*e
    print("H-star lower bound before o(1)",res)
    res.inside(".00898231182",".008983")
```

### 实际输出

```text
AB first layer [0.1166450426074421, 0.1166450426074422]
BB first layer [0.0822009769465827, 0.0822009769465828]
T_7 [0.0049650244322224, 0.0049650244322226]
U_11 [0.0076442931357800, 0.0076442931357804]
E_AB [0.0123645570942619, 0.0123645570942620]
old simplified geometric cap [0.0056109047661186, 0.0056109047661187]
retained denominator BB cost [0.00551676962642973425, 0.00551676962642973426]
exp(-2 gamma) [0.3152367516871169, 0.3152367516871934]
H-star lower bound before o(1) [0.0089823118407410, 0.0089823118407993]
```
