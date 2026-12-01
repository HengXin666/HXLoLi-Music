"""kfx formkit: shapes and timing helpers shared by the 物象字 verbs (kfx_verbs_light / _sea / _life / _gene).  (song-agnostic)

Why a kit: every 物象字 does the same four things around its own drawing, and getting any of them wrong is a defect
the user has already seen (README 坑 28 / 34 / 35):
  1. pick the parts of the glyph by shape (kfx_glyphart: dots / left / top / holes / a stroke's free tip),
  2. either draw ON the glyph and ride its pose (kfx_glyphart.follow; the real glyph stays, so `离场: 碎` still breaks it),
     or hide it for a window and draw its parts (kfx_glyphart.swap) - then it must come back before the line breaks,
     or the verb must break its own drawing (`own_break`),
  3. end on the frame the glyph breaks and let the drawing fall with the shards (`with_break`),
  4. shape the thing itself with fine layers (soft glow under, body, inner tone, a thin light edge), never one flat
     polygon (用户 2026-11-24/25: 粗糙 / 大块粗多边形 are rejected).
"""
import math
from kfx_core import ev, bgr, mix, WHITE, BLACK
from kfx_hit import poly_d
from kfx_draw import ms
import kfx_glyphart as A
from kfx_ice_base import _fall


# ---------------------------------------------------------------- shapes (local px, y down)

def circle(r, cx=0.0, cy=0.0, n=20):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ellipse(rx, ry, cx=0.0, cy=0.0, n=24):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def bez(p0, p1, p2, p3, n=10):
    out = []
    for k in range(n + 1):
        t = k / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def ribbon(path, w0, w1=None, cap=True):
    """a polyline drawn as a band whose width runs from w0 to w1 (tapers to a point when w1 = 0)."""
    w1 = w0 if w1 is None else w1
    n = len(path)
    L, R = [], []
    for k, (x, y) in enumerate(path):
        a, b = path[max(0, k - 1)], path[min(n - 1, k + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        d = math.hypot(tx, ty) or 1
        nx, ny = -ty / d, tx / d
        w = (w0 + (w1 - w0) * k / max(1, n - 1)) / 2
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    return L + R[::-1]


def leaf(length, width, n=10):
    """a leaf / feather vane: pointed at both ends, base at (0, 0), tip at (length, 0), widest a third along."""
    up = [(length * k / n, -width / 2 * math.sin(math.pi * (k / n) ** 0.8)) for k in range(n + 1)]
    dn = [(length * k / n, width / 2 * math.sin(math.pi * (k / n) ** 0.8) * 0.8) for k in range(n, -1, -1)]
    return up + dn[1:-1]


def rot(ps, deg, about=(0.0, 0.0)):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [(about[0] + (x - about[0]) * c - (y - about[1]) * s, about[1] + (x - about[0]) * s + (y - about[1]) * c) for x, y in ps]


def move(ps, dx, dy):
    return [(x + dx, y + dy) for x, y in ps]


def scale(ps, k, about=(0.0, 0.0)):
    return [(about[0] + (x - about[0]) * k, about[1] + (y - about[1]) * k) for x, y in ps]


def center(ps):
    return (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))


def box(ps):
    return (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps))


# ---------------------------------------------------------------- glyph parts

def holes(cs):
    """the glyph's windows (the counters of 目 田 口 ...), local px, largest first."""
    return sorted((h for c in cs for h in c.holes), key=lambda h: -abs(A.area(h)))


def up_tips(cs, need=16.0, side=6.0):
    """places on top of a stroke with open air above (a pocket a sprout / flame can stand in without touching another
    stroke): [(point, free height)], local px, the roomiest first. A point qualifies when its outline faces up."""
    out = []
    bx = A.ink_box(cs)
    inside = lambda q: any(A.inside(q, c.outer) and not any(A.inside(q, h) for h in c.holes) for c in cs)
    for c in cs:
        p = c.outer
        n = len(p)
        for k in range(0, n, 2):
            (x0, y0), (x1, y1) = p[k - 1], p[(k + 1) % n]
            x, y = p[k]
            if abs(y1 - y0) > abs(x1 - x0) * 0.35 or y > bx[1] + (bx[3] - bx[1]) * 0.6:
                continue
            if not inside((x, y + 1.5)) or inside((x, y - 1.5)):
                continue
            hgt = 0.0
            while hgt < need * 1.6 and not any(inside((x + dx, y - 2 - hgt)) for dx in (-side, 0, side)):
                hgt += 1.0
            if hgt >= need:
                out.append(((x, y), hgt))
    out.sort(key=lambda q: (-min(q[1], need * 1.4), -q[0][0]))
    return out


# ---------------------------------------------------------------- drawing and breaking with the line

def put(fx, name, layer, t0, t1, at, polys, tags, style='FX'):
    e = ev(layer, t0, t1, style, name, f"\\an7\\pos({at[0]:.1f},{at[1]:.1f})\\shad0{tags}\\p1", A.d_of(polys) + "{\\p0}")
    fx.append(e)
    return e


def put_mv(fx, name, layer, t0, t1, a, b, polys, tags, m0=0, m1=None, style='FX'):
    m1 = ms(t1 - t0) if m1 is None else m1
    e = ev(layer, t0, t1, style, name, f"\\an7\\move({a[0]:.1f},{a[1]:.1f},{b[0]:.1f},{b[1]:.1f},{m0},{m1})\\shad0{tags}\\p1",
           A.d_of(polys) + "{\\p0}")
    fx.append(e)
    return e


def glow(col, b=3.0, bl=4.0, a1=0x90, a3=0xA8):
    return f"\\bord{b}\\1c{bgr(col)}\\3c{bgr(col)}\\1a&H{a1:02X}&\\3a&H{a3:02X}&\\blur{bl}"


def body(col, edge=None, b=0.7, bl=0.45, a1=0x00, a3=0x10):
    edge = edge or mix(col, BLACK, 0.45)
    return f"\\bord{b}\\1c{bgr(col)}\\3c{bgr(edge)}\\1a&H{a1:02X}&\\3a&H{a3:02X}&\\blur{bl}"


def flat(col, a=0x00, bl=0.4):
    return f"\\bord0\\1c{bgr(col)}\\1a&H{a:02X}&\\blur{bl}"


def broke_at(L, g):
    """when glyph g broke (kfx_shatter), or when the line broke if g was hidden by a verb, else its exit."""
    return getattr(g, 'shatter_at', None) or getattr(L, 'shatter_t0', None) or g.t_out


def with_break(L, g, evs, pieces=None, tags=None, cl='', rnd=None, drop=(10, 22)):
    """cut the events at the frame g breaks; pieces() -> screen polygons that then fall (kfx_ice_base._fall)."""
    def f():
        t = round(broke_at(L, g), 2)
        for e in evs:
            if e['e'] > t:
                e['e'] = max(e['s'], t)
        if pieces and rnd is not None and t > min((e['s'] for e in evs), default=t):
            life = max(0.3, min(0.6, g.t_end - t + 0.1))
            _fall(L.fx, evs[0]['n'] if evs else 'fx', t, life, pieces(t), tags, rnd, cl, drop=drop)
        L.fx[:] = [e for e in L.fx if e['e'] - e['s'] > 0.005]
    L.after_shatter = getattr(L, 'after_shatter', []) + [f]


def draw_rest(fx, name, c, g, t0, t1, at, cs, layers, cl, fade=(60, 60)):
    """the glyph's other components as the skin draws them (so a swap is invisible), and its ruby."""
    for lay, tags in layers:
        put(fx, name, lay, t0, t1, at, [p for x in cs for p in x.polys()], tags + f"\\fad({fade[0]},{fade[1]}){cl}")
    A.draw_ruby(fx, g, c.line, t0, t1, name.replace('fx:', 'ly:'), c.P, at)


def word_time(c, ch, default):
    """the note of the first glyph after the span whose text is `ch` (a verb ·<字> argument), else default."""
    if ch and ch.replace('.', '', 1).isdigit():
        return float(ch)
    if ch:
        last = c.span[-1]
        seen = False
        for g in c.line.glyphs:
            if g is last:
                seen = True
                continue
            if seen and g.ch == ch:
                return g.a
    return default


def drop_events(fx, evs, t, rnd, life=0.45):
    """a drawing that a verb held past the line's break (its glyph swapped out, so kfx_shatter skipped it): every
    event ends at t, and a copy of it drops a little, turns a little and fades over `life` - the way the shards go."""
    import re
    for e in list(evs):
        if e['e'] <= t or e['s'] >= t:
            if e['s'] >= t:
                e['e'] = e['s']
            continue
        e['e'] = round(t, 2)
        tx = re.sub(r"\\fad\(\d+,\d+\)", '', e['tx'])
        tx = re.sub(r"\\t\([^()]*(\([^()]*\))?[^()]*\)", '', tx)        # its own animation is over
        m = re.search(r"\\pos\(([-\d.]+),([-\d.]+)\)", tx)
        if not m:
            continue
        x, y = float(m.group(1)), float(m.group(2))
        dx, dy, rz = rnd.uniform(-8, 8), rnd.uniform(10, 22), rnd.uniform(-14, 14)
        tx = tx.replace(m.group(0), f"\\move({x:.1f},{y:.1f},{x + dx:.1f},{y + dy:.1f})\\org({x:.1f},{y:.1f})"
                        f"\\t(0,{ms(life)},1.4,\\frz{rz:.0f})\\t({ms(life * 0.3)},{ms(life)},\\alpha&HFF&)", 1)
        fx.append(dict(e, s=round(t, 2), e=round(t + life, 2), tx=tx))
    fx[:] = [e for e in fx if e['e'] - e['s'] > 0.005]
