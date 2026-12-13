"""Gate: design.md carries the emotional reading, the per-section arc, and a filled per-line design table"""

import os
import re

COLS = ["句", "情绪", "意境", "主母题", "辅助母题", "出现", "唱到", "离场", "物象"]
EMPTY = {"", "-", "—", "TODO", "todo", "?", "？", "无", "待定"}
AUX_SPLIT = re.compile(r"[;；、/]")


def sections(md):
    out, cur = {}, None
    for ln in md.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", ln)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur:
            out[cur].append(ln)
    return out


def table(lines):
    rows = [ln for ln in lines if ln.strip().startswith("|")]
    if len(rows) < 2:
        return None, []
    head = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    body = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows[2:]]
    return head, body


def line_ids(cell):
    ids = set()
    for a, b in re.findall(r"L(\d+)\s*[-~]\s*L?(\d+)", cell):
        ids |= set(range(int(a), int(b) + 1))
    for a in re.findall(r"L(\d+)", cell):
        ids.add(int(a))
    return ids


def find(secs, key):
    return next((v for k, v in secs.items() if key in k), None)


def check(path, lines, chars_json=None):
    probs = []
    if not os.path.exists(path):
        return {
            "gate": "design_table",
            "status": "FAIL",
            "summary": f"missing {path}",
            "rows": [],
        }
    secs = sections(open(path, encoding="utf-8").read())
    n = len(lines)
    reading = find(secs, "情绪读解")
    if not reading or len([x for x in reading if x.strip()]) < 3:
        probs.append(
            "no '## 情绪读解' section with the song-only reading, the anime reading, and the turn"
        )
    arc = find(secs, "情绪弧")
    head, body = table(arc or [])
    if not head or not all(c in head for c in ["段", "句", "情绪", "强度"]):
        probs.append("no '## 情绪弧' table with columns 段 | 句 | 情绪 | 强度")
    else:
        cov = set()
        for r in body:
            cov |= line_ids(r[head.index("句")] if len(r) > head.index("句") else "")
        miss = sorted(set(range(n)) - cov)
        if miss:
            probs.append(f"情绪弧 does not cover lines {miss[:12]}")
    tab = find(secs, "逐句设计")
    head, body = table(tab or [])
    if not head or not all(c in head for c in COLS):
        probs.append("no '## 逐句设计' table with columns " + " | ".join(COLS))
    else:
        seen = set()
        for r in body:
            r = r + [""] * (len(head) - len(r))
            ids = line_ids(r[head.index("句")])
            if len(ids) != 1:
                continue
            k = ids.pop()
            seen.add(k)
            empty = [
                c for c in COLS[1:] if r[head.index(c)] in EMPTY and c != "辅助母题"
            ]
            if empty:
                probs.append(f"L{k:02d} empty: {', '.join(empty)}")
            aux = [
                x
                for x in AUX_SPLIT.split(r[head.index("辅助母题")])
                if x.strip() and x.strip() not in EMPTY
            ]
            if len(aux) > 3:
                probs.append(f"L{k:02d} has {len(aux)} aux motifs, max 3")
            img = r[head.index("物象")]
            if (
                ".png" not in img
                and not img.startswith("无:")
                and not img.startswith("无：")
            ):
                probs.append(
                    f"L{k:02d} 物象 names no generated image (.png) and no '无: <reason>'"
                )
        miss = sorted(set(range(n)) - seen)
        if miss:
            probs.append(f"逐句设计 has no row for lines {miss[:12]}")
    return {
        "gate": "design_table",
        "status": "FAIL" if probs else "PASS",
        "summary": f"{len(probs)} problems in {os.path.basename(path)}"
        + (f": {probs[:3]}" if probs else ""),
        "rows": [{"problem": p, "pass": False} for p in probs[:60]],
    }
