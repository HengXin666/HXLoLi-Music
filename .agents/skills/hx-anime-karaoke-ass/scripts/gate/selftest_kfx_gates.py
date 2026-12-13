"""Self-test for kfx_gates: synthetic songs that must pass or fail each content gate"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: FX,Noto Serif SC,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CN,Noto Serif SC,{cn},&H00FFFFFF,&H000000FF,&H00161616,&H00000000,-1,0,0,0,100,100,1,0,1,2.2,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def blob(r, n=12):
    """A closed outline with n points, radius r, in \\p1 units"""
    import math

    pts = [
        (
            round(r * math.cos(2 * math.pi * k / n)),
            round(r * math.sin(2 * math.pi * k / n)),
        )
        for k in range(n)
    ]
    return "m %d %d l " % pts[0] + " ".join("%d %d" % p for p in pts[1:])


def tc(t):
    return f"0:{int(t // 60):02d}:{t % 60:05.2f}"


def song(move, motifs, card, cn=52, ruby_fs=34, tag=False):
    lines = []
    ink = 0.91 * 72 / 2
    rink = 0.83 * ruby_fs / 2
    t = 1.0
    while t < 5.0:
        for k in range(3):
            x = 900 + 80 * k
            dy = 3 * ((t * 10) % 7) if move else 0
            nm = f"fx:g:0:{k}" if tag else "fx"
            lines.append(
                f"Dialogue: 20,{tc(t)},{tc(t + 0.04)},FX,{nm},0,0,0,,{{\\an7\\pos({x},{916 + dy})\\p1}}{blob(ink, 24)}"
            )
            if k < 2:
                lines.append(
                    f"Dialogue: 30,{tc(t)},{tc(t + 0.04)},FX,fx,0,0,0,,{{\\an7\\pos({x},{862 + dy})\\p1}}{blob(rink)}"
                )
        for m in range(motifs):
            lines.append(
                f"Dialogue: 6,{tc(t)},{tc(t + 0.04)},FX,fx,0,0,0,,{{\\an7\\pos({700 + 40 * m + 30 * t},{820})\\p1}}{blob(8, 8)}"
            )
        t = round(t + 0.04, 2)
    lines.append(
        f"Dialogue: 45,{tc(1.0)},{tc(5.0)},CN,cn,0,0,0,,{{\\an5\\pos(960,1004)}}测试"
    )
    if card:
        lines.append(
            f"Dialogue: 50,{tc(0.0)},{tc(0.9)},CN,card,0,0,0,,{{\\an5\\pos(960,540)}}作詞 Test"
        )
    return HEAD.replace("{cn}", str(cn)) + "\n".join(lines) + "\n"


def run(ass, lyrics, only):
    d = tempfile.mkdtemp()
    open(os.path.join(d, "lyrics.txt"), "w").write(lyrics)
    json.dump(
        [
            {"line": 0, "unit": u, "mora": 0, "text": "あ", "s": 2.0 + u, "e": 2.6 + u}
            for u in range(3)
        ],
        open(os.path.join(d, "timing.json"), "w"),
    )
    open(os.path.join(d, "a.ass"), "w").write(ass)
    out = os.path.join(d, "r.json")
    subprocess.run(
        [
            sys.executable,
            os.path.join(HERE, "kfx_gates.py"),
            "--project",
            d,
            "--ass",
            os.path.join(d, "a.ass"),
            "--only",
            only,
            "--json",
            out,
        ],
        capture_output=True,
    )
    return {r["gate"]: r["status"] for r in json.load(open(out))}


def main():
    ok = "00:01.00 | [雨|あ][風|か]あ | 测试\n"
    merged = "00:01.00 | [雨風|あめかぜ]あ | 测试\n"
    cases = [
        (
            "moving glyphs pass motion",
            song(True, 3, False),
            ok,
            "motion",
            "glyph_motion",
            "PASS",
        ),
        (
            "static glyphs fail motion",
            song(False, 3, False),
            ok,
            "motion",
            "glyph_motion",
            "FAIL",
        ),
        (
            "moving motifs pass density",
            song(True, 3, False),
            ok,
            "density",
            "density",
            "PASS",
        ),
        (
            "no motifs fail density",
            song(True, 0, False),
            ok,
            "density",
            "density",
            "FAIL",
        ),
        (
            "tagged moving glyphs pass motion",
            song(True, 3, False, tag=True),
            ok,
            "motion",
            "glyph_motion",
            "PASS",
        ),
        (
            "tagged static glyphs fail motion",
            song(False, 3, False, tag=True),
            ok,
            "motion",
            "glyph_motion",
            "FAIL",
        ),
        ("card fails", song(True, 3, True), ok, "cards", "no_cards", "FAIL"),
        ("no card passes", song(True, 3, False), ok, "cards", "no_cards", "PASS"),
        (
            "merged ruby fails",
            song(True, 3, False),
            merged,
            "ruby",
            "ruby_per_kanji",
            "FAIL",
        ),
        ("spec sizes pass", song(True, 3, False), ok, "type", "typography", "PASS"),
        ("CN 44 fails", song(True, 3, False, cn=44), ok, "type", "typography", "FAIL"),
        (
            "ruby 26 fails",
            song(True, 3, False, ruby_fs=26),
            ok,
            "type",
            "typography",
            "FAIL",
        ),
    ]
    bad = 0
    for name, ass, lyr, only, gate, want in cases:
        got = run(ass, lyr, only).get(gate)
        flag = "ok " if got == want else "BAD"
        bad += got != want
        print(f"{flag} {name}: {got} (want {want})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
