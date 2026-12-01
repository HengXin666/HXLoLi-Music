"""kfx verbs: 物象字 of light - the light a word holds, without fire. (2026-11-25, first used on 罪恶王冠 OP2 v5)

    字明   明 ...  明 is 日 (sun) + 月 (moon). On the note the sun's windows light up warm and a soft warm halo stands
           around the 日; on ·<字> (the word they fight with, e.g. ·奪) and the
           beats after it the two halves are pulled apart and snap back, one tug a beat, and each tug the light is
           weaker; on the last it is out. Before the line leaves, the halves are whole again and the real glyph is back.

Why no flame: fire / burning were rejected on オンリー (README 坑 6) and stay rejected; 灯 in the same song was left alone.
The light here is inside the glyph's own windows, not a glowing ball beside the word (the red light ball was rejected
on オンリー too): it reads as "the light inside 明" because it has the shape of 日's windows."""
from kfx_core import bgr, mix, WHITE, BLACK
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
from kfx_verbs_form import _beat, _beats, _layers
import kfx_glyphart as A
import kfx_formkit as K

WARM = (255, 196, 92)
AMBER = (196, 108, 24)


def V_glyph_light(c):
    """字明: the sun half of 明 holds a light; the two halves are fought over (pulled apart a beat at a time from ·<字>)
    and the light weakens with every tug until it is out."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    if len(cs) < 2:
        return
    sun = min(cs, key=lambda x: x.c[0])
    moon = max(cs, key=lambda x: x.c[0])
    if not sun.holes:
        return
    L = c.line
    bt = _beat(c)
    a = g.a
    t_back = g.t_out - 0.14
    if t_back - a < 1.2:
        return
    t_fight = K.word_time(c, c.arg(0), a + 2 * bt)
    tugs = _beats(c, t_fight - 0.1, t_back - 0.35)[:3] or [min(t_fight, t_back - 0.6)]
    A.swap(g, a - 0.02, t_back)

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        at = A.pos(g, a - 0.07)
        lay = _layers(c, g)
        A.draw_ruby(fx, g, L, a - 0.08, t_back + 0.06, nm.replace('fx:', 'ly:'), c.P, at)
        # positions of each half over time: still, then a tug on each beat (out on the beat, back after it)
        keys = [(a - 0.08, 0.0)]
        for b in tugs:
            keys += [(b - 0.12, 0.0), (b + 0.04, 5.0), (b + 0.34, 0.0)]
        keys.append((t_back + 0.06, 0.0))
        keys = sorted(keys)
        n = len(tugs)
        lvl = lambda t: max(0.0, 1.0 - sum(1 for b in tugs if b + 0.04 <= t + 1e-6) / n)

        def half(comp, sgn, extra):
            loc = [[(px - comp.c[0], py - comp.c[1]) for px, py in p] for p in comp.polys()]
            for (t0, d0), (t1, d1) in zip(keys, keys[1:]):
                if t1 - t0 < 0.01:
                    continue
                p0 = (at[0] + comp.c[0] + sgn * d0, at[1] + comp.c[1])
                p1 = (at[0] + comp.c[0] + sgn * d1, at[1] + comp.c[1])
                fd = "\\fad(60,0)" if t0 < a else ("\\fad(0,60)" if t1 > t_back else '')
                for lay_, tags in lay:
                    K.put_mv(fx, nm, lay_, t0, t1, p0, p1, loc, tags + fd + cl)
                extra(t0, t1, p0, p1)

        def sun_light(t0, t1, p0, p1):
            if t1 <= a or lvl(t0) <= 0.0:
                return
            k0 = lvl(t0)
            win = [[(px - sun.c[0], py - sun.c[1]) for px, py in h] for h in sun.holes]
            al = lambda k: int(0xFF - (0xFF - 0x18) * k)
            gl = lambda k: int(0xFF - (0xFF - 0x48) * k)
            dur = ms(t1 - t0)
            on = "\\alpha&HFF&\\t(0,220,\\alpha&H{:02X}&)".format(al(k0)) if t0 < a + 0.01 else ''
            off = f"\\t({max(0, dur - 140)},{dur},\\1a&H{al(lvl(t1)):02X}&)" if lvl(t1) < k0 else ''
            K.put_mv(fx, nm, 5, max(t0, a), t1, p0, p1, win, f"\\bord0.7\\1c{bgr(WARM)}\\3c{bgr(AMBER)}\\1a&H{al(k0):02X}&\\3a&H{al(k0):02X}&\\blur0.5{on}{off.replace('1a', '3a') if off else ''}{off}{cl}")
            K.put_mv(fx, nm, 5, max(t0, a), t1, p0, p1, win, f"\\bord2.2\\1c{bgr(WARM)}\\3c{bgr(WARM)}\\1a&HFF&\\3a&H{min(255, al(k0) + 0x50):02X}&\\blur2.6"
                     + ("\\3a&HFF&\\t(0,220,\\3a&H{:02X}&)".format(min(255, al(k0) + 0x50)) if t0 < a + 0.01 else '')
                     + (f"\\t({max(0, dur - 140)},{dur},\\3a&H{min(255, al(lvl(t1)) + 0x50):02X}&)" if lvl(t1) < k0 else '') + cl)
            halo = K.ellipse((sun.box[2] - sun.box[0]) * 0.95, (sun.box[3] - sun.box[1]) * 0.7, n=28)
            offh = f"\\t({max(0, dur - 140)},{dur},\\1a&H{gl(lvl(t1)):02X}&)" if lvl(t1) < k0 else ''
            K.put_mv(fx, nm, 0, max(t0, a), t1, p0, p1, [halo], f"\\bord0\\1c{bgr(mix(WARM, c.col, .25))}\\1a&H{gl(k0):02X}&\\blur8"
                     + ("\\alpha&HFF&\\t(0,260,\\alpha&H{:02X}&)".format(gl(k0)) if t0 < a + 0.01 else '') + offh + cl)

        half(sun, -1, sun_light)
        half(moon, 1, lambda *a_: None)   # (silver in the moon's windows read as grey fill at real size: left out)
        for x in cs:
            if x is not sun and x is not moon:
                loc = [[(px - x.c[0], py - x.c[1]) for px, py in p] for p in x.polys()]
                for lay_, tags in lay:
                    K.put(fx, nm, lay_, a - 0.08, t_back + 0.06, (at[0] + x.c[0], at[1] + x.c[1]), loc, tags + f"\\fad(60,60){cl}")
    _late(L, late)


LIGHT_VERBS = {'字明': V_glyph_light}
