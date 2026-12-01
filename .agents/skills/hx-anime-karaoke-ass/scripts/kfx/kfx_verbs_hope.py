"""kfx verbs: light that ends a song well - a line leaves into light instead of breaking, a line comes out of light.

Why (用户 2026-11-26, 罪恶王冠 v7 -> v8): "最后那一段渐渐有一种好起来的感觉, 这时候不应该用碎片了, 应该用希望之光, 给人这种氛围感".
A song-wide exit (全局 `离场: 碎`) is right for a song of breaking crystal, but the way a line leaves says what it feels like:
when the song turns toward hope (here from 悲しみの夜を超える時 on, the picture going from the red stage to white and gold
light), shards would say the opposite. So these lines leave the way light does: slow, warm, upward, without a flash.

    光收[·<秒>]   on the line's first patch; the whole line. No shatter for this line (it sets L.own_exit; kfx_build calls it
                 after every verb has posed the glyphs). Before each glyph leaves, a warm light rises through its ink from
                 the foot up; then the glyph lifts a few px and fades into a soft warm halo of its own shape that swells
                 and dims, while small motes of light rise from it and fade. <秒> = how long the halo and motes linger
                 (default 1.4); the glyphs themselves stretch their fade when the next line is far (never into it). When
                 the next line comes right away, the light stays small (motes start at the glyph tops, the halo is gone
                 before the new line is read). Anything another verb drew on a glyph fades with it.
    光生[·<秒>]   the line condenses out of warm light: each glyph's halo comes first, then the glyph rises out of it from
                 a blur; the whole line is readable <秒> (default 0.7) before its first note (an entrance is read before
                 it is sung). Refuses (ValueError) when the previous line leaves no room.
No flicker (every alpha runs one way), no turning, nothing over the CN row (motes rise upward only).
"""
import random
from kfx_core import kf, ev, bgr, mix, WHITE
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip

CORE, WARM, HALO = (255, 250, 236), (255, 220, 150), (255, 196, 96)


def _ink(g, P):
    from kfx_shatter import simplify
    return [[(round(x * 2) / 2, round(y * 2) / 2) for x, y in simplify(p, 0.7)] for cp in A.comps(g, P) for p in cp.polys()]


def _free(e):
    e['_free'] = True                    # lives past the line's end (kfx_build 特效跟行 leaves it), still clipped to the box
    return e


def _fade_others(L, mine):
    """what other verbs drew on the line fades with the glyphs (instead of breaking with them)."""
    t0 = min(g.t_out for g in L.glyphs)
    t1 = max(g.t_end for g in L.glyphs)
    for e in L.fx:
        if id(e) in mine or e.get('_free') or e['e'] <= t0 + 0.01:      # _free: a set piece that stays with the picture (金棒)
            continue
        e['e'] = min(e['e'], t1)
        a = max(0.0, t0 - e['s'])
        b = max(a + 0.05, t1 - e['s'])
        i = e['tx'].index('}')
        e['tx'] = e['tx'][:i] + f"\\t({ms(a)},{ms(b)},\\1a&HFF&\\3a&HFF&)" + e['tx'][i:]


# Agent Notes: 物件长在字脚下的缝里 (kfx_crys_kit.seam), 离场跟情绪走 (光收 不碎), 纹理原大可见; 新动作默认关
# .agents/notes/implemented/feature/2026-11-26-kfx-seam-hope-v8.md
def V_light_exit(c):
    """光收[·<秒>]: see the module doc."""
    L, P = c.line, c.P
    if getattr(L, 'own_exit', None):
        return
    linger = float(c.arg(0, 1.4))
    gl = _real(L.glyphs)
    nxt = [x for x in (P.get('_lines') or []) if x.idx == L.idx + 1]
    nx_in = min((g.t_in for g in nxt[0].glyphs), default=1e9) if nxt else 1e9
    if nxt:                                   # the next line may still move its entrance earlier (登场 / 光生 need ~1.7 s)
        nx_in = min(nx_in, nxt[0].s - 1.75)
    near = nx_in - max(g.t_out for g in gl) < 0.6

    def run():
        fx, nm, cl = L.fx, c.name, clip(c)
        rnd = random.Random(L.idx * 113 + 1)
        mine = set()
        t_out = min(g.t_out for g in gl)
        if not near:                                 # room: the words take their time to go
            t_end = min(nx_in - 0.08, t_out + max(0.9, min(2.4, linger * 1.5)))
            for g in L.glyphs:
                g.t_end = max(g.t_end, round(t_end, 2))
            L.t_end = max(L.t_end, max(g.t_end for g in L.glyphs))
        for k, g in enumerate(gl):
            to, te = g.t_out, g.t_end
            d = te - to
            g.tracks.append(kf((to, {}), (to + d * 0.35, dict(dy=-3, sx=0.02, sy=0.04, bl=0.6)),
                               (te, dict(dy=-10 if not near else -6, sx=0.06, sy=0.1, am=-1, bl=4))))
            polys = _ink(g, P)
            if not polys:
                continue
            tl = max(g.b + 0.02, to - 0.55)
            at = A.pos(g, tl)
            bx = A.ink_box(A.comps(g, P))
            x0, x1 = at[0] + bx[0] - 6, at[0] + bx[2] + 6
            yb, yt = at[1] + bx[3] + 4, at[1] + bx[1] - 4
            # 1. warm light rising through the ink from the foot up
            for e in A.follow(fx, nm, 5, g, tl, te, polys,
                              f"\\bord2.2\\1c{bgr(CORE)}\\3c{bgr(WARM)}\\blur1.6\\clip({x0:.0f},{yb:.0f},{x1:.0f},{yb:.0f})",
                              lambda s0, s1, tl=tl, to=to, te=te: (ramp([(tl, 0x90), (to, 0x30), (te, 255)], s0, s1, '1a')
                                                                   + ramp([(tl, 0xB0), (to, 0x50), (te, 255)], s0, s1, '3a')
                                                                   + (f"\\t({ms(max(0, tl - s0))},{ms(max(0.05, to - s0))},0.6,\\clip({x0:.0f},{yt:.0f},{x1:.0f},{yb:.0f}))"
                                                                      if s0 < to else f"\\clip({x0:.0f},{yt:.0f},{x1:.0f},{yb:.0f})"))):
                mine.add(id(e))
            # 2. the halo of the glyph's own shape that swells and dims (left where the glyph was)
            ha = A.pos(g, to)
            h_end = min(to + linger + 0.4, nx_in + 0.1)          # gone before the next line is read
            # v9 (坑 45): never past the next line's entrance + 0.15 s, even when that leaves the halo under 0.4 s - the
            # whole-line hand-over (离场时机 整句*) can leave only 0.2-0.3 s, and a halo standing in the new line is residue
            h_end = max(to + (0.15 if P.get('tail_whole') else 0.4), h_end)
            last = not nxt
            pk, bw, bl = ('&H50&', 20, 14) if last else ('&H70&', 12 if near else 16, 9 if near else 12)
            e = ev(0, to - 0.2, h_end, 'FX', nm, f"\\an7\\pos({ha[0]:.1f},{ha[1]:.1f})\\shad0\\1a&HFF&\\bord3\\3c{bgr(HALO)}\\3a&HB0&\\blur5"
                   f"\\t(0,{ms(0.5)},\\3a{pk})\\t({ms(0.2)},{ms(h_end - to + 0.2)},0.6,\\bord{bw}\\blur{bl})"
                   f"\\t({ms(0.6)},{ms(h_end - to + 0.2)},\\3a&HFF&){cl}\\p1", A.d_of(polys) + "{\\p0}")
            fx.append(_free(e))
            mine.add(id(e))
            # 3. motes of light rising from the word
            n = 2 if near else (10 if last else 5)
            for j in range(n):
                s = to - 0.25 + rnd.uniform(0, 0.7)
                x = ha[0] + rnd.uniform(bx[0], bx[2]) * 0.9
                y = ha[1] + (bx[1] - 2 if near else rnd.uniform(bx[1], bx[3]))
                life = rnd.uniform(0.7, 1.0) if near else rnd.uniform(1.2, 1.9) * (1.3 if not nxt else 1.0)
                if nxt and P.get('tail_whole'):          # v9: motes are out before the new line is read
                    life = min(life, nx_in + (0.2 if near else 0.3) - s)
                    if life < 0.25:
                        continue
                rise = rnd.uniform(26, 44) if near else rnd.uniform(48, 96)
                r = rnd.uniform(2.0, 3.4) if last else rnd.uniform(1.4, 2.6)
                dot = [(r * 0.7 * u, r * 0.7 * v) for u, v in ((0, -1.4), (1, -1), (1.4, 0), (1, 1), (0, 1.4), (-1, 1), (-1.4, 0), (-1, -1))]
                x2 = x + rnd.uniform(-10, 10)
                e = ev(6, s, s + life, 'FX', nm, f"\\an7\\move({x:.1f},{y:.1f},{x2:.1f},{y - rise:.1f})\\shad0\\bord1.4\\1c{bgr(CORE)}"
                       f"\\3c{bgr(HALO)}\\1a&HFF&\\3a&HFF&\\blur1.2\\t(0,{ms(0.25)},\\1a&H10&\\3a&H60&)"
                       f"\\t({ms(life * 0.4)},{ms(life)},\\1a&HFF&\\3a&HFF&){cl}\\p1", poly_d(dot) + "{\\p0}")
                fx.append(_free(e))
                mine.add(id(e))
        _fade_others(L, mine)
    L.own_exit = run


def V_light_entrance(c):
    """光生[·<秒>]: see the module doc."""
    L, P = c.line, c.P
    if getattr(L, 'lit_in', False):
        return
    L.lit_in = True
    gl = _real(L.glyphs)
    n = len(gl)
    lead = float(c.arg(0, 0.7))
    d, dur = min(0.07, 0.7 / max(1, n)), 0.55
    T0 = round(min(g.a for g in gl) - lead - (n - 1) * d - dur, 2)
    prev = [x for x in (P.get('_lines') or []) if x.idx == L.idx - 1]
    lo = (prev[0].t_end + 0.02) if prev else 0.0
    if T0 < lo:
        raise ValueError(f'L{L.idx:02d} 光生: 没有地方提前 {lead} s 进场 (上一句 {lo:.2f} 才走, 需要 {T0:.2f})')
    from kfx_verbs_mvact import _drop_entrance
    for k, g in enumerate(gl):
        _drop_entrance(g)
        g.t_in = round(T0 + 0.25 + k * d, 2)
    L.t_in = T0

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        for k, g in enumerate(gl):
            t = g.t_in
            g.tracks.append(kf((t, dict(am=-1, dy=8, sy=-0.06, bl=6)), (t + 0.3, dict(am=-0.2, dy=2, bl=1.5)), (t + dur, {})))
            polys = _ink(g, P)
            if not polys:
                continue
            at = A.pos(g, t + dur)
            e = ev(0, t - 0.25, t + dur + 0.9, 'FX', nm, f"\\an7\\pos({at[0]:.1f},{at[1]:.1f})\\shad0\\1a&HFF&\\bord14\\3c{bgr(HALO)}\\3a&HFF&\\blur12"
                   f"\\t(0,{ms(0.3)},\\3a&H78&)\\t(0,{ms(dur + 0.25)},0.7,\\bord4\\blur4)\\t({ms(dur + 0.25)},{ms(dur + 1.15)},\\3a&HFF&){cl}\\p1",
                   A.d_of(polys) + "{\\p0}")
            fx.append(e)
    _late(L, late)


HOPE_VERBS = {'光收': V_light_exit, '光生': V_light_entrance}
