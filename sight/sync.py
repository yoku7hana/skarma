"""sight/sync —— 写成 markdown 表格，按组分段。"""
from pathlib import Path

def _esc(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ").strip()

def _cells(v, r, skip=None):
    out = []
    for c in v["cols"]:
        if c == skip:
            continue
        if c == v["gcol"]:
            out.append(v["by_id"].get(r[c]) or v["by_en"].get(r[c]) or r[c])
        else:
            out.append(r[c] or "")
    return out

def _table(cols, rows_cells):
    out = ["| " + " | ".join(_esc(c) for c in cols) + " |",
           "|" + "|".join("---" for _ in cols) + "|"]
    for cells in rows_cells:
        out.append("| " + " | ".join(_esc(c) for c in cells) + " |")
    return out

def volume_md(v):
    gcol = v["gcol"]
    cols = [c for c in v["cols"] if c != gcol]
    out = [f"# {v['path'].stem}  ({len(v['rows'])})"]

    if not gcol:
        out += [""] + _table(cols, [_cells(v, r, gcol) for r in v["rows"]])
        return "\n".join(out) + "\n"

    buckets = {}
    for r in v["rows"]:
        buckets.setdefault(r[gcol], []).append(r)

    for g, rows in buckets.items():
        name = v["by_id"].get(g) or v["by_en"].get(g) or g
        out += ["", f"## {name}  ({len(rows)})", ""]
        out += _table(cols, [_cells(v, r, gcol) for r in rows])

    return "\n".join(out) + "\n"

def write(vols, outdir):
    outdir, paths = Path(outdir), []
    for v in vols:
        p = outdir / f"{v['path'].stem}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(volume_md(v), encoding="utf-8")
        paths.append(p)
    return paths

def entries_md(title, entries):
    if not entries:
        return f"# {title}  (0)\n"
    v0 = entries[0][0]
    gcol = v0["gcol"]
    cols = [c for c in v0["cols"] if c != gcol]
    out = [f"# {title}  ({len(entries)})"]

    if not gcol:
        out += [""] + _table(cols, [_cells(v, r, gcol) for v, r in entries])
        return "\n".join(out) + "\n"

    buckets = {}
    for v, r in entries:
        buckets.setdefault(r[gcol], []).append((v, r))

    for g, es in buckets.items():
        name = v0["by_id"].get(g) or v0["by_en"].get(g) or g
        out += ["", f"## {name}  ({len(es)})", ""]
        out += _table(cols, [_cells(v, r, gcol) for v, r in es])

    return "\n".join(out) + "\n"

def write_entries(title, entries, outdir, filename):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    p = outdir / filename
    p.write_text(entries_md(title, entries), encoding="utf-8")
    return p
