# Cost Guides Science · DeepSeek 接力说明

**交接日期 2026-12-28。目标是完成一篇可在 arXiv 公开的英文研究预印本。尚未投稿。** 项目中文总题暂定《从算术张量几何到科研决策——资源下界与分步检验的价值》。英文题目为 *From Arithmetic Tensor Geometry to Research Decisions — Resource Bounds and the Value of Sequential Testing*。用户允许调整题名，希望保留前瞻性，但每个可证命题都要尽量用 Lean 认证。术语用“算术张量几何”。

## 给接力者的第一条指令

请从当前进度继续，先复核论文和形式化证明的对应关系，优先找反例。不要重新做十二张卡的项目规划。保留原来的研究路线图、归档笔记和空白实验表。每个新结论都写明假设、证明、可能失效的条件和 Lean 文件。不要把构造数据说成实测，不要声称新颖性已经确认，未经作者明确授权不要发布。

实际项目目录为 **F:\Cost Guides Science\Cost Guides Science**。外层有另一份用户追加了 Lean 要求的研究路线图，原始 ZIP 只是旧版。下列路径都从内层项目算起。

| 文件 | 作用 |
|---|---|
| [paper/main.tex](paper/main.tex) | 英文工作稿，待作者审阅、署名和最终排版 |
| [paper/anc/Screen.lean](paper/anc/Screen.lean) | 64 位指标的整数幂比较、有理数界矛盾、星形构造逐系数证明 |
| [paper/anc/FirstFailure.lean](paper/anc/FirstFailure.lean) | 失败后停止的逐状态支配、首个失败压缩、前缀保真、任意集合覆盖不增 |
| [paper/anc/Envelope.lean](paper/anc/Envelope.lean) | 任意测试数的上界、达到上界的原子分布、所有子集约束及临界价格比 |
| [paper/anc/Interval.lean](paper/anc/Interval.lean) | 正反顺序界、参数构造、区间插值、真子集价值为零时的费用界 |
| [paper/anc/Laboratory.lean](paper/anc/Laboratory.lean) | 两个同批量价值但停止选择相反的有理数例子 |
| [paper/anc/check.py](paper/anc/check.py) | Python 标准库分数运算，独立决策树与列表枚举对照 |
| [proofs/Benchmarks.lean](proofs/Benchmarks.lean) | 泡茶可行排程和下界、瓶颈、Q04–08 与 Q11 部分代数核验，独立于投稿稿件 |

## 论文实际解决了什么

**第一层，先筛掉数学上不可行的目标。** 请直接复核 OpenAI [2026-12-11 版原文](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex) 第 1.1 定理及推论 1.2 的直和论证，约第 219–283 行。单位等边三角形上三方共享 64 位指标，未归一化对角张量的权重为 96，全部元素数的二进对数为 192。只许至多 4 项，逐点局部线性映射，每项连线权重上限 W。分母位数 b=1，整除参数 q=63，相对 Frobenius 误差不超过 1/384。由 129^64 < 2·128^64 得总误差参数 e≤1/32。直和给 P(Z)≤W+3。若 W≤83，原不等式左端至少 310/32，右端小于 9，矛盾。两条 64 位线在 W=128 时有精确构造。**83 是排除界，128 是可行上界，中间没有分类。** 原论文的谱定理作为外部前提，未在本项目重新证明。几何权重不能直接折成机时。

**第二层，决定是否付费查条件。** 构造合同中每项交付的隐藏上限只能取 83 或 128，各自不可共享资源，一项审查揭示一项上限。所有要求都通过才能成功。若上限已公开，无需为查它付费。这个情景是应用假设，后面的决策论证明可独立成立。

取拒绝收益 0，全通过接受收益 a>0，任一失败接受收益 −1。n≥2，成功概率 p∈(0,1)，g=pa≤1−p，δ=1−p−g。允许任意相关性，检测准确、等价收费 c、无副作用。记 X(S) 为集合 S 命中至少一项失败的概率。批量检测 S 的毛价值 G(S)=max(0,X(S)−δ)。任何失败后都可立即拒绝，沿全通过分支只需一条有序列表。其前 j 项为 S_j，长度 k，预期检测数 D=Σ_{j=0}^{k−1}(1−X(S_j))。批量临界价 τ=max G(S)/|S|，分步临界价 σ=max G(S_k)/D，均取非空策略。收费严格低于临界价才有正净收益，打平可直接不测。

1. 已知 τ≤t，g/n≤t≤g。令 h_j=min(g,jt)，D_k=1+Σ_{j=1}^{k−1}(p+g−h_j)。分步最优净值的精确上界为 max(0,max_k(h_k−cD_k))。构造只在全通过和单项失败上放质量，第一项失败质量 δ+t，其余为 h_j−h_{j−1}。同一分布对所有价格同时达界。各前缀的覆盖率不超过 δ+h_j 是证明关键。
2. σ/τ≤n/[1+(n−1)(p+g/2)]，t=g/n 的上述构造取等。用残差 r_j=max(0,g−jt) 的平方差求和，详见 Envelope.lean 中的 trapezoid、area_bound 和 ratio_bound。
3. 若最优批量净值曲线恒为 max(0,g−nc)，则 σ 的精确范围是 [g/(1+(n−1)(1+p)/2), g/(1+(n−1)(p+g/2))]。若进一步每个真子集毛价值都为零，要求 ng≤1−p，上端改为 g/(1+(n−1)(p+ng/2))。正序和逆序给下端。令第一项失败质量 η+s，其余每项 s=(1−p−η)/n，按第一项优先检查。η 从零变到 δ 或 1−p−ng，得到全部中间值。
4. 反例按“全过、仅 X 失败、仅 Y 失败、全败”排列，L=(25,35,35,5)%，H=(25,55,15,5)%。成功多省 60 机分钟，失败多耗 120，每测一次耗 10。两边单项毛值均为 0，全测毛值 15。先查 X，失败即停，否则查 Y，期望付费分别 16 与 14。故 L 最优不查，H 最优查，净省 1。可见即使知道每个固定子集的决策价值，也可能遗漏提前停止的收益。

## 如何复现和继续

在 PowerShell 中切换到内层目录。已使用 Lean 4.24.0，仅依赖 Std，所有文件独立运行。当前电脑可临时复用下方路径，换机请用同版本 lean 命令。Python 3.11.9 下旧项目 14 项测试通过。当前环境 Python 3.13 的临时目录权限曾导致旧测试失败，改为 3.11 即可。新检查不写临时文件。

```powershell
Set-Location -LiteralPath 'F:\Cost Guides Science\Cost Guides Science'
$lean = Join-Path $env:TEMP 'cgs_lean_424_verify\lean-4.24.0-windows\bin\lean.exe'
if (-not (Test-Path -LiteralPath $lean)) { $lean = 'lean' }
& $lean --version
foreach ($f in (Get-ChildItem -Path .\proofs\*.lean, .\paper\anc\*.lean)) {
  & $lean $f.FullName
  if ($LASTEXITCODE -ne 0) { throw $f.Name }
}
py -3.11 -B .\paper\anc\check.py
py -3.11 -X utf8 -B -m unittest discover -s tests -v
Push-Location .\paper
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
Pop-Location
```

已分别运行六个 Lean 文件，均通过。Python 检查 6,390 组分布与参数，25,560 次树与列表比对，另有 276 次极值构造比对。有限枚举只能检错。个人学习对照实验为 0/6 对，未获得真实科研绩效或学习数据。

**下一轮请按以下顺序做。**

1. 对照英文稿逐条复核假设。现有 Lean 验证的是有理数模型中的关键引理，整篇实数概率论和外部谱定理尚未端到端形式化。优先把分布、列表、Profile 的衔接及两个区间定理的整体陈述接上，禁止用 sorry、admit 或添加未经说明的公理填空。核查原文编号、误差定义和归一化。
2. 查重重点放在有代价的序贯检验、合取条件、信息价值、部分识别与极值分布。已有 [Krause–Guestrin](https://arxiv.org/abs/1401.3474)、[Bayer-Zubek](https://arxiv.org/abs/1207.4176)、[Agnetis 等](https://arxiv.org/abs/2101.05473)、[Hellerstein 等](https://arxiv.org/abs/2208.03810)、[Bach 命题 3.2](https://arxiv.org/abs/1111.6453)。注意固定次序允许早停的文献与预付全批口径不同。首个失败压缩与已有次模贪心有关。优先核查上述精确上界和区间是否已有同结果，不要宣称首创。
3. 做独立审读，检验张量应用能否体现真实科研选择。若只能支撑假设算例，就在标题、摘要和结论里限制主张。篇幅优先给可检验的定理与证据。不要把泡茶、个人学习实验、量子设备实测混为同一证据。

## arXiv 投稿前检查

- [投稿总则](https://info.arxiv.org/help/submit/index.html)和[学术审核与生成式 AI 披露](https://info.arxiv.org/help/moderation/index.html)要求实质性的学术贡献。此处采用英文稿，暂考虑 [cs.AI 或 math.OC](https://arxiv.org/category_taxonomy)，依最终贡献选主类。arXiv 审核不等同于同行评审。Lean 属项目要求。
- [作者及元数据](https://info.arxiv.org/help/prep.html)须由作者确认真实署名、顺序、单位、授权和所有作者同意，替换工作稿署名，摘要不超过 1920 字符。保留重大 AI 使用披露，若 DeepSeek 参与也请如实补充。AI 不列作者。作者本人核对全文、注册、[背书](https://info.arxiv.org/help/endorsement.html)及[许可证](https://info.arxiv.org/help/license/index.html)。
- 按 [TeX 规则](https://info.arxiv.org/help/submit_tex.html)从干净目录编译，按[附件规则](https://info.arxiv.org/help/ancillary_files.html)仅打包根层 main.tex 与 anc/ 中必要文件，参考文献内嵌。不要上传项目全集、个人记录、生成 PDF 或日志。上传后作者逐页核对平台生成的 PDF 和元数据再决定提交。**arXiv 未投稿；2026-12-29 作者指示后已将本目录推送到公开 GitHub 仓库 https://github.com/SZz-Gx/cost-guides-science （不含 .workbuddy 记忆、LaTeX 构建产物与日志）。**

## 2026-12-29 交接补充（第 2 条的进展，正文已改）

- **筛除界上侧从 128 改为 $W=72\log_2 3\approx114.12$**：`paper/main.tex` §1.1 的 Lemma 已写“$W\le83$ 不存在；$W=72\log_2 3$ 存在”，证明为 6 点 0/1 解（三个两两正交的 2+2+2 划分）+ 24 次张量幂 + 4 块覆盖；§1.2 合同示例的隐上限改为 “83 or 115”；§5 同步；新增文献 Strassen 1987 与 Kopparty–Moshkovitz–Zuiddam 2023。已两次 pdflatex 编译通过。
- **新增 Lean 文件**：`paper/anc/Capacity.lean`（6 点 0/1 恒等式 `decide +kernel`，以及 $4\cdot6^{24}\ge2^{64}$、$2^{64}\le3^{48}$、$3^{72}\le2^{115}$）；`paper/anc/Star.lean`（$W=124$ 的四块恒等式，已被 114.12 超过但保留为简洁替代）。共 8 个 Lean 文件通过。张量幂乘法性与块嵌入仍为文稿论证，未形式化。
- **等价归约与文献**：三边平衡线积容量 $=\mathrm Q(\langle r,r,r\rangle)$（Strassen subrank）；边界 subrank 精确 $=\lceil3r^2/4\rceil$（Strassen 1987 + KMW 2020/2023）；精确 subrank 一般未知。本会话人工证明 $\mathrm Q(M_2)=2<3$（未 Lean 化，见 `notes/研究记录_三边线积与subrank.md`）；$\mathrm Q(M_3)\ge6$ 已由 0/1 整数解严格认证（`lab/certify_m3/RESULT.md`，独立复算 0 违例）。
- **未决区间**：$84\le W<72\log_2 3$（整数 84–114）未分类；普适下界仍为 83（仅 $G_0=0$ 时秩计数给 93，未写入正文）。子 agent 正在扫 $r=4,5$ 的数值 subrank（`lab/probe_subrank/`），结果仅供数值参考，未经认证不得写入正文。
- **纪律不变**：数值残差不是证明；构造非实测；未对外发布。
- **数值参考（未认证，2026-12-29 子 agent）**：`lab/probe_subrank/RESULT.md` 报告数值 Q(M_4)≥9（s=10 不确定 1.4e-4，s=11/12 疑似不可行）、Q(M_5)≥12；按已测数据 W_min 仍为 72log₂3（唯一最优 4×3²⁴）。条件阈值：Q(M_4)=11→W=108；Q(M_4)=12→W=105.51；Q(M_5)=18→W=104.49；Q(M_5)=19→W=102.28。第二轮已派：组合法精确搜单点行 0/1 解（r=4..8）、数值扫 r=5 s=13–16 与 r=6 s=13–22。
- **最终修订（2026-12-29 收束）**：论文 Lemma 现为 $W\le83$ 不可行、**$W=99+3\log_2 21\approx112.18$ 可达**（0/1 基础块 r=3（6 元）、r=7（22 元）、r=8（32 元）的 Kronecker 幂与张量积，R=3·7·8^11，4 项；4·6·22·32^11=33·2^59≥2^64）；gap 写 $84\le W<99+3\log_221$；合同 cap 改 “83 or 113”。`Capacity.lean` 已含 r=3/7/8 三元组条件核验与幂算术；8 个 Lean 文件、`check.py`、两次 pdflatex 均通过。`lab/certify_m3/RESULT2.md` 记录单点行 ansatz 在 r=4..8 的下界（r=4:9、r=5:12、r=6:18、r=7:22、r=8:32）；注意 ansatz 内最优≠一般 subrank 上界。
