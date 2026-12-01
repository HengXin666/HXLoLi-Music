"""kfx verbs: crystal closing in on the words and bursting off them (晶侵 晶缠) - the v7 growth, kept as it was.

Why (用户 2026-11-26, 罪恶王冠 v7): "1:03 背景是结晶向主角靠近, 一点一点长起来, 连身上都长起来, 后面又突然破碎, 配合斗争中打转".
v8 had moved these druses into the seam under the line along with 晶棱; the user corrected that (2026-11-26): "1:05 这里的特效
可以保持和之前的一样, 我是说结晶长出来的那种特效. 我之前没有提到你要改这里, 你要改的是另一处的." So this is the v7 code,
unchanged (positions, sizes, counts, growth, randomness): only the place the user names gets changed (README 坑 40).
Split out of kfx_verbs_mvcrys.py on 2026-11-26 (v8b) so 晶肤 can keep its v8 seam base and texture.

    晶侵             crystal grows from the edges of the lyric box toward the line, one cluster per beat, larger as it
                     gets nearer; it is still there when the next line comes (晶缠 picks it up).
    晶缠·<秒>         ... keeps growing toward this (shorter) line, then climbs onto it: its glyphs are covered by crystal
                     facets from the outside in; at <秒> (the picture's burst) all of it bursts off in a swirl and the
                     words, freed, twist once and settle.
"""
import random
from kfx_core import kf, ev, bgr, mix, WHITE
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_verbs_ice_glass import facets
from kfx_crys_kit import LAV, clip as _clip, screen as _screen, motes, burst as _burst


def spike_polys(Ln, w):
    """a crystal spike along +x from the origin: lit half and shaded half of a pointed prism (v7: no light sliver)."""
    s = 0.68
    return [(0, -w), (s * Ln, -w), (Ln, 0), (0, 0)], [(0, 0), (Ln, 0), (s * Ln, w), (0, w)]


def draw_spike(fx, nm, sp, pal, t0, t1, cl, grow=True, gone=None, lay=3):
    """sp = (base, ang deg on screen, length, half width, grow-start[, shade 0..1]); grows from its base, lives to t1;
    gone=(t, dur) turns it white and fades it (the crystal vanishing)."""
    base, ang, Ln, w, tg = sp[:5]
    k = sp[5] if len(sp) > 5 else 0.0
    lt, dk = mix(pal['lt'], pal['dk'], 0.35 * k), mix(pal['dk'], pal.get('deep', pal['dk']), 0.6 * k)
    for poly, col, al, edge in zip(spike_polys(Ln, w), (lt, dk), (0x10, 0x20), (pal['edge'], mix(pal['lt'], pal['dk'], .3))):
        a = max(t0, tg)
        gr = f"\\fscx1\\t(0,{ms(0.3)},0.5,\\fscx100)" if grow and tg >= t0 - 1e-6 else ''
        dz = ''
        if gone:
            td, dd = gone
            dz = f"\\t({ms(td - a)},{ms(td - a + dd * 0.4)},\\1c{bgr(WHITE)})\\t({ms(td - a + dd * 0.2)},{ms(td - a + dd)},\\1a&HFF&\\3a&HFF&\\blur2.5)"
        if t1 - a > 0.01:
            fx.append(ev(lay, a, t1, 'FX', nm, f"\\an7\\pos({base[0]:.1f},{base[1]:.1f})\\org({base[0]:.1f},{base[1]:.1f})\\frz{-ang:.1f}"
                         f"\\shad0\\bord0.8\\1c{bgr(col)}\\3c{bgr(edge)}\\1a&H{al:02X}&\\3a&H30&\\blur0.4{gr}{dz}{cl}\\p1", poly_d(poly) + "{\\p0}"))


def cluster(rnd, base, up, spread, n, lmin, lmax, wmin, wmax, tg, dt=0.06):
    """a crystal druse: n prisms fanned from one root (the longest near the middle, a few short ones at the foot),
    roots jittered along the ground, each its own shade; long ones first so the short ones sit in front."""
    out = []
    for i in range(n):
        u = (i / (n - 1) - 0.5) if n > 1 else 0.0
        ln = lmax - (lmax - lmin) * (abs(u) * 2) ** 1.3 * rnd.uniform(0.7, 1.0)
        if rnd.random() < 0.25:
            ln *= rnd.uniform(0.45, 0.7)
        w = max(wmin, min(wmax, ln * rnd.uniform(0.12, 0.17)))
        root = (base[0] + rnd.uniform(-0.3, 0.3) * lmax, base[1] + rnd.uniform(-2, 3))
        out.append((root, up + u * spread + rnd.uniform(-8, 8), ln, w, tg + dt * abs(u) * n, rnd.uniform(0, 1)))
    return sorted(out, key=lambda s: -s[2])


def _facet_layer(c, g, fs, bx, pal, t_on, rel_on, t_off, alpha=0x58, white_off=True, cut=None, tone=(0.1, 1.0)):
    """the glyph's ink as translucent crystal facets riding the glyph; facet k appears at rel_on(cen) and goes at t_off(cen)."""
    evs = []
    for polys, cen, b in fs:
        col = mix(mix(pal['deep'], pal['dk'], 0.5), pal['lt'], min(1.0, tone[0] + tone[1] * b) ** 1.3)
        ta, td = rel_on(cen), t_off(cen)
        if td - ta < 0.05:
            continue

        def anim(s0, s1, ta=ta, td=td, col=col):
            out = ramp([(ta, 255), (ta + 0.16, alpha), (td, alpha), (td + 0.3, 255)], s0, s1, '1a')
            out += ramp([(ta, 255), (ta + 0.16, 0x78), (td, 0x78), (td + 0.3, 255)], s0, s1, '3a')
            out += f"\\1c{bgr(WHITE if white_off and s0 >= td + 0.1 else col)}"
            if white_off:
                if s0 <= td < s1:
                    out += f"\\t({ms(td - s0)},{ms(td - s0 + 0.1)},\\1c{bgr(WHITE)})"
            return out
        evs += A.follow(c.line.fx, c.name, 5, g, ta, cut if cut else min(td + 0.32, g.t_end), polys,
                        f"\\bord0.7\\3c{bgr(pal['edge'])}\\blur0.4{_clip(c)}", anim)
    return evs


def _ends(gl):
    return gl[0].x - gl[0].w / 2 - 14, gl[-1].x + gl[-1].w / 2 + 14


def _creep(rnd, P, ts, frm, to, y, big):
    """one druse per time in ts on each side, from frm toward to along the line's foot, each a little nearer and taller,
    overlapping into one growing mass (the shot: crystal closing in a little at a time)."""
    out = []
    n = len(ts)
    for j, t in enumerate(ts):
        u = (j + 1) / n
        for side in (-1, 1):
            x = frm[side] + (to[side] - frm[side]) * u
            ln = big[0] + (big[1] - big[0]) * u
            out += cluster(rnd, (x, y), -90 - side * 30, 130, 7, ln * 0.3, ln, 4, 12, t)
    return out


def V_creep(c):
    """晶侵: see the module doc (底片 1:02.7-1:07 crystal closes in on 集 a little at a time)."""
    L, P = c.line, c.P
    gl = _real(L.glyphs)
    bts = [b for b in (P.get('beats') or []) if L.s <= b <= L.t_out - 0.15] or [L.s]
    b = P['box']
    xl, xr = _ends(gl)
    frm, to = {-1: b[0] + 22, 1: b[2] - 22}, {-1: max(b[0] + 30, xl - 8), 1: min(b[2] - 30, xr + 8)}
    y = P['y'] + gl[0].size * 0.5
    rnd = random.Random(L.idx * 31)
    sp = _creep(rnd, P, bts[::2] if len(bts) > 5 else bts, frm, to, y, (40, 74))
    P['_creep'] = dict(sp=sp, at=to, t=L.t_end, y=y)

    def late():
        for s in sp:
            draw_spike(L.fx, c.name, s, LAV, L.t_in, L.t_end, _clip(c))
    _late(L, late)


def V_bind(c):
    """晶缠·<秒>: see the module doc (底片 1:07-1:09.7 crystal climbs 集, 1:09.75 it bursts while they spin)."""
    L, P = c.line, c.P
    tb = float(c.arg(0))
    gl = _real(L.glyphs)
    st = P.get('_creep') or dict(sp=[], at={-1: P['box'][0] + 22, 1: P['box'][2] - 22}, t=L.t_in, y=P['y'] + gl[0].size * 0.5)
    tc = tb - 0.85
    xl, xr = _ends(gl)
    to = {-1: xl - 6, 1: xr + 6}
    rnd = random.Random(L.idx * 37)
    bts = [b for b in (P.get('beats') or []) if L.s - 0.01 <= b <= tc - 0.1]
    steps = sorted(set([round(t, 2) for b in bts for t in (b, b + 0.35) if t < tc - 0.05])) or [L.s]
    sp = _creep(rnd, P, steps, st['at'], to, st['y'], (70, 92))
    for side, g in ((-1, gl[0]), (1, gl[-1])):                  # spikes rooted at the outer glyphs' feet, up along them
        gx = g.x + side * g.w * 0.38
        sp += cluster(rnd, (gx, st['y'] - 2), -90 - side * 18, 40, 4, 22, 48, 4, 8, tc - 0.15)
    old = [(s[0], s[1], s[2], s[3], st['t'] - 1) for s in st['sp']]

    def late():
        fx, nm, cl = L.fx, c.name, _clip(c)
        for s in old:
            draw_spike(fx, nm, s, LAV, st['t'], tb, cl, grow=False)
        for s in sp:
            draw_spike(fx, nm, s, LAV, L.t_in, tb, cl)
        cx = (gl[0].x + gl[-1].x) / 2
        half = max(1.0, (gl[-1].x - gl[0].x) / 2 + 40)
        shards = []
        for g in gl:
            fs, bx = facets(g, P, rnd)
            if not fs:
                continue
            gx = g.x
            on = lambda cen, gx=gx: tc + 0.55 * (1 - min(1.0, abs(gx + cen[0] - cx) / half)) + 0.1 * (cen[1] - bx[1]) / max(1, bx[3] - bx[1])
            _facet_layer(c, g, fs, bx, LAV, tc, on, lambda cen: tb + 0.5, alpha=0x30, white_off=False, cut=tb, tone=(0.0, 0.7))
            at = A.pos(g, tb)
            for polys, cen, b in fs:
                if on(cen) < tb - 0.05:
                    col = mix(LAV['dk'], LAV['lt'], 0.2 + 0.8 * b)
                    shards += [([(at[0] + x, at[1] + y) for x, y in p], col) for p in polys if len(p) >= 3]
            g.tracks.append(kf((tb - 0.001, {}), (tb + 0.05, dict(sx=0.16, sy=0.16, rz=-5)), (tb + 0.2, dict(sx=-0.03, sy=-0.03, rz=3)),
                               (tb + 0.42, {})))
        for s in old + sp:
            for poly, col in zip(spike_polys(s[2], s[3]), (LAV['lt'], LAV['dk'])):
                shards.append((_screen(poly, s[0], s[1]), col))
        _burst(fx, nm, shards, tb, (cx, P['y']), rnd, cl)
        motes(fx, nm, [(cx + rnd.uniform(-half, half), P['y'] + rnd.uniform(-30, 30)) for _ in range(14)], tb, LAV, rnd, cl, rise=(30, 70), life=0.7)
    _late(L, late)


CRYSGROW_VERBS = {'晶侵': V_creep, '晶缠': V_bind}
