#!/usr/bin/env python3
"""skarma 星魔兽 —— 星台（交互）。"""
import importlib.util, json, os, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = Path.home() / ".skarma.json"
OUT = "_hon"

def cap(rel, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

ch = cap("sight/channel.py", "skarma_channel")
sy = cap("sight/sync.py", "skarma_sync")

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def ask(p="> "):
    try:
        return input(p).strip()
    except (EOFError, KeyboardInterrupt):
        return ""

def save(st):
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")

def load():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}

def nothing():
    clear()
    print("Nothing happened.")
    print("什么都没有发生。")
    print()
    ask()

def coord(st):
    clear()
    print("Initialize coordinates.")
    print("初始化坐标。")
    print()
    p = ask()
    if not p:
        return False
    root = Path(p.strip('"'))
    if not root.is_dir():
        print()
        print("路径不存在 " + str(root))
        ask()
        return False
    st["root"] = str(root)
    save(st)
    return True

def power():
    clear()
    print("Choose a power to borrow.")
    print("请选择要借用的能力。")
    print()
    print("1) Sight 视觉")
    print()
    return ask() == "1"

def sight_menu():
    clear()
    print("*SKARMA* sees through everything, and lays down a memory.")
    print("*星魔兽* 看穿一切，生成了一份记忆。")
    print()
    print("1) Sync 同步")
    print("2) Find 查找")
    print()
    return ask()

def vols_of(it):
    if it["k"] == "coll":
        return it["c"]["volumes"]
    return [v for c in it["r"]["collections"] for v in c["volumes"]]

def do_sync(st, vols):
    clear()
    root = Path(st["root"])
    paths = []
    for v in vols:
        repo = v["path"].relative_to(root).parts[0]
        paths += sy.write([v], root / OUT / repo)
    for p in paths:
        print(str(p))
    print()
    print("同步完成。")
    print()
    ask()

def overview(st, repos):
    items, n = [], 0
    for r in repos:
        n += 1
        items.append({"k": "repo", "r": r, "n": n})
        for c in r["collections"]:
            n += 1
            items.append({"k": "coll", "r": r, "c": c, "n": n})

    while True:
        clear()
        print("Syncing...")
        print("正在同步...")
        print()

        prev = None
        for it in items:
            if it["k"] == "repo" and prev == "coll":
                print()
            if it["k"] == "repo":
                print(f'{it["n"]})  ===== {it["r"]["name"]} {it["r"]["cn"]} =====')
            else:
                c = it["c"]
                vr = sum(len(v["rows"]) for v in c["volumes"])
                if c.get("nested"):
                    print(f'{it["n"]})  {c["name"]} {c["cn"]}: volumes 册 ({len(c["volumes"])}) rows 行 ({vr})')
                else:
                    print(f'{it["n"]})  {c["name"]} {c["cn"]}: rows 行 ({vr})')
            prev = it["k"]

        print()
        print("S + n) Sync 同步")
        print("C + n) Channel 引导")
        print()

        cmd = ask()
        if not cmd:
            return

        if cmd[0] in "Ss" and cmd[1:].isdigit():
            it = next((x for x in items if x["n"] == int(cmd[1:])), None)
            if it:
                do_sync(st, vols_of(it))
            continue

        if cmd[0] in "Cc" and cmd[1:].isdigit():
            it = next((x for x in items if x["n"] == int(cmd[1:])), None)
            if it:
                channel(st, it)
            continue

        if cmd.isdigit():
            nothing()
            continue

def channel(st, it):
    vols = vols_of(it)

    if len(vols) > 1:
        while True:
            clear()
            print("Channeling...")
            print("引导中...")
            print()
            print(f'{it["r"]["name"]}/{it["c"]["name"]} {it["c"]["cn"]}')
            print(f'volumes 册 ({len(vols)})')
            print(f'total rows 总行数 ({sum(len(v["rows"]) for v in vols)})')
            print(f'bad rows 坏度 ({len(ch.check(vols))})')
            print()
            for i, v in enumerate(vols, 1):
                print(f'{i}) {ch.vol_title(v)} ({len(v["rows"])})')
            print()
            print("S + n) Sync 同步")
            print("C + n) Channel 引导")
            print()

            cmd = ask()
            if not cmd:
                return

            if cmd[0] in "Ss" and cmd[1:].isdigit():
                i = int(cmd[1:])
                if 1 <= i <= len(vols):
                    do_sync(st, [vols[i - 1]])
                continue

            if cmd[0] in "Cc" and cmd[1:].isdigit():
                i = int(cmd[1:])
                if 1 <= i <= len(vols):
                    rows_view(st, [vols[i - 1]])
                continue

            if cmd.isdigit():
                nothing()
                continue
        return

    rows_view(st, vols)

def rows_view(st, vols):
    ents = ch.entries_of(vols)
    bad = ch.check(vols)
    title = ch.vol_title(vols[0])
    kws, first = [], True

    while True:
        clear()
        if first:
            print("Channeling...")
            print("引导中...")
            print()
            first = False

        shown = ch.narrow(ents, kws)
        print(title)
        print(f'rows 行 ({len(shown)})')
        print(f'bad rows 坏度 ({len(bad)})')
        print()
        if bad:
            for rid, t in bad[:20]:
                print(f"  {rid}  {t}")
            print()
        print("使用关键字进行收束。")
        print()
        if kws:
            print("keyword: " + " ".join(kws))
            print()
            gs = ch.by_prefix(shown)
            for i, (pref, es) in enumerate(gs, 1):
                print(f"{i}) {pref} ({len(es)})")
            print()
            print("S + n) Sync 同步")
            print("C + n) Channel 引导")
            print()

        cmd = ask()
        if not cmd:
            return

        if cmd[0] in "Ss" and cmd[1:].isdigit():
            gs = ch.by_prefix(ch.narrow(ents, kws))
            i = int(cmd[1:])
            if 1 <= i <= len(gs):
                pref, es = gs[i - 1]
                clear()
                root = Path(st["root"])
                repo = es[0][0]["path"].relative_to(root).parts[0]
                p = sy.write_entries(pref, es, root / OUT / repo,
                                     pref.rstrip("_") + ".md")
                print(str(p))
                print()
                print("同步完成。")
                print()
                ask()
            continue

        if cmd[0] in "Cc" and cmd[1:].isdigit():
            gs = ch.by_prefix(ch.narrow(ents, kws))
            i = int(cmd[1:])
            if 1 <= i <= len(gs):
                expand(gs[i - 1])
            continue

        if cmd.isdigit():
            nothing()
            continue

        kws.append(cmd)

def _w(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)

def _table(rows):
    if not rows:
        return
    n = max(len(r) for r in rows)
    wid = [0] * n
    for r in rows:
        for i, c in enumerate(r):
            if i < n - 1:
                wid[i] = max(wid[i], _w(c))
    for r in rows:
        line = ""
        for i, c in enumerate(r):
            if i < n - 1:
                line += c + " " * max(0, wid[i] - _w(c)) + "  "
            else:
                line += c
        print("  " + line.rstrip())

def expand(group):
    pref, es = group
    while True:
        clear()
        print(f"{pref} rows 行 ({len(es)})")
        print()
        rows = [ch.cells(v, r) for v, r in es[:200]]
        if len({id(v) for v, _ in es}) == 1:
            rows = [list(es[0][0]["cols"])] + rows
        _table(rows)
        if len(es) > 200:
            print(f"  … ({len(es) - 200})")
        print()
        cmd = ask()
        if not cmd:
            return
        nothing()

def cli():
    if len(sys.argv) < 2 or sys.argv[1] != "sync":
        return False
    target = Path(sys.argv[2] if len(sys.argv) > 2 else ".").resolve()
    repo = ch.scan_one(target)
    if not repo:
        print("没有找到可同步的内容。")
        return True
    vols = [v for c in repo["collections"] for v in c["volumes"]]
    paths = sy.write(vols, target / OUT)
    for p in paths:
        print(str(p))
    print()
    print("同步完成。")
    return True

def main():
    if cli():
        return
    st = load()
    if not st.get("root") or not Path(st["root"]).is_dir():
        if not coord(st):
            return
    repos = None
    while True:
        if not power():
            return
        while True:
            c = sight_menu()
            if c == "1":
                if repos is None:
                    repos = ch.scan(st["root"])
                do_sync(st, [v for r in repos
                             for col in r["collections"]
                             for v in col["volumes"]])
                continue
            elif c == "2":
                if repos is None:
                    repos = ch.scan(st["root"])
                if not repos:
                    clear()
                    print("没有找到仓库。")
                    print()
                    ask()
                    continue
                overview(st, repos)
                continue
            else:
                break

if __name__ == "__main__":
    main()
