"""Gate: the ASS carries lyrics and their imagery only; no title, credit, or interlude cards"""

import re

WORDS = [
    "作詞",
    "作曲",
    "編曲",
    "作词",
    "编曲",
    "制作",
    "字幕",
    "Heng_Xin",
    "Claude",
    "GPT",
    "Gemini",
    "OP",
    "ED",
    "feat",
]
EDGE_S = 1.0


def textlike_row(evs):
    """Three or more glyph-sized outlines side by side at one height read as a line of text"""
    pts = sorted(
        (e.cy, e.cx)
        for e in evs
        if e.draw and not e.img and e.npts >= 20 and 30 <= e.h <= 140
    )
    for i in range(len(pts)):
        row = {round(x / 30) for y, x in pts if abs(y - pts[i][0]) <= 12}
        if len(row) >= 3:
            return True
    return False


def check(evs, lines, spans, cn_style, title=""):
    words = WORDS + ([title] if title else [])
    lyric_cn = {ln.cn.replace(" ", "") for ln in lines}
    probs = []
    for e in evs:
        if e.name.lower().startswith("card"):
            probs.append(f"event {e.i} named {e.name}")
            continue
        if e.draw:
            continue
        txt = re.sub(r"\{[^}]*\}", "", e.text).replace("\\N", "").strip()
        if not txt:
            continue
        if e.style == cn_style and txt.replace(" ", "") in lyric_cn:
            continue
        hit = [
            w
            for w in words
            if w and re.search(rf"(?<![A-Za-z]){re.escape(w)}(?![A-Za-z])", txt)
        ]
        probs.append(
            f"text event {e.i} at {e.s:.2f}s not a lyric line: {txt[:24]!r}"
            + (f" (credit words {hit})" if hit else "")
        )
    gaps = []
    if spans:
        edges = sorted(spans)
        free = [(-1e9, edges[0][0] - EDGE_S), (edges[-1][1] + EDGE_S, 1e9)]
        free += [
            (a[1] + EDGE_S, b[0] - EDGE_S)
            for a, b in zip(edges, edges[1:])
            if b[0] - a[1] > 2 * EDGE_S
        ]
        for a, b in free:
            outside = [e for e in evs if e.s >= a and e.e <= b and e.style != cn_style]
            if outside and textlike_row(outside):
                gaps.append(f"text-like drawings between {max(a, 0):.1f}s and {b:.1f}s")
    probs += gaps
    return {
        "gate": "no_cards",
        "status": "FAIL" if probs else "PASS",
        "summary": f"{len(probs)} non-lyric text or card events"
        + (f": {probs[:4]}" if probs else ""),
        "rows": [{"problem": p, "pass": False} for p in probs[:40]],
    }
