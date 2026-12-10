"""sight/channel —— 扫盘、索引、校验、收束。"""
import csv
from pathlib import Path

CN_REPO = {"fantasy-lexicon": "幻想词库", "record": "记录"}
CN_COLL = {"info": "信息", "stat": "数值",
           "basho": "场所", "face": "人", "trace": "物",
           "characters": "角色", "locales": "地理", "items": "道具",
           "timeline": "时间线", "story": "故事", "memories": "回忆"}
CN_VOL = {"species": "物种", "illume": "颜色", "knowledge": "知识",
          "world": "世界", "culture": "建成", "landscape": "地形"}
SKIP_COLL = {"vocab"}

def load_csv(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def _group(p):
    by_id, by_en = {}, {}
    gp = p.with_name(p.stem + "_group.csv")
    if not gp.exists():
        return by_id, by_en
    try:
        g = load_csv(gp)
    except Exception:
        return by_id, by_en
    if not g:
        return by_id, by_en
    gc = list(g[0])
    gid = gc[0]
    glabel = next((c for c in ("zh_name", "name_cn", "zh") if c in gc), gid)
    gen = "en_name" if "en_name" in gc else None
    for r in g:
        zh = r[glabel]
        lab = f"{r[gen]} {zh}" if gen and r[gen] else zh
        by_id[r[gid]] = lab
        if gen and r[gen]:
            by_en[r[gen]] = lab
    return by_id, by_en

def gname(v, val):
    return v["by_id"].get(val) or v["by_en"].get(val) or val

def gok(v, val):
    return val in v["by_id"] or val in v["by_en"]

def _volume(p, coll):
    try:
        rows = load_csv(p)
    except Exception:
        return None
    if not rows or not list(rows[0]):
        return None
    cols = list(rows[0])
    by_id, by_en = _group(p)
    gcol = None
    for c in cols[1:]:
        vals = [r[c] for r in rows if r[c]]
        if vals and all((v in by_id or v in by_en) for v in vals):
            gcol = c
            break
    return {"path": p, "rows": rows, "cols": cols, "id_col": cols[0],
            "coll": coll,
            "zh": next((c for c in ("zh_name", "name_cn", "zh") if c in cols), None),
            "en": "en_name" if "en_name" in cols else None,
            "by_id": by_id, "by_en": by_en, "gcol": gcol}

def _vols_in(d):
    """返回 (vols, nested)。nested 表示 CSV 在子目录里（即存在册层）。"""
    vols = []
    for p in sorted(d.glob("*.csv")):
        if p.stem.endswith("_group"):
            continue
        v = _volume(p, d.name)
        if v:
            vols.append(v)
    if vols:
        return vols, False
    for sub in sorted(d.iterdir()):
        if not sub.is_dir() or sub.name.startswith("."):
            continue
        for p in sorted(sub.glob("*.csv")):
            if p.stem.endswith("_group"):
                continue
            v = _volume(p, sub.name)
            if v:
                vols.append(v)
    return vols, True

def scan_one(path):
    d = Path(path)
    if not d.is_dir():
        return None
    colls = []
    for sub in sorted(d.iterdir()):
        if not sub.is_dir() or sub.name.startswith("."):
            continue
        if sub.name in SKIP_COLL:
            continue
        vols, nested = _vols_in(sub)
        if vols:
            colls.append({"name": sub.name,
                          "cn": CN_COLL.get(sub.name, sub.name),
                          "volumes": vols,
                          "nested": nested})
    if not colls:
        return None
    return {"name": d.name, "cn": CN_REPO.get(d.name, d.name),
            "collections": colls}

def scan(root):
    repos, root = [], Path(root)
    if not root.is_dir():
        return repos
    for d in sorted(root.iterdir()):
        if d.name == "skarma" or not (d / ".git").exists():
            continue
        r = scan_one(d)
        if r:
            repos.append(r)
    return repos

def check(vols):
    bad, seen = [], set()
    for v in vols:
        for r in v["rows"]:
            rid = r[v["id_col"]]
            if rid in seen:
                bad.append((rid, "duplicate_id"))
            seen.add(rid)
            if v["gcol"]:
                g = r[v["gcol"]]
                if g and not gok(v, g):
                    bad.append((rid, "dangling_group"))
    return bad

def entries_of(vols):
    return [(v, r) for v in vols for r in v["rows"]]

def narrow(entries, kws):
    for kw in kws:
        k = kw.lower()
        entries = [e for e in entries
                   if k in " ".join(str(x) for x in e[1].values()).lower()]
    return entries

def by_prefix(entries):
    groups = {}
    for v, r in entries:
        rid = r[v["id_col"]] or ""
        pref = rid.split("_")[0] + "_" if "_" in rid else rid
        groups.setdefault(pref, []).append((v, r))
    return sorted(groups.items(), key=lambda kv: -len(kv[1]))

def cells(v, r):
    out = []
    for c in v["cols"]:
        out.append(gname(v, r[c]) if c == v["gcol"] else (r[c] or ""))
    return out

def vol_title(v):
    cn = CN_VOL.get(v.get("coll"), "")
    return v["path"].stem + (" " + cn if cn else "")
