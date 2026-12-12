"""kfx reenter (K10): a lyric glyph is built once; once fully on screen it must not leave and be built again (issue #15).

  python3 kfx_reenter.py <ass or dir>... [--fonts DIR]     K10 on every lyric ASS (fonts default: fonts/ beside it), exit 1 on any

Each glyph (a ly:* JP / LAT event cluster: same text, same resting place) is rendered alone with its own events, so a
neighbour's glow never counts. Built: the body (grey > BODY) in the resting cell reaches SHOWN of its most. Gone: no ink
(grey > INK) left near it, a hop or a slide still counts as on screen. A glyph that is built, gone, then built again
before its line leaves is a replayed entrance: a sung action that hides the glyph and rebuilds it from its pixels.
"""
import os, re, subprocess, tempfile
import numpy as np

BODY = 128       # grey level of the glyph body (fill)
INK = 40         # grey level of any lyric ink (fill, edge or glow)
SHOWN = 0.6      # share of the glyph's most body that counts as built
GONE = 0.1       # share of its most ink under which the glyph is off screen
FPS = 25
MOVE = re.compile(r'\\(?:move|pos)\((-?[\d.]+),(-?[\d.]+)')


def _ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def _glyphs(evs, fs):
    """cluster one line's main-row glyph events into glyphs: same text, same resting place."""
    out = []
    for e in evs:
        if e['style'] not in ('JP', 'LAT') or '\\p1' in e['text']:
            continue
        ch = e['text'][e['text'].rfind('}') + 1:]
        m = MOVE.search(e['text'])
        if not ch.strip() or not m:
            continue
        x, y = float(m.group(1)), float(m.group(2))
        g = next((g for g in out if g['ch'] == ch and abs(g['x'] - x) < fs * 0.35 and abs(g['y'] - y) < fs * 0.35), None)
        if g is None:
            g = dict(ch=ch, x=x, y=y, s=e['s'], e=e['e'])
            out.append(g)
        g['s'], g['e'] = min(g['s'], e['s']), max(g['e'], e['e'])
    return out


def _render(head, evs, fonts, t0, t1, box):
    X0, Y0, X1, Y1 = (v // 2 * 2 for v in box)       # yuv420: crop on even pixels or the frames come out shifted
    p = os.path.join(tempfile.mkdtemp(), 'l.ass')
    open(p, 'w', encoding='utf-8-sig').write(head + ''.join(e['raw'] for e in evs))
    w, h = X1 - X0, Y1 - Y0
    vf = f"setpts=PTS+{t0}/TB,ass={p}:fontsdir={fonts},crop={w}:{h}:{X0}:{Y0},format=gray"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black:s=1920x1080:r={FPS}:d={t1 - t0:.3f}',
                        '-vf', vf, '-f', 'rawvideo', '-'], capture_output=True, check=True)
    n = len(r.stdout) // (w * h)
    return np.frombuffer(r.stdout[:n * w * h], np.uint8).reshape(n, h, w), (X0, Y0)


def episodes(body, ink, t0):
    """(gone, back) times where the glyph, once built (body >= SHOWN), left the screen (ink <= GONE) and was built again."""
    mb, mi = body.max(), ink.max()
    if mb <= 0:
        return []
    shown, gone, out = False, None, []
    for i, (b, c) in enumerate(zip(body, ink)):
        t = t0 + i / FPS
        if b >= SHOWN * mb:
            if gone is not None:
                out.append((gone, t))
                gone = None
            shown = True
        elif shown and gone is None and c <= GONE * mi:
            gone = t
    return out


# Agent Notes: 字只生成一次, 唱到动作不许藏字再拼回 (issue #15)
# .agents/notes/implemented/bug-fix/2026-12-13-kfx-reenter-built-once.md
def k10(path, fonts):
    txt = open(path, encoding='utf-8-sig').read()
    head = txt[:txt.index('[Events]')] + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
    fs = float(re.search(r'^Style: JP,[^,]*,([\d.]+)', txt, re.M).group(1))
    lines = {}
    for raw in txt.splitlines(True):
        if raw.startswith('Dialogue:'):
            f = raw.rstrip('\n').split(',', 9)
            if f[4].startswith('ly:'):
                lines.setdefault(f[4], []).append(dict(raw=raw, s=_ts(f[1]), e=_ts(f[2]), style=f[3], text=f[9]))
    bad = []
    for name, evs in sorted(lines.items()):
        gl = _glyphs(evs, fs)
        if not gl:
            continue
        hw, hh = fs * 0.42, fs * 0.5
        box = (max(0, int(min(g['x'] for g in gl) - 2 * fs)), max(0, int(min(g['y'] for g in gl) - 2 * fs)),
               min(1920, int(max(g['x'] for g in gl) + 2 * fs)), min(1080, int(max(g['y'] for g in gl) + 2 * fs)))
        for ch in sorted({g['ch'] for g in gl}):
            mine = [e for e in evs if e['style'] in ('JP', 'LAT') and e['text'].endswith('}' + ch)]  # one char: no neighbour's glow
            t0, t1 = min(e['s'] for e in mine), max(e['e'] for e in mine)
            fr, (bx, by) = _render(head, mine, fonts, t0, t1, box)
            same = sorted((g for g in gl if g['ch'] == ch), key=lambda g: g['x'])
            for k, g in enumerate(same):
                x0, y0 = int(g['x'] - hw) - bx, int(g['y'] - hh) - by
                i0, i1 = int((g['s'] - t0) * FPS), int((g['e'] - t0) * FPS) + 1
                body = (fr[i0:i1, max(0, y0):y0 + int(2 * hh), max(0, x0):x0 + int(2 * hw)] > BODY).sum(axis=(1, 2))
                l = int((same[k - 1]['x'] + g['x']) / 2) - bx if k else 0      # a hop or a slide is still on screen:
                r = int((same[k + 1]['x'] + g['x']) / 2) - bx if k + 1 < len(same) else fr.shape[2]   # ink anywhere near
                ink = (fr[i0:i1, :, max(0, l):r] > INK).sum(axis=(1, 2))
                for a, b in episodes(body, ink, t0 + i0 / FPS):
                    bad.append(f'K10 {name} {ch} @{g["x"]:.0f}: on screen, gone at {a:.2f}s, back at {b:.2f}s; '
                               f'a shown glyph is built again (issue #15)')
    return bad


def main():
    import argparse, sys
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--fonts')
    a = ap.parse_args()
    files = []
    for p in a.paths:
        files += sorted(os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs if f.endswith('.ass')) if os.path.isdir(p) else [p]
    fail = 0
    for f in files:
        if ',ly:L' not in open(f, encoding='utf-8-sig').read():
            continue
        bad = k10(f, a.fonts or os.path.join(os.path.dirname(f), 'fonts'))
        for b in bad:
            print(b)
        print(f'{f}: {len(bad)} K10 problems' + (' -> FAIL' if bad else ' -> PASS'))
        fail |= bool(bad)
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
