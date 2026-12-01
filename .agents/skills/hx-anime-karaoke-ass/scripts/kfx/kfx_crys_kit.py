"""kfx crystal kit: the drawing parts the crystal verbs share (kfx_verbs_mvcrys 晶肤, kfx_verbs_ice_ridge 晶棱; kfx_verbs_crysgrow
晶侵 晶缠 keep their own v7 prism/druse/facet drawing and borrow only clip/screen/motes/burst/LAV from here).
Split out of kfx_verbs_mvcrys.py on 2026-11-26 (v8: a file stays under 300 lines).

    seam / seam_box  the gap between the JP row and the CN row: where a crystal of the words grows (用户 2026-11-26:
                     "冰晶...在文本的上方太突兀了, 也不贴着文字. 我希望在...日语文本和中文文本中间那一块地方长出来").
                     Used by 晶棱 and 晶肤 only (晶侵/晶缠 stay where v7 had them, user 2026-11-26). A verb that grows something there first pushes its line's CN row down by a few px (room), so the
                     crystal has ~40 px and never touches the CN glyphs.
    draw_spike       one crystal prism (lit half, shaded half, a light sliver along the lit edge) growing from its root.
    cluster          a druse: prisms fanned from one root.
    facet_layer      a glyph's ink as crystal facets riding the glyph (kfx_glyphart.follow), with optional highlight planes.
    motes / burst    light motes rising; shards leaving in a swirl.
"""
import math
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import ms
from kfx_hit import poly_d
import kfx_glyphart as A
from kfx_ice_base import ramp

ICE = dict(lt=(236, 248, 255), dk=(96, 156, 236), deep=(30, 70, 168), edge=(255, 255, 255), mote=(200, 236, 255))
LAV = dict(lt=(248, 244, 255), dk=(146, 124, 214), deep=(70, 46, 138), edge=(255, 255, 255), mote=(236, 226, 255))


def clip(c, m=12):
    """the lyric box + 5 % (P['box']) less a margin: kfx_check K2 measures its own box a few px tighter."""
    b = c.P.get('box')
    return '' if not b else '\\clip(%d,%d,%d,%d)' % (round(b[0] + m), round(b[1] + m), round(b[2] - m), round(b[3] - m))


# ---------------------------------------------------------------- the seam between the JP row and the CN row

def seam(L, P, room=14):
    """make room in the seam for this line: its CN row moves down `room` px (once; the largest asked wins)."""
    r = max(getattr(L, 'seam_room', 0), room)
    L.seam_room = r
    L.cn_y = P['y'] + P['cn_dy'] + r


def foot(g, P):
    """the glyph's ink bottom on screen at rest."""
    cs = A.comps(g, P)
    return g.y + (A.ink_box(cs)[3] if cs else g.size * 0.45)


def seam_box(L, P, gl):
    """(top, bottom, cn_x0, cn_x1): top = the lowest JP ink foot + 3, bottom = 3 px over the CN glyph tops, and the CN
    row's horizontal extent (outside it the seam is open downward too)."""
    top = max(foot(g, P) for g in gl) + 3
    bot = L.cn_y - P['cn_fs'] * 0.36 - 3
    half = len(L.cn) * P['cn_fs'] * 0.375 + 4
    return top, bot, P['cx'] - half, P['cx'] + half


# ---------------------------------------------------------------- prisms and druses

def spike_polys(Ln, w):
    """a crystal spike along +x from the origin: lit half and shaded half of a pointed prism, and a light sliver."""
    s = 0.68
    lit = [(0, -w), (s * Ln, -w), (Ln, 0), (0, 0)]
    sh = [(0, 0), (Ln, 0), (s * Ln, w), (0, w)]
    sl = [(Ln * 0.08, -w * 0.72), (s * Ln * 0.98, -w * 0.72), (Ln * 0.9, -w * 0.12), (Ln * 0.08, -w * 0.3)]
    return lit, sh, sl


def screen(poly, base, ang):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(base[0] + x * c - y * s, base[1] + x * s + y * c) for x, y in poly]


def draw_spike(fx, nm, sp, pal, t0, t1, cl, grow=True, gone=None, lay=3, sliver=True):
    """sp = (base, ang deg on screen, length, half width, grow-start[, shade 0..1]); grows from its base, lives to t1;
    gone=(t, dur) turns it white and fades it (the crystal vanishing)."""
    base, ang, Ln, w, tg = sp[:5]
    k = sp[5] if len(sp) > 5 else 0.0
    lt, dk = mix(pal['lt'], pal['dk'], 0.35 * k), mix(pal['dk'], pal.get('deep', pal['dk']), 0.6 * k)
    lit, sh, sl = spike_polys(Ln, w)
    parts = [(lit, lt, 0x10, pal['edge'], 0.8), (sh, dk, 0x18, mix(pal['lt'], pal['dk'], .3), 0.8)]
    if sliver and Ln > 24:
        parts.append((sl, WHITE, 0x40, WHITE, 0))
    a = max(t0, tg)
    for j, (poly, col, al, edge, bd) in enumerate(parts):
        gr = f"\\fscx1\\t(0,{ms(0.3)},0.5,\\fscx100)" if grow and tg >= t0 - 1e-6 else ''
        dz = ''
        if gone:
            td, dd = gone
            dz = (f"\\t({ms(td - a)},{ms(td - a + dd * 0.4)},\\1c{bgr(WHITE)})"
                  f"\\t({ms(td - a + dd * 0.2)},{ms(td - a + dd)},\\1a&HFF&\\3a&HFF&\\blur2.5)")
        if t1 - a > 0.01:
            fx.append(ev(lay + (1 if j == 2 else 0), a, t1, 'FX', nm, f"\\an7\\pos({base[0]:.1f},{base[1]:.1f})\\org({base[0]:.1f},{base[1]:.1f})"
                         f"\\frz{-ang:.1f}\\shad0\\bord{bd}\\1c{bgr(col)}\\3c{bgr(edge)}\\1a&H{al:02X}&\\3a&H30&\\blur{0.4 if j < 2 else 0.8}{gr}{dz}{cl}\\p1",
                         poly_d(poly) + "{\\p0}"))


def cluster(rnd, base, up, spread, n, lmin, lmax, wmin, wmax, tg, dt=0.06):
    """a crystal druse: n prisms fanned from one root (the longest near the middle), roots jittered, each its own shade;
    long ones first so the short ones sit in front."""
    out = []
    for i in range(n):
        u = (i / (n - 1) - 0.5) if n > 1 else 0.0
        ln = lmax - (lmax - lmin) * (abs(u) * 2) ** 1.3 * rnd.uniform(0.7, 1.0)
        if rnd.random() < 0.2:
            ln *= rnd.uniform(0.5, 0.75)
        w = max(wmin, min(wmax, ln * rnd.uniform(0.13, 0.18)))
        root = (base[0] + rnd.uniform(-0.12, 0.12) * lmax, base[1] + rnd.uniform(-1.5, 1.5))
        out.append((root, up + u * spread + rnd.uniform(-4, 4), ln, w, tg + dt * abs(u) * n, rnd.uniform(0, 1)))
    return sorted(out, key=lambda s: -s[2])


def fit_height(sp, ymin, ymax):
    """shorten a prism so its tip and its flanks stay inside [ymin, ymax] (the seam)."""
    base, ang, Ln, w = sp[:4]
    s = math.sin(math.radians(ang))
    room = (base[1] - ymin) if s < 0 else (ymax - base[1])
    lim = (room - w * abs(math.cos(math.radians(ang)))) / max(0.05, abs(s))
    return (base, ang, max(8.0, min(Ln, lim)), w) + tuple(sp[4:])


def motes(fx, nm, pts, t, pal, rnd, cl, rise=(18, 40), life=0.55, size=(1.6, 2.8)):
    for (x, y) in pts:
        r = rnd.uniform(*size)
        d = [(0, -r * 1.6), (r, 0), (0, r * 1.6), (-r, 0)]
        dx, dy = rnd.uniform(-8, 8), -rnd.uniform(*rise)
        fx.append(ev(6, t, t + life, 'FX', nm, f"\\an7\\move({x:.1f},{y:.1f},{x + dx:.1f},{y + dy:.1f})\\shad0\\bord1\\1c{bgr(WHITE)}"
                     f"\\3c{bgr(pal['mote'])}\\3a&H60&\\blur0.8\\t({ms(life * 0.3)},{ms(life)},\\1a&HFF&\\3a&HFF&){cl}\\p1", poly_d(d) + "{\\p0}"))


def simp(polys, tol=0.6):
    """facet / ink polygons simplified (a facet is drawn small and translucent: 0.6 px is invisible, the file is far smaller)."""
    from kfx_shatter import simplify
    return [[(round(x * 2) / 2, round(y * 2) / 2) for x, y in simplify(p, tol)] for p in polys if len(p) >= 3]


def _shrink(p, k):
    cx = sum(x for x, _ in p) / len(p)
    cy = sum(y for _, y in p) / len(p)
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in p]


def facet_layer(c, g, fs, bx, pal, rel_on, t_off, alpha=0x58, white_off=True, cut=None, tone=(0.1, 1.0), edge=(0.7, 0x78),
                planes=0.0, layer=5, sung=None):
    """the glyph's ink as translucent crystal facets riding the glyph; facet k appears at rel_on(cen), goes at t_off(cen).
    tone = (base, span) of the deep->light shade by the facet's light; edge = (border px, its alpha): the facet edges are
    the lines of light that make a crystal read as crystal. planes > 0: the brightest facets also get a white inner
    plane (the facet shrunk to 45 %) - the light caught inside the crystal. sung=(a, b): before a the facets are a shade
    darker and light up over the note (the karaoke still reads through the crystal)."""
    evs = []
    y0, y1 = (bx[1], bx[3]) if bx else (-1, 1)
    for polys, cen, b in fs:
        polys = simp(polys)
        v = 1 - (cen[1] - y0) / max(1, y1 - y0)                      # 1 at the top: lighter (lit from above)
        col = mix(mix(pal['deep'], pal['dk'], 0.5), pal['lt'], max(0.0, min(1.0, tone[0] + tone[1] * (0.7 * b + 0.3 * v))) ** 1.3)
        ta, td = rel_on(cen), t_off(cen)
        if td - ta < 0.05:
            continue
        end = cut if cut else min(td + 0.32, g.t_end)

        def anim(s0, s1, ta=ta, td=td, col=col, al=alpha, ea=edge[1]):
            out = ramp([(ta, 255), (ta + 0.16, al), (td, al), (td + 0.3, 255)], s0, s1, '1a')
            out += ramp([(ta, 255), (ta + 0.16, ea), (td, ea), (td + 0.3, 255)], s0, s1, '3a')
            if sung and s0 < sung[0] and not (white_off and s0 >= td + 0.1):
                dim = mix(col, pal['deep'], 0.45)
                out += f"\\1c{bgr(dim)}"
                if s1 > sung[0]:
                    out += f"\\t({ms(sung[0] - s0)},{ms(sung[1] - s0)},\\1c{bgr(col)})"
            else:
                out += f"\\1c{bgr(WHITE if white_off and s0 >= td + 0.1 else col)}"
            if white_off and s0 <= td < s1:
                out += f"\\t({ms(td - s0)},{ms(td - s0 + 0.1)},\\1c{bgr(WHITE)})"
            return out
        evs += A.follow(c.line.fx, c.name, layer, g, ta, end, polys, f"\\bord{edge[0]}\\3c{bgr(pal['edge'])}\\blur0.4{clip(c)}", anim)
        if planes and b > 1 - planes:
            inner = [_shrink(p, 0.45) for p in polys if len(p) >= 3]
            evs += A.follow(c.line.fx, c.name, layer + 1, g, ta + 0.1, end, inner, f"\\bord0\\1c{bgr(WHITE)}\\blur0.8{clip(c)}",
                            lambda s0, s1, ta=ta, td=td: ramp([(ta + 0.1, 255), (ta + 0.3, 0x50), (td, 0x50), (td + 0.2, 255)], s0, s1, '1a'))
    return evs


def burst(fx, nm, shards, t, c0, rnd, cl, life=0.62):
    """the crystal leaves in a swirl: outward from c0 plus a turn (counter-clockwise), each piece turning on itself
    < 80 deg, fading in the second half."""
    for poly, col in shards:
        mx = sum(p[0] for p in poly) / len(poly)
        my = sum(p[1] for p in poly) / len(poly)
        rx, ry = mx - c0[0], (my - c0[1]) * 2.2
        m = math.hypot(rx, ry) or 1.0
        rx, ry = rx / m, ry / m
        sp = rnd.uniform(90, 200)
        sw = rnd.uniform(70, 140)
        vx, vy = rx * sp + ry * sw, ry * sp * 0.6 - rx * sw * 0.6
        loc = [(x - mx, y - my) for x, y in poly]
        rz = rnd.uniform(35, 75) * (1 if rnd.random() < 0.8 else -1)
        fx.append(ev(6, t, t + life, 'FX', nm, f"\\an7\\move({mx:.1f},{my:.1f},{mx + vx * life:.1f},{my + vy * life:.1f})\\shad0\\bord0.7"
                     f"\\1c{bgr(col)}\\3c{bgr(WHITE)}\\1a&H20&\\3a&H40&\\blur0.4\\t(0,{ms(life)},0.7,\\frz{rz:.0f})"
                     f"\\t({ms(life * 0.45)},{ms(life)},\\1a&HFF&\\3a&HFF&){cl}\\p1", poly_d(loc) + "{\\p0}"))
