"""kfx reenter (K10): a lyric glyph is built once; once on screen it must not leave and be built again (issue #15).

  python3 kfx_reenter.py <ass or dir>... [--fonts DIR] [--jobs N]     K10 on every lyric ASS (fonts default: fonts/
                                                                       beside it), exit 1 on any problem ALLOW does not name
  workers: --jobs, else env KFX_JOBS, else JOBS (kept low for a shared desktop; CI raises it)

Each glyph of a line is rendered alone with its own events: the line's JP / LAT events of its character, split by place
when the character occurs more than once (a place is where that character's events stay longest; each event goes to the
nearest place), so a neighbour's glow never counts. Ink is every pixel above INK grey anywhere around the line, so a
hop, a slide, a squash or a cut glyph whose pieces drift is still on screen. On screen: ink at SHOWN of the glyph's usual
ink (its REF percentile). Gone: ink at most GONE of it, nothing of the glyph is drawn. On screen, gone, then on screen
again before its line leaves is a replayed entrance: a sung action that hides the glyph and builds it again. A glyph
drawn as art by fx events while its text hides (字浪, 字泪) is not seen here: ALLOW names it after a render check.
"""
import os, re, subprocess, tempfile
from multiprocessing import Pool
import numpy as np

INK = 16         # grey level of any lyric ink (fill, edge or glow)
SHOWN = 0.15     # share of the usual ink that counts as on screen (an unsung glyph has a quarter of its sung glow)
GONE = 0.01      # share of the usual ink at or under which the glyph is off screen (a glyph squashed to a line is not)
REF = 80         # percentile of the glyph's inked frames taken as its usual ink
PLACE = 0.5      # events of one character closer than PLACE x font size belong to one place
KEEP = 0.3       # a place holds at least KEEP of the busiest place's event time, else it is a passing pose
FPS = 25
JOBS = 2         # default render workers
MOVE = re.compile(r'\\(?:move|pos)\((-?[\d.]+),(-?[\d.]+)')

# (file name, line, character): why the glyph is designed to leave and come back; the report lists them, K10 passes them
ALLOW = {
    ('果てなき風の軌跡さえ_双版混合.ass', 'ly:L08', '創'):
        '开创·創: 灰字收起, 从两倍大金色砸入 (蓄力砸下), 设计稿 L08 的主动作',
    ('果てなき風の軌跡さえ_双版混合.ass', 'ly:L03', '消'):
        '字雨: 消 的点落成雨, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('果てなき風の軌跡さえ_双版混合.ass', 'ly:L06', '海'):
        '字浪: 海 卷成浪, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('果てなき風の軌跡さえ_双版混合.ass', 'ly:L14', '涙'):
        '字泪: 涙 的三点水汇成泪滴, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('EGOIST - The Everlasting Guilty Crown (罪恶王冠 OP2).ass', 'ly:L04', '雨'):
        '雨 落下雨滴, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('EGOIST - The Everlasting Guilty Crown (罪恶王冠 OP2).ass', 'ly:L18', '明'):
        '明 碎成晶片再亮起, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('EGOIST - The Everlasting Guilty Crown (罪恶王冠 OP2).ass', 'ly:L36', '涙'):
        '涙 落下泪滴, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('EGOIST - The Everlasting Guilty Crown (罪恶王冠 OP2).ass', 'ly:L40', '海'):
        '海 起浪, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('adrenaline!!! - TrySail.ass', 'ly:L03', '流'):
        '流 被水流冲过, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('adrenaline!!! - TrySail.ass', 'ly:L11', '涙'):
        '涙 落下泪滴, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
    ('adrenaline!!! - TrySail.ass', 'ly:L56', '涙'):
        '涙 落下泪滴, 字由自身墨迹的 fx 绘图画出, 画面上一直在',
}


def _ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def _places(evs, fs):
    """the x of each place one character's events stay at, busiest first."""
    xs = sorted((e['x'], e['e'] - e['s']) for e in evs)
    groups = []
    for x, d in xs:
        if groups and x - groups[-1][-1][0] < fs * PLACE:
            groups[-1].append((x, d))
        else:
            groups.append([(x, d)])
    w = [(sum(d for _, d in g), sum(x * d for x, d in g) / max(1e-6, sum(d for _, d in g))) for g in groups]
    top = max(v for v, _ in w)
    return [x for v, x in sorted(w, reverse=True) if v >= KEEP * top]


def _render(head, evs, fonts, t0, t1, box):
    X0, Y0, X1, Y1 = (v // 2 * 2 for v in box)       # yuv420: crop on even pixels or the frames come out shifted
    p = os.path.join(tempfile.mkdtemp(), 'l.ass')
    open(p, 'w', encoding='utf-8-sig').write(head + ''.join(e['raw'] for e in evs))
    w, h = X1 - X0, Y1 - Y0
    vf = f"setpts=PTS+{t0}/TB,ass={p}:fontsdir={fonts},crop={w}:{h}:{X0}:{Y0},format=gray"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black:s=1920x1080:r={FPS}:d={t1 - t0:.3f}',
                        '-vf', vf, '-f', 'rawvideo', '-'], capture_output=True, check=True)
    os.remove(p)
    n = len(r.stdout) // (w * h)
    return np.frombuffer(r.stdout[:n * w * h], np.uint8).reshape(n, h, w)


def episodes(ink, t0):
    """(gone, back) times where the glyph, once on screen, left it and came back."""
    lit = ink[ink > 0]
    if not len(lit):
        return []
    ref = np.percentile(lit, REF)
    shown, gone, out = False, None, []
    for i, c in enumerate(ink):
        t = t0 + i / FPS
        if c >= SHOWN * ref:
            if gone is not None:
                out.append((gone, t))
                gone = None
            shown = True
        elif shown and gone is None and c <= GONE * ref:
            gone = t
    return out


def _line(job):
    """K10 problems of one line: [(line, character, x, gone, back)]."""
    head, name, evs, fs, fonts = job
    main = [e for e in evs if e['style'] in ('JP', 'LAT') and '\\p1' not in e['text'] and MOVE.search(e['text'])]
    for e in main:
        m = MOVE.search(e['text'])
        e['ch'], e['x'], e['y'] = e['text'][e['text'].rfind('}') + 1:], float(m.group(1)), float(m.group(2))
    main = [e for e in main if e['ch'].strip()]
    if not main:
        return []
    box = (max(0, int(min(e['x'] for e in main) - 2 * fs)), max(0, int(min(e['y'] for e in main) - 2 * fs)),
           min(1920, int(max(e['x'] for e in main) + 2 * fs)), min(1080, int(max(e['y'] for e in main) + 2 * fs)))
    out = []
    for ch in sorted({e['ch'] for e in main}):
        mine = [e for e in main if e['ch'] == ch]
        places = _places(mine, fs)
        for x in places:
            own = [e for e in mine if min(places, key=lambda p: abs(p - e['x'])) == x]
            t0, t1 = min(e['s'] for e in own), max(e['e'] for e in own)
            fr = _render(head, own, fonts, t0, t1, box)
            ink = (fr > INK).sum(axis=(1, 2))
            out += [(name, ch, x, a, b) for a, b in episodes(ink, t0)]
    return out


# Agent Notes: 字只生成一次, 唱到动作不许藏字再拼回 (issue #15)
# .agents/notes/implemented/bug-fix/2026-12-13-kfx-reenter-built-once.md
def k10(path, fonts, jobs=None, allowed=None):
    """K10 problems of one ASS; allowed (a list) collects the ones ALLOW passes."""
    txt = open(path, encoding='utf-8-sig').read()
    head = txt[:txt.index('[Events]')] + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
    fs = float(re.search(r'^Style: JP,[^,]*,([\d.]+)', txt, re.M).group(1))
    lines = {}
    for raw in txt.splitlines(True):
        if raw.startswith('Dialogue:'):
            f = raw.rstrip('\n').split(',', 9)
            if f[4].startswith('ly:'):
                lines.setdefault(f[4], []).append(dict(raw=raw, s=_ts(f[1]), e=_ts(f[2]), style=f[3], text=f[9]))
    work = [(head, n, evs, fs, fonts) for n, evs in sorted(lines.items())]
    with Pool(jobs or int(os.environ.get('KFX_JOBS', JOBS))) as pool:
        hits = [h for r in pool.map(_line, work, chunksize=1) for h in r]
    bad, base = [], os.path.basename(path)
    for name, ch, x, a, b in hits:
        msg = f'K10 {name} {ch} @{x:.0f}: on screen, gone at {a:.2f}s, back at {b:.2f}s; a shown glyph is built again (issue #15)'
        why = ALLOW.get((base, name, ch))
        if why is None:
            bad.append(msg)
        elif allowed is not None:
            allowed.append(f'{msg} [ALLOW: {why}]')
    return bad


def main():
    import argparse, sys
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--fonts')
    ap.add_argument('--jobs', type=int)
    a = ap.parse_args()
    files = []
    for p in a.paths:
        files += sorted(os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs if f.endswith('.ass')) if os.path.isdir(p) else [p]
    fail = 0
    for f in files:
        if ',ly:L' not in open(f, encoding='utf-8-sig').read():
            continue
        ok = []
        bad = k10(f, a.fonts or os.path.join(os.path.dirname(f), 'fonts'), a.jobs, ok)
        for b in bad + ok:
            print(b)
        print(f'{f}: {len(bad)} K10 problems, {len(ok)} allowed' + (' -> FAIL' if bad else ' -> PASS'), flush=True)
        fail |= bool(bad)
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
