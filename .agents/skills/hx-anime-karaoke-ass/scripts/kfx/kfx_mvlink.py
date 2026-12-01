"""kfx mvlink: the lyrics answer the picture under them (mv_shots.json from kfx_mv.py) without drawing it again.

Three links, all off unless the design asks (so a song without them renders byte-identical):
  全局 `画面: mv_shots.json`   colour: each line's edge / glow / outer rim leans toward the colour of the shot it is on,
                               and changes with the cut (0.25 s ease); a bright ground under the lyrics darkens the edge.
                               hit: a break that lands while a line is being sung (breaks[].hit) gives its glyphs one
                               small knock in the direction the picture breaks.
  全局 `离场: 碎·画面`          the line-change shatter (kfx_shatter) follows the break on screen at that moment
                               (breaks[].exit): pieces fly the way the picture's pieces fly, cut like them (glass = long
                               slivers along the flight, crystal = facets / radial from the impact, light = fine motes
                               that fade early, debris = heavy chunks that fall, dust = slow crumble), starting in the
                               order the picture breaks (from its impact point, or upstream first). No break = random.
  全局 `画面色锁: #RRGGBB ...`  line colours the picture must not pull (a colour that carries meaning, e.g. the one red).

Why (用户 2026-11-25, 罪恶王冠 v6): "特效可以关联画面里的内容... 不要跟画面重复". The picture already shows the glass /
crystal / debris; drawing them again next to the words is what was rejected before (kfx_README 坑 16). What the words can
do instead is *answer* it: take the light of the shot (neighbouring hue, never the same flat colour), and break the way the
picture breaks. Hue rule: if the shot's key colour is within 120 deg of the line colour, lean toward it (60 % of the gap,
at most `画面色摆幅` deg, default 35); if it is near-complementary, keep the line hue (it already stands out on it).
Shots shorter than 0.7 s inherit the colour before them (a montage would make the edge flicker).
"""
import colorsys, math, os, random
from kfx_core import hexrgb, mix, bgr, BLACK, kf, total

EASE = 0.25
DRAWN = {'虚空', '晶破', '晶化', '晶棱', '霜华', '裂', '晶肤', '晶缠', '残影'}    # verbs that draw on the glyph where it stands (plus every 字* verb)
MIN_SHOT = 0.7


# ---------------------------------------------------------------- colour

def _hsv(rgb):
    return colorsys.rgb_to_hsv(*(c / 255 for c in rgb))


def _rgb(h, s, v):
    return tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v))))


def key_color(shot):
    """the shot's colour that reads as its light: weighty, saturated, not black. None for a grey / white / black shot."""
    best = None
    for hx, w in zip(shot['colors'], shot['weights']):
        rgb = hexrgb(hx)
        h, s, v = _hsv(rgb)
        if w >= 0.12 and s >= 0.18 and v >= 0.2:
            sc = w * s * (0.5 + v)
            if best is None or sc > best[0]:
                best = (sc, rgb)
    return best[1] if best else None


def accent(line_rgb, shot, swing=35.0, locked=False):
    h, s, v = _hsv(line_rgb)
    k = key_color(shot)
    if k is not None and not locked:
        hk = _hsv(k)[0]
        d = ((hk - h + 0.5) % 1.0 - 0.5) * 360
        if abs(d) <= 120:
            h += math.copysign(min(abs(d) * 0.6, swing), d) / 360
    if shot['bright']:
        v, s = min(v, 0.62), min(1.0, s * 1.15)
    else:
        v = max(v, 0.85)
    return _rgb(h, s, v), bool(shot['bright'])


# Agent Notes: 画面关联默认关 (金样与其它歌逐字节不变); 关联画面但不重画画面里的物件; breaks 由人眼标注, 机器只给候选
# .agents/notes/implemented/feature/2026-11-25-kfx-mv-link.md
def keys(mv, t0, t1, line_rgb, swing=35.0, locked=False):
    """[(t, rgb, bright)] over a line on screen t0..t1, one key per shot it spans (short shots inherit)."""
    out = []
    for s in mv['shots']:
        if s['t1'] <= t0 or s['t0'] >= t1:
            continue
        if out and s['t1'] - s['t0'] < MIN_SHOT:
            continue
        if min(s['t1'], t1) - max(s['t0'], t0) < 0.05:   # a shot that only grazes the line's edge
            continue
        c, b = accent(line_rgb, s, swing, locked)
        if out and b == out[-1][2] and sum((x - y) ** 2 for x, y in zip(c, out[-1][1])) < 20 ** 2:
            continue
        out.append((round(max(t0, s['t0']), 2), c, b))
    return out


def at(ks, t):
    """(colour now, bright, (target colour, ms left of the ease) or None)."""
    j = max([i for i, k in enumerate(ks) if k[0] <= t + 1e-6] or [0])
    t_, c, b = ks[j]
    if j and t < t_ + EASE:
        k = (t - t_) / EASE
        return mix(ks[j - 1][1], c, k), b, (c, int(round((t_ + EASE - t) * 1000)))
    return c, b, None


def skin_layers(g, line):
    """the default skin's four layers, coloured by the shot under the line at each segment's start (kfx_song.Skin)."""
    ks = line.acc_keys

    def tags(layer, acc, bright, k, bold):
        dark = mix(acc, BLACK, 0.9 if bright else 0.82)
        if layer == 1:
            return f"\\bord{(7.5 if bright else 6) * k:.1f}\\shad0\\1c{bgr(dark)}\\3c{bgr(dark)}"
        if layer == 2:                    # unsung: on a bright ground the dark rim is wider (a pale glyph on white vanishes)
            return f"\\bord{(3.2 if bright else 2.4) * k:.1f}\\shad0\\1c{bgr((244, 241, 236))}\\3c{bgr(mix(dark, BLACK, .4))}"
        if layer == 3:
            return f"\\bord{(6 + 4 * bold) * k:.1f}\\shad0\\1c{bgr(acc)}\\3c{bgr(acc)}"
        return f"\\bord{2.6 * k:.1f}\\shad0\\3c{bgr(acc)}"

    def make(layer, k, bold):
        def f(t, c):
            acc, bright, ease = at(ks, t)
            s = tags(layer, acc, bright, k, bold)
            if layer == 4:
                s = s.replace('\\3c', f"\\1c{bgr(c)}\\3c")
            if ease:
                tg = tags(layer, ease[0], bright, k, bold).replace('\\shad0', '')
                s += f"\\t(0,{ease[1]},{tg})"
            return s
        return f

    def L(is_rb):
        k = 0.6 if is_rb else 1.0
        bold = g.glow
        return [(1, make(1, k, bold), 'all'), (2, make(2, k, bold), 'pale'), (3, make(3, k, bold), 'sung'), (4, make(4, k, bold), 'sung')]
    return L


def recolor(L):
    """the verbs' own drawings (物象字 swaps, 虚空, 冰晶, set pieces) were drawn in the line's colour at build time; give
    them the shot's colour too, so a swapped glyph never shows a different edge from its neighbours. Any \\1c-\\4c equal to
    the line colour (or the skin's dark / pale shades of it) is replaced by the colour at the event's start, and steps
    with the cuts inside the event."""
    import re
    base = L.color
    dk = mix(base, BLACK, 0.82)
    codes = {bgr(base): 0, bgr(dk): 1, bgr(mix(dk, BLACK, .4)): 2}

    def shade(c, b, k):
        d = mix(c, BLACK, 0.9 if b else 0.82)
        return (c, d, mix(d, BLACK, .4))[k]
    rx = re.compile(r'\\([1-4])c(&H[0-9A-F]{6}&)')
    for e in L.fx:
        hit = [(m.group(1), codes[m.group(2)]) for m in rx.finditer(e['tx']) if m.group(2) in codes]
        if not hit:
            continue
        c0, b0, _ = at(L.acc_keys, e['s'])
        if b0 and any(k == 1 for _, k in hit):     # the skin's outer rim on a bright ground (Skin.alphas)
            e['tx'] = e['tx'].replace('\\3a&H78&', '\\3a&H30&')
        e['tx'] = rx.sub(lambda m: f"\\{m.group(1)}c{bgr(shade(c0, b0, codes[m.group(2)]))}" if m.group(2) in codes else m.group(0), e['tx'])
        steps = ''
        for t, c, b in L.acc_keys[1:]:
            if e['s'] < t < e['e']:
                a = int(round((t - e['s']) * 1000))
                steps += f"\\t({a},{a + int(EASE * 1000)}," + ''.join(f"\\{n}c{bgr(shade(c, b, k))}" for n, k in dict(hit).items()) + ')'
        if steps:
            e['tx'] = e['tx'].replace('}', steps + '}', 1)


def cn_transitions(L, t_in, t_end, layer):
    """\\t colour steps for one CN layer event that starts at t_in (the CN line is a single event per layer)."""
    out = ''
    for t, c, b in L.acc_keys[1:]:
        if t_in < t < t_end:
            dark = mix(c, BLACK, 0.9 if b else 0.82)
            a = int(round((t - t_in) * 1000))
            col = {1: f"\\1c{bgr(dark)}\\3c{bgr(dark)}", 2: f"\\3c{bgr(mix(dark, BLACK, .4))}", 3: f"\\3c{bgr(c)}"}[layer]
            out += f"\\t({a},{a + int(EASE * 1000)},{col})"
    return out


# ---------------------------------------------------------------- the shatter follows the picture

FORMS = {   # cut families, shard count, spin cap, speed / gravity factors, when the fade starts
    'glass':   dict(cuts=('slash', 'cross'), k=(4, 6), spin=28.0, speed=1.45, grav=0.5, fade=0.5),
    'crystal': dict(cuts=('shards', 'radial'), k=(3, 5), spin=55.0, speed=1.15, grav=0.7, fade=0.45),
    'light':   dict(cuts=('shards', 'columns'), k=(4, 6), spin=28.0, speed=0.75, grav=0.25, fade=0.3),
    'debris':  dict(cuts=('shards', 'strata'), k=(2, 4), spin=85.0, speed=0.9, grav=1.4, fade=0.32),   # gone before the floor
    'dust':    dict(cuts=('columns', 'shards'), k=(3, 5), spin=28.0, speed=0.5, grav=0.6, fade=0.3),
}
SPEED = {'快': 1.25, '中': 1.0, '慢': 0.7}


def exit_break(mv, idx):
    for b in mv.get('breaks', []):
        if idx in b.get('exit', ()):
            return b
    return None


def follow_plan(pl, b, L, prev=None, seed=0):
    """the random plan of kfx_shatter.plan, overridden by the picture's break b (kept: everything the picture says
    nothing about). Adjacent driven lines still differ in their cut when the form allows it."""
    r = random.Random(seed * 131 + L.idx)
    F = FORMS[b['form']]
    q = dict(pl)
    cuts = [c for c in F['cuts'] if not prev or c != prev.get('cut')] or list(F['cuts'])
    q['cut'] = r.choice(cuts)
    q['k'] = F['k']
    q['spin'] = min(q['spin'], F['spin'])
    q['speed'] = r.uniform(55, 90) * F['speed'] * SPEED.get(b.get('speed'), 1.0)
    q['grav'] = r.uniform(18, 34) * F['grav']
    q['fade'] = F['fade']
    q['form'] = b['form']
    q['mv'] = b['id']
    if b.get('dir') == 'radial':
        ix, iy = b.get('impact', (0.5, 0.5))
        q['motion'], q['order'] = 'burst', 'impact'
        q['impact'] = min(0.95, max(0.05, (ix * 1920 - L.x0) / max(1.0, L.x1 - L.x0)))
        q['stagger'] = 0.35
        if q['cut'] == 'radial':
            q['angle'] = 0.0
    else:
        dx, dy = b['dir']
        n = math.hypot(dx, dy) or 1.0
        q['motion'], q['dir'] = 'dir', (dx / n, dy / n)
        q['order'] = ('l2r' if dx > 0 else 'r2l') if abs(dx / n) > 0.3 else 'together'   # upstream glyphs go first
        q['stagger'] = 0.4
        if dy / n < -0.5:
            q['grav'] = -abs(q['grav']) * 0.3                 # rising pieces: no fall, a little lift
        q['angle'] = math.degrees(math.atan2(dy, dx))       # glass slivers / slash cuts lie along the flight
        if q['cut'] == 'columns' and abs(dx / n) > 0.7:
            q['cut'] = 'strata'
    t = b.get('burst', b['t0'])
    q['t_sync'] = t if L.t_out - 0.05 <= t <= L.t_end - 0.25 else None
    return q


# ---------------------------------------------------------------- a knock when the picture breaks mid-line

def hits(mv, L, protect, amp=4.0):
    """breaks[].hit: the glyphs on screen get one knock along the break (4 px, 0.2 s), on the break's frame.
    protect(g) -> True for glyphs a verb draws on in place (物象字, 虚空): moving them would tear the drawing off."""
    n = 0
    for b in mv.get('breaks', []):
        if L.idx not in b.get('hit', ()):
            continue
        t = round(b.get('burst', b['t0']), 2)
        if b.get('dir') == 'radial':
            ux, uy = 0.0, -1.0
        else:
            dx, dy = b['dir']
            m = math.hypot(dx, dy) or 1.0
            ux, uy = dx / m, dy / m
        for g in L.glyphs:
            if g.kind == 'space' or not (g.t_in + 0.3 <= t <= g.t_out - 0.25) or protect(g):
                continue
            if total(g.tracks, t)['am'] <= -0.5:
                continue
            if b.get('dir') == 'radial':                    # outward from the line's middle
                ux = max(-1.0, min(1.0, (g.x - (L.x0 + L.x1) / 2) / max(1.0, (L.x1 - L.x0) / 2)))
                uy = -0.6
            g.tracks.append(kf((t - 0.001, {}), (t + 0.04, dict(dx=ux * amp, dy=uy * amp, bl=0.6)),
                               (t + 0.11, dict(dx=-ux * amp * 0.4, dy=-uy * amp * 0.4)), (t + 0.2, {})))
            n += 1
    return n


def load(proj, name):
    import kfx_mv
    p = os.path.join(proj, name)
    if not os.path.exists(p):
        raise FileNotFoundError(f'全局 画面: {name} 不存在 (先跑 kfx_mv.py scan, 再按 sheet 标 breaks)')
    return kfx_mv.load(proj) if name == 'mv_shots.json' else __import__('json').load(open(p, encoding='utf-8'))


def report(proj, design='design.md'):
    """append the computed colour of every line (shot by shot) to <工程>/mv_analysis.md, under "## 字色"."""
    import kfx_build as B
    d, lines, P, errs = B.check_design(proj, open(os.path.join(proj, design), encoding='utf-8').read(), B.default_fonts(proj))
    G = B.globals_from(d)
    mv = load(proj, G['mv'])
    out = ['## 字色 (kfx_mvlink: 段落色 -> 每个镜头的描边色; 亮 = 歌词带亮底, 描边压深)', '',
           '| 行 | 段落色 | 镜头色 (时间 色 底) |', '|---|---|---|']
    for L in lines:
        c = d['lines'][L.idx]['fields']['色'][:7].upper()
        ks = keys(mv, L.t_in, L.t_end, hexrgb(c), G.get('mv_swing', 35.0), c in G.get('mv_lock', []))
        out.append(f"| L{L.idx:02d} | {c}{' 锁' if c in G.get('mv_lock', []) else ''} | " +
                   ' -> '.join(f"{t:.1f} #{r:02X}{g:02X}{b_:02X} {'亮' if br else '暗'}" for t, (r, g, b_), br in ks) + ' |')
    p = os.path.join(proj, 'mv_analysis.md')
    txt = open(p, encoding='utf-8').read().split('\n## 字色')[0].rstrip('\n')
    open(p, 'w', encoding='utf-8').write(txt + '\n\n' + '\n'.join(out) + '\n')
    return p


if __name__ == '__main__':
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == 'report':
        print(report(sys.argv[2]))
    else:
        print(__doc__)
