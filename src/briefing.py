# -*- coding: utf-8 -*-
"""选品对标与内容复盘：生成对标账号库与竞品监测简报。"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_competitors():
    return json.load(open(os.path.join(ROOT, "examples", "sample_competitors.json"), encoding="utf-8"))

def export_benchmark(rows, out="benchmark_accounts.csv"):
    fields = ["account", "platform", "category", "price_band", "top_content", "views_30d", "avg_engagement"]
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return out

def make_briefing(rows, out="竞品监测简报.md"):
    total_views = sum(r["views_30d"] for r in rows)
    avg_eng = sum(r["avg_engagement"] for r in rows) / max(len(rows), 1)
    lines = [
        "# 竞品监测简报（演示数据）", "",
        "## 一、对标概览",
        "- 对标账号数：%d" % len(rows),
        "- 近 30 天合计播放：%s" % format(total_views, ","),
        "- 平均互动率：%.1f%%" % (avg_eng * 100), "",
        "## 二、内容策略观察",
    ]
    for r in rows:
        lines.append("- **%s**（%s，%s）：主打「%s」，近 30 天播放 %s，互动率 %.1f%%"
                     % (r["account"], r["platform"], r["price_band"], r["top_content"],
                        format(r["views_30d"], ","), r["avg_engagement"] * 100))
    lines += ["", "## 三、选品与达人建议",
              "1. 优先对标同类价格带的高互动内容结构，复用其开场钩子与场景化演示。",
              "2. 达人筛选按互动率与类目匹配度加权，避免单纯看粉丝量。",
              "3. 将本简报与达人合作清单同步至商务与内容团队，支撑投放选人。"]
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return out

if __name__ == "__main__":
    rows = load_competitors()
    print("对标账号库：", export_benchmark(rows))
    print("竞品监测简报：", make_briefing(rows))
