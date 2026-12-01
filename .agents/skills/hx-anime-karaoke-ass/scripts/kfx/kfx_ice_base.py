"""kfx ice base: what the 冰晶 verbs share (kfx_verbs_ice 霜华, kfx_verbs_ice_ridge 晶棱, kfx_verbs_ice_glass 晶化) and the
other verbs that draw on a glyph and must break with it under `离场: 碎` (kfx_verbs_sea / _light / _life / _gene).
Split out of kfx_verbs_ice.py on 2026-11-25 (hard rule: a file stays under 300 lines).

    ramp            alpha keys -> tags of one event (used with kfx_glyphart.follow)
    _end_at_shatter the overlay of a glyph ends on the frame the glyph breaks (kfx_shatter sets g.shatter_at)
    _fall           a drawn piece lets go: falls a little, turns a little, fades (how a drawing breaks with its line)
"""
from kfx_core import ev, ahex, clip_poly
from kfx_hit import poly_d
from kfx_draw import ms

FROST = (236, 248, 255)
CYAN = (118, 212, 255)
DEEP = (40, 104, 186)


# ---------------------------------------------------------------- shared

def ramp(keys, s0, s1, tag):
    """alpha keys [(t, 0..255)] as tags of an event over [s0, s1]: the value at s0, then one \\t per key segment."""
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (ta, va), (tb, vb) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                return va + (vb - va) * (0 if tb == ta else (t - ta) / (tb - ta))
        return keys[-1][1]
    out = f"\\{tag}{ahex(at(s0))}"
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        a, b = max(ta, s0), min(tb, s1)
        if b - a > 0.005 and abs(va - vb) > 0.5:
            out += f"\\t({ms(a - s0)},{ms(b - s0)},\\{tag}{ahex(at(b))})"
    return out


def _ink(cs):
    return [p for c in cs for p in c.polys()]


def _bands(polys, y0, y1, n):
    """the glyph's ink cut into n horizontal bands (local px), top first: a vertical gradient that moves with the glyph."""
    out = []
    for k in range(n):
        a, b = y0 + (y1 - y0) * k / n - (0.4 if k else 2), y0 + (y1 - y0) * (k + 1) / n + (0.4 if k < n - 1 else 2)
        ps = [q for q in (clip_poly(clip_poly(p, 0, 1, b), 0, -1, -a) for p in polys) if len(q) >= 3]
        out.append(ps)
    return out


def _end_at_shatter(L, g, evs):
    """the overlay of g ends on the frame its glyph breaks (kfx_shatter sets g.shatter_at)."""
    def f():
        t = getattr(g, 'shatter_at', None)
        if t is None:
            return
        for e in evs:
            if e['e'] > t:
                e['e'] = max(e['s'], round(t, 2))
        L.fx[:] = [e for e in L.fx if e['e'] - e['s'] > 0.005]
    L.after_shatter = getattr(L, 'after_shatter', []) + [f]


def _fall(fx, name, t0, life, polys_screen, tags, rnd, cap, drop=(12, 24), side=0.0):
    """a drawn piece (screen polys) lets go at t0: falls a little, turns a little (< 30 deg), fades."""
    for ps in polys_screen:
        cx = sum(p[0] for p in ps) / len(ps)
        cy = sum(p[1] for p in ps) / len(ps)
        loc = [(x - cx, y - cy) for x, y in ps]
        dx = side * rnd.uniform(4, 12) + rnd.uniform(-6, 6)
        dy = rnd.uniform(*drop)
        rz = rnd.uniform(-28, 28)
        fx.append(ev(tags[0], t0, t0 + life, 'FX', name, f"\\an7\\move({cx:.1f},{cy:.1f},{cx + dx:.1f},{cy + dy:.1f})"
                     f"\\shad0{tags[1]}\\t(0,{ms(life)},1.5,\\frz{rz:.0f})\\t({ms(life * 0.35)},{ms(life)},\\1a&HFF&\\3a&HFF&){cap}\\p1",
                     poly_d(loc) + "{\\p0}"))

