"""kfx_legibility: fill vs edge contrast of every lyric glyph event (字体配色模板, shared/text-legibility.md).

用户 2026-11-29: "有些字根本就看不清楚"; "把这种东西做成模板化". Reads out.kfx.ass, for every Dialogue whose text carries
both \\1c and \\3c (different colours) with \\bord > 0.5, an opaque-ish fill (\\1a or \\alpha < 0x60) and a life over
0.25 s (flashes are exempt) and no \\p drawing (particles and props are not glyphs), computes the WCAG ratio of fill vs edge. Lyric text here is large (>= 60 px), so the bar is
3.0:1 (FAIL) and 4.5:1 (WARN). Prints the worst lines.

usage: kfx_legibility.py out.kfx.ass [--top 12]
"""
import re, sys, argparse
from collections import defaultdict
from kfx_legible import ratio

C = re.compile(r'\\([13])c&H([0-9A-Fa-f]{6})&')
A = re.compile(r'\\(?:1a|alpha)&H([0-9A-Fa-f]{2})&')
B = re.compile(r'\\bord([0-9.]+)')


def t2s(t):
    h, m, s = t.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def rgb(bgrhex):
    b, g, r = int(bgrhex[0:2], 16), int(bgrhex[2:4], 16), int(bgrhex[4:6], 16)
    return (r, g, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ass')
    ap.add_argument('--top', type=int, default=12)
    a = ap.parse_args()
    worst = defaultdict(lambda: (99.0, None))
    n = bad = warn = 0
    for ln in open(a.ass, encoding='utf-8-sig'):
        if not ln.startswith('Dialogue:'):
            continue
        p = ln.split(',', 9)
        if len(p) < 10 or t2s(p[2]) - t2s(p[1]) < 0.25:
            continue
        tx = p[9]
        if '\\p1' in tx or '\\p2' in tx or '\\p3' in tx or '\\p4' in tx:      # drawings (particles, petals, props) are not glyphs
            continue
        cs = C.findall(tx)
        c1 = [v for k, v in cs if k == '1']
        c3 = [v for k, v in cs if k == '3']
        bs = B.findall(tx)
        if not c1 or not c3 or not bs or float(bs[-1]) <= 0.5:
            continue
        al = A.findall(tx)
        if al and int(al[0], 16) >= 0x60:
            continue
        f, e = rgb(c1[-1]), rgb(c3[-1])
        if f == e:
            continue
        r = ratio(f, e)
        n += 1
        key = p[4] or p[3]
        if r < worst[key][0]:
            worst[key] = (r, (p[1], '#%02X%02X%02X' % f, '#%02X%02X%02X' % e))
        if r < 3.0:
            bad += 1
        elif r < 4.5:
            warn += 1
    rows = sorted(worst.items(), key=lambda kv: kv[1][0])[:a.top]
    for k, (r, info) in rows:
        print(f'  {k:10s} min {r:4.1f}:1  @{info[0]} fill {info[1]} edge {info[2]}')
    print(f'{a.ass}: {n} glyph events, {bad} below 3:1, {warn} below 4.5:1 -> {"FAIL" if bad else "PASS"}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
