"""kfx verbs: more of what the shot does, done by the words (v8, 2026-11-26; same method as kfx_verbs_mvact: per shot ask
"what is the picture doing", then do the same kind of thing the words' own way). Song-agnostic; times come from the design.

    黑屑·<t0>·<t1>    a figure crumbles from the head into black flakes flying up (罪恶王冠 2:17.8): the line comes in
                      as a dark shell (its ink cut into black facets with a cold rim light) and from t0 to t1 the shell
                      flakes off top first, each flake flying up and to the right, turning a little, shrinking, fading;
                      the words underneath are left (on a white shot a black word reads better, never worse).
    快切·<秒>:<#色>…   a montage of characters cut every few frames (2:53.6-3:01.5): each glyph, on its note, is dressed in
                      the accent colour of the shot it is sung in (a white flash and a pop, like 变装 but one glyph at a
                      time) and keeps it, so the line ends as a chain of everyone's colours (その手は大事な人と繋ぐ).
                      A colour '-' ends the montage: glyphs sung after it keep the line's own colour.
    坠落·<t0>·<t1>    the camera falls with a falling man (0:50.9-0:55.7) and he lands (0:55.67): from t0 the line sinks,
                      faster and faster, its glyphs drifting apart a little and leaning; at t1 it hits the ground (squash,
                      one small bounce) and stays down, tilted, until it leaves.
    拥·<t0>           two people holding each other in the storm (4:26.6-4:31.5): from t0 the two halves of the line draw
                      in toward its middle and lean in, like arms closing, and a soft violet glow (the storm's colour) gathers around it.
    夕照              the crystal tower and the faces looking up in the sunset (4:01.5-4:05): on each glyph's note its ink
                      is cut into facets lit from above in the sunset's colours (gold at the top, orange, rose at the
                      foot), its edge and halo turn sunset too, and the glyph lifts its head a little; the facets break
                      with the line.
"""
import math, random
from kfx_core import kf, ev, bgr, mix, hexrgb, WHITE, BLACK
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp, _end_at_shatter
from kfx_verbs_ice_glass import facets
from kfx_crys_kit import clip, facet_layer, simp, seam

SHELL, RIM = (16, 20, 24), (120, 228, 214)
# the sung glyph's own edge and halo turn to the sunset too (an outfit without the flash: kfx_verbs_mvact.dress)
SUN_LOOK = dict(fill=(255, 244, 226), edge=(206, 92, 70), glow=(255, 150, 96), rim=(70, 24, 36), soft=True, name='夕照')
SUNSET = dict(lt=(255, 236, 178), dk=(252, 158, 104), deep=(206, 98, 124), edge=(255, 244, 222))


def V_crumble(c):
    """黑屑·<t0>·<t1>: see the module doc."""
    L, P = c.line, c.P
    t0, t1 = float(c.arg(0)), float(c.arg(1))
    gl = _real(L.glyphs)

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        rnd = random.Random(L.idx * 89 + 3)
        top = min(g.y - g.size * 0.5 for g in gl)
        bot = max(g.y + g.size * 0.5 for g in gl)
        for g in gl:
            fs, bx = facets(g, P, rnd)
            for polys, cen, b in fs:
                polys = simp(polys)
                rel = (g.y + cen[1] - top) / max(1, bot - top)         # 0 at the top of the line: the head goes first
                tr = round(t0 + (t1 - t0 - 0.35) * rel + rnd.uniform(0, 0.12), 2)
                if tr <= g.t_in + 0.05:
                    continue
                col = mix(SHELL, (54, 70, 74), 0.6 * b)
                A.follow(fx, nm, 5, g, g.t_in, tr, polys, f"\\bord1\\1c{bgr(col)}\\3c{bgr(RIM)}\\3a&H40&\\blur0.5{cl}",
                         lambda s0, s1, g=g: ramp([(g.t_in, 255), (g.t_in + 0.2, 0)], s0, s1, '1a'))
                at = A.pos(g, tr)
                for p in polys:
                    if len(p) < 3:
                        continue
                    mx = at[0] + sum(x for x, _ in p) / len(p)
                    my = at[1] + sum(y for _, y in p) / len(p)
                    loc = [(at[0] + x - mx, at[1] + y - my) for x, y in p]
                    life = rnd.uniform(0.6, 0.95)
                    dx, dy = rnd.uniform(25, 85), -rnd.uniform(70, 150)
                    rz = rnd.uniform(-45, 45)
                    fx.append(ev(6, tr, tr + life, 'FX', nm, f"\\an7\\move({mx:.1f},{my:.1f},{mx + dx:.1f},{my + dy:.1f},0,{ms(life)})"
                                 f"\\shad0\\bord0.8\\1c{bgr(col)}\\3c{bgr(RIM)}\\3a&H70&\\blur0.4"
                                 f"\\t(0,{ms(life)},0.6,\\frz{rz:.0f}\\fscx45\\fscy45)\\t({ms(life * 0.4)},{ms(life)},\\1a&HFF&\\3a&HFF&){cl}\\p1",
                                 poly_d(loc) + "{\\p0}"))
    _late(L, late)


def look_of(col):
    """an outfit (kfx_verbs_mvact LOOKS) from one accent colour: pale tint fill, the colour as edge and halo, a deep rim."""
    return dict(fill=mix(col, WHITE, 0.45), edge=mix(col, BLACK, 0.25), glow=col, rim=mix(col, BLACK, 0.86), name='快切')


def V_cuts(c):
    """快切·<秒>:<#色>...: see the module doc."""
    L = c.line
    cuts = []
    for a in c.args:
        t, col = a.split(':')
        cuts.append((round(float(t), 2), None if col == '-' else hexrgb(col)))
    cuts.sort(key=lambda x: x[0])
    gl = _real(L.glyphs)

    def shot_at(t):
        cur = None
        for tc, col in cuts:
            if tc <= t + 1e-6:
                cur = (tc, col)
        return cur

    def late():
        for g in gl:
            first = shot_at(g.a)
            if not first or first[1] is None:
                continue
            ts = [(round(g.a, 2), first[1])] + [(tc, col) for tc, col in cuts if g.a + 0.05 < tc < g.b - 0.05 and col is not None]
            g.looks = [(t, look_of(col)) for t, col in ts]
            for t, _ in ts:
                g.tracks.append(kf((t, dict(sx=0.18, sy=0.18, dy=-3)), (t + 0.09, dict(sx=0.05, sy=0.05)), (t + 0.22, {})))
    _late(L, late)


def V_fall(c):
    """坠落·<t0>·<t1>: see the module doc."""
    L = c.line
    t0, t1 = float(c.arg(0)), float(c.arg(1))
    gl = _real(L.glyphs)
    rnd = random.Random(L.idx * 17)
    seam(L, c.P, 20)                      # the sinking words never reach the CN row: it makes room

    def late():
        n = len(gl)
        for k, g in enumerate(gl):
            if g.t_out <= t0:
                continue
            u = k / max(1, n - 1) - 0.5
            jit = rnd.uniform(-3, 3)
            down = dict(dy=9 + jit * 0.6, rz=-2.5 + u * 1.5, dx=u * 6)
            keys = [(t0, {}), (t0 + (t1 - t0) * 0.55, dict(dy=3 + jit * 0.3, rz=-0.8, dx=u * 2)), (t1, down)]
            if t1 < g.t_out:
                keys += [(t1 + 0.06, dict(down, sy=-0.12, sx=0.07, dy=down['dy'] + 2)), (t1 + 0.16, dict(down, dy=down['dy'] - 4)),
                         (t1 + 0.28, dict(down, rz=down['rz'] - 1.5)), (g.t_end + 0.01, dict(down, rz=down['rz'] - 1.5))]
            else:
                keys += [(g.t_end + 0.01, down)]
            g.tracks.append(kf(*keys))
    _late(L, late)


def V_embrace(c):
    """拥·<t0>: see the module doc."""
    L, P = c.line, c.P
    t0 = float(c.arg(0))
    gl = _real(L.glyphs)
    cx = (gl[0].x + gl[-1].x) / 2
    half = max(1.0, (gl[-1].x - gl[0].x) / 2)

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        for g in gl:
            a = max(t0, g.t_in + 0.2)
            if g.t_out <= a + 0.2:
                continue
            u = (g.x - cx) / half                                     # -1 .. 1
            hold = dict(dx=-u * 24, rz=u * -3.5 * min(1.0, abs(u) * 1.4))
            g.tracks.append(kf((a, {}), (a + 0.7, dict(hold, dx=hold['dx'] * 1.1)), (a + 1.0, hold), (g.t_end + 0.01, hold)))
            ink = simp([p for cp in A.comps(g, P) for p in cp.polys()], 1.2)
            if ink:                                  # the cloud light under it: one still event at the held pose (blurred)
                at = A.pos(g, a + 1.0)
                b_ = g.t_out
                fx.append(ev(0, a, b_, 'FX', nm, f"\\an7\\pos({at[0]:.1f},{at[1]:.1f})\\shad0\\1a&HFF&\\bord9\\3c{bgr((214, 150, 232))}\\3a&HFF&\\blur10"
                             f"\\t(0,{ms(0.9)},\\3a&H98&)\\t({ms(max(0.95, b_ - a - 0.15))},{ms(b_ - a)},\\3a&HFF&){cl}\\p1", A.d_of(ink) + "{\\p0}"))
    _late(L, late)


def V_sunset(c):
    """夕照: see the module doc. Put on the line's first patch; acts on the whole line."""
    L, P = c.line, c.P
    if getattr(L, 'sunset', False):
        return
    L.sunset = True
    gl = _real(L.glyphs)
    for g in gl:
        g.shard_skin = [(5, f"\\bord0.8\\1c{bgr(mix(SUNSET['lt'], SUNSET['dk'], .4))}\\3c{bgr(SUNSET['edge'])}\\blur0.4", "\\1a&H48&\\3a&H40&", 0.4)]

    def late():
        rnd = random.Random(L.idx * 59 + 11)
        for g in gl:
            fs, bx = facets(g, P, rnd)
            if not fs:
                continue
            D = max(0.25, min(0.45, g.b - g.a))
            y0, y1 = bx[1], bx[3]
            evs = facet_layer(c, g, fs, bx, SUNSET, lambda cen, g=g, D=D: g.a + D * (cen[1] - y0) / max(1, y1 - y0),
                              lambda cen, g=g: g.t_end + 1.0, alpha=0x28, white_off=False, cut=g.t_end, tone=(0.2, 0.85),
                              edge=(0.9, 0x50), planes=0.22)
            _end_at_shatter(L, g, evs)
            g.looks = [(round(g.a, 2), SUN_LOOK)]
            if g.t_out > g.a + 0.3:
                g.tracks.append(kf((g.a, {}), (g.a + 0.3, dict(dy=-4, sy=0.03)), (g.t_end + 0.01, dict(dy=-4, sy=0.03))))
    _late(L, late)


SCENE_VERBS = {'黑屑': V_crumble, '快切': V_cuts, '坠落': V_fall, '拥': V_embrace, '夕照': V_sunset}
