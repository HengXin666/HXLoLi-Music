"""Gate: every kanji has its own ruby unit, and that ruby sits centred over that kanji on screen"""

OFFSET_PITCH = 0.25
BAD_FRAC = 0.3


def kana_count(r):
    return len([c for c in r if not c.isspace()])


def check(lines, views):
    merged = [f"L{ln.idx:02d} {c.ch}" for ln in lines for c in ln.chars if c.merged]
    seen = {}
    for c in (c for ln in lines for c in ln.chars if c.merged):
        seen.setdefault(c.ch, 0)
    rows, bad_kanji, checked, unmapped = [], 0, 0, []
    for v in views:
        if not v.ok or not v.mapped:
            unmapped.append(v.line.idx)
            continue
        ks = [(k, c) for k, c in enumerate(v.glyphs) if c.kanji and c.reading]
        want = sum(kana_count(c.reading) for _, c in ks)
        if not ks:
            continue
        off = {k: [] for k, _ in ks}
        for t, fr in v.frames.items():
            if any(fr["slot"][k] is None for k, _ in ks):
                continue
            rub = sorted(fr["ruby"], key=lambda e: e.cx)
            dedup = []
            for e in rub:
                if (
                    dedup
                    and abs(dedup[-1].cx - e.cx) < 0.25 * e.w
                    and abs(dedup[-1].cy - e.cy) < 0.25 * e.h
                ):
                    continue
                dedup.append(e)
            if len(dedup) != want:
                continue
            i = 0
            for k, c in ks:
                n = kana_count(c.reading)
                grp = dedup[i : i + n]
                i += n
                gx = (min(e.x0 for e in grp) + max(e.x1 for e in grp)) / 2
                off[k].append(abs(gx - fr["slot"][k]["cx"]))
        line_bad = []
        for k, c in ks:
            if not off[k]:
                continue
            checked += 1
            far = sum(o > OFFSET_PITCH * v.pitch for o in off[k])
            if far > BAD_FRAC * len(off[k]):
                line_bad.append(c.ch)
        bad_kanji += len(line_bad)
        rows.append(
            {
                "line": v.line.idx,
                "kanji": len(ks),
                "off_centre": "".join(line_bad),
                "pass": not line_bad,
            }
        )
    fail = bool(merged) or bad_kanji > 0 or checked == 0
    summ = f"{len(merged)} kanji share a ruby unit in lyrics.txt; {bad_kanji}/{checked} kanji have ruby off their own centre on screen"
    if merged:
        summ += f" ({', '.join(merged[:8])})"
    if unmapped:
        summ += f"; screen check skipped on {len(unmapped)} unmapped lines"
    return {
        "gate": "ruby_per_kanji",
        "status": "FAIL" if fail else "PASS",
        "summary": summ,
        "rows": rows,
    }
