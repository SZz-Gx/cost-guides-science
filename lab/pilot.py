"""只读核查个人配对记录。运行 python -m lab.pilot [记录.csv]。"""

import csv
from datetime import date
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
import sys

FIELDS = "pair order arm task date diagnosis practice check log score status note".split()
PLAN = Path(__file__).resolve().parents[1] / "pilot" / "plan.csv"


def load(path):
    pairs = defaultdict(dict)
    tasks = set()
    dates = set()
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("表头或列顺序与 plan.csv 不符")
        for i, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f"第 {i} 行列数不符")
            row = {k: v.strip() for k, v in row.items()}
            code, order, arm = row["pair"], row["order"], row["arm"]
            if not code or order not in ("1", "2") or arm not in ("A", "B"):
                raise ValueError(f"第 {i} 行编号、顺序或策略有误")
            if arm in pairs[code] or any(r["order"] == order for r in pairs[code].values()):
                raise ValueError(f"{code} 的策略或顺序重复")
            if not row["task"] or row["task"] in tasks:
                raise ValueError(f"第 {i} 行题号缺失或重复")
            tasks.add(row["task"])
            status = row["status"]
            if status == "ok":
                try:
                    day = date.fromisoformat(row["date"])
                    times = tuple(int(row[k]) for k in FIELDS[5:9])
                    score = int(row["score"])
                except ValueError:
                    raise ValueError(f"第 {i} 行日期或整数记录有误") from None
                if day in dates:
                    raise ValueError(f"第 {i} 行日期与另一次有效记录重复")
                dates.add(day)
                if times != ((0, 24, 5, 1) if arm == "A" else (3, 21, 5, 1)):
                    raise ValueError(f"第 {i} 行时间分配不符，请核实或标记 deviation")
                if not 0 <= score <= 4:
                    raise ValueError(f"第 {i} 行分数须为 0 至 4")
                row["day"] = day
            elif status in ("interrupted", "deviation"):
                if not row["note"]:
                    raise ValueError(f"第 {i} 行请说明中断或偏离原因")
            elif status or any(row[k] for k in FIELDS[4:10]):
                raise ValueError(f"第 {i} 行状态未知或漏填")
            pairs[code][arm] = row
    if not pairs:
        raise ValueError("记录为空，请保留配对行")
    return pairs


def summarize(path=PLAN):
    pairs = load(path)
    counts, orders, diffs = Counter(), defaultdict(list), []
    lines = []
    for code, pair in pairs.items():
        for arm in ("A", "B"):
            counts[arm, pair.get(arm, {}).get("status") or "pending"] += 1
        if any(pair.get(a, {}).get("status") != "ok" for a in ("A", "B")):
            states = [pair.get(a, {}).get("status") or "pending" for a in ("A","B")]
            lines.append(f"{code}  未配对  A={states[0]}  B={states[1]}")
            continue
        order = "AB" if pair["A"]["order"] == "1" else "BA"
        if pair[order[0]]["day"] >= pair[order[1]]["day"]:
            raise ValueError(f"{code} 实际日期与预排顺序不符，请核实或标记 deviation")
        delta = int(pair["B"]["score"]) - int(pair["A"]["score"])
        lines.append(f"{code}  {order}  B−A = {delta:+d}")
        orders[order].append(delta)
        diffs.append(delta)
    lines.append(f"完整配对 {len(diffs)}/{len(pairs)}")
    for arm in ("A", "B"):
        lines.append(arm + "  " + "  ".join(f"{s}={counts[arm, s]}" for s in
                                           ("ok","pending","interrupted","deviation")))
    if diffs:
        lines.append(f"平均 B−A = {mean(diffs):+.2f} 项，正 {sum(d>0 for d in diffs)}，"
                     f"平 {sum(d==0 for d in diffs)}，负 {sum(d<0 for d in diffs)}")
        for seq in ("AB","BA"):
            lines.append(f"{seq} 顺序平均差 {mean(orders[seq]):+.2f}" if orders[seq]
                         else f"{seq} 尚无完整配对")
        lines.append("只报告已观察到的配对差异，请一并核查中断和顺序影响。")
    else:
        lines.append("尚无完整数据，不能判断两种策略的效果。")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("用法：python -m lab.pilot [记录.csv]")
    try:
        print(summarize(sys.argv[1] if len(sys.argv) == 2 else PLAN))
    except (OSError, ValueError, csv.Error) as exc:
        raise SystemExit(str(exc))
