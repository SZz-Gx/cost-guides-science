# 研究记录：三边线积、矩阵乘法张量的 subrank 与权重下界（第 2 条）

**日期** 2026-12-28 起，2026-12-29 更新　**任务** 接力说明第 2 条：在“≤4 项、每项权重 ≤W、局域线性映射、$Z\in\frac12\mathbb Z$、相对 Frobenius 误差 ≤1/384”下压低 $W<128$，或抬高下界 83。**性质** 结论 A0（W=124）与 A1（W=72log₂3）已严格；C、D 为人工/整数证明，D 的基础恒等式已 Lean 核验。

## 结论 A1（严格，当前最好）：$W=72\log_2 3\approx114.12$ 可达

**基础块（r=3，6 个坐标）**：六个三元组 $(p_a,q_a,r_a)$（a=0..5）取
$(0,0,0),(1,0,1),(0,1,2),(1,2,2),(2,2,0),(2,1,1)$。令 $A,B,C\in\{0,1\}^{6\times9}$ 满足
$A_{a,3p_a+q_a}=B_{a,3p_a+r_a}=C_{a,3q_a+r_a}=1$，其余为 0。则
$T[a,b,c]=(A\otimes B\otimes C)G_3=[p_a=p_b][q_a=q_c][r_b=r_c]=\delta_{abc}$，即 $\mathrm Q(M_3)\ge6$。
等价结构：$p,q,r$ 是 6 个元素上三个两两正交的 2+2+2 划分；解不孤立（逐行缩放族，12 维参数族，Jacobian 秩 132、零度 30）。

**张量幂（t=24）**：$G_3^{\otimes t}=G_{3^t}$，取 Kronecker 幂 $A^{\otimes t}$ 等（仍为 0/1 矩阵）得
三边各一条维数 $3^{t}$ 的线（权重 $3t\log_2 3$）→ $\mathrm{GHZ}_{6^t}$。取 $t=24$：
- 每项权重 $W=72\log_2 3\approx114.1173\le115$（$3^{72}\le2^{115}$）；
- 局域输入维数 $3^{48}\ge2^{64}=d$；输出块长 $6^{24}=4{,}738{,}381{,}338{,}328{,}616{,}896\le d$；
- 4 项放入 4 个互不相交块，$4\cdot6^{24}=18{,}953{,}525{,}353{,}286{,}467{,}584\ge2^{64}=18{,}446{,}744{,}073{,}709{,}551{,}616$（余量 2.75%），第 4 块用局域投影截断。
故 **$W\le72\log_23$**，$Z=Y\in\frac12\mathbb Z$，$G_0=0$，$L=0$，$m=4$。

**Lean**：`paper/anc/Capacity.lean` 以 `decide +kernel` 核验 6×6×6 全部 216 个分量恒等式，以及 `power_cover`（$4\cdot6^{24}\ge2^{64}$）、`local_dim`（$2^{64}\le3^{48}$）、`weight_bound`（$3^{72}\le2^{115}$）。张量幂的乘法性与块嵌入是文稿中的数学论证（未形式化）；手工/整数脚本（`lab/certify_m3/verify_exact.py`、本会话独立复算）均零违例。

## 结论 A0（严格，已被 A1 超过，保留为简洁替代）：$W=124$ 可达

4 个星形项（两线 $AB,AC$，每条维数 $r=2^{62}$），第 $k$ 项在 $A$ 把 $|i,i\rangle\mapsto e_{kr+i}$，其余 $|i,j\rangle\mapsto0$，$B,C$ 把 $i\mapsto e_{kr+i}$，覆盖 4 个长度 $2^{62}$ 的块。每项权重 124。Lean：`paper/anc/Star.lean`（一般 r 的四块指示函数恒等式 + 算术 124、$4\cdot2^{62}=2^{64}$）。

## 结论 B（等价性）：三边平衡线积的容量 $=\mathrm Q(\langle r,r,r\rangle)$

三边各一条维数 $r$ 的线（权重 $3\log_2 r$）。把局域映射写成 $A_i,B_j,C_k\in M_r$（$i,j,k<s$），则
$T_{ijk}=\langle C_k,A_i^{\mathsf T}B_j\rangle$。$T=\delta_{ijk}$ 等价于 $\langle s\rangle\le M_r$（三角形张量=按指标重排的 $r\times r$ 矩阵乘法张量）。故单块容量 $s_{\max}(r)=\mathrm Q(\langle r,r,r\rangle)$（Strassen subrank）；$M_r^{\otimes t}=M_{r^t}$ 给 $\mathrm Q(M_{r^t})\ge\mathrm Q(M_r)^t$。

## 文献坐标（2026-12-28 查询）

- Strassen 1987（J. Reine Angew. Math. 375/376, 406–443）：边界 subrank 下界 $\underline{\mathrm Q}(\langle m,m,m\rangle)\ge\lceil3m^2/4\rceil$。
- Kopparty–Moshkovitz–Zuiddam（CCC 2020；Discrete Analysis 2023，arXiv:2002.09472）：几何秩给出 $\underline{\mathrm Q}\le\mathrm{GR}=\lceil3m^2/4\rceil$，边界 subrank 精确；对精确 subrank 只给上界 $\mathrm Q\le\lceil3m^2/4\rceil$（改进此前 $m^2-m+1$）。
- 渐近 subrank 最大 $\tilde{\mathrm Q}(M_r)=r^2$。一般 $m$ 的精确 $\mathrm Q(\langle m,m,m\rangle)$ 文献未定。
- $\mathrm Q\le\underline{\mathrm Q}$ 可严格：本项目 $\mathrm Q(M_2)=2<3=\underline{\mathrm Q}(M_2)$，$\mathrm Q(M_3)\ge6<7=\underline{\mathrm Q}(M_3)$（6 精确、上界 7）。
- 边界构造允许退化/极限，不能用于本问题（$Z$ 须真在 $\frac12\mathbb Z$ 且为 4 项精确之和）。

## 结论 C（人工证明，待 Lean 化）：$\mathrm Q(M_2)=2$

$\mathrm Q\ge2$ 有显式解（$A_0=I,A_1=X,B_0=I,B_1=Z,C_0=I/2,C_1=XZ/2$）。设 $s=3$ 有解，$M_{ij}=A_i^{\mathsf T}B_j$。
1. $W=\mathrm{span}\{M_{ij}:i\ne j\}$ 满足 $\dim W\le1$；$\dim W=0$ 推出矛盾，故 $\dim W=1$，非对角项 $\propto M$，$\{M,M_{00},M_{11},M_{22}\}$ 为 $M_2$ 的基。
2. $\mathrm{rank}\,M=2$：规范设 $M=I$，可逆性回代推出某对角线 $\propto M$，矛盾。
3. $\mathrm{rank}\,M=1$：规范设 $M=E_{11}$。某 $A_i$ 可逆则某对角线 $\propto E_{11}$，矛盾；故所有 $A_i,B_j$ 秩 $\le1$，$M_{ij}=(u_i\!\cdot s_j)r_iv_j^{\mathsf T}$，$\mu=U^{\mathsf T}S$ 秩 $\le2$ 而对角元非零。记 $P,Q$ 为平行于 $e_1$ 的指标集：$|P|=3$ 或 $|Q|=3$ 时四条基元挤在 2 维；$|P|,|Q|\le2$ 时取 $i_0\notin P,j_0\notin Q$：$i_0\ne j_0$ 则 $\det\mu=\prod\mu_{kk}\ne0$ 秩 3 矛盾；$i_0=j_0$ 则剩余 $2\times2$ 块秩 $\le1$ 迫使两条对角线 $\propto E_{11}$，矛盾。
数值 s=3 残差底 $\sim10^{-6}$，与此一致。

## 结论 D（已认证 + 数值）：$\mathrm Q(M_3)\ge6$ 严格；$\mathrm Q(M_3)=6$ 疑似

- **认证**：子 agent `certify-m3` 找到 0/1 解（见 A1），精确整数算术 216 方程 0 违例（`lab/certify_m3/verify_exact.py`，RESULT.md）；本会话独立复算同样 0 违例。
- 数值：s=4,5,6 残差 $10^{-12}$–$10^{-16}$；s=7 残差底 $\approx5.4\times10^{-2}$（疑似不可行；上界 7）。s=4,5 的可行解也可由 6 点解删坐标得到（删去一个三元组/取子集即可，若 $\langle6\rangle\le M_3$ 则对任意 $s\le6$ 取前 s 个坐标即得）。
- 子 agent `probe-subrank` 正在探测 $r=4,5$ 与最优 W（结果另见 `lab/probe_subrank/RESULT.md`）。

## 权重现状与下界

- 原稿筛除界：$W\le83$ 不可行（条件于 ATG Thm 1.1）。现在可行上界 $72\log_23\approx114.12$；未决区间 $84\le W<72\log_23$（整数表述：$84$ 到 $114$ 未分类）。
- 仅当 $G_0=0$ 时，用三切口秩 + AM–GM 对 4 项得 $W\ge93$（每项 $a_ib_ic_i=2^{2W}$，$12\cdot2^{2W/3}\ge3d(1-\epsilon^2)$）。$G_0$ 非零时该论证失效；普适下界仍以原稿 83 为准。
- 若 $\mathrm Q(M_r)$ 取边界上界 $\lceil3r^2/4\rceil$，连续优化给出极限 $W\to93.6$ 附近（即 4 项+秩计数下界 93 的邻近），但精确 $\mathrm Q$ 在一般 r 未知。

## 文稿与文件更新（2026-12-29）

- `paper/main.tex`：Lemma `lem:screen` 改为“$W\le83$ 不存在；$W=72\log_23$ 存在”，证明改写为 6 点 0/1 解 + 24 次张量幂 + 4 块；补 Strassen subrank 说明与两条文献；§1.2 合同示例的隐上限改为 “83 or 115”；§5 说明同步。已通过两次 pdflatex 编译。
- `paper/anc/Star.lean`（W=124 四块恒等式）、`paper/anc/Capacity.lean`（6 点 0/1 恒等式 + 幂算术）均 Lean 4.24.0 通过；连同旧 6 文件共 8 个 Lean 文件通过。
- `lab/subrank_probe.py`（探索脚本）、`lab/certify_m3/`（认证脚本与 RESULT.md）、`lab/probe_subrank/`（r=4/5 探测，进行中）。

## 修正记录

- 首版 ALS 共轭错误导致连 s=2 都找不到；修正后 s=2 显式解成立。
- 曾以为 $G_2\to\mathrm{GHZ}_3$ 可达（会给出 W=120）；结论 C 推翻（$\mathrm Q(M_2)=2$）。
- 曾把 r=3,s=6 的数值解当“待代数识别”；子 agent 1 发现数值解每行秩 1 的支撑结构直接给出 0/1 整数解，无需高精度/代数数认证。
- 初版 Lean `Star.lean` 存在 `subst` 误删变量、`rw` motive 依赖、`omega` 不识别交换乘法等错误，已逐一修正；最终有 1 条无害 linter 警告（`simp [h1,h2]` 中 h2 未使用）。


## 结论 E（数值，未认证；子 agent `probe-subrank`，2026-12-29）

方法：ALS + LM 混合（解析雅可比），判定阈值 RMS<1e-10 可行 / >1e-3 疑似不可行。详见 `lab/probe_subrank/RESULT.md`。
- r=4：s=8（4.6e-17）、s=9（6.9e-17）数值可行；s=10 最佳 1.4e-4（九轮中一轮，其余卡 0.03–0.04）→ 不确定；s=11（3.9e-2）、s=12（4.2e-2）→ 疑似不可行。故数值 Q(M_4)≥9。
- r=5：s=9,10,11,12 均 ~1e-17 数值可行，数值 Q(M_5)≥12；s=13–19 未测。
- 由 q(2)=2（已证）、q(3)=6、q(4)=9、q(5)=12（后三数值）加块对角/张量幂生成的 q 表中，容量/权重效率最高仍是 r=3（log₂q/log₂r=1.6309；r=4: 1.5850；r=5: 1.5440）。
- 最小 W 表：已测数据下 **W_min=72log₂3=114.1173**（唯一最优方案 4×3²⁴；第 4 项不可省：3·6²⁴=2^{63.624}<2^64）。
  条件情形：Q(M_4)=11→W=108（4×4¹⁸）；=12→W=105.51（3×3²·4¹⁶）；Q(M_5)=18→W=104.49（3×5¹⁵）；=19→W=102.28（4×3·5¹⁴）。纯族 r=4 s=9→W=120、r=5 s=12→W=125.38，均不如 114.12。
- 猜想 Q(M_r)=⌈3r²/4⌉−1：r=2 已证、r=3 支持（上界 7，s=7 停在 0.054）；r=4 仅证到数值 ≥9，11/12 未定；r=5,6 未测。

## 第二轮委派（2026-12-29 深夜）
- `certify-m3`：在“单点行 0/1”ansatz（每行一个 1，三元组 (p,q,r)∈[r]³，条件 [p_a=p_b][q_a=q_c][r_b=r_c]=δ_{abc}）下做组合搜索/CP-SAT，求 r=4..8 的最大 s 与显式三元组，精确整数验证；这是可直接给出 Q(M_r) 严格下界、并把 W 推向 108/104 的路线。
- `probe-subrank`：数值扫 r=5 的 s=13..16 与 r=6 的 s=13..22（限时），如有残差 <1e-12 的候选，抽取结构/保存矩阵供精确认证。

## 第二轮数值结果补记（probe-subrank，2026-12-29，均未认证）
- 新数值可行：r=6 s=13（RMS 8.1e-16）、s=15（1.0e-16）→ 数值 Q(M_6)≥15；解为稠密一般位置，无 0/1/置换块结构（argmax 二值化后错项 15/22，不可交精确认证）。
- 未找到（弱证据，每例 110s 1–2 轮）：r=5 s=13–16；r=6 s=17,19,21,22。
- 更新 q 表：q(6)=15、q(7)=16、q(18)=90；效率 r=6 为 1.5114 < r=3 的 1.6309。**W_min 仍为 72log₂3=114.1173（4×3²⁴）**，无改善。

## 最终修订（2026-12-29 收束）：$W=99+3\log_2 21\approx112.18$

- `certify-m3` 第二轮（单点行 0/1 ansatz；三元组文件 `lab/certify_m3/best_r*.json`，`verify_best.py` 精确整数验证全过；主会话独立复算 r=7 与 r=8 零违例）：Q(M_3)≥6（ansatz 内最优）、Q(M_4)≥9（ansatz 内最优）、Q(M_5)≥12、Q(M_6)≥18、Q(M_7)≥22、Q(M_8)≥32。**ansatz 内上界不等于一般 subrank 上界**，只作为“该 ansatz 内不可再高”的说明。
- 效率 log₂s/(3log₂r)：r=8 为 5/9=0.5556（最高），r=3 为 0.5436，r=6 为 0.5377（q=18），r=4 为 0.5283。
- 在已认证原子 {(3,6),(4,9),(5,12),(6,18),(7,22),(8,32)} 上穷举指数（张量幂/乘积、≤4 项）：最优 **R=3·7·8^11=180 388 626 432，W=3log₂R=99+3log₂21=112.17695**；每项容量 S=6·22·32^11=2^{62.0445}；4 项合计 2^64.0445=1.03125·2^64；局域维 R²=3.254e22≥2^64。次优为 3 项方案 R=3·8^12, W=108+3log₂3=112.7549。
- 论文同步：Lemma 现写 W=99+3log₂21 可达（三项 0/1 基础块 r=3/7/8 列表 + 11 次幂 + 张量积 + 4 块），gap 84≤W<99+3log₂21，合同 cap “83 or 113”，§5 同步；`Capacity.lean` 增 `base7_condition`、`base8_condition` 与四条幂算术；8 个 Lean 文件 + `check.py` + pdflatex 全通过。
- 下界：普适仍为 83；仅 G₀=0 时秩计数给 W≥93（未入正文）。调研文献未见与 112 这个具体数值相同的结论；但请勿宣称新颖性已确认。
