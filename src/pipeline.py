# -*- coding: utf-8 -*-
"""获客工作流：多平台数据标准化 → 清洗去重 → 达人评分 → 线索台账导出。"""
import argparse
import csv
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class SourceAdapter:
    """平台数据源统一接口。生产环境按官方 API 实现 fetch()。"""
    name = "base"

    def fetch(self, raw):
        return raw


class OfflineAdapter(SourceAdapter):
    name = "offline-sample"

    def fetch(self, raw):
        rows = []
        for item in raw:
            rows.append({
                "id": str(item.get("id", "")).strip(),
                "name": str(item.get("name", "")).strip(),
                "platform": item.get("platform", self.name),
                "category": item.get("category", ""),
                "fans": int(item.get("fans") or 0),
                "engagement_rate": float(item.get("engagement_rate") or 0),
                "gmv_30d": float(item.get("gmv_30d") or 0),
            })
        return rows


def normalize(rows, target_category="食品饮料"):
    """清洗、去重、计算类目匹配度。"""
    seen, out = set(), []
    for r in rows:
        if not r["id"] or r["id"] in seen:
            continue
        seen.add(r["id"])
        r["category_match"] = 1.0 if r["category"] == target_category else 0.35
        out.append(r)
    return out


def score(row, weights, thresholds):
    """按统一权重打分并给出跟进优先级。"""
    fan_norm = min(math.log10(max(row["fans"], 1)) / 6.0, 1.0)
    gmv_norm = min(row["gmv_30d"] / 1000000.0, 1.0)
    eng_norm = min(row["engagement_rate"] / 0.08, 1.0)
    s = (eng_norm * weights["engagement_rate"]
         + row["category_match"] * weights["category_match"]
         + gmv_norm * weights["gmv_30d"]
         + fan_norm * weights["fan_scale"]) * 100
    s = round(s, 1)
    level = "A-优先对接" if s >= thresholds["priority_a_score"] else "B-观察跟进"
    if row["fans"] < thresholds["min_fans"]:
        level = "C-暂不跟进"
    return s, level


def run(input_path, output_path, category="食品饮料"):
    cfg = json.load(open(os.path.join(ROOT, "config", "sources.json"), encoding="utf-8"))
    raw = json.load(open(input_path, encoding="utf-8"))
    rows = normalize(OfflineAdapter().fetch(raw), category)
    result = []
    for r in rows:
        s, level = score(r, cfg["weights"], cfg["thresholds"])
        r["score"] = s
        r["priority"] = level
        r["follow_status"] = "待分发"
        result.append(r)
    result.sort(key=lambda x: x["score"], reverse=True)
    fields = ["id", "name", "platform", "category", "fans", "engagement_rate",
              "gmv_30d", "category_match", "score", "priority", "follow_status"]
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(result)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="电商自动获客线索台账生成")
    ap.add_argument("--input", default=os.path.join(ROOT, "examples", "sample_leads.json"))
    ap.add_argument("--output", default="leads.csv")
    ap.add_argument("--category", default="食品饮料")
    a = ap.parse_args()
    res = run(a.input, a.output, a.category)
    print("已输出 %d 条线索 -> %s" % (len(res), a.output))
    for r in res:
        print("  %-8s %-10s score=%-5s %s" % (r["id"], r["name"], r["score"], r["priority"]))
