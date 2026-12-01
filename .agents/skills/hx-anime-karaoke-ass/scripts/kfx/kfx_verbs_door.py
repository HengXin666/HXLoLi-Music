"""kfx door verb (adrenaline!!!, エロマンガ先生 ED, 2026-11-28; split from kfx_verbs_laundry to keep files <= 300 lines).

    越境[·大][·<字>]  crossing the line of the door (境界線 = 紗霧's door): a thin seam of warm light stands in the gap
               left of <字> (default the span's first glyph), brighter on each bar head; on <字>'s note the door opens -
               a band of warm light sweeps from the seam to the line's end BEHIND the glyphs (fast then slow, 0.4 s), its
               leading edge a white core; each glyph lights up when the front reaches it (warm glow on its own ink, then
               the outside colour). ·大: wider, longer, the lit glyphs step up 8 px and grow 12 % on the first frame,
               the whole line brightens once. v2 2026-11-28: v1 was only a flare at the seam; at 1:05 it read as a
               cursor, not a door opening.
"""
from kfx_core import bgr, mix, WHITE, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_ice_base import ramp
import kfx_glyphart as A

SEAM, OUTSIDE = (255, 226, 170), (200, 232, 255)


def _word_glyph(c, gl):
    for a in c.args:
        if a and a != '大':
            for g in gl:
                if g.ch == a:
                    return g
    return gl[0]


def V_cross(c):
    """越境[·大][·<字>]: see the module doc."""
    L, cl = c.line, _clip(c)
    big = '大' in c.args
    span = [g for g in _real(c.span)]
    allg = _real(L.glyphs)
    if not span:
        return
    gate = _word_glyph(c, span)
    SEAM, OUTSIDE = mix(L.color, WHITE, 0.72), mix(L.color, WHITE, 0.45)   # v2: the line's own light, no warm on cold
    T = gate.a
    right = [g for g in allg if g.x > gate.x - 1 and g.t_in < T < g.t_out - 0.2]
    xe0 = max(g.x + g.w / 2 for g in allg) if allg else gate.x
    sw = 0.5 if big else 0.4

    def front(g):                                   # when the sweep's front reaches g (inverse of 1-(1-u)^3)
        f = max(0.0, min(1.0, (g.x - gate.x + gate.w) / max(1.0, xe0 - gate.x + gate.w)))
        return T + sw * (1 - (1 - f) ** (1 / 3))
    for k, g in enumerate(right):
        t = front(g)
        g.dim.append((t + 0.35, mix(OUTSIDE, WHITE, .35) if big else OUTSIDE))
        if big:
            add(g, (t - 0.01, {}), (t + 0.03, dict(dy=-8, sx=0.12, sy=0.12)), (t + 0.3, dict(dy=-8)), (g.t_out, dict(dy=-8)))
        else:
            add(g, (t - 0.01, {}), (t + 0.05, dict(dy=-4)), (t + 0.35, {}))
    if big:
        for g in allg:
            if g.t_in < T < g.t_out:
                g.glow = max(g.glow, 0.6)

    def late():
        prev = [g for g in allg if g.x < gate.x - 1]
        v = total(gate.tracks, T)
        sx = (gate.x + v['dx'] - gate.w / 2 + (max(g.x + g.w / 2 for g in prev) if prev else gate.x - gate.w)) / 2 if prev else gate.x - gate.w * 0.62
        h = gate.size * 0.78
        top, bot = gate.y - h, gate.y + h * 0.75
        seam = f"m {sx - 1.2:.1f} {top:.1f} l {sx + 1.2:.1f} {top:.1f} {sx + 1.2:.1f} {bot:.1f} {sx - 1.2:.1f} {bot:.1f} "
        t0 = min(g.t_in for g in allg)
        from kfx_motif import beats_in, is_down
        bl = [b for k, b in beats_in(c.P, t0, T) if is_down(c.P, k)]     # bar heads only: K1 counts alpha swings
        keys = [(t0, 0xD0)]
        for b in bl:
            keys += [(b, 0xD0), (b + 0.02, 0x70), (b + 0.3, 0xD0)]
        keys.append((T, 0xC0))
        for lay, tags in ((0, f"\\bord6\\blur7\\1c{bgr(SEAM)}\\3c{bgr(SEAM)}"), (1, f"\\bord0\\blur1\\1c{bgr(WHITE)}")):
            L.fx.append(ev(lay, t0, T, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0{tags}{ramp(keys, t0, T, 'alpha')}{cl}\\p1", seam + "{\\p0}"))
        life = 0.9 if big else 0.6
        wide = 22 if big else 12
        for k in range(8):                          # the flare: the gap opens, 先快后慢, then fades
            u = 1 - 0.65 ** (k + 1)
            w = 1.2 + wide * u
            d = f"m {sx - w * 0.3:.1f} {top - 6 * u:.1f} l {sx + w:.1f} {top - 6 * u:.1f} {sx + w:.1f} {bot + 6 * u:.1f} {sx - w * 0.3:.1f} {bot + 6 * u:.1f} "
            s0, s1 = T + life * k / 8, T + life * (k + 1) / 8
            a = int(0x30 + 0xCF * (k / 8) ** 1.5)
            L.fx.append(ev(0, s0, s1, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord{8 + 6 * u:.1f}\\blur{9 + 6 * u:.1f}\\1c{bgr(SEAM)}\\3c{bgr(SEAM)}\\alpha&H{a:02X}&{cl}\\p1", d + "{\\p0}"))
            L.fx.append(ev(1, s0, s1, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur1.5\\1c{bgr(WHITE)}\\alpha&H{min(255, a + 0x20):02X}&{cl}\\p1", seam + "{\\p0}"))
        # the door opens: a band of warm light sweeps from the seam to the line's end behind the glyphs (先快后慢,
        # 0.5 s), stays a moment and fades; its leading edge is a white core. Drawn behind the glyphs, inside the band.
        xe = max(g.x + g.w / 2 for g in allg) + gate.size * 0.35
        sweep, hold, fade = (0.5, 0.5, 1.1) if big else (0.4, 0.2, 0.7)
        nfr = int((sweep + hold + fade) * 30)
        for k in range(nfr):
            tt = k / 30
            u = min(1.0, tt / sweep)
            u = 1 - (1 - u) ** 3
            xr = sx + (xe - sx) * u
            if tt < sweep + hold:
                a = 0x58 if big else 0x80
            else:
                a = int((0x58 if big else 0x80) + (0xFF - (0x58 if big else 0x80)) * min(1, (tt - sweep - hold) / fade))
            sk = 10
            d = f"m {sx:.1f} {top - 4:.1f} l {xr + sk:.1f} {top - 4:.1f} {xr - sk:.1f} {bot + 4:.1f} {sx:.1f} {bot + 4:.1f} "
            s0, s1 = T + tt, T + tt + 1 / 30
            L.fx.append(ev(0, s0, s1, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur{10 if big else 7}\\1c{bgr(SEAM)}\\alpha&H{a:02X}&{cl}\\p1", d + "{\\p0}"))
            if u < 0.999:
                e = f"m {xr + sk - 2:.1f} {top - 6:.1f} l {xr + sk + 2:.1f} {top - 6:.1f} {xr - sk + 2:.1f} {bot + 6:.1f} {xr - sk - 2:.1f} {bot + 6:.1f} "
                L.fx.append(ev(1, s0, s1, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord{4 if big else 3}\\blur4\\1c{bgr(WHITE)}\\3c{bgr(SEAM)}\\alpha&H20&{cl}\\p1", e + "{\\p0}"))
        for k, g in enumerate(right):               # the light reaches each glyph: warm glow on its own ink
            polys = _ink(g, c.P)
            if not polys:
                continue
            t = front(g)
            A.follow(L.fx, c.name, 0, g, t, min(t + 0.7, g.t_out), polys, f"\\bord{12 if big else 8}\\1c{bgr(SEAM)}\\3c{bgr(SEAM)}\\blur10{cl}",
                     lambda s0, s1, t=t: ramp([(t, 0x18 if big else 0x50), (t + 0.25, 0x30 if big else 0x70), (t + 1.0, 0xFF)], s0, s1, 'alpha'))
    _late(L, late)



DOOR_VERBS = {'越境': V_cross}
