"""Gate: every lyric glyph changes shape or pose itself while it appears, while it is sung, and while it leaves"""

POS_PX = 2.0
SIZE_FR = 0.04
ROT_DEG = 1.5
SCALE_PCT = 4.0
STILL_PX = 0.3


def pose(o):
    es = [e for e in o["evs"] if e.fa < 0xC0] or o["evs"]
    es.sort(key=lambda e: e.npts, reverse=True)
    e = es[0]
    return (e.cx, e.cy, e.w, e.h, e.frz, e.sx, e.sy, e.animated)


def moved(ps, g):
    if len(ps) < 2:
        return False
    if any(p[7] for p in ps):
        return True
    col = list(zip(*ps))
    rng = [max(c) - min(c) for c in col[:7]]
    return (
        rng[0] >= POS_PX
        or rng[1] >= POS_PX
        or rng[2] >= SIZE_FR * g
        or rng[3] >= SIZE_FR * g
        or rng[4] >= ROT_DEG
        or rng[5] >= SCALE_PCT
        or rng[6] >= SCALE_PCT
    )


def still(p, q):
    return (
        abs(p[0] - q[0]) < STILL_PX
        and abs(p[1] - q[1]) < STILL_PX
        and abs(p[2] - q[2]) < STILL_PX
        and abs(p[3] - q[3]) < STILL_PX
        and abs(p[4] - q[4]) < 0.2
        and abs(p[5] - q[5]) < 0.5
        and abs(p[6] - q[6]) < 0.5
        and not p[7]
        and not q[7]
    )


def phases(c, first, last):
    ap_end = c.s if c.s > first + 0.08 else first + 0.4
    ap = (first, min(first + 1.2, ap_end))
    sung = (c.s, c.e + 0.15)
    ex = (max(c.e + 0.1, last - 1.5), last + 0.01)
    return {"appear": ap, "sung": sung, "exit": ex}


def check(views):
    rows, bad, total, skipped = [], 0, 0, []
    for v in views:
        if not v.ok or not v.mapped:
            skipped.append(v.line.idx)
            continue
        miss = {"appear": 0, "sung": 0, "exit": 0}
        worst_still = 0.0
        for k, c in enumerate(v.glyphs):
            track = [
                (t, pose(fr["slot"][k]))
                for t, fr in sorted(v.frames.items())
                if fr["slot"][k]
            ]
            if not track:
                for ph in miss:
                    miss[ph] += 1
                continue
            first, last = track[0][0], track[-1][0]
            for ph, (a, b) in phases(c, first, last).items():
                ps = [p for t, p in track if a <= t <= b]
                if not moved(ps, v.g):
                    miss[ph] += 1
            run = best = 0
            for (_, p), (_, q) in zip(track, track[1:]):
                run = run + 1 if still(p, q) else 0
                best = max(best, run)
            worst_still = max(worst_still, best * 0.1)
        n = len(v.glyphs)
        total += 1
        fail = any(miss.values())
        bad += fail
        rows.append(
            {
                "line": v.line.idx,
                "glyphs": n,
                "still_appear": miss["appear"],
                "still_sung": miss["sung"],
                "still_exit": miss["exit"],
                "longest_still_s": round(worst_still, 1),
                "pass": not fail,
            }
        )
    status = "FAIL" if bad or not total else "PASS"
    summary = f"{total - bad}/{total} lines: every glyph moves in appear, sung and exit"
    if skipped:
        summary += f"; {len(skipped)} lines not mapped to glyph slots: {skipped[:12]}"
    return {"gate": "glyph_motion", "status": status, "summary": summary, "rows": rows}
