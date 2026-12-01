"""kfx glyphart: a glyph as drawable parts (strokes / components), read from the font file.  (song-agnostic)

Why: "物象字" (the word becomes its thing: the dots of 雨 rain, the 氵 of 涙 weeps, the 罒 of 罪 is a crown) has to move
parts of the glyph itself. libass draws a glyph as one piece of text, so a verb cannot move one stroke of it. Here the
glyph's outline is read from the same font file libass uses (fontTools, the metrics kfx_ink.py already checks against
libass), flattened to polygons in screen pixels around the glyph centre, and grouped into components: an outer contour
with the holes inside it. A verb then hides the real glyph for a short window (`swap`), draws the components with the
same layers as the skin (so the swap is invisible), moves the components it means, and hands back to the real glyph.

Component selectors are by shape, not by character, so the same verb works on any glyph with that shape:
  dots(cs)      small components (the 3 dots of 氵, the 4 of 雨, the 2 of 冫)
  top(cs, f)    components whose centre is in the top fraction f of the ink (罒 of 罪/置/罰, 艹, 宀)
"""
import math, os
from functools import lru_cache
from fontTools.pens.basePen import BasePen
from kfx_core import ev, bgr, mix, WHITE, BLACK, ahex, total
from kfx_ink import _font, FONTS


class _Flat(BasePen):
    """outline -> list of closed polylines (font units, y up); curves flattened to ~steps segments."""

    def __init__(self, gs, steps=8):
        super().__init__(gs)
        self.cs, self.cur, self.steps = [], [], steps

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for k in range(1, self.steps + 1):
            t = k / self.steps
            u = 1 - t
            self.cur.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                             u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for k in range(1, self.steps + 1):
            t = k / self.steps
            u = 1 - t
            self.cur.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))

    def _closePath(self):
        if len(self.cur) > 2:
            self.cs.append(self.cur)
        self.cur = []

    _endPath = _closePath


def area(p):
    return 0.5 * sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))


def inside(pt, poly):
    x, y = pt
    c = False
    for k in range(len(poly)):
        (x1, y1), (x2, y2) = poly[k], poly[k - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


class Comp:
    """one component: an outer contour and its holes, local screen px (origin = glyph centre, y down)."""

    def __init__(self, outer, holes):
        self.outer, self.holes = outer, holes
        xs = [p[0] for p in outer]
        ys = [p[1] for p in outer]
        self.box = (min(xs), min(ys), max(xs), max(ys))
        self.c = ((self.box[0] + self.box[2]) / 2, (self.box[1] + self.box[3]) / 2)
        self.area = abs(area(outer)) - sum(abs(area(h)) for h in holes)

    def polys(self):
        return [self.outer] + self.holes


@lru_cache(None)
def _outline(path, ch, fs):
    f, cmap, gs, asc, desc, upem = _font(path)
    g = cmap.get(ord(ch))
    if g is None:
        return ()
    pen = _Flat(gs)
    gs[g].draw(pen)
    s = fs / (asc - desc)
    adv = f['hmtx'][g][0]
    loc = lambda p: (-adv * s / 2 + p[0] * s, -(asc - desc) * s / 2 + (asc - p[1]) * s)
    cs = [[loc(p) for p in c] for c in pen.cs]
    if not cs:                                          # a space: no ink
        return ()
    # outer = same winding as the largest contour; a hole belongs to the smallest outer that contains it
    big = max(cs, key=lambda c: abs(area(c)))
    sg = 1 if area(big) > 0 else -1
    outers = [c for c in cs if area(c) * sg > 0]
    holes = [c for c in cs if area(c) * sg <= 0]
    comps = {id(o): (o, []) for o in outers}
    for h in holes:
        own = [o for o in outers if inside(h[0], o)]
        if own:
            comps[id(min(own, key=lambda o: abs(area(o))))][1].append(h)
    return tuple(Comp(o, hs) for o, hs in comps.values())


def comps(g, P):
    """components of glyph g as drawn (font file from P, size = the glyph's font size).
    A latin group ({(Yeah!)|...}: one glyph, several letters, style LAT) is laid out letter by letter in the LAT face
    with its advances, centred like the real text (2026-11-28 adrenaline!!!: verbs on call lines; before this it
    raised in ord()). The synthetic italic of the LAT style is not applied, so the ink is upright."""
    if len(g.ch) > 1:
        return _latin(g, P)
    fs = getattr(g, 'fs', P['jp_fs'])
    name = P['fonts']['JP'][0] if 'fonts' in P else 'ShipporiMinchoB1-Bold.ttf'
    name = getattr(g, 'font', None) or name           # 艺字 (kfx_verbs_kachou3): a word drawn in its own brush face
    path = os.path.join(P.get('fontdir', FONTS), name)
    return list(_outline(path, g.ch, round(fs, 2)))


def _latin(g, P):
    name = (P.get('fonts') or {}).get('LAT', ('CormorantGaramond-Light.ttf',))[0]
    path = os.path.join(P.get('fontdir', FONTS), name)
    if not os.path.exists(path):
        path = os.path.join(FONTS, 'CormorantGaramond-Light.ttf')
    fs = round(getattr(g, 'size', None) or P.get('lat_fs', P['jp_fs']), 2)
    f, cmap, gs, asc, desc, upem = _font(path)
    s = fs / (asc - desc)
    advs = [f['hmtx'][cmap[ord(ch)]][0] * s if ord(ch) in cmap else fs * 0.3 for ch in g.ch]
    x, out = -sum(advs) / 2, []
    for ch, a in zip(g.ch, advs):
        dx = x + a / 2
        for cp in _outline(path, ch, fs):
            out.append(Comp([(px + dx, py) for px, py in cp.outer], [[(px + dx, py) for px, py in h] for h in cp.holes]))
        x += a
    return out


def ink_box(cs):
    return (min(c.box[0] for c in cs), min(c.box[1] for c in cs), max(c.box[2] for c in cs), max(c.box[3] for c in cs))


def dots(cs, frac=0.06):
    """small components (dots / short ticks): area under frac of the ink box."""
    b = ink_box(cs)
    A = (b[2] - b[0]) * (b[3] - b[1])
    return [c for c in cs if c.area < A * frac]


def left(cs, f=0.4):
    b = ink_box(cs)
    return [c for c in cs if c.c[0] < b[0] + (b[2] - b[0]) * f]


def top(cs, f=0.4):
    b = ink_box(cs)
    return [c for c in cs if c.c[1] < b[1] + (b[3] - b[1]) * f]


def d_of(polys, dx=0.0, dy=0.0, k=1.0, about=(0.0, 0.0)):
    """ASS drawing of polygons, translated and scaled about a point."""
    out = []
    for p in polys:
        q = [(about[0] + (x - about[0]) * k + dx, about[1] + (y - about[1]) * k + dy) for x, y in p]
        out.append('m ' + ' '.join((f"{x:.1f} {y:.1f}" if j != 1 else f"l {x:.1f} {y:.1f}") for j, (x, y) in enumerate(q)))
    return ' '.join(out)


def skin_layers(line, fill=WHITE, glow=0.0):
    """the default skin's sung layers (kfx_song.Skin) as drawing tags, so a drawn component looks like the glyph."""
    acc = line.color
    dark = mix(acc, BLACK, 0.82)
    return [(1, f"\\bord6\\1a&HFF&\\3c{bgr(dark)}\\3a&H78&\\blur6"),
            (3, f"\\bord{6 + 4 * glow:.1f}\\1a&HFF&\\3c{bgr(acc)}\\3a&H88&\\blur7"),
            (4, f"\\bord2.6\\1c{bgr(fill)}\\3c{bgr(acc)}\\blur0.9")]


def swap(g, t0, t1, fade=0.06):
    """hide the real glyph (and its ruby) during [t0, t1]; the verb draws it meanwhile (see draw_ruby)."""
    from kfx_core import kf
    tr = kf((t0 - fade, {}), (t0, dict(am=-1)), (t1, dict(am=-1)), (t1 + fade, {}))
    g.tracks.append(tr)
    return tr


def pos(g, t):
    v = total(g.tracks, t)
    return g.x + v['dx'], g.y + v['dy']


def draw_ruby(fx, g, line, t0, t1, name, P, at):
    """the ruby of a swapped glyph, drawn as sung text at its rest place (the real ruby is hidden with the glyph)."""
    for r in g.rubies:
        for lay, tags in skin_layers(line):
            # glow layer is \\bord6.0 when glow=0: normalise first, else it became the malformed \\bord3.6.0
            k = tags.replace('\\bord6.0', '\\bord6').replace('\\bord6', '\\bord3.6').replace('\\bord2.6', '\\bord1.6')
            fx.append(ev(lay + 20, t0, t1, 'RB', name, f"\\an5\\pos({at[0] + r.ox:.1f},{at[1] + r.oy:.1f})\\shad0{k}", r.ch))


def follow(fx, name, layer, g, t0, t1, polys, tags, anim=None, style='FX'):
    """draw local polygons (glyph-centred px) on glyph g during [t0, t1], riding the glyph's own pose timeline (one
    event per segment between its track keys, \\move + \\fscx/\\fscy + \\frz about the glyph centre, as kfx_glyph renders
    the real glyph), so whatever a verb does to the word, the drawing stays on it. anim(s0, s1) -> extra tags for the
    segment's event, timed from s0 (see kfx_verbs_ice.ramp). Returns the events (also appended to fx)."""
    from kfx_draw import ms
    r0, r1 = round(t0, 2), round(t1, 2)                 # centiseconds, as the ASS times are written
    T = {r0, r1}
    for tr in g.tracks:
        T.update(round(t, 2) for t in tr.times())
    T = sorted(t for t in T if r0 <= t <= r1)
    d = d_of(polys) + "{\\p0}"
    out = []
    for s0, s1 in zip(T, T[1:]):
        if s1 - s0 < 0.005:
            continue
        va, vb = total(g.tracks, s0), total(g.tracks, s1)
        ama, amb = 1 + va['am'], 1 + vb['am']
        if ama <= 0.003 and amb <= 0.003:
            continue
        dur = ms(s1 - s0)
        pa = (g.x + va['dx'], g.y + va['dy'])
        pb = (g.x + vb['dx'], g.y + vb['dy'])
        rot = f"\\org({pa[0]:.1f},{pa[1]:.1f})\\frz{-va['rz']:.2f}" if abs(va['rz']) > 0.01 or abs(vb['rz']) > 0.01 else ''
        trot = f"\\frz{-vb['rz']:.2f}" if rot else ''
        gone = "\\1a&HFF&\\3a&HFF&" if amb <= 0.01 < ama else ''
        extra = anim(s0, s1) if anim else ''
        e = ev(layer, s0, s1, style, name, f"\\an7\\move({pa[0]:.1f},{pa[1]:.1f},{pb[0]:.1f},{pb[1]:.1f},0,{dur})"
               f"\\fscx{(1 + va['sx']) * 100:.1f}\\fscy{(1 + va['sy']) * 100:.1f}{rot}\\shad0{tags}{extra}"
               f"\\t(0,{dur},\\fscx{(1 + vb['sx']) * 100:.1f}\\fscy{(1 + vb['sy']) * 100:.1f}{trot}{gone})\\p1", d)
        fx.append(e)
        out.append(e)
    return out
