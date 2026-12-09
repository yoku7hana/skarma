#!/usr/bin/env python3
"""sight/view —— 交互式查看一个 lexicon 仓库。"""
import csv, sys
from collections import defaultdict
from pathlib import Path

def load(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def find_label(cols, prefer=("zh_name", "name_cn", "zh", "en_name", "name")):
    return next((c for c in prefer if c in cols), None)

def group_map(p):
    """<stem>_group.csv 存在时，返回 {组ID: 组名}。"""
    gp = p.with_name(p.stem + "_group.csv")
    if not gp.exists():
        return {}
    g = load(gp)
    if not g:
        return {}
    gid = list(g[0])[0]
    glabel = find_label(list(g[0])) or list(g[0])[1]
    return {r[gid]: r[glabel] for r in g}

def detect_group_col(rows, gmap):
    """找哪一列的值全部落在组表里。"""
    if not gmap:
        return None
    for c in rows[0]:
        vals = [r[c] for r in rows if r[c]]
        if vals and all(v in gmap for v in vals):
            return c
    return None

def show(p, rows):
    cols = list(rows[0])
    idc = cols[0]
    label = find_label(cols) or idc
    gmap = group_map(p)
    gcol = detect_group_col(rows, gmap)

    print(f"\n=== {p.name}  ({len(rows)} 条) ===\n")
    if gcol:
        buckets = defaultdict(list)
        for r in rows:
            buckets[r[gcol]].append(r)
        for g, items in buckets.items():
            print(f"[{gmap.get(g, g)}]")
            for r in items:
                d = (r.get("description") or "").strip('"')
                name = r[label] or r[idc]
                print(f"  {r[idc]}  {name}" + (f"  —  {d}" if d and d != "-" else ""))
            print()
    else:
        for r in rows:
            d = (r.get("description") or "").strip('"')
            print(f"  {r[idc]}  {r[label] or ''}" + (f"  —  {d}" if d and d != "-" else ""))

def main():
    if len(sys.argv) < 2:
        sys.exit("用法: python view.py <仓库路径>")
    repo = Path(sys.argv[1]).resolve()
    tables = []
    for p in sorted(repo.rglob("*.csv")):
        if ".git" in p.parts or p.stem.endswith("_group"):
            continue
        try:
            rows = load(p)
        except Exception:
            continue
        if rows:
            tables.append((p, rows))

    if not tables:
        sys.exit("没有找到表。")

    while True:
        print("\n可选的表：")
        for i, (p, rows) in enumerate(tables, 1):
            print(f"  {i}) {p.relative_to(repo)}  ({len(rows)} 条)")
        print("  0) 退出")
        s = input("\n选择: ").strip()
        if s == "0" or s == "":
            break
        if not s.isdigit() or not (1 <= int(s) <= len(tables)):
            print("无效选择")
            continue
        show(*tables[int(s) - 1])

if __name__ == "__main__":
    main()