"""kfx verbs: two more things the shot does in the climaxes, done by the words (v9, 2026-11-26; method of kfx_verbs_mvact:
per shot ask "what is the picture doing", then do the same kind of thing the words' own way). Song-agnostic; every time
comes from the design. Off unless a design names them.

Why (用户 2026-11-26, 罪恶王冠 v8c -> v9): "物象 = 特效性的东西, 关联 MV 画面内容去做, 高潮部分还欠缺" - the climax shots
that still had nothing of their own: the glass breaking into white light with crystals rising (3:18.5-3:25), and the
last shot, a hand reaching up into the gold (4:49.3-4:51).

    裂光·<t>[·<秒>]   the screen cracks and bursts into white light, blue crystal flakes floating up after it (罪恶王冠
                      3:18.5 cracks on black, 3:19.0 white burst, 3:19.4-3:25 flakes rise): at <t> the burst runs
                      through the line from its middle outward - each glyph lights white for a moment and is pushed out
                      a little (more the further out it stands) and settles; then for <秒> (default 2.4) a few slim blue
                      crystal flakes rise out of the seam at the two ends of the line, beside the end glyphs, one per
                      beat, and fade before they reach the glyphs' middle (never over a glyph, never above the line).
    仰伸·<t0>[·<秒>]  a hand reaches up into the light (4:49.3 集 reaches up, 4:51 gold rays from above): from <t0> the
                      line rises into a stair, left glyph lowest, last glyph highest (the arm), each leaning a little
                      toward the light, eased in over <秒> (default 0.6), and stays reaching until it leaves.
"""
import math, random
from kfx_core import kf, ev, bgr, mix, WHITE
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip, foot, spike_polys

FLAKE = dict(lt=(196, 220, 255), dk=(72, 104, 206), edge=(236, 244, 255))


def _beats(P, t0, t1):
    bs = [b for b in P.get('beats') or [] if t0 <= b <= t1]
    if len(bs) < 2:
        n = max(2, int((t1 - t0) / 0.42))
        bs = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    return bs


# 高潮段补演画面 (裂光 / 仰伸), 默认关; 物件只从行两端的缝里起, 不过字中线 (kfx_README 坑 45 46 同一次改动)
def V_burstlight(c):
    """裂光·<t>[·<秒>]: see the module doc."""
    from kfx_verbs_mvact import _ink
    L, P = c.line, c.P
    t = float(c.arg(0))
    dur = float(c.arg(1, 2.4))
    gl = _real(L.glyphs)
    cx = (L.x0 + L.x1) / 2
    half = max(1.0, (L.x1 - L.x0) / 2)
    # the burst lands on the line wherever it is: on screen already -> through it; still coming in -> it comes in on it
    t = max(t, min(g.t_in for g in gl) + 0.03)
    for g in gl:
        d = min(1.0, abs(g.x - cx) / half)
        ts = round(t + 0.12 * d, 3)
        if not (g.t_in <= ts <= g.t_out - 0.3):
            continue
        s = -1 if g.x < cx else 1
        g.tracks.append(kf((ts - 0.001, {}), (ts + 0.07, dict(dx=s * (2 + 7 * d), sx=0.06, sy=0.06)),
                           (ts + 0.5, dict(dx=s * 0.5 * d)), (ts + 0.9, {})))
    gl_on = [g for g in gl if g.t_in <= t + 0.12 <= g.t_out - 0.3]

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        for g in gl_on:
            d = min(1.0, abs(g.x - cx) / half)
            ts = round(t + 0.12 * d, 3)
            polys = _ink(g, P)
            # the burst is white on the picture, so on the words it is a cold blue-white rim of light (white on white is lost)
            A.follow(fx, nm, 6, g, ts, ts + 0.55, polys, f"\\bord2.6\\1c{bgr(mix(FLAKE['lt'], WHITE, .55))}\\3c{bgr(FLAKE['dk'])}\\blur2.2{cl}",
                     lambda s0, s1, ts=ts: ramp([(ts, 255), (ts + 0.06, 30), (ts + 0.55, 255)], s0, s1, '1a')
                     + ramp([(ts, 255), (ts + 0.06, 60), (ts + 0.55, 255)], s0, s1, '3a'))
        if not gl_on:
            return
        rnd = random.Random(L.idx * 131 + 7)
        ends = [gl_on[0], gl_on[-1]]
        mid = sum(g.y for g in gl_on) / len(gl_on)
        for k, b in enumerate(_beats(P, t + 0.35, t + dur)[:6]):
            g = ends[k % 2]
            side = -1 if g is ends[0] else 1
            if b > g.t_out - 0.2:
                continue
            at = A.pos(g, b)
            x = at[0] + side * (g.w / 2 + rnd.uniform(6, 16))
            y0 = foot(g, P) + rnd.uniform(4, 9)
            y1 = mid + rnd.uniform(0, 6)                       # fades by the glyphs' middle: never over, never above
            Ln, w = rnd.uniform(18, 26), rnd.uniform(3.6, 4.8)
            ang = -90 + side * rnd.uniform(8, 22)
            life = min(1.1, g.t_out - b)
            lit, sh, sl = spike_polys(Ln, w)
            for j, (poly, col) in enumerate(((lit, FLAKE['lt']), (sh, FLAKE['dk']), (sl, WHITE))):
                fx.append(ev(5, b, b + life, 'FX', nm,
                             f"\\an7\\move({x:.1f},{y0:.1f},{x + side * rnd.uniform(2, 6):.1f},{y1:.1f},0,{ms(life)})"
                             f"\\org({x:.1f},{y0:.1f})\\frz{-ang:.1f}\\shad0\\bord0.7\\1c{bgr(col)}\\3c{bgr(FLAKE['edge'])}"
                             f"\\1a&HFF&\\3a&HFF&\\blur0.4\\t(0,{ms(0.12)},\\1a&H{(0x08, 0x10, 0x30)[j]:02X}&\\3a&H30&)"
                             f"\\t({ms(life * 0.45)},{ms(life)},\\1a&HFF&\\3a&HFF&){cl}\\p1", poly_d(poly) + "{\\p0}"))
    _late(L, late)


def V_reachup(c):
    """仰伸·<t0>[·<秒>]: see the module doc."""
    L = c.line
    t0 = float(c.arg(0))
    du = float(c.arg(1, 0.6))
    gl = _real(L.glyphs)
    n = max(1, len(gl) - 1)
    for k, g in enumerate(gl):
        if not (g.t_in <= t0 < g.t_out):
            continue
        f = k / n
        up = dict(dy=-(3 + 19 * f), rz=2.6 * f)
        g.tracks.append(kf((t0 - 0.001, {}), (t0 + du * 0.4, dict(dy=up['dy'] * 0.75, rz=up['rz'] * 0.75)), (t0 + du, up)))


CLIMAX_VERBS = {'裂光': V_burstlight, '仰伸': V_reachup}
