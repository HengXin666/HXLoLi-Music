"""kfx verbs: 晶化 (the third and strongest 冰晶 on the words; see kfx_verbs_ice for why and the order). Split out 2026-11-25."""
import math, random
from kfx_core import ev, bgr, mix, WHITE, BLACK, clip_poly
from kfx_hit import poly_d
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
import kfx_glyphart as A
from kfx_shatter import pieces_of
from kfx_verbs_form import _voronoi, _beat, VIOLET
from kfx_ice_base import CYAN, DEEP, ramp, _ink, _end_at_shatter, _fall


def facets(g, P, rnd):
    """the glyph's ink cut into crystal facets: [(polys, centroid, brightness 0..1)], local px. A kanji gets 4 x 3
    cells, a kana 3 x 3 (fewer, larger facets on a thin glyph read as cracks, not crystal)."""
    cs = A.comps(g, P)
    if not cs:
        return [], None
    bx = A.ink_box(cs)
    x0, y0, x1, y1 = bx
    kx, ky = (4, 3) if g.kind == 'kanji' else (3, 3)
    seeds = [(x0 + (x1 - x0) * (i + 0.5 + rnd.uniform(-.38, .38)) / kx, y0 + (y1 - y0) * (j + 0.5 + rnd.uniform(-.38, .38)) / ky)
             for i in range(kx) for j in range(ky)]
    rect = [(x0 - 3, y0 - 3), (x1 + 3, y0 - 3), (x1 + 3, y1 + 3), (x0 - 3, y1 + 3)]
    cells = _voronoi(rect, seeds)
    out = []
    light = math.radians(-125)                      # light from the upper left
    for polys, cen, aw in pieces_of(_ink(cs), cells):
        tilt = rnd.uniform(0, 2 * math.pi)
        b = 0.5 + 0.5 * math.cos(tilt - light)
        b = max(0.0, min(1.0, b * rnd.uniform(0.75, 1.0) * 0.85 + 0.2 * (1 - (cen[1] - y0) / max(1, y1 - y0))))
        out.append((polys, cen, b))
    return out, bx


ICE_DEEP = mix(mix(DEEP, CYAN, 0.25), VIOLET, 0.18)


def V_crystallize(c):
    """晶化: the words of the span turn to crystal. On each glyph's note its ink is cut into facets (about nine) that
    crystallise from the bottom up in 0.2-0.4 s, each facet its own shade between deep ice and white (lit from the upper
    left, lighter at the top), every facet edge a thin line of light. Later a glint passes once through the facets from
    left to right. ·倒影 (on one patch, optionally ·倒影·<字>: that word's note, else the longest note in the span): a sheet
    of ice opens under the line from below that word to both line ends, and every crystal word stands reflected in it
    (flipped, squashed, faint). The sheet sits between the JP line and the CN line, never on the CN glyphs. The words
    break as ice shards (shard_skin) and the sheet breaks into slabs that drop with them."""
    L = c.line
    span = _real(c.span)
    bt = _beat(c)
    for g in span:
        g.shard_skin = [(5, f"\\bord0.8\\1c{bgr(mix(CYAN, WHITE, .5))}\\3c{bgr(WHITE)}\\blur0.4", "\\1a&H48&\\3a&H30&", 0.4)]
    args = list(c.args)
    want_floor = '倒影' in args
    who = next((x for x in args if x != '倒影'), None)

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        rnd = random.Random(L.idx * 53 + int(span[0].a * 10))
        gl = _real(L.glyphs)
        done = {}
        if not hasattr(L, 'ice_glint'):
            L.ice_glint = None
        for g in span:
            fs, bx = facets(g, c.P, rnd)
            if not fs:
                continue
            D = max(0.2, min(0.4, g.b - g.a))
            y0, y1 = bx[1], bx[3]
            evs = []
            for polys, cen, b in fs:
                ta = g.a + 0.03 + D * (1 - (cen[1] - y0) / max(1, y1 - y0))
                col = mix(mix(ICE_DEEP, BLACK, 0.22), WHITE, 0.95 * b)
                hi = mix(col, WHITE, 0.8)
                keys = [(ta, 255), (ta + 0.12, 0x10)]
                evs += A.follow(fx, nm, 5, g, ta, g.t_end, polys, f"\\bord0\\1c{bgr(col)}\\blur0.35{cl}",
                                lambda s0, s1, keys=keys, col=col, hi=hi, cen=cen, g=g: ramp(keys, s0, s1, '1a') + _glint(L, g, cen, s0, s1, col, hi))
                evs += A.follow(fx, nm, 6, g, ta, g.t_end, polys, f"\\bord0.75\\1c{bgr(col)}\\3c{bgr(mix(CYAN, WHITE, .92))}\\1a&HFF&\\blur0.3{cl}",
                                lambda s0, s1, ta=ta: ramp([(ta, 255), (ta + 0.12, 0x24)], s0, s1, '3a'))
            done[id(g)] = (fs, bx, g.a + D + 0.15)
            _end_at_shatter(L, g, evs)
        if want_floor:
            _floor(c, L, gl, span, who, done, cl, rnd)
    # the glint: once, left to right, after the line's last crystal formed (shared by every patch of the line)
    t_last = max(g.a for g in span)
    L.ice_glint = max(getattr(L, 'ice_glint', None) or 0, t_last)
    _late(L, late)


def _glint(L, g, cen, s0, s1, col, hi):
    gl = _real(L.glyphs)
    t = (L.ice_glint or g.a) + 0.25
    if t > g.t_out - 0.3:
        t = max(g.a + 0.5, g.t_out - 0.95)
    x0, x1 = gl[0].x, gl[-1].x
    tg = t + 0.6 * ((g.x + cen[0]) - x0) / max(1, x1 - x0)
    if not (s0 <= tg < s1 - 0.1):
        return ''
    return f"\\t({ms(tg - s0)},{ms(tg - s0 + 0.12)},\\1c{bgr(hi)})\\t({ms(tg - s0 + 0.12)},{ms(tg - s0 + 0.45)},\\1c{bgr(col)})"


def _floor(c, L, gl, span, who, done, cl, rnd):
    """the sheet of ice under the line, and the crystal words reflected in it."""
    fx, nm, P = L.fx, c.name, c.P
    pick = [g for g in span if who and g.ch == who] or [max(span, key=lambda g: g.b - g.a)]
    g0 = pick[0]
    t0 = g0.a + 0.08
    ink_bot = max((A.ink_box(A.comps(g, P))[3] for g in gl if A.comps(g, P)), default=g0.size * 0.55)
    top = P['y'] + ink_bot + 3
    cn_top = L.cn_y - P['cn_fs'] * 0.45
    th = max(5.0, min(12.0, cn_top - top - 2))
    X0, X1 = gl[0].x - gl[0].w / 2 - 14, gl[-1].x + gl[-1].w / 2 + 14
    sx = g0.x
    t_open = 0.65
    reveal = f"\\clip({sx - 2:.0f},{top - 4:.0f},{sx + 2:.0f},{top + th + 4:.0f})\\t(0,{ms(t_open)},0.5,\\clip({X0 - 2:.0f},{top - 4:.0f},{X1 + 2:.0f},{top + th + 4:.0f}))"
    # the sheet: a long thin lens of ice (thickest under the middle, tapering to nothing at both ends), cut into slanted
    # slabs, alternately lit and shaded, translucent, fading out toward the ends; its top edge catches a thin light
    mid, half = (X0 + X1) / 2, (X1 - X0) / 2
    thick = lambda x: th * max(0.0, 1 - abs((x - mid) / half) ** 3)
    cuts = [X0]
    while cuts[-1] < X1 - 40:
        cuts.append(min(X1, cuts[-1] + rnd.uniform(55, 100)))
    cuts[-1] = X1
    slabs = []
    for k, (a_, b_) in enumerate(zip(cuts, cuts[1:])):
        s_ = rnd.uniform(4, 9) * (1 if k % 2 else -1)
        xa, xb = a_ + (0 if k == 0 else s_), b_ + (0 if k == len(cuts) - 2 else s_)
        n = 6
        topl = [(xa + (xb - xa) * i / n, top) for i in range(n + 1)]
        bot = [(x_ - s_ if 0 < i < n or (i == 0 and k) or (i == n and k < len(cuts) - 2) else x_, top + thick(x_)) for i, (x_, _) in enumerate(topl)][::-1]
        poly = topl + bot
        u = abs((a_ + b_) / 2 - mid) / half
        alpha = int(0x88 + 0x68 * u ** 1.5)
        slabs.append((poly, mix(ICE_DEEP, WHITE, 0.25 + 0.35 * (k % 2)), alpha))
    t_break = {}
    for poly, col, al in slabs:
        mxs = sum(p[0] for p in poly) / len(poly)
        over = min(gl, key=lambda g: abs(g.x - mxs))
        e = ev(4, t0, over.t_end, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0.5\\1c{bgr(col)}\\3c{bgr(mix(CYAN, WHITE, .7))}"
               f"\\1a&H{al:02X}&\\3a&H{min(255, al + 0x30):02X}&\\blur0.6{reveal}\\p1", poly_d(poly) + "{\\p0}")
        e['_slab'] = (poly, col, over)
        fx.append(e)
    for k in range(10):                               # the light on the top edge, strongest in the middle
        u0, u1 = -1 + 0.2 * k, -1 + 0.2 * (k + 1)
        xa, xb = mid + u0 * (half - 8), mid + u1 * (half - 8)
        al = int(0x20 + 0xC0 * max(abs(u0), abs(u1)) ** 2)
        seg = [(xa, top - 0.5), (xb, top - 0.5), (xb, top + 0.6), (xa, top + 0.6)]
        fx.append(dict(ev(6, t0, gl[-1].t_end, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\1c{bgr(WHITE)}\\1a&H{min(255, al):02X}&\\blur0.6{reveal}\\p1",
                             poly_d(seg) + "{\\p0}"), _edge=True))
    # reflections: each crystal word flipped about the sheet's top, squashed to the sheet; appears when the word is crystal
    for g in gl:
        if id(g) not in done:
            continue
        fs, bx, t_ok = done[id(g)]
        reach = t0 + t_open * min(1.0, abs(g.x - sx) / max(1.0, max(sx - X0, X1 - sx))) ** 0.7
        ts_ = max(reach, t_ok)
        k = th / max(1.0, bx[3] - bx[1]) * 0.95
        at = A.pos(g, ts_)
        for polys, cen, b in fs:
            col = mix(ICE_DEEP, WHITE, 0.15 + 0.6 * b)
            ref = [[(at[0] + x, top + (bx[3] - y) * k) for x, y in p] for p in polys]
            fx.append(dict(ev(5, ts_, g.t_end, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\1c{bgr(col)}\\1a&HFF&\\t(0,200,\\1a&H30&)\\blur0.6"
                              f"\\clip({X0:.0f},{top:.0f},{X1:.0f},{top + th:.0f})\\p1",
                              ' '.join(poly_d(p) for p in ref) + "{\\p0}"), _ref=g))

    def breakup():
        for e in list(fx):
            if '_slab' in e:
                poly, col, over = e.pop('_slab')
                t = round(getattr(over, 'shatter_at', None) or over.t_out, 2)
                e['e'] = max(e['s'], t)
                mx = sum(p[0] for p in poly) / len(poly)
                halves = [[p for p in clip_poly(poly, 1, 0, mx)], [p for p in clip_poly(poly, -1, 0, -mx)]]
                _fall(fx, nm, t, 0.45, [h for h in halves if len(h) >= 3],
                      (4, f"\\bord0.5\\1c{bgr(col)}\\3c{bgr(WHITE)}\\1a&H78&\\3a&H70&\\blur0.5"), rnd, cl, drop=(6, 14))
            elif '_ref' in e:
                g = e.pop('_ref')
                t = round(getattr(g, 'shatter_at', None) or g.t_out, 2)
                e['e'] = max(e['s'], t)
            elif e.pop('_edge', False):
                e['e'] = max(e['s'], round(min(getattr(g, 'shatter_at', g.t_out) for g in gl), 2))
        fx[:] = [e for e in fx if e['e'] - e['s'] > 0.005]
    L.after_shatter = getattr(L, 'after_shatter', []) + [breakup]




GLASS_VERBS = {'晶化': V_crystallize}
