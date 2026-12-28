"""用 Python 标准库核算问题卡里的小模型。运行 python -m lab.examples。"""

from itertools import combinations, product
from math import isfinite


def check_probability(p):
    if not 0 <= p <= 1:
        raise ValueError("概率应在 0 到 1 之间")


def tea(start=1, boil=15, prep=4, unattended=True):
    """一个人做准备工作，只有无人值守的烧水可以与备茶并行。"""
    if not all(isfinite(x) and x >= 0 for x in (start, boil, prep)):
        raise ValueError("用时必须有限且非负")
    return start + (max(boil, prep) if unattended else boil + prep)


def gains(a=1, b=15, c=4):
    """三个研发方案各自相对同一基线节省的分钟数。"""
    base = tea(a, b, c)
    return (base - tea(a / 2, b, c), base - tea(a, b * 0.8, c),
            base - tea(a, b, 0))


def comparison(p, fee_seconds):
    """慢工序恰有一道，优化该工序能省一分钟。返回比较的净收益，单位为秒。"""
    check_probability(p)
    if not isfinite(fee_seconds) or fee_seconds < 0:
        raise ValueError("测量费应为非负有限值")
    return 60 * (1 - max(p, 1 - p)) - fee_seconds


def platform(accuracy):
    """兼容与否先验各半，两种状态下的测试正确率相同。期望净省机时。"""
    check_probability(accuracy)
    # 报兼容、不兼容各一半。看到每种信号后，可在共建和各自优化中再选。
    return (max(12, 20 * accuracy) + max(12, 20 * (1 - accuracy))) / 2 - 2


def audit(h, fee):
    """比较不校验、先校验两种最优期望，最后给出校验价值上限。"""
    check_probability(h)
    if not isfinite(fee) or fee < 0:
        raise ValueError("校验成本应为非负有限值")
    direct = max(12, platform(0.7 + 0.2 * h))
    informed = h * max(12, platform(0.9)) + (1 - h) * max(12, platform(0.7))
    return direct, informed - fee, informed - direct


# 四个世界等可能。知道分布，不知道自己在哪一个世界。
WORLDS = tuple(product((0, 1), repeat=2))


def stop(worlds):
    """不再测量，所有与已有信息相容的世界必须共用一个选择。"""
    a = tea()
    b = sum(tea(boil=10 if x == y else 22) for x, y in worlds) / len(worlds)
    return (a, "A") if a <= b else (b, "B")


def split(worlds, index):
    return tuple(tuple(w for w in worlds if w[index] == value) for value in (0, 1))


def fixed_tests(indices=(), fee=0.5):
    """预先承诺测完选定因素，之后选壶。"""
    if fee < 0 or not isfinite(fee) or len(set(indices)) != len(indices):
        raise ValueError("费用或检测集合错误")
    groups = [WORLDS]
    for i in indices:
        if i not in (0, 1):
            raise ValueError("只能选择 0 或 1")
        groups = [sub for group in groups for sub in split(group, i) if sub]
    after = sum(len(g) * stop(g)[0] for g in groups) / len(WORLDS)
    return len(indices) * fee + after


def choose(depth=2, fee=0.5):
    """有限步向前看。直接选壶也在可选集合，打平时不再花钱。"""
    if not isinstance(depth, int) or depth < 0 or fee < 0 or not isfinite(fee):
        raise ValueError("步数应为非负整数，费用应为非负有限值")

    def visit(worlds, remaining, steps):
        value, action = stop(worlds)
        if steps == 0:
            return value, action
        for i in remaining:
            others = tuple(j for j in remaining if j != i)
            future = sum(len(g) / len(worlds) * visit(g, others, steps - 1)[0]
                         for g in split(worlds, i) if g)
            if fee + future < value:
                value, action = fee + future, ("测 X", "测 Y")[i]
        return value, action

    return visit(WORLDS, (0, 1), depth)


def study(days, p=1.0):
    """一天或两天，每天最多做一个动作。迁移任务只有完成先修后才可选。"""
    if days not in (1, 2):
        raise ValueError("本例只讨论一天或两天")
    check_probability(p)
    options = {("常规练习",) * days: 3 * days}
    if days == 1:
        options[("补先修",)] = 0
    else:
        options.update({("常规练习", "补先修"): 3, ("补先修", "常规练习"): 3,
                        ("补先修", "迁移任务"): 8 * p})
    top = max(options.values())
    return top, [actions for actions, gain in options.items() if gain == top]


def portfolio(shared_a=3, shared_b=2):
    """预算为两份。允许空集与并列最优解。协同收益只计一次。"""
    scores = {"A": 7, "B": 6, "T": 4}
    result = {}
    for k in range(3):
        for group in combinations(scores, k):
            gain = sum(scores[j] for j in group)
            if "T" in group:
                gain += shared_a * ("A" in group) + shared_b * ("B" in group)
            result["+".join(group) or "空集"] = gain
    best = max(result.values())
    return best, [g for g in result if result[g] == best], result


def main():
    print("Cost Guides Science  |  教学设定的验算，不含个人实测数据")
    print("\nQ02  泡茶总用时（分钟）")
    print(f"串行 {tea(unattended=False)}，并行 {tea()}，烧水只需 3 分钟时 {tea(boil=3)}。")
    print("\nQ03  各方案依次节省的分钟数（启动减半、烧水减时 20%、备茶归零）")
    for b in (15, 3):
        print(f"烧水 {b} 分钟    " + " / ".join(f"{v:g}" for v in gains(b=b)))
    print("同时为 15 分钟时，单独改快与一起改快的收益    " +
          " / ".join(str(tea(1,15,15)-tea(1,b,c)) for b,c in [(14,15),(15,14),(14,14)]))
    print("\nQ04  花 6 秒测出哪个环节更慢")
    for p in (0.5, 0.95):
        print(f"烧水更慢的先验概率 {p:.0%}    净收益 {comparison(p,6):+.1f} 秒")
    direct, verify, upper = audit(0.5, 0.2)
    print("\nQ05  双实验室校验决策（期望净节省机时）")
    print(f"不校验 {direct:g}，先校验 {verify:g}，校验价值上限 {upper:g}。")
    print("\nQ06  预先决定检查的因素（预计总分钟数）")
    for label, indices in [("不查",()),("只查 X",(0,)),("只查 Y",(1,)),("都查",(0,1))]:
        print(f"{label}    {fixed_tests(indices):g}")
    print("\nQ07  有限步选择")
    for depth,fee in [(1,0.5),(2,0.5),(2,1.25)]:
        v,m = choose(depth,fee)
        print(f"看 {depth} 步，每次 {fee:g} 分钟    第一步 {m}，预计总用时 {v:g} 分钟")
    print("\nQ08  学习期限与先修（分数为假设）")
    for days,p in [(1,1),(2,1),(2,0.75),(2,0.5)]:
        value, paths = study(days,p)
        print(f"{days} 天，成功率 {p:.0%}    最优期望 {value:g} 分    " +
              " 或 ".join(" → ".join(path) for path in paths))
    print("\nQ11  科研组合（年度净节省机时）")
    best, choices, table = portfolio()
    for group, v in table.items():
        print(f"{group}    {v:g}")
    print(f"最佳组合 {', '.join(choices)}，预计节省 {best:g} 机时。")


if __name__ == "__main__":
    main()
