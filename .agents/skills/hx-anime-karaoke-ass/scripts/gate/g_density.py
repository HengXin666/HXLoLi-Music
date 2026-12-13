"""Gate: around every sung line something besides text, ruby and fill is on screen, and something is moving"""

from glyphtrack import STEP, group

MIN_OBJECTS = 2
MAX_STILL_S = 0.3


def sig(fr):
    out = []
    for o in fr["row"]:
        for e in o["evs"]:
            out.append(
                (
                    e.key,
                    round(e.cx),
                    round(e.cy),
                    round(e.w),
                    round(e.h),
                    round(e.frz * 2),
                    round(e.sx),
                    round(e.sy),
                )
            )
    for e in fr["ruby"] + fr["other"]:
        out.append(
            (
                e.key,
                round(e.cx),
                round(e.cy),
                round(e.w),
                round(e.h),
                round(e.frz * 2),
                round(e.sx),
                round(e.sy),
            )
        )
    return sorted(out)


def check(views):
    rows, bad, total = [], 0, 0
    for v in views:
        if not v.ok:
            continue
        ts = sorted(v.frames)
        live = [t for t in ts if v.frames[t]["row"]]
        if not live:
            continue
        a, b = live[0], live[-1]
        span = [t for t in ts if a <= t <= b]
        thin, run, worst, prev = 0, 0, 0, None
        counts = []
        for t in span:
            fr = v.frames[t]
            extra = fr["other"] + [e for o in fr.get("spare", []) for e in o["evs"]]
            objs = group([e for e in extra if e.draw], 6.0)
            counts.append(len(objs))
            if len(objs) < MIN_OBJECTS:
                thin += 1
            s = sig(fr)
            anim = any(e.animated for o in fr["row"] for e in o["evs"]) or any(
                e.animated for e in fr["other"]
            )
            if prev is not None and s == prev and not anim:
                run += 1
                worst = max(worst, run)
            else:
                run = 0
            prev = s
        total += 1
        still_s = round(worst * STEP, 1)
        fail = thin > 0 or still_s > MAX_STILL_S
        bad += fail
        cs = sorted(counts)
        rows.append(
            {
                "line": v.line.idx,
                "samples": len(span),
                "thin_samples": thin,
                "thin_pct": round(100 * thin / max(1, len(span))),
                "motif_p10": cs[len(cs) // 10] if cs else 0,
                "motif_median": cs[len(cs) // 2] if cs else 0,
                "longest_still_s": still_s,
                "pass": not fail,
            }
        )
    status = "FAIL" if bad or not total else "PASS"
    return {
        "gate": "density",
        "status": status,
        "summary": f"{total - bad}/{total} lines: >= {MIN_OBJECTS} motif objects every {STEP} s and no still run > {MAX_STILL_S} s",
        "rows": rows,
    }
