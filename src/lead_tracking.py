# -*- coding: utf-8 -*-
"""线索跟进：分发、状态流转与投放效果复盘。"""
import csv
import os

FLOW = ["待分发", "已分发", "沟通中", "已合作", "已放弃"]
FIELDS = ["id", "name", "platform", "score", "priority", "follow_status", "owner", "review_note"]

def dispatch(rows, owner="商务组"):
    for r in rows:
        if r.get("follow_status") == "待分发":
            r["follow_status"] = "已分发"
            r["owner"] = owner
    return rows

def advance(row, status, note=""):
    if status not in FLOW:
        raise ValueError("非法状态：" + status)
    if FLOW.index(status) < FLOW.index(row.get("follow_status", "待分发")):
        raise ValueError("线索状态不可回退")
    row["follow_status"] = status
    row["review_note"] = note
    return row

def export(rows, out="lead_tracking.csv"):
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return out

if __name__ == "__main__":
    sample = [
        {"id": "D-1002", "name": "样例达人B", "platform": "飞瓜数据", "score": 77.8,
         "priority": "A-优先对接", "follow_status": "待分发"},
        {"id": "D-1001", "name": "样例达人A", "platform": "蒲公英", "score": 57.1,
         "priority": "B-观察跟进", "follow_status": "待分发"},
    ]
    dispatch(sample)
    advance(sample[0], "沟通中", "已发送合作 brief，待确认档期")
    print("线索台账：", export(sample))
    for r in sample:
        print("  %s %s -> %s (%s)" % (r["id"], r["name"], r["follow_status"], r.get("review_note", "")))
