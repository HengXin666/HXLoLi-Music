"""kfx verbs: 冰晶 on the words themselves, in three strengths, for a song whose best phrase comes back several times
(2026-11-25, first used on 罪恶王冠 OP2 "この歌が聴こえてる" x4; the fourth is 晶破 in kfx_verbs_form). Song-agnostic.

Why (用户 2026-11-25): "还是缺了一点物象的冰晶, 特别是前面那几段的高潮, 很单调. 『この歌が聴こえてる』这几段是我认为最好听的,
这几段的高潮要重点修饰." The user's favourite phrase is the climax of every chorus, so each time it comes it gets a crystal
of its own, and they grow stronger from one chorus to the next until the last one breaks its slab (晶破). Rules the
user set before: the word itself changes (not a picture beside it); nothing between the words on the reading path
(晶径 was rejected); nothing over the CN line; no flashing, no spinning, no pasted triangles; every shape once per song;
the line still leaves by 碎 and its crystal breaks with it.

    霜华   (restrained) one word frosts over on its note: rime needles grow out of its own outline in three steps on the
           note's beats, with frost ferns at its stroke corners; when the phrase runs on, the rime lifts off as light dust.
    晶棱   (more) the melody crystallises: over the ruby, one crystal column per glyph grows on its note, as tall as the
           sung pitch (pitch.json, kfx_pitch.py), so the row of crystals is the tune; the sung words go cold (a cyan to white
           fill); a glint runs along the crest on the last note; at the exit the columns break and fall with the line.
    晶化   (strongest) the words turn to crystal: each glyph's ink is cut into facets that crystallise from the bottom up on
           its note, each facet its own shade of ice, its edges catching light; ·倒影[·<字>] also lays a sheet of ice under
           the line on that word's note, spreading to both sides, with the crystal words reflected in it; the words break
           as ice shards (kfx_shatter shard_skin) and the sheet breaks with them.

How the drawing stays on the word: a glyph is drawn as polygons from the font file (kfx_glyphart), on top of the real
glyph's fill, and follows the glyph's pose segment by segment (kfx_glyphart.follow): the same pose timeline the real
glyph is rendered through, so a verb that lifts or tilts the word carries the frost with it. Under `离场: 碎`
kfx_shatter calls back (L.after_shatter) once it knows when each glyph breaks; the overlay ends on that frame and its
pieces break with the glyph."""
import math, random
from kfx_core import ev, bgr, WHITE
from kfx_hit import poly_d
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
import kfx_glyphart as A
from kfx_verbs_form import _beats, _beat
from kfx_ice_base import FROST, CYAN, ramp, _ink, _end_at_shatter


# ---------------------------------------------------------------- 霜华

def _walk(poly, step):
    """points every `step` px along a closed contour, with the unit tangent there."""
    out, carry = [], 0.0
    n = len(poly)
    for k in range(n):
        (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        tx, ty = (x1 - x0) / L, (y1 - y0) / L
        d = step - carry
        while d <= L:
            out.append(((x0 + tx * d, y0 + ty * d), (tx, ty)))
            d += step
        carry = L - (d - step)
    return out


def _in_ink(pt, comp):
    return A.inside(pt, comp.outer) and not any(A.inside(pt, h) for h in comp.holes)


def _needle(p, d, L, w):
    nx, ny = -d[1], d[0]
    return [(p[0] + nx * w / 2, p[1] + ny * w / 2), (p[0] + d[0] * L, p[1] + d[1] * L), (p[0] - nx * w / 2, p[1] - ny * w / 2)]


def _rot(d, deg):
    r = math.radians(deg)
    return (d[0] * math.cos(r) - d[1] * math.sin(r), d[0] * math.sin(r) + d[1] * math.cos(r))


def _free(p, d, cs, reach):
    """nothing of the glyph's ink along p -> p + d * reach (a needle there would cross a stroke or fill a gap)."""
    k = 2.5
    while k <= reach:
        q = (p[0] + d[0] * k, p[1] + d[1] * k)
        if any(_in_ink(q, c) for c in cs):
            return False
        k += 2.5
    return True


def rime(cs, rnd, step=5.0, max_ferns=7):
    """rime on a glyph: [(point, outward dir, length, is_fern)], local px. Needles stand out of the outline where
    there is open air (never across a stroke, never filling a narrow gap or a small window); ferns grow at the sharp
    convex corners on the glyph's outside (its stroke ends), at most max_ferns, spread out, the outermost first."""
    out, ferns = [], []
    bx = A.ink_box(cs)
    gc = ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)
    for c in cs:
        for poly in c.polys():
            pts = _walk(poly, step)
            m = len(pts)
            if m < 6:
                continue
            nrm = []
            for (p, (tx, ty)) in pts:
                n = (ty, -tx)
                if _in_ink((p[0] + n[0] * 1.6, p[1] + n[1] * 1.6), c):
                    n = (-n[0], -n[1])
                nrm.append(n)
            for k, (p, _) in enumerate(pts):
                a, b = nrm[k - 2], nrm[(k + 2) % m]
                turn = math.degrees(math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1]))))
                bis = (a[0] + b[0], a[1] + b[1])
                L = math.hypot(*bis)
                if turn > 48 and L > 1e-3:
                    bis = (bis[0] / L, bis[1] / L)
                    if _free(p, bis, cs, 14):
                        ferns.append((p, bis))
                if _free(p, nrm[k], cs, 7.5):
                    out.append((p, nrm[k], 1.8 + 5.0 * rnd.random() ** 2, False))   # v5: a touch longer (v4 read as faint)
    ferns.sort(key=lambda f: -math.hypot(f[0][0] - gc[0], f[0][1] - gc[1]))
    pick = []
    for p, d in ferns:
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 16 for q, _ in pick):
            pick.append((p, d))
        if len(pick) == max_ferns:
            break
    out = [x for x in out if all(math.hypot(x[0][0] - q[0], x[0][1] - q[1]) > 5 for q, _ in pick)]
    return out + [(p, d, rnd.uniform(13, 17), True) for p, d in pick]   # v5: 10-13.5 px read as faint at real size


def _rime_polys(rm, k, ferns=True):
    ps = []
    for p, d, L, fern in rm:
        if fern:
            if not ferns:
                continue
            L = L * k
            ps.append(_needle(p, d, L, 1.5))
            for f, sl, ang in ((0.32, 0.46, 58), (0.62, 0.3, 62)):
                q = (p[0] + d[0] * L * f, p[1] + d[1] * L * f)
                for s in (-1, 1):
                    ps.append(_needle(q, _rot(d, s * ang), L * sl, 0.95))
        else:
            ps.append(_needle(p, d, L * k, 1.15))
    return ps


def _star(s):
    """a speck of light dust: a thin four-armed sparkle, long arms up/down."""
    w = s * 0.18
    return [(0, -s), (w, -w), (s * 0.62, 0), (w, w), (0, s * 0.9), (-w, w), (-s * 0.62, 0), (-w, -w)]


# Agent Notes: 冰晶按用户最爱乐句的出现次序递进 (霜华 -> 晶棱 -> 晶化 -> 晶破); 画在字上跟字姿态, 与 离场 碎 一起碎
# .agents/notes/implemented/feature/2026-11-25-kfx-ice-chorus-progression.md
def V_frost_bloom(c):
    """霜华: the word frosts over on its note. Rime needles grow out of its own outline in three steps (its note, its
    beats / second kana), the edge turns white with frost, ferns open at its stroke ends on the last step. On the first
    beat after the word (or ·<秒>) the rime lets go: it shrinks back in two steps while specks of light dust rise from it
    and fade. The frosted edge stays until the line breaks, and breaks with it (the shards keep the frost edge)."""
    L = c.line
    bt = _beat(c)
    for g in _real(c.span):
        cs = A.comps(g, c.P)
        if not cs:
            continue
        rnd = random.Random(L.idx * 7919 + sum(map(ord, g.ch)) * 31 + int(round(g.a * 100)))   # no str hash: PYTHONHASHSEED
        a, b = g.a, max(g.b, g.a + 0.3)
        st = sorted({a} | {r.a for r in g.rubies} | {t for t in _beats(c, a + 0.1, b + 0.05)})
        steps = [a]
        for t in st:
            if t - steps[-1] >= 0.12 and len(steps) < 3:
                steps.append(t)
        while len(steps) < 3:
            steps.append(steps[-1] + 0.16)
        arg = c.arg(0)
        bs = _beats(c, b, g.t_out - 0.55)
        late_b = [t for t in bs if t >= b + 0.5]
        t_sub = float(arg) if arg and arg.replace('.', '', 1).isdigit() else (late_b or bs or [b + 0.1])[0]
        t_sub = min(max(t_sub, steps[-1] + 0.3), g.t_out - 0.5)
        rm = rime(cs, rnd)
        g.shard_skin = [(5, f"\\bord1.1\\1c{bgr(FROST)}\\3c{bgr(WHITE)}\\blur0.5", "\\1a&HFF&\\3a&H40&", 0.5)]

        def late(g=g, cs=cs, rm=rm, steps=steps, t_sub=t_sub, rnd=rnd):
            fx, nm = L.fx, c.name
            cl = _clip(c)
            evs = []
            glow = f"\\bord1.9\\1c{bgr(CYAN)}\\3c{bgr(CYAN)}\\blur2.4\\1a&H48&\\3a&H78&"
            crisp = f"\\bord0.45\\1c{bgr(FROST)}\\3c{bgr(WHITE)}\\blur0.35"
            # the frosted edge: white over the glyph's own edge from the first step to the break
            edge = f"\\bord1.2\\1c{bgr(FROST)}\\3c{bgr(FROST)}\\blur0.6\\1a&HFF&"
            evs += A.follow(fx, nm, 5, g, steps[0] - 0.02, g.t_end, _ink(cs), edge + cl,
                            lambda s0, s1: ramp([(steps[0], 255), (steps[0] + 0.2, 0x38)], s0, s1, '3a'))
            # three growth steps, then two steps back (sublimating)
            ks = [(steps[0], steps[1], 0.4, False), (steps[1], steps[2], 0.72, True), (steps[2], t_sub, 1.0, True),
                  (t_sub, t_sub + 0.3, 0.6, True), (t_sub + 0.3, t_sub + 0.55, 0.3, False)]
            for s0, s1, k, fern in ks:
                if s1 - s0 < 0.03:
                    continue
                ps = _rime_polys(rm, k, fern)
                last = s0 >= t_sub + 0.29
                for lay, tg in ((6, glow), (7, crisp)):
                    fade = (lambda u0, u1, s1=s1: ramp([(s1 - 0.25, 0), (s1, 255)], u0, u1, 'alpha')) if last else None
                    evs += A.follow(fx, nm, lay, g, s0, s1, ps, tg + cl, fade)
            # light dust rising from where the rime was
            tips = [(p[0] + d[0] * Lx, p[1] + d[1] * Lx) for p, d, Lx, fern in rm if fern or rnd.random() < 0.12]
            rnd.shuffle(tips)
            at = A.pos(g, t_sub)
            for j, (x, y) in enumerate(tips[:18]):
                t0 = t_sub + (j % 3) * bt / 4 + rnd.uniform(0, 0.08)
                life = rnd.uniform(0.75, 1.15)
                life = min(life, g.t_end - t0)
                if life < 0.3:
                    continue
                X, Y = at[0] + x, at[1] + y
                s = rnd.uniform(3.2, 5.6)
                dy = -rnd.uniform(18, 44)
                dx = rnd.uniform(-10, 10)
                for lay, tg in ((6, f"\\bord1.4\\1c{bgr(CYAN)}\\3c{bgr(CYAN)}\\blur1.8\\1a&H50&\\3a&H90&"),
                                (7, f"\\bord0\\1c{bgr(WHITE)}\\blur0.3")):
                    fx.append(ev(lay, t0, t0 + life, 'FX', nm, f"\\an7\\move({X:.1f},{Y:.1f},{X + dx:.1f},{Y + dy:.1f},0,{ms(life)})"
                                 f"\\shad0{tg}\\alpha&HFF&\\t(0,90,\\alpha&H00&)\\t({ms(life * 0.45)},{ms(life)},\\alpha&HFF&){cl}\\p1",
                                 poly_d(_star(s)) + "{\\p0}"))
            _end_at_shatter(L, g, evs)
        _late(L, late)




ICE_VERBS = {'霜华': V_frost_bloom}
