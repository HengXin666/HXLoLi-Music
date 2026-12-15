#!/usr/bin/env python3
"""Check design.md per-line table (header with 句 and the fifteen dimension columns; other columns allowed): all fifteen present and filled, no method repeated in a column."""
import re
import sys

COLS = ["出场", "出现", "唱到", "唱完", "离开", "逐字", "跟随", "卡点", "动词", "形容词副词", "物象", "意象", "艺术字", "绘制", "动效"]
OPTIONAL = {"动词", "形容词副词"}  # may be "无: reason"
SEP = set("-: ")


def norm(c):
    # "来源 (档案编号)" -> "来源"; strip markdown emphasis
    return re.sub(r"\s*[\(（].*$", "", c.replace("*", "").strip())


def tables(md):
    """Yield (header, rows) for every Markdown table in md."""
    head, body = None, []
    for ln in md.splitlines() + [""]:
        if not ln.lstrip().startswith("|"):
            if head is not None:
                yield head, body
            head, body = None, []
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if head is None:
            head = [norm(c) for c in cells]
        elif all(set(c) <= SEP and c for c in cells):
            continue
        else:
            body.append(dict(zip(head, cells)))


def main():
    if len(sys.argv) != 2:
        print("usage: check_lines.py <design.md>")
        return 2
    md = open(sys.argv[1], encoding="utf-8").read()
    found = None
    for head, body in tables(md):
        if "句" in head and sum(c in COLS for c in head) >= 3:
            found = (head, body)
            break
    if not found:
        print("FAIL no per-line table with columns 句 + " + " ".join(COLS))
        return 1
    head, body = found
    missing = [c for c in COLS if c not in head]
    if missing:
        print("FAIL per-line table is missing columns: " + " ".join(missing))
        return 1
    rs = [r for r in body if re.match(r"L\d+", r.get("句", ""))]
    if not rs:
        print("FAIL per-line table has no rows with 句 = L<n>")
        return 1
    bad = 0
    for c in COLS:
        seen = {}
        for r in rs:
            v = r.get(c, "")
            if not v:
                print(f"FAIL {r['句']} column {c} empty")
                bad += 1
                continue
            if c in OPTIONAL and re.match(r"无[:：]", v):
                continue
            key = re.split(r"[:：]", v, 1)[0].strip() if re.search(r"[:：]", v) else v[:8]
            if key in seen:
                print(f"FAIL column {c}: {r['句']} repeats '{key}' from {seen[key]}")
                bad += 1
            seen.setdefault(key, r["句"])
    print(f"{'FAIL' if bad else 'PASS'} {len(rs)} lines, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
