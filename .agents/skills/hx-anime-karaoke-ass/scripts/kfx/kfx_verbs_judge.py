"""kfx judge verbs: line-specific effects of 華鳥風月 (2026-11-29 trial; see steps/4-kfx/42-text-main/impl/per-line.md).

Each verb is one line's meaning acted on its words, its turn landing on the word where the sentence turns. Generic
code, no song text inside; the words are chosen in design.md.

    断台·<字>    "rightness on a pedestal, knocked down": a gold rule stands under every glyph LEFT of <字> from the
                 line's entry; on <字>'s note it snaps in the middle, both halves drop and tilt (fast then slow,
                 0.35 s) and the glyphs on it slump (tilt 7 deg, sink 9 px) for the rest of the line.
    盖印·<秒>..  "the four words land like a seal": the k-th glyph of the span is stamped at the k-th time (the MV
                 frame where that kanji lands on a character): one frame at 160 %, down to 100 % in 3 frames, and a
                 vermilion square seal rim (rounded corners) closes round it the same way, held faintly to the end.
    刀痕         "a slash lands on every beat": on each beat a thin cut runs diagonally across the next glyph, drawn
                 ON its ink only (clipped to the glyph), in the line's dark red; the cuts stay.
    悬问·<字>    "the question hangs": on <字>'s note every other glyph of the line goes pale (alpha 0xA0) and <字>
                 lifts 8 px and turns white - left alone in the air.
    墨花·<字>    "love that does not fear the stain": ink seeps through the span glyph by glyph on their notes (a
                 circle growing from each glyph's left edge, clipped to its ink); the glyphs after the ink lean back
                 INTO it (toward the left) instead of away; on <字> a red spider lily opens behind the glyph out of
                 the ink, with a dark silhouette rim.
"""
import math
from kfx_core import bgr, mix, WHITE, BLACK, ev
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_verbs_fizz import circ, FPS
from kfx_verbs_kachou import flower
import kfx_glyphart as A

GOLD, SEAL = (226, 186, 96), (214, 58, 40)


def _gate(c, gl):
    a = next((x for x in c.args if not x.replace('.', '', 1).isdigit()), None)
    return next((g for g in gl if g.ch == a), None)


def _quad(p):
    return 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(p)) + ' '


def V_pedestal(c):
    """断台·<字>: see the module doc."""
    L, cl = c.line, _clip(c)
    allg = _real(L.glyphs)
    gate = _gate(c, allg)
    if gate is None:
        return
    T = gate.a
    on = [g for g in allg if g.x < gate.x - 1]
    if not on:
        return
    for k, g in enumerate(on):
        s = -1 if k < len(on) / 2 else 1
        add(g, (T - 0.001, {}), (T + 0.1, dict(dy=10, rz=7 * s)), (T + 0.35, dict(dy=16, rz=12 * s)), (g.t_out, dict(dy=16, rz=12 * s)))

    def late():
        x0, x1 = min(g.x - g.w / 2 for g in on) - 6, max(g.x + g.w / 2 for g in on) + 6
        y = max(g.y for g in on) + on[0].size * 0.5
        t0, t1 = min(g.t_in for g in on), max(g.t_out for g in on)
        deep = mix(L.color, BLACK, 0.6)
        look = f"\\an7\\pos(0,0)\\shad0\\bord1.4\\blur0.5\\1c{bgr(GOLD)}\\3c{bgr(deep)}"
        L.fx.append(ev(0, t0, T, 'FX', c.name, f"{look}\\fad(200,0){cl}\\p1", _quad([(x0, y), (x1, y), (x1, y + 5), (x0, y + 5)]) + "{\\p0}"))
        xm = (x0 + x1) / 2
        n = int(0.6 * FPS)
        for f in range(n):
            u = 1 - (1 - min(1, f / (0.35 * FPS))) ** 2
            a = math.radians(14 * u)
            drop = 22 * u
            fade = int(0xFF * max(0, (f - n + 6) / 6))
            left = [(xm - 2, y + drop * 0.3), (x0, y + drop + (xm - x0) * math.sin(a)), (x0, y + 5 + drop + (xm - x0) * math.sin(a)), (xm - 2, y + 5 + drop * 0.3)]
            right = [(xm + 2, y + drop * 0.3), (x1, y + drop + (x1 - xm) * math.sin(a)), (x1, y + 5 + drop + (x1 - xm) * math.sin(a)), (xm + 2, y + 5 + drop * 0.3)]
            L.fx.append(ev(0, T + f / FPS, T + (f + 1) / FPS, 'FX', c.name, f"{look}\\alpha&H{fade:02X}&{cl}\\p1", _quad(left) + _quad(right) + "{\\p0}"))
    _late(L, late)


def _rrect(w, h, r):
    k = 0.5523 * r
    return (f"m {-w + r:.1f} {-h:.1f} l {w - r:.1f} {-h:.1f} b {w - r + k:.1f} {-h:.1f} {w:.1f} {-h + r - k:.1f} {w:.1f} {-h + r:.1f} "
            f"l {w:.1f} {h - r:.1f} b {w:.1f} {h - r + k:.1f} {w - r + k:.1f} {h:.1f} {w - r:.1f} {h:.1f} "
            f"l {-w + r:.1f} {h:.1f} b {-w + r - k:.1f} {h:.1f} {-w:.1f} {h - r + k:.1f} {-w:.1f} {h - r:.1f} "
            f"l {-w:.1f} {-h + r:.1f} b {-w:.1f} {-h + r - k:.1f} {-w + r - k:.1f} {-h:.1f} {-w + r:.1f} {-h:.1f} ")


def V_seal(c):
    """盖印·<秒>..: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    ts = [float(a) for a in c.args if a.replace('.', '', 1).isdigit()]
    pairs = [(g, max(t, g.t_in + 0.04)) for g, t in zip(gl, ts) if t < g.t_out - 0.2]   # the line may enter after the MV frame
    for g, t in pairs:
        add(g, (t - 0.001, {}), (t, dict(sx=0.6, sy=0.6)), (t + 0.035, dict(sx=0.25, sy=0.25)), (t + 0.1, {}))

    def late():
        for g, t in pairs:
            s = g.size * 0.56
            d = _rrect(s, s, s * 0.18)
            dur = int((g.t_out - t) * 1000)
            pop = "\\fscx160\\fscy160\\t(0,33,\\fscx120\\fscy120)\\t(33,100,\\fscx100\\fscy100)"
            # a hanko: a vermilion block behind the glyph and a hard rim round it, stamped down on the MV's frame
            L.fx.append(ev(0, t, g.t_out, 'FX', c.name, f"\\an7\\pos({g.x:.1f},{g.y:.1f})\\shad0\\bord0\\blur0.5\\1c{bgr(SEAL)}\\1a&H38&"
                           f"{pop}\\t(500,1200,\\1a&H78&)\\t({max(0, dur - 200)},{dur},\\alpha&HFF&){cl}\\p1", d + "{\\p0}"))
            L.fx.append(ev(1, t, g.t_out, 'FX', c.name, f"\\an7\\pos({g.x:.1f},{g.y:.1f})\\shad0\\bord4.5\\blur0.5\\1a&HFF&\\3c{bgr(SEAL)}"
                           f"{pop}\\t({max(0, dur - 200)},{dur},\\alpha&HFF&){cl}\\p1", d + "{\\p0}"))
    _late(L, late)


def V_cuts(c):
    """刀痕: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    bl = [b for _, b in beats_in(c.P, gl[0].a - 0.05, max(g.t_out for g in gl) - 0.3)]
    for k, b in enumerate(bl):
        g = gl[k % len(gl)]
        add(g, (b - 0.001, {}), (b + 0.04, dict(dx=3, rz=-3)), (b + 0.2, {}))

    def late():
        cut = (200, 24, 40)
        for k, b in enumerate(bl):
            g = gl[k % len(gl)]
            polys = _ink(g, c.P)
            if not polys:
                continue
            h = g.size * 0.6
            sgn = 1 if k % 2 == 0 else -1
            band = _quad([(g.x - h, g.y - sgn * h * 0.8 - 2.6), (g.x + h, g.y + sgn * h * 0.8 - 2.6), (g.x + h, g.y + sgn * h * 0.8 + 2.6), (g.x - h, g.y - sgn * h * 0.8 + 2.6)]).strip()
            A.follow(L.fx, c.name, 7, g, b, b + 2 / FPS, polys, f"\\bord0\\blur0.3\\1c&HFFFFFF&\\clip({band.replace('2.6', '5.0')})")
            A.follow(L.fx, c.name, 7, g, b + 2 / FPS, g.t_out, polys, f"\\bord0\\blur0.3\\1c{bgr(cut)}\\clip({band})")
    _late(L, late)


def V_hang(c):
    """悬问·<字>: see the module doc."""
    L = c.line
    allg = _real(L.glyphs)
    q = _gate(c, allg)
    if q is None:
        return
    T = q.a
    for g in allg:
        if g is q:
            g.dim.append((T, WHITE))
            add(g, (T - 0.001, {}), (T + 0.15, dict(dy=-8, sx=0.08, sy=0.08)), (g.t_out, dict(dy=-8, sx=0.08, sy=0.08)))
        elif g.t_in < T < g.t_out:
            add(g, (T - 0.001, {}), (T + 0.2, dict(am=-0.55)), (g.t_out, dict(am=-0.55)))


def V_inkbloom(c):
    """墨花·<字>: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]
    flw = _gate(c, gl)
    if not gl:
        return
    for k, g in enumerate(gl[1:], 1):
        add(g, (g.a - 0.001, {}), (g.a + 0.18, dict(dx=-4, rz=5)), (g.a + 0.6, dict(dx=-2, rz=3)), (g.t_out, dict(dx=-2, rz=3)))

    def late():
        ink = (150, 18, 40)      # crimson: the stain shows on any glyph colour and is the spider lily's own red
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            x0 = g.x - g.w * 0.6
            for f in range(10):
                r = g.w * 1.3 * (1 - (1 - (f + 1) / 10) ** 2)
                cd = circ(r, x0, g.y).strip()
                t0 = g.a + f / 20
                A.follow(L.fx, c.name, 5, g, t0, g.a + (f + 1) / 20 if f < 9 else g.t_out, polys, f"\\bord0\\blur0.4\\1c{bgr(ink)}\\1a&H00&\\clip({cd})")
        if flw is not None:
            g = flw
            pet, cen = flower('彼岸', g.size * 0.85)
            t0, t1 = g.a + 0.05, g.t_out
            dur = int((t1 - t0) * 1000)
            pos = f"\\an7\\pos({g.x + g.w * 0.62:.1f},{g.y - g.size * 0.42:.1f})\\shad0\\fscx30\\fscy30\\t(0,450,0.45,\\fscx100\\fscy100)\\t({max(0, dur - 200)},{dur},\\alpha&HFF&)"
            red = (214, 36, 48)
            L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord4.5\\blur0.6\\1a&HFF&\\3c{bgr(mix(red, BLACK, .8))}{cl}\\p1", pet + "{\\p0}"))
            L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord1.6\\blur0.5\\1c{bgr(red)}\\3c{bgr(mix(red, BLACK, .6))}{cl}\\p1", pet + "{\\p0}"))
            L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord0.6\\blur0.4\\1c{bgr(mix(red, WHITE, .3))}{cl}\\p1", cen + "{\\p0}"))
    _late(L, late)


JUDGE_VERBS = {'断台': V_pedestal, '盖印': V_seal, '刀痕': V_cuts, '悬问': V_hang, '墨花': V_inkbloom}
