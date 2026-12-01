"""kfx verbs: crystal actions the picture performs, done by the words (song-agnostic; times come from the design).

Why (用户 2026-11-26, 罪恶王冠 v7): "0:13 背景是人们身上的结晶消失了. 文字本身可以带结晶纹理, 随 MV 画面同步消失; 甚至可以在
这一行字两边做一些物体, 像是字的基底" / "1:03 背景是结晶向主角靠近, 一点一点长起来, 连身上都长起来, 后面又突然破碎, 配合斗争中
打转". The crystal is not drawn as scenery next to the words (坑 16, 33): it happens *to* the words, at the moment it
happens in the shot - it covers them, grows toward them and onto them, vanishes from them, bursts off them.
v8 (用户 2026-11-26): 晶肤's base grows in the seam between the JP row and the CN row, at the words' feet, never over the
line ("在上面太突兀了, 也不贴着文字"); the texture must read at 1080p real size ("纹理做得不够明显, 看不出效果").

    晶肤·<t1>·<t2>   the line comes in already crystal: its ink cut into facets (deep ice to white, lit from above, every
                     facet edged with light, the brightest with a white plane inside; unsung facets are a shade darker and
                     light up on the note) in a cold glow, and a big crystal druse on each side rooted at the words' feet
                     (two clusters a side, never higher than the words). The crystal vanishes in two waves with the
                     picture (left half + left base at t1, the rest at t2: facets go white bottom-up and fade, motes
                     rise) and leaves plain words. The line's exit waits until the crystal is gone.
    晶侵 晶缠         kfx_verbs_crysgrow.py - the v7 growth, unchanged. v8 had moved them into the seam too; the user
                     corrected it (2026-11-26: "1:05 这里的特效可以保持和之前的一样...我之前没有提到你要改这里, 你要改的是另一处的"):
                     the seam was asked for 晶棱 only, so 晶侵/晶缠 grow from the lyric box edges again as in v7.
"""
import random
from kfx_core import kf, mix, bgr
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_verbs_ice_glass import facets
from kfx_crys_kit import ICE, clip, seam_box, draw_spike, cluster, fit_height, motes, facet_layer, simp
from kfx_verbs_crysgrow import CRYSGROW_VERBS


def V_skin(c):
    """晶肤·<t1>·<t2>: see the module doc (底片 0:11.9-12.6 a man's crystals vanish, 0:13.4-14.2 a girl's)."""
    L, P = c.line, c.P
    t1, t2 = float(c.arg(0)), float(c.arg(1))
    gl = _real(L.glyphs)
    mid = (gl[0].x + gl[-1].x) / 2
    wave = {id(g): (t1 if g.x < mid else t2) for g in gl}
    need = t2 + 1.3
    nxt = [x for x in (P.get('_lines') or []) if x.idx == L.idx + 1]
    if nxt:
        need = min(need, nxt[0].s - 1.6)
    dt = need - min(g.t_out for g in gl)
    if dt > 0:                                         # the exit waits until the crystal is gone
        for g in L.glyphs:
            g.t_out += dt
            g.t_end += dt
        L.t_out += dt
        L.t_end += dt

    prev = [x for x in (P.get('_lines') or []) if x.idx == L.idx - 1]
    t_in = max((prev[0].t_end + 0.02) if prev else 0.0, min(g.a for g in gl) - 1.15)
    if t_in < L.t_in - 0.05:                           # the crystal is formed (and read) before the first note
        from kfx_verbs_mvact import _drop_entrance
        for k, g in enumerate(L.glyphs):
            _drop_entrance(g)
            g.t_in = round(t_in + min(0.25, 0.022 * k), 2)
            g.tracks.insert(0, kf((g.t_in, dict(dy=16, am=-1, bl=4, sy=0.12)), (g.t_in + 0.28, {})))
        L.t_in = round(t_in, 2)

    def late():
        rnd = random.Random(L.idx * 71 + 5)
        cl, fx, nm = clip(c), L.fx, c.name
        for g in gl:
            fs, bx = facets(g, P, rnd)
            if not fs:
                continue
            y0, y1 = bx[1], bx[3]
            rel = lambda cen: (y1 - cen[1]) / max(1, y1 - y0)          # 0 at the bottom, 1 at the top
            w = wave[id(g)]
            off = lambda cen, w=w, g=g: w + 0.4 * rel(cen) + 0.25 * abs(g.x - mid) / max(1, mid - gl[0].x)
            facet_layer(c, g, fs, bx, ICE, lambda cen, g=g: g.t_in + 0.08 + 0.3 * rel(cen), off, alpha=0x14,
                        tone=(0.0, 1.15), edge=(1.1, 0x28), planes=0.3, sung=(g.a, max(g.b, g.a + 0.15)))
            ink = simp([p for cp in A.comps(g, P) for p in cp.polys()], 1.0)
            A.follow(fx, nm, 0, g, g.t_in, w + 0.6, ink, f"\\bord6\\1a&HFF&\\3c{bgr(mix(ICE['dk'], ICE['lt'], .35))}\\blur6{cl}",
                     lambda s0, s1, g=g, w=w: _ramp_glow(g.t_in, w, s0, s1))
            at = A.pos(g, w + 0.2)
            motes(fx, nm, [(at[0] + rnd.uniform(-22, 22), at[1] + rnd.uniform(-16, 24)) for _ in range(6)], w + 0.15, ICE, rnd, cl,
                  rise=(26, 56), life=0.8, size=(2.0, 3.4))
        top = min(g.y + A.ink_box(A.comps(g, P))[1] for g in gl if A.comps(g, P))
        sy, sb, _, _ = seam_box(L, P, gl)
        root_y = (sy + sb) / 2
        b = P['box']
        for side, g, w in ((-1, gl[0], t1), (1, gl[-1], t2)):
            end = g.x + side * g.w / 2
            room = (end - b[0] - 12) if side < 0 else (b[2] - 12 - end)
            for k, (dx, n, lmax, wmax, lean) in enumerate(((min(34, room * 0.35), 9, 104, 15, 18), (min(76, room * 0.7), 6, 66, 11, 34))):
                bx_ = end + side * dx
                sp = cluster(rnd, (bx_, root_y), -90 + side * lean, 96, n, 26, lmax, 5, wmax, gl[0].t_in - 0.05 + 0.12 * k)
                for s in sp:
                    s = fit_height(s, top + 2, root_y + 4)
                    draw_spike(fx, nm, s, ICE, gl[0].t_in - 0.05, w + 0.6, cl, gone=(w + rnd.uniform(0, 0.25), 0.45))
            motes(fx, nm, [(end + side * rnd.uniform(10, 80), root_y - rnd.uniform(4, 70)) for _ in range(10)], w + 0.1, ICE, rnd, cl,
                  rise=(26, 60), life=0.8, size=(2.0, 3.4))
    _late(L, late)


def _ramp_glow(t_in, w, s0, s1):
    from kfx_ice_base import ramp
    return ramp([(t_in, 255), (t_in + 0.3, 0x90), (w, 0x90), (w + 0.6, 255)], s0, s1, '3a')


MVCRYS_VERBS = {'晶肤': V_skin, **CRYSGROW_VERBS}
