#!/usr/bin/env python3
"""Check design.md per-line table: all fifteen columns filled, no method repeated in a column (method = text before the first colon)."""
import re, sys

COLS = ["出场", "出现", "唱到", "唱完", "离开", "逐字", "跟随", "卡点", "动词", "形容词副词", "物象", "意象", "艺术字", "绘制", "动效"]
OPTIONAL = {"动词", "形容词副词"}  # may be "无: reason"


def rows(md):
    head, out = None, []
    for ln in md.splitlines():
        if not ln.startswith("|"):
            head = None if not ln.strip() else head
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(c in COLS + ["句", "歌词", "来源"] or c.startswith("---") or set(c) <= set("-: ") for c in cells) and any(c in COLS for c in cells):
            head = cells
            continue
        if head and not set("".join(cells)) <= set("-: "):
            out.append(dict(zip(head, cells)))
    return out


def main():
    md = open(sys.argv[1], encoding="utf-8").read()
    rs = [r for r in rows(md) if re.match(r"L\d+", r.get("句", ""))]
    if not rs:
        print("FAIL no per-line table with columns 句 + " + " ".join(COLS))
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
