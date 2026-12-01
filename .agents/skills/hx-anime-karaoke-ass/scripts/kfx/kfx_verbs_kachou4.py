"""kfx verbs: 華鳥風月 v7 (2026-11-29), AE-style lettering baked frame by frame: the glyph itself is one animation
(HANDOFF v6.3, shared/art-lettering.md). Song-agnostic, default off; every time comes from the design.

    笔写[·<提前秒>]        on any span: every glyph of the line (except one that has its own 笔演) is written by light in
                       its stroke order just before it is sung (the pen leads the voice by up to <提前秒>, default 0.75):
                       a white-hot head and a short trail in the line's sung colour inside the ink (clipped), a pen tip
                       of light; the glyph is on screen from its entrance and keeps its own colours, so karaoke still
                       tells sung from unsung. Strokes: assets/kanjivg/strokes.json (KanjiVG, CC BY-SA 3.0) fitted to
                       the ink box, or the hand-traced STROKES for brush faces.
    笔演·<花|鸟|风|月>·<秒>[·<秒>]  a title glyph as one animation: from the first <秒> the pen writes it stroke by stroke and
                       the written strokes hold the sung colour until it is sung, then it acts out its meaning:
                       花  the last stroke grows a peony vine (vector, revealed along its length), leaves on the beats,
                           bud -> half open -> full bloom (pre-scaled pictures swapped per frame), petals fall onto
                           the strokes, the glyph dips and its edge flushes pink;
                       鸟  the last strokes (the four dots) peel off as feathers, fly up and become a bird that beats its
                           wings and flies off over the line; one feather drifts back down onto the glyph;
                       风  the strokes are blown out as streams of light (trim paths) that loop and come back, leaves
                           tumble along them, the painted gust sweeps behind, the glyphs it passes lean;
                       月  the full moon rises behind the glyph, a ray of moonlight reaches each stroke as it is written,
                           the halo breathes on the beats, a moonlit edge once it is sung.
                       The second <秒> moves the act (花 petal fall, 鸟 take-off, 风 gust, 月 the moon's exit).
                       Pictures: the project's art/c_*.png; \\1img is never scaled with \\fscx (known-gaps 10).
                       Only the HXLoLi libass draws \\1img: render_octopus --fontsdir fonts.

Everything is drawn per frame (30 fps) at the glyph's own pose (kfx_glyphart.total), so it rides the other verbs.
"""
import math
from kfx_core import kf, ev, bgr
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip
from kfx_verbs_mvact import _ink
from kfx_legible import palette

FPS = 30.0
PEN_CORE, PEN_GLOW = (255, 250, 236), (255, 214, 120)
VINE, VINE_EDGE = (58, 112, 46), (22, 50, 20)
LEAF, LEAF_LIT, LEAF_EDGE = (66, 132, 56), (128, 186, 92), (22, 52, 22)
PETAL, PETAL_DEEP, PETAL_EDGE = (248, 168, 190), (222, 78, 120), (128, 30, 64)
RIM = (246, 150, 176)

# 華 in YujiBoku, stroke order as the standard (KanjiVG 083ef: 艹 3, then 4 horizontals and 2 short verticals, the long
# vertical last), centre lines traced on the brush face, in its ink box (0..1). The light is clipped to the ink, so a
# centre line only has to stay inside its stroke.
STROKES = {
    '華': [
        [(0.09, 0.15), (0.30, 0.155), (0.60, 0.135), (0.80, 0.11), (0.93, 0.17)],
        [(0.26, 0.04), (0.31, 0.09), (0.35, 0.18), (0.37, 0.25)],
        [(0.62, 0.01), (0.67, 0.08), (0.63, 0.17), (0.61, 0.25)],
        [(0.17, 0.31), (0.50, 0.29), (0.73, 0.265), (0.81, 0.30)],
        [(0.11, 0.47), (0.35, 0.465), (0.60, 0.45), (0.80, 0.44), (0.94, 0.48)],
        [(0.20, 0.32), (0.25, 0.40), (0.27, 0.50), (0.29, 0.60)],
        [(0.69, 0.33), (0.70, 0.42), (0.68, 0.52), (0.66, 0.60)],
        [(0.01, 0.63), (0.25, 0.625), (0.55, 0.605), (0.80, 0.60), (0.99, 0.66)],
        [(0.20, 0.755), (0.45, 0.745), (0.68, 0.725), (0.83, 0.77)],
        [(0.50, 0.31), (0.50, 0.55), (0.50, 0.80), (0.505, 0.99)],
    ],
}

# the vine, in the ink box (W, H units): out of the foot of the last stroke, round the right side, up into the gap
# before the next glyph, to the flower above the glyph's top right
VINE_PATH = [(0.505, 0.97), (0.66, 1.05), (0.92, 1.0), (1.07, 0.78), (1.10, 0.48), (1.08, 0.18), (1.12, -0.10), (1.15, -0.30), (1.13, -0.44)]
FLOWER_AT = (1.16, -0.80)
LEAVES = [(0.30, 1, 1.30), (0.55, -1, 1.15), (0.80, 1, 0.95)]     # (u on the vine, side, size)
TENDRILS = [(0.45, -1), (0.70, 1)]
BUD = [18, 26, 34, 42, 48]
HALF = [52, 62, 72, 80]
FULL = [84, 94, 104, 112, 108, 104]
PETAL_TARGETS = [(0.22, 0.10), (0.48, 0.08), (0.72, 0.06), (0.36, 0.26), (0.62, 0.24), (0.86, 0.42), (0.16, 0.44)]


def _beats(P, t0, t1):
    return [b for b in (P.get('beats') or []) if t0 <= b < t1]


def _frames(t0, t1):
    n = max(1, int(math.ceil((t1 - t0) * FPS - 1e-6)))
    return [round(t0 + k / FPS, 3) for k in range(n)] + [round(t1, 3)]


def _ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def _smooth(pts, n=10):
    """Catmull-Rom through pts, n samples per span."""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def _cum(pts):
    c = [0.0]
    for a, b in zip(pts, pts[1:]):
        c.append(c[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return c


def _cut(pts, f):
    """the first fraction f (by length) of a polyline, and the point and heading where it ends."""
    c = _cum(pts)
    L = c[-1] * min(1.0, max(0.0, f))
    out = [pts[0]]
    for i in range(1, len(pts)):
        if c[i] >= L:
            a, b = pts[i - 1], pts[i]
            s = 0 if c[i] == c[i - 1] else (L - c[i - 1]) / (c[i] - c[i - 1])
            e = (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)
            out.append(e)
            return out, e, math.atan2(b[1] - a[1], b[0] - a[0])
        out.append(pts[i])
    a, b = pts[-2], pts[-1]
    return out, pts[-1], math.atan2(b[1] - a[1], b[0] - a[0])


def _orient(poly, cw=True):
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    return poly if (s > 0) == cw else poly[::-1]


def _circle(x, y, r, n=12):
    return _orient([(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


def _brush(pts, r):
    """a round brush along a polyline: one quad per segment and a disc per joint, all wound one way (nonzero = union)."""
    if len(pts) > 6:
        pts = pts[:-1:2] + [pts[-1]]
    polys = [_circle(pts[0][0], pts[0][1], r, 8)]
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        if d < 0.3:
            continue
        nx, ny = -dy / d * r, dx / d * r
        polys.append(_orient([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]))
        polys.append(_circle(b[0], b[1], r, 8))
    return polys


def _ribbon(pts, w0, w1):
    """a tapered ribbon along a polyline (the vine), width w0 at the root to w1 at the tip, round tip."""
    if len(pts) < 2:
        return []
    c = _cum(pts)
    L = c[-1] or 1.0
    left, right = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        w = (w0 + (w1 - w0) * c[i] / L) / 2
        left.append((p[0] - dy / d * w, p[1] + dx / d * w))
        right.append((p[0] + dy / d * w, p[1] - dx / d * w))
    return [_orient(left + right[::-1]), _circle(pts[-1][0], pts[-1][1], w1 / 2, 8)]


def _leaf(base, ang, size, k):
    """a leaf from its base along ang, grown to k (0..1.15); two polygons: the whole leaf and its lit half."""
    Lf, wf = 17 * size * k, 7.5 * size * k
    if Lf < 0.6:
        return None, None
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(u, v):
        return (base[0] + u * ca - v * sa, base[1] + u * sa + v * ca)
    top = [tr(Lf * t, -wf * math.sin(math.pi * t) * (1 - 0.25 * t)) for t in [i / 8 for i in range(9)]]
    bot = [tr(Lf * t, wf * math.sin(math.pi * t) * (1 - 0.25 * t)) for t in [i / 8 for i in range(8, -1, -1)]]
    mid = [tr(Lf * t, 0) for t in [i / 8 for i in range(8, -1, -1)]]
    return _orient(top + bot[1:]), _orient(top + mid[1:])


def _tendril(base, ang, side, f, size=7.0):
    """a curl that winds in as it grows (f 0..1)."""
    pts = []
    n = max(2, int(18 * f))
    for i in range(n + 1):
        t = i / 18
        r = size * (1 - 0.75 * t)
        a = ang + side * t * 4.2
        pts.append((base[0] + math.cos(ang) * size * t * 1.4 + side * math.cos(a + side * math.pi / 2) * r * t,
                    base[1] + math.sin(ang) * size * t * 1.4 + side * math.sin(a + side * math.pi / 2) * r * t))
    return _ribbon(pts, 1.4, 0.7)


def _petal(cx, cy, ang, flip, s):
    """a peony petal (fan with a ruffled rim), rotated by ang and flipped (flip -1..1 is cos of the turn about its axis)."""
    out = []
    for i in range(15):
        t = -1 + 2 * i / 14
        r = s * (1.0 - 0.08 * abs(math.sin(t * 7.5)))
        out.append((r * math.sin(t * 0.95) * 0.95, -r * math.cos(t * 0.95)))
    out = [(0.0, s * 0.18)] + out
    ca, sa = math.cos(ang), math.sin(ang)
    return _orient([(cx + (x * flip) * ca - y * sa, cy + (x * flip) * sa + y * ca) for x, y in out])


def _d(polys):
    return ''.join(poly_d(p) for p in polys if p) + "{\\p0}"


_KVG = None


def _kvg():
    global _KVG
    if _KVG is None:
        import json
        import os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'kanjivg', 'strokes.json')
        _KVG = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return _KVG


def _span(pts, f0, f1):
    """the part of a polyline between length fractions f0 and f1 (a trim path)."""
    if f1 <= f0:
        return []
    part = _cut(pts, f1)[0]
    if f0 <= 0:
        return part
    return _cut(part[::-1], 1 - f0 / f1)[0][::-1]


def _ink_box(polys):
    xs = [x for p in polys for x, _ in p]
    ys = [y for p in polys for _, y in p]
    return min(xs), min(ys), max(xs), max(ys)


def stroke_lines(ch, polys):
    """the glyph's strokes in order as centre lines in glyph-local px: the hand-traced STROKES first (brush faces),
    else KanjiVG fitted to the ink box. [] when the character has no stroke data (it is then not written by light)."""
    bx0, by0, bx1, by1 = _ink_box(polys)
    W, H = bx1 - bx0, by1 - by0
    if ch in STROKES:
        return [_smooth([(bx0 + x * W, by0 + y * H) for x, y in s], 6) for s in STROKES[ch]]
    ks = _kvg().get(ch)
    if not ks:
        return []
    kx = [x for s in ks for x, _ in s]
    ky = [y for s in ks for _, y in s]
    k0, k1, l0, l1 = min(kx), max(kx), min(ky), max(ky)
    sx = W / max(k1 - k0, 0.15)
    sy = H / max(l1 - l0, 0.15)
    ox = bx0 + (W - (k1 - k0) * sx) / 2 if k1 - k0 < 0.15 else bx0
    oy = by0 + (H - (l1 - l0) * sy) / 2 if l1 - l0 < 0.15 else by0
    return [[(ox + (x - k0) * sx, oy + (y - l0) * sy) for x, y in s] for s in ks]


class _Ctx:
    """per-glyph drawing helpers at the glyph's own pose."""

    def __init__(self, L, nm, g, P, cl):
        self.L, self.nm, self.g, self.P, self.cl = L, nm, g, P, cl
        self.polys = _ink(g, P)
        if self.polys:
            self.bx0, self.by0, self.bx1, self.by1 = _ink_box(self.polys)
            self.W, self.H = self.bx1 - self.bx0, self.by1 - self.by0
            self.S = max(self.W, self.H)

    def loc(self, p):
        return (self.bx0 + p[0] * self.W, self.by0 + p[1] * self.H)

    def pose(self, t):
        v = A.total(self.g.tracks, t)
        return self.g.x + v['dx'], self.g.y + v['dy'], 1 + v['sx'], 1 + v['sy']

    def absd(self, pl, t):
        ox, oy, kx, ky = self.pose(t)
        return [[(ox + x * kx, oy + y * ky) for x, y in p] for p in pl if p]

    def at(self, p, t):
        ox, oy, kx, ky = self.pose(t)
        return ox + p[0] * kx, oy + p[1] * ky

    def clip_ink(self, t):
        if not hasattr(self, '_coarse'):
            from kfx_shatter import simplify
            self._coarse = [simplify(p, 1.1) for p in self.polys]
        ox, oy, kx, ky = self.pose(t)
        return "\\clip(" + ''.join('m ' + ' '.join((f"{ox + x * kx:.0f} {oy + y * ky:.0f}" if k != 1 else f"l {ox + x * kx:.0f} {oy + y * ky:.0f}")
                                                       for k, (x, y) in enumerate(p)) for p in self._coarse if len(p) > 2) + ")"

    def put(self, layer, t0, t1, tags, pl):
        pl = [p for p in pl if p]
        if pl and t1 - t0 > 0.004:
            self.L.fx.append(ev(layer, t0, t1, 'FX', self.nm, f"\\an7\\pos(0,0)\\bord0\\shad0{tags}\\p1", _d(pl)))

    def img(self, layer, t0, t1, png, cx, cy, alpha=0, extra=''):
        iw, ih = _size(self.P, png)
        a = max(0, min(255, int(alpha)))
        self.L.fx.append(ev(layer, t0, t1, 'FX', self.nm, f"\\an7\\pos({cx - iw / 2:.1f},{cy - ih / 2:.1f})\\bord0\\shad0"
                            f"\\1img({png})\\alpha&H{a:02X}&{extra}{self.cl}\\p1", f"m 0 0 l {iw} 0 l {iw} {ih} l 0 {ih}"))


def _schedule(lines, T0, T1, gap=0.02):
    lens = [max(_cum(s)[-1], 1.0) for s in lines]
    budget = max(0.05, T1 - T0 - gap * (len(lines) - 1))
    wts = [l ** 0.7 for l in lens]
    out, t = [], T0
    for w in wts:
        du = budget * w / sum(wts)
        out.append((round(t, 3), round(t + du, 3)))
        t += du + gap
    return out


def _write(X, T0, T1, col, keep, r_k=0.09, tip=True):
    """the pen writes the glyph stroke by stroke over [T0, T1], light clipped to the ink, drawn per frame at the pose.
    keep: the written strokes hold col (a title word, 笔演); else only a short trail of light follows the pen and the
    glyph keeps its own colours (笔写: karaoke still tells sung from unsung)."""
    lines = stroke_lines(X.g.ch, X.polys)
    if not lines:
        return []
    sched = _schedule(lines, T0, T1)
    r = r_k * X.S
    tint = tuple(int(0.45 * a + 0.55 * b) for a, b in zip(col, PEN_CORE)) if keep else col
    hot = PEN_CORE if keep else tuple(int(0.7 * a + 0.3 * b) for a, b in zip(col, PEN_CORE))
    fr = _frames(T0, T1 + (0 if keep else 0.14))
    for a, b in zip(fr, fr[1:]):
        done, trail, head, tp = [], [], [], None
        for s, (s0, s1) in zip(lines, sched):
            if a >= s1:
                if keep:
                    done += _brush(s, r)
                elif a - s1 < 0.14:
                    trail.append((a - s1, _brush(_cut(s[::-1], 0.4)[0], r)))
            elif a >= s0:
                f = _ease((a - s0) / (s1 - s0) * 0.9 + 0.1)
                part, tp, _ = _cut(s, f)
                if keep:
                    done += _brush(part, r)
                else:
                    trail.append((0.0, _brush(_cut(part[::-1], 0.5)[0], r)))
                head = _brush(_cut(part[::-1], 0.3 if keep else 0.15)[0], r * (0.9 if keep else 0.75))
        ci = X.clip_ink(a)
        if done:
            X.put(25, a, b, f"\\1c{bgr(col)}\\blur1{ci}", X.absd(done, a))
        if trail:
            fresh = [p for age, pl in trail if age < 0.05 for p in pl]
            old = [p for age, pl in trail if age >= 0.05 for p in pl]
            if fresh:
                X.put(25, a, b, f"\\1c{bgr(tint)}\\1a&H18&\\blur0.8{ci}", X.absd(fresh, a))
            if old:
                X.put(25, a, b, f"\\1c{bgr(tint)}\\1a&H90&\\blur0.8{ci}", X.absd(old, a))
        if head and keep:
            X.put(26, a, b, f"\\1c{bgr(hot)}\\blur1.5{ci}", X.absd(head, a))
        if tp and tip:
            tx, ty = X.at(tp, a)
            if keep:
                X.put(28, a, b, f"\\1c{bgr(tint)}\\1a&H40&\\blur6{X.cl}", [_circle(tx, ty, r * 1.7)])
                X.put(28, a, b, f"\\1c{bgr(PEN_CORE)}\\blur1{X.cl}", [_circle(tx, ty, r * 0.45)])
            else:
                X.put(28, a, b, f"\\1c{bgr(hot)}\\1a&H70&\\blur3{X.cl}", [_circle(tx, ty, r * 0.9)])
                X.put(28, a, b, f"\\1c{bgr(PEN_CORE)}\\blur0.6{X.cl}", [_circle(tx, ty, r * 0.28)])
    return lines


# Agent Notes: 華鳥風月 kfx v7 (笔演 笔写: 字本身的一段动画, 光沿笔顺写出, 再演字义)
# .agents/notes/implemented/feature/2026-11-29-kfx-kachou-v7-brushplay.md
def V_brushwrite(c):
    """笔写[·<提前秒>]: see the module doc."""
    L, P = c.line, c.P
    lead = float(c.arg(0)) if c.args else 0.75
    nm, cl = c.name, clip(c)
    col = palette(getattr(L, 'color', (200, 72, 106)))['sung']

    def late():
        gl = [g for g in _real(L.glyphs) if not getattr(g, '_bp', False)]
        for g in gl:
            X = _Ctx(L, nm, g, P, cl)
            if not X.polys:
                continue
            we = g.a - 0.04
            n = len(stroke_lines(g.ch, X.polys)) or 1
            d = min(lead, max(0.28, 0.16 + 0.045 * n))
            ws = max(g.t_in + 0.03, we - d)
            if we - ws < 0.16:
                continue
            _write(X, round(ws, 3), round(we, 3), col, keep=False)
    _late(L, late)


def V_brushplay(c):
    """笔演·<花|鸟|风|月>·<秒>[·<秒>]: see the module doc."""
    L, P = c.line, c.P
    kind = c.arg(0)
    T0 = float(c.arg(1))
    Tx = float(c.arg(2)) if len(c.args) > 2 else None
    g = _real(c.span)[0]
    g._bp = True
    nm, cl = c.name, clip(c)
    bx = P.get('box')
    if bx:                                                # kfx_check K2: the lyric box + 5 %, whose top is P['y'] - 122
        cl = '\\clip(%d,%d,%d,%d)' % (bx[0] + 6, P.get('y', 905) - 122, bx[2] - 6, bx[3] - 6)
    W1 = max(T0 + 0.3, g.a - 0.03)
    beats = _beats(P, W1, W1 + 3.0)
    sung = palette(getattr(L, 'color', (200, 72, 106)))['sung']
    pt = W1 + 0.02
    g.tracks.append(kf((pt, {}), (pt + 0.06, dict(sx=0.05, sy=0.05, dy=-2)), (pt + 0.22, {})))
    plan = dict(T0=T0, W1=W1, beats=beats, Tx=Tx, sung=sung)
    if kind == '花':
        _plan_flower(g, plan)
    elif kind == '鸟':
        _plan_bird(g, plan)
    elif kind == '风':
        _plan_wind(g, L, plan)
    elif kind == '月':
        _plan_moon(g, plan)
    else:
        raise ValueError(f'笔演·{kind}: 花 鸟 风 月')

    def late():
        X = _Ctx(L, nm, g, P, cl)
        if not X.polys:
            return
        lines = stroke_lines(g.ch, X.polys) if getattr(g, '_drawn', False) else _write(X, T0, W1, sung, keep=True)
        if not getattr(g, '_drawn', False):
            A.follow(L.fx, nm, 25, g, W1, W1 + 0.75, X.polys, f"\\bord0\\1c{bgr(sung)}\\blur1{cl}",
                     lambda s0, s1: ramp([(W1, 0x00), (W1 + 0.3, 0x00), (W1 + 0.75, 0xFF)], s0, s1, '1a'))
        {'花': _flower, '鸟': _bird, '风': _wind, '月': _moon}[kind](X, plan, lines)
    _late(L, late)


# ---------------------------------------------------------------- 花: the last stroke grows into a peony

def _plan_flower(g, pl):
    W1, beats = pl['W1'], pl['beats']
    half_t = next((b for b in beats if b > W1 + 0.4), W1 + 0.5)
    full_t = round(half_t + 0.23, 3)
    Tp = pl['Tx'] or next((b for b in beats if b > full_t + 0.15), full_t + 0.25)
    pl.update(b1=beats[0] if beats else W1 + 0.05, half_t=half_t, full_t=full_t, Tp=Tp, land0=Tp + 0.24, T_end=Tp + 0.72)
    land0 = pl['land0']
    g.tracks.append(kf((land0, {}), (land0 + 0.06, dict(dy=2.5, sy=-0.03)), (land0 + 0.24, {})))


def _flower(X, pl, lines):
    L, P, cl = X.L, X.P, X.cl
    W1, b1, half_t, full_t, Tp, land0, T_end = (pl[k] for k in ('W1', 'b1', 'half_t', 'full_t', 'Tp', 'land0', 'T_end'))
    S = X.S
    vine = _smooth([X.loc(p) for p in VINE_PATH], 10)
    Tv0, Tv1 = W1, half_t - 0.17
    bud_t = Tv1 - 0.05
    fx_, fy_ = X.loc(FLOWER_AT)
    tip_end = vine[-1]
    ang_end = math.atan2(tip_end[1] - vine[-2][1], tip_end[0] - vine[-2][0])
    leaf_ts = [b1, round((b1 + half_t) / 2, 3), round(half_t - 0.08, 3)]
    petals = []
    rnd = 0x5EED1E
    for k, (px, py) in enumerate(PETAL_TARGETS):
        rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
        sa = (rnd >> 8) % 628 / 100
        sr = 10 + (rnd >> 4) % 22
        petals.append(dict(s=(fx_ + math.cos(sa) * sr * 0.8 - 6, fy_ + math.sin(sa) * sr * 0.6), d=X.loc((px, py)),
                           t0=round(Tp + 0.035 * k, 3), t1=round(land0 + 0.03 * k + ((rnd >> 12) % 10) / 100, 3),
                           ang=(rnd >> 16) % 628 / 100, sz=0.11 * S * (0.85 + ((rnd >> 20) % 30) / 100),
                           ph=(rnd >> 3) % 628 / 100, sw=5 + (rnd >> 24) % 6))
    fr = _frames(Tv0, T_end)
    for a, b in zip(fr, fr[1:]):
        out = 1.0 if a < T_end - 0.22 else max(0.0, (T_end - a) / 0.22)
        alf = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        f = _ease((a - Tv0) / (Tv1 - Tv0)) if a < Tv1 else 1.0
        part, tip, ang = _cut(vine, f)
        if len(part) >= 2:
            X.put(0, a, b, f"\\1c{bgr(VINE)}\\3c{bgr(VINE_EDGE)}\\bord0.7\\blur0.5{alf}{cl}", X.absd(_ribbon(part, 4.6, 2.0), a))
        for u, side in TENDRILS:
            if f > u:
                _, base, an = _cut(vine, u)
                X.put(0, a, b, f"\\1c{bgr(VINE)}\\3c{bgr(VINE_EDGE)}\\bord0.5\\blur0.4{alf}{cl}",
                      X.absd(_tendril(base, an + side * 1.1, side, min(1.0, (f - u) / 0.25)), a))
        lf, lit = [], []
        for (u, side, sz), lt in zip(LEAVES, leaf_ts):
            if a < lt:
                continue
            age = a - lt
            k = 1.15 * _ease(age / 0.1) if age < 0.1 else 1.15 - 0.15 * _ease((age - 0.1) / 0.12)
            _, base, an = _cut(vine, u)
            p1, p2 = _leaf(base, an + side * 0.95, sz, k)
            lf.append(p1)
            lit.append(p2)
        X.put(0, a, b, f"\\1c{bgr(LEAF)}\\3c{bgr(LEAF_EDGE)}\\bord0.7\\blur0.4{alf}{cl}", X.absd(lf, a))
        X.put(0, a, b, f"\\1c{bgr(LEAF_LIT)}\\bord0\\blur0.6\\1a&H40&{alf}{cl}", X.absd(lit, a))
        pics = []
        if bud_t <= a < half_t + 0.07:
            i = min(len(BUD) - 1, int((a - bud_t) * FPS))
            pics.append((f'art/c_bud_{BUD[i]}.png', 1.0 if a < half_t else 1 - (a - half_t) / 0.07))
        if half_t <= a < full_t + 0.07:
            i = min(len(HALF) - 1, int((a - half_t) * FPS))
            pics.append((f'art/c_half_{HALF[i]}.png', min(1.0, (a - half_t) / 0.05 + 0.3) if a < full_t else 1 - (a - full_t) / 0.07))
        if a >= full_t:
            i = min(len(FULL) - 1, int((a - full_t) * FPS))
            w = 108 if Tp <= a < Tp + 0.1 else FULL[i]
            pics.append((f'art/c_full_{w}.png', min(1.0, (a - full_t) / 0.05 + 0.3)))
        for png, fade in pics:
            iw, ih = _size(P, png)
            if a >= half_t:
                cx, cy = X.at((fx_, fy_), a)
            else:
                cx, cy = X.at((tip_end[0] + math.cos(ang_end) * 6, tip_end[1] + math.sin(ang_end) * 6 - 4 - ih * 0.35), a)
            X.img(0, a, b, png, cx, cy, 255 * (1 - max(0.0, min(1.0, fade)) * out))
        pf, pd = [], []
        for q in petals:
            if a < q['t0']:
                continue
            x, y, an, fl = _fall(q, a)
            pf.append(_petal(x, y, an, fl, q['sz']))
            pd.append(_petal(x, y + q['sz'] * 0.1, an, fl * 0.55, q['sz'] * 0.55))
        X.put(26, a, b, f"\\1c{bgr(PETAL)}\\3c{bgr(PETAL_EDGE)}\\bord0.6\\blur0.4{alf}{cl}", X.absd(pf, a))
        X.put(26, a, b, f"\\1c{bgr(PETAL_DEEP)}\\bord0\\blur0.8\\1a&H50&{alf}{cl}", X.absd(pd, a))
    A.follow(L.fx, X.nm, 24, X.g, land0, land0 + 0.5, X.polys, f"\\bord1.8\\1a&HFF&\\3c{bgr(RIM)}\\blur1.5{cl}",
             lambda s0, s1: ramp([(land0, 0x40), (land0 + 0.5, 0xFF)], s0, s1, '3a'))


def _fall(q, a):
    """a falling thing: swaying, turning about its axis, landing at d and resting."""
    if a < q['t1']:
        u = (a - q['t0']) / (q['t1'] - q['t0'])
        e = u * u * (3 - 2 * u)
        x = q['s'][0] + (q['d'][0] - q['s'][0]) * e + math.sin(q['ph'] + u * 7) * q['sw'] * (1 - u)
        y = q['s'][1] + (q['d'][1] - q['s'][1]) * e
        fl = math.cos(q['ph'] + u * 9)
        an = q['ang'] + 0.6 * math.sin(u * 5)
    else:
        x, y = q['d']
        fl, an = 0.85, q['ang'] + 0.6 * math.sin(5)
    fl = fl if abs(fl) > 0.18 else math.copysign(0.18, fl or 1)
    return x, y, an, fl


# ---------------------------------------------------------------- 鸟: the last strokes become feathers, the feathers a bird

FEATHER, FEATHER_EDGE = (246, 250, 255), (70, 96, 150)
BIRD_W = [30, 40, 52, 64]


def _feather(cx, cy, ang, s, flip=1.0):
    pts = []
    for i in range(11):
        t = i / 10
        w = s * 0.22 * math.sin(math.pi * t) ** 0.8 * (1.1 - 0.4 * t)
        pts.append((s * (t - 0.5), -w))
    for i in range(10, -1, -1):
        t = i / 10
        w = s * 0.18 * math.sin(math.pi * t) ** 0.8 * (1.1 - 0.4 * t)
        pts.append((s * (t - 0.5), w))
    ca, sa = math.cos(ang), math.sin(ang)
    return _orient([(cx + x * ca - y * flip * sa, cy + x * sa + y * flip * ca) for x, y in pts])


def _plan_bird(g, pl):
    W1, beats = pl['W1'], pl['beats']
    tb = pl['Tx'] or next((b for b in beats if b > W1 + 0.3), W1 + 0.45)
    pl.update(tb=tb, T_end=tb + 1.25)
    g.tracks.append(kf((tb, {}), (tb + 0.05, dict(dy=-7, sy=0.06)), (tb + 0.12, dict(dy=1.5, sy=-0.03)), (tb + 0.3, {})))


def _bird(X, pl, lines):
    L, P, cl = X.L, X.P, X.cl
    W1, tb, T_end = pl['W1'], pl['tb'], pl['T_end']
    S = X.S
    dots = [s[len(s) // 2] for s in lines[-4:]] if len(lines) >= 4 else [X.loc((0.5, 0.9))]
    B = (X.bx1 + 0.35 * S, X.by0 - 0.55 * S)                         # where the feathers gather into the bird
    feathers = []
    for k, d in enumerate(dots):
        feathers.append(dict(s=d, t0=round(W1 + 0.07 * k, 3), ph=k * 1.7, ang=-0.6 + 0.35 * k, sw=10 + 6 * k, arc=14 + 9 * k))
    p0, p1, p2 = B, (X.bx0 + 0.2 * S, X.by0 - 1.25 * S), (X.bx0 - 2.6 * S, X.by0 - 0.95 * S)

    def path(u):
        return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
    drop = dict(s=None, d=X.loc((0.55, 0.06)), t0=tb + 0.28, t1=tb + 0.95, ang=0.4, ph=0.9, sw=7, sz=0.45 * S)
    fr = _frames(W1, T_end)
    for a, b in zip(fr, fr[1:]):
        out = 1.0 if a < T_end - 0.2 else max(0.0, (T_end - a) / 0.2)
        alf = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        fe = []
        for q in feathers:                                            # feathers peel off the dots and fly to B
            if a < q['t0'] or a >= tb + 0.04:
                continue
            u = min(1.0, (a - q['t0']) / max(0.1, tb - q['t0']))
            e = _ease(u)
            x = q['s'][0] + (B[0] - q['s'][0]) * e + math.sin(q['ph'] + u * 6) * q['sw'] * (1 - u)
            y = q['s'][1] + (B[1] - q['s'][1]) * e - math.sin(math.pi * u) * q['arc']
            fe.append(_feather(x, y, q['ang'] + u * 2.2, 0.5 * S * (1 - 0.3 * u), math.cos(q['ph'] + u * 8)))
        if fe:
            X.put(27, a, b, f"\\1c{bgr(FEATHER)}\\3c{bgr(FEATHER_EDGE)}\\bord0.7\\blur0.5{cl}", X.absd(fe, a))
        if a >= tb - 0.03:                                            # the bird: wings beat every 2 frames
            u = min(1.0, (a - tb) / (T_end - tb))
            e = u * (0.6 + 0.4 * u)
            x, y = path(e)
            n = int((a - tb) * FPS)
            wi = min(len(BIRD_W) - 1, n) if n < len(BIRD_W) else len(BIRD_W) - 1 - (1 if u > 0.75 else 0)
            frame = 'A' if (n // 2) % 2 == 0 else 'B'
            cx, cy = X.at((x, y), a)
            fl = 1.0 if a > tb + 0.03 else 0.5
            X.img(27, a, b, f'art/c_bird{frame}_{BIRD_W[wi]}.png', cx, cy, 255 * (1 - fl * out))
            if n < 4:                                                 # the flash where the feathers became the bird
                X.put(28, a, b, f"\\1c{bgr(PEN_CORE)}\\1a&H{0x40 + n * 0x30:02X}&\\blur8{cl}",
                      X.absd([_circle(B[0], B[1], 0.45 * S * (1 + 0.3 * n))], a))
        if a >= drop['t0']:                                           # one feather comes back down onto the glyph
            if drop['s'] is None:
                drop['s'] = path(min(1.0, (drop['t0'] - tb) / (T_end - tb)) * 0.8)
            x, y, an, fl = _fall(drop, a)
            X.put(26, a, b, f"\\1c{bgr(FEATHER)}\\3c{bgr(FEATHER_EDGE)}\\bord0.7\\blur0.5{alf}{cl}",
                  X.absd([_feather(x, y, an, drop['sz'], fl)], a))
    t = drop['t1']
    A.follow(L.fx, X.nm, 24, X.g, t, t + 0.45, X.polys, f"\\bord1.8\\1a&HFF&\\3c{bgr((150, 190, 255))}\\blur1.5{cl}",
             lambda s0, s1: ramp([(t, 0x40), (t + 0.45, 0xFF)], s0, s1, '3a'))


# ---------------------------------------------------------------- 风: the strokes are blown into streams of light and come back

STREAM = (236, 255, 228)
WLEAF, WLEAF_EDGE = (120, 190, 80), (30, 70, 24)


def _plan_wind(g, L, pl):
    W1, beats = pl['W1'], pl['beats']
    tg = pl['Tx'] or next((b for b in beats if b > W1 + 0.15), W1 + 0.3)
    pl.update(tg=tg, T_end=tg + 1.15)
    for h in _real(L.glyphs):                                         # the gust leans the glyphs it passes
        d = h.x - g.x
        if -30 <= d < 320 and h.t_in < tg + 0.3 < h.t_out:
            k = 1 - max(0, d) / 320
            t = tg + 0.1 + max(0, d) / 900
            h.tracks.append(kf((t, {}), (t + 0.14, dict(rz=-8 * k, dx=6 * k)), (t + 0.5, dict(rz=1.5 * k)), (t + 0.8, {})))


def _wind(X, pl, lines):
    L, P, cl = X.L, X.P, X.cl
    tg, T_end = pl['tg'], pl['T_end']
    S = X.S
    # the strokes are blown out as long streams of light that ride over the next words in waves (above the ink, never
    # through it), the highest one curls once at its end
    streams = []
    top = X.by0
    for k, s in enumerate(lines[:4]):
        p = s[len(s) // 2]
        hgt = (0.12 + 0.16 * k) * S
        amp, lam, ph = (0.07 + 0.02 * k) * S, (0.9 + 0.2 * k) * S, k * 1.3
        Lx = (3.2 + 0.4 * k) * S
        pts = [p, (p[0] + 0.25 * S, top - hgt * 0.5)]
        n = 24
        for j in range(n + 1):
            d = 0.3 * S + Lx * j / n
            pts.append((p[0] + d, top - hgt - amp * math.sin(d / lam * 2 * math.pi + ph)))
        if k == 3:
            ex, ey = pts[-1]
            R = 0.22 * S
            for j in range(1, 15):
                th = -math.pi / 2 - j / 14 * 2 * math.pi
                pts.append((ex + R * math.cos(th) + j * 0.8, ey + R + R * math.sin(th)))
        streams.append(dict(pts=_smooth(pts, 2), t0=round(tg + 0.06 * k, 3), w=1.2 + 0.5 * (k % 2)))
    leaves = [dict(k=k, ph=k * 2.1) for k in range(3)]
    fr = _frames(tg, T_end)
    wpng = 'art/b_wind.png'
    ww, wh = _size(P, wpng)
    for a, b in zip(fr, fr[1:]):
        out = 1.0 if a < T_end - 0.2 else max(0.0, (T_end - a) / 0.2)
        alf = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        rib, core = [], []
        for q in streams:
            u = (a - q['t0']) / 0.9
            if u <= 0 or u >= 1.25:
                continue
            h, t_ = min(1.0, _ease(u)), max(0.0, min(1.0, (u - 0.35) / 0.9))   # trim path: head runs ahead, tail follows
            seg = _span(q['pts'], t_, h)
            if len(seg) >= 2:
                rib += _ribbon(seg, q['w'] * 0.5, q['w'] * 1.6)
                core += _ribbon(seg, 0.4, q['w'] * 0.6)
        X.put(26, a, b, f"\\1c{bgr(pl['sung'])}\\bord0\\blur2\\1a&H30&{alf}{cl}", X.absd(rib, a))
        X.put(27, a, b, f"\\1c{bgr(STREAM)}\\bord0\\blur0.6{alf}{cl}", X.absd(core, a))
        lf = []
        for q in leaves:                                              # leaves tumble along the streams
            st = streams[q['k'] * 2 % len(streams)] if streams else None
            if not st:
                break
            u = (a - st['t0'] - 0.08) / 1.0
            if not 0 < u < 1:
                continue
            _, p, an = _cut(st['pts'], _ease(u))
            lf.append(_leaf(p, an + math.sin(q['ph'] + u * 9) * 1.2, 0.8, 1.0)[0])
        X.put(27, a, b, f"\\1c{bgr(WLEAF)}\\3c{bgr(WLEAF_EDGE)}\\bord0.6\\blur0.4{alf}{cl}", X.absd(lf, a))
        u = (a - tg) / (T_end - tg)                                   # the painted gust sweeps through behind
        gx = X.bx0 + 0.2 * S + u * (3.2 * S)
        cx, cy = X.at((gx, X.by0 - 1.05 * S), a)
        X.img(0, a, b, wpng, cx, cy, 255 * (1 - 0.38 * min(1.0, u * 6, (1 - u) * 5) * out))


# ---------------------------------------------------------------- 月: the full moon rises, its light writes the glyph

MOON_W = [40, 56, 72, 88]
MOONLIGHT = (196, 216, 255)


def _plan_moon(g, pl):
    T0, W1, beats = pl['T0'], pl['W1'], pl['beats']
    pl.update(rise=T0 - 0.5, T_end=(pl['Tx'] or W1 + 1.6))


def _moon_center(X):
    return (X.bx0 - 0.35 * X.S, X.by0 - 1.25 * X.S)


def _moon(X, pl, lines):
    L, P, cl = X.L, X.P, X.cl
    rise, T0, W1, T_end = pl['rise'], pl['T0'], pl['W1'], pl['T_end']
    S = X.S
    mc = _moon_center(X)
    sched = _schedule(lines, T0, W1)
    bts = _beats(P, W1, T_end)
    fr = _frames(rise, T_end)
    for a, b in zip(fr, fr[1:]):
        out = 1.0 if a < T_end - 0.3 else max(0.0, (T_end - a) / 0.3)
        u = _ease((a - rise) / 0.6)
        i = min(len(MOON_W) - 1, int(u * (len(MOON_W) - 1) + 0.5))
        cy = mc[1] + (1 - u) * 0.6 * S
        breath = 0.0
        for bt in bts:
            if bt <= a < bt + 0.45:
                breath = max(breath, 1 - (a - bt) / 0.45)
        hx, hy = X.at((mc[0], cy), a)
        rh = 0.55 * S * (0.5 + 0.5 * u) * (1 + 0.12 * breath)
        ah = int(0xFF - (0x80 + 0x40 * breath) * u * out)
        X.put(0, a, b, f"\\1c{bgr((70, 100, 190))}\\blur14\\1a&H{ah:02X}&{cl}", [_circle(hx, hy, rh * 1.5, 24)])
        X.img(0, a, b, f'art/c_moon_{MOON_W[i]}.png', hx, hy, 255 * (1 - 0.82 * min(1.0, u * 1.4) * out))
        rays = []
        for s, (s0, s1) in zip(lines, sched):                         # a ray of moonlight to the stroke being written
            if s0 - 0.03 <= a < s0 + 0.06:
                p = X.at(s[0], a)
                dx, dy = p[0] - hx, p[1] - hy
                dd = math.hypot(dx, dy) or 1
                nx, ny = -dy / dd * 1.2, dx / dd * 1.2
                rays.append(_orient([(hx + nx * 3, hy + ny * 3), (p[0] + nx, p[1] + ny), (p[0] - nx, p[1] - ny), (hx - nx * 3, hy - ny * 3)]))
        if rays:
            X.put(27, a, b, f"\\1c{bgr(MOONLIGHT)}\\1a&H50&\\blur1.5{cl}", rays)
    t = W1 + 0.05
    A.follow(L.fx, X.nm, 24, X.g, t, t + 0.6, X.polys, f"\\bord2\\1a&HFF&\\3c{bgr(MOONLIGHT)}\\blur2{cl}",
             lambda s0, s1: ramp([(t, 0x30), (t + 0.6, 0xFF)], s0, s1, '3a'))


_SIZES = {}


def _size(P, png):
    import os
    from PIL import Image
    k = (P.get('proj', ''), png)
    if k not in _SIZES:
        _SIZES[k] = Image.open(os.path.join(P.get('proj', ''), png)).size
    return _SIZES[k]


KACHOU4_VERBS = {'笔演': V_brushplay, '笔写': V_brushwrite}
