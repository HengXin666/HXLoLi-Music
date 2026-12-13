"""Run the kfx content gates on one built ASS: glyph motion, density, per-kanji ruby, typography, no cards, design table

hx-karaoke kfx_gates.py --project dev/<anime>/<song> --ass <built.ass> [--design <design.md>] [--json out.json]
Exit 1 when any gate fails."""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import g_cards
import g_density
import g_design
import g_motion
import g_ruby
import g_type
from assscan import parse
from glyphtrack import Index, LineView
from lyricsmap import load


def spans(evs, lines, cn_style):
    cn = sorted((e for e in evs if e.style == cn_style), key=lambda e: e.s)
    if len(cn) == len(lines):
        return [(e.s, e.e) for e in cn]
    return [(ln.s - 0.8, ln.e + 1.0) for ln in lines]


def main():
    """Agent Notes
    .agents/notes/implemented/process/2026-12-13-karaoke-content-gates.md
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--ass", required=True)
    ap.add_argument("--design")
    ap.add_argument("--lyrics")
    ap.add_argument("--timing")
    ap.add_argument("--cn-style", default="CN")
    ap.add_argument("--only", default="")
    ap.add_argument("--json")
    a = ap.parse_args()
    lyr = a.lyrics or os.path.join(a.project, "lyrics.txt")
    tim = a.timing or os.path.join(a.project, "timing.json")
    lines = load(lyr, tim)
    evs = parse(a.ass)
    idx = Index(evs)
    sp = spans(evs, lines, a.cn_style)
    want = set(a.only.split(",")) if a.only else None
    need_views = not want or want & {"motion", "density", "ruby", "type"}
    views = (
        [LineView(ln, s, idx, a.cn_style) for ln, s in zip(lines, sp)]
        if need_views
        else []
    )
    res = []
    if not want or "motion" in want:
        res.append(g_motion.check(views))
    if not want or "density" in want:
        res.append(g_density.check(views))
    if not want or "ruby" in want:
        res.append(g_ruby.check(lines, views))
    if not want or "type" in want:
        res.append(g_type.check(a.ass, evs, views, a.cn_style))
    if not want or "cards" in want:
        res.append(g_cards.check(evs, lines, sp, a.cn_style))
    if not want or "design" in want:
        res.append(
            g_design.check(a.design or os.path.join(a.project, "design.md"), lines)
        )
    for r in res:
        print(f"{r['status']:5} {r['gate']:13} {r['summary']}")
        for row in r.get("rows", []):
            if not row.get("pass", True):
                print(
                    "      ",
                    json.dumps(
                        {k: v for k, v in row.items() if k != "pass"},
                        ensure_ascii=False,
                    ),
                )
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    sys.exit(1 if any(r["status"] == "FAIL" for r in res) else 0)


if __name__ == "__main__":
    main()
