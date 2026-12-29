# Cost Guides Science

**代价如何指导学习与科研选题**　|　研究项目 v0.1　|　2026-12-28

如果今天只有 30 分钟，是直接练习，还是先花 3 分钟找薄弱点？这 3 分钟也要从 30 分钟里扣。这个问题足够小，可以先算、再试、再决定是否推广。

## 使用许可

本项目的代码和配套文档采用 [MIT-NC 非商业许可](LICENSE)（项目自定义版本，`LicenseRef-MIT-NC`）。允许非商业使用、修改和再分发，须保留版权声明和完整许可。**商用须事先另获版权方书面许可**，包括销售副本、集成到商业产品或服务中。

本次变更不追溯撤销[此前版本](https://github.com/SZz-Gx/cost-guides-science/blob/43c0bb6f1baa1f2b435d90af6304300a9a0bd2b5/LICENSE)已授予的 MIT 权利。第三方材料按各自条款处理。

## 第一次打开

1. 读 [研究路线图](研究路线图.md)。其中有 12 个可以单独开对话的子问题，以及一段新项目开场白。
2. 从 [Q02 泡茶](questions/Q02.md) 开始。先用纸笔算 16 与 20，再试一次把烧水时间改成 3 分钟。如果只想花 15 分钟，做到这里即可。
3. 想核算时读 [已算出的示例](results/examples.txt)。如果想用代码改变假设，可以运行下面的命令。
4. 想检验学习效果时，再读 [个人实验方案](pilot/README.md)。项目尚未采集个人实验数据。

## 用 Windows 打开

将压缩包直接解压到 `F:\`，压缩包自带 `Cost Guides Science` 这一层目录。若已有同名目录，请先解压至空目录，避免覆盖自己的文件。

用资源管理器或 VS Code 打开 `F:\Cost Guides Science` 即可读文档。以下命令在 PowerShell 中执行。代码仅使用 Python 标准库，建议使用 Python 3.10 或更新版本。电脑上若使用 `python` 启动解释器，可用它代替 `py -3`。

```powershell
Set-Location -LiteralPath 'F:\Cost Guides Science'
py -3 -B -m lab.examples
py -3 -B -m unittest discover -s tests -v
py -3 -B -m lab.pilot
```

第三条命令运行自动测试。最后一条读取带空白成绩栏的预排表，首次运行应报告 0 个完整配对。它不写入成绩。已有计算笔记可直接阅读，交互运行该笔记需 Jupyter 环境。

## 直接打开问题卡

| 起点与信息 | 选择与应用 |
|---|---|
| [Q01　“目前最值得”指谁的什么目标？](questions/Q01.md) | [Q07　何时停止评估并开始行动？](questions/Q07.md) |
| [Q02　泡茶为什么最少需要 16 分钟？](questions/Q02.md) | [Q08　今天的先修能改变明天哪些选择？](questions/Q08.md) |
| [Q03　局部进步为什么有时没有整体收益？](questions/Q03.md) | [Q09　每日计划能改善我的学习吗？](questions/Q09.md) |
| [Q04　为选对方向，值得量化哪些信息？](questions/Q04.md) | [Q10　换人、换技能、换目标后还成立吗？](questions/Q10.md) |
| [Q05　量化工具本身值不值得校验？](questions/Q05.md) | [Q11　多个实验室怎样共同选择科技子树？](questions/Q11.md) |
| [Q06　单项贪心会漏掉哪些组合？](questions/Q06.md) | [Q12　算术张量几何能提供怎样的物理约束？](questions/Q12.md) |

## 目录

| 位置 | 用法 |
|---|---|
| [研究路线图.md](研究路线图.md) | 项目首页、依赖关系、建议的研究顺序 |
| [questions](questions/) | Q01 至 Q12，每张卡含输入、方法、检验及可提交的成果 |
| [notes/模型约定.md](notes/模型约定.md) | 区分行动代价、评价量化行为、收益与约束 |
| [notes/研究记录模板.md](notes/研究记录模板.md) | 在观察结果前记录预测，事后写下反例与修订 |
| [notes/资料索引.md](notes/资料索引.md) | 资料来源、用处和边界 |
| [lab/examples.py](lab/examples.py) | 泡茶、诊断、校验、联合信息、学习先修和科研协作示例 |
| [pilot](pilot/) | 个人学习对照方案、预排表、练习样例 |
| [lab/pilot.py](lab/pilot.py) | 检查记录、配对差值、异常与剔除原因 |
| [archive/Cost-Guides-Science.ipynb](archive/Cost-Guides-Science.ipynb) | 保留上一次的计算笔记，内容未改动 |
| [tests](tests/) | 示例与记录工具的自动测试 |

## 当前能说到哪一步

- 可以证明，在规定的工序约束下，烧水和洗茶具并行的最短用时是 16 分钟。
- 可以构造单项贪心遗漏有效组合的反例，也可以算出一项校验在指定假设下值多少机时。
- 仍待检验的主张包括改善个人学习、迁移到他人、指导多实验室选题与算术张量几何能否贡献有效界限。算例通过只说明实现符合这些假设。

项目没有自动修改日程、联网同步或采集个人数据的功能。若以后建立版本库，请将私人学习记录留在本地。
