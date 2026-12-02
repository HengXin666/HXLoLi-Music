"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン (2026-12-02), song-agnostic, default off. Sources (design.md 意象):
白 counts chess as a 0/1 game and reads the board by calculation (Wikipedia ノーゲーム・ノーライフ); the lyric
"白・黒・壱・零"; 人類種's piece is the King; the world rule 【十の盟約】 sworn with "盟約に誓って"; the bell that
ナスカ put in for "hope" (リスアニ 2014-05-21).

    零壱[·聚|·散]  binary: 聚 = before the line is read, each glyph is gathered from small 0/1 digits that fly in to its
                   own ink and the glyph fades in under them (done before it is sung); 散 = when the line leaves, each
                   glyph lets go of 0/1 digits from its ink and they go out, the glyph fades. The way in (round, from
                   the left, rain, from the right, rising) and the way out (up, right, fall, left, burst) are picked by
                   the line number, so neighbouring lines differ (rule 51). Digits are text in
                   the pixel face DotGothic16, line light with a dark edge.
    翻棋           an othello stone turned: as each glyph is sung it narrows to an edge (0.08 s), its fill swaps (even
                   glyphs to white, odd to the line colour's dark) and it opens again (0.12 s).
    盟約[·<字>]    the oath: a frame round the whole lyric block (ruby top to the Chinese line, a stadium, so it crosses
                   no glyph) is drawn from its left end (空) and its right end (白) at once and closes at the top and
                   bottom middles on <字>'s note (default the span's first glyph); ten short ticks stand out from it
                   (十の盟約), one light swells along it and it fades in 1.2 s; the span's glyphs go white-hot and settle.
    鐘             the bell of hope: from the span's first note and on each later bar head of the line (three at most)
                   a thin ring leaves the lyric block's edge and opens outward 40 px and fades (never through glyphs);
                   the span nods 3 px on each ring.
    王[·黒]        人類種's piece: a King (white, ·黒 black) is set down beside the line's end on the first bar head
                   (drops 26 px, squashes, settles), hops 4 px on every bar head, and is lifted off as the line leaves.
"""
import math
import random
from kfx_core import ev, bgr, mix, WHITE, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_ice_base import ramp
from kfx_motif import beats_in, is_down
import kfx_glyphart as A
from kfx_ngnl_kit import _points, _band, _ellipse_pts, _block, _stadium, _stroke, _king

DIGIT_FONT = 'DotGothic16'
INK_DARK = (34, 28, 48)
FPS = 30.0


def _digit(fx, nm, t0, t1, p0, p1, tags, ch):
    from kfx_draw import ms
    fx.append(ev(12, t0, t1, 'FX', nm, f"\\an5\\move({p0[0]:.1f},{p0[1]:.1f},{p1[0]:.1f},{p1[1]:.1f},0,{ms(t1 - t0)})"
                 f"\\fn{DIGIT_FONT}\\b0\\i0\\shad0{tags}", ch))


IN_FORMS = ('ring', 'left', 'rain', 'right', 'rise')
OUT_FORMS = ('up', 'right', 'fall', 'left', 'burst')


def _from(form, rnd, g, px, py):
    """where a gathering digit starts: round the glyph, from the left / right, falling from above, rising from below."""
    r = rnd.uniform(0.7, 1.15) * g.size
    if form == 'ring':
        ang = rnd.uniform(0, 2 * math.pi)
        return g.x + px + math.cos(ang) * r, g.y + py + math.sin(ang) * r * 0.6
    if form in ('left', 'right'):
        s = -1 if form == 'left' else 1
        return g.x + px + s * r * 1.3, g.y + py + rnd.uniform(-10, 10)
    if form == 'rain':
        return g.x + px + rnd.uniform(-8, 8), g.y + py - r * 0.9
    return g.x + px + rnd.uniform(-8, 8), g.y + py + r * 0.8


def _to(form, rnd, p0, g):
    """where a leaving digit goes."""
    if form == 'up':
        return p0[0] + rnd.uniform(-14, 14), p0[1] - rnd.uniform(26, 58)
    if form in ('left', 'right'):
        s = -1 if form == 'left' else 1
        return p0[0] + s * rnd.uniform(50, 110), p0[1] + rnd.uniform(-12, 6)
    if form == 'fall':
        return p0[0] + rnd.uniform(-10, 10), p0[1] + rnd.uniform(30, 62)
    ang = math.atan2(p0[1] - g.y, p0[0] - g.x + 1e-3)
    d = rnd.uniform(34, 70)
    return p0[0] + math.cos(ang) * d, p0[1] + math.sin(ang) * d * 0.6


def V_binary(c):
    """零壱[·聚|·散]: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    mode = '散' if '散' in c.args else '聚'
    light = mix(c.col, WHITE, 0.7)
    rnd = random.Random(int(L.s * 100) + (7 if mode == '散' else 3))
    span = _real(c.span)
    # rule 51: each line takes its own way in / out (seeded by the line number, neighbours differ)
    form = (IN_FORMS if mode == '聚' else OUT_FORMS)[(L.idx * 3 + (1 if mode == '散' else 0)) % 5]
    for k, g in enumerate(span):
        pts = _points(g, c.P, 12 if mode == '聚' else 14, rnd)
        fs = max(14, round(g.size * 0.2))
        base = f"\\fs{fs}\\bord1.6\\blur0.6\\1c{bgr(light)}\\3c{bgr(INK_DARK)}{cl}"
        if mode == '聚':
            t0 = g.t_in + 0.015 * k
            t1 = min(t0 + 0.34, g.a - 0.2)
            if t1 - t0 < 0.18:
                continue
            add(g, (g.t_in, dict(am=-1)), (t1 - 0.12, dict(am=-1)), (t1 + 0.06, {}))
            for j, (px, py) in enumerate(pts):
                p0 = _from(form, rnd, g, px, py)
                p1 = (g.x + px, g.y + py)
                s = t0 + rnd.uniform(0, 0.08)
                al = ramp([(s, 0xFF), (s + 0.08, 0x10), (t1 - 0.05, 0x10), (t1 + 0.12, 0xFF)], s, t1 + 0.12, 'alpha')
                _digit(L.fx, nm, s, t1 + 0.12, p0, p1, base + al, rnd.choice('01'))
        else:
            t0 = g.t_out
            life = max(0.3, min(0.6, g.t_end - g.t_out))     # gone before the next line is read (kfx_residue)
            add(g, (t0, {}), (t0 + min(0.25, life * 0.7), dict(am=-1, dy=-4)))
            for j, (px, py) in enumerate(pts):
                s = t0 + rnd.uniform(0, 0.06)
                p0 = (g.x + px, g.y + py)
                p1 = _to(form, rnd, p0, g)
                e = t0 + life
                al = ramp([(s, 0x30), (s + 0.04, 0x10), (e, 0xFF)], s, e, 'alpha')
                _digit(L.fx, nm, s, e, p0, p1, base + al, rnd.choice('01'))


def V_othello(c):
    """翻棋: see the module doc."""
    dark = mix(c.col, WHITE, 0.3)        # v3: the 'black' face is the line colour, not ink (dark fill on a dark edge read 1.5:1)
    for k, g in enumerate(_real(c.span)):
        a = g.a
        add(g, (a - 0.02, {}), (a + 0.08, dict(sx=-0.94, sy=0.04)), (a + 0.2, {}))
        g.dim.append((a + 0.08, (246, 244, 250) if k % 2 == 0 else dark))
        g.glow = max(g.glow, 0.45)


def _word(c, gl):
    for a in c.args:
        for g in gl:
            if a and g.ch == a:
                return g
    return gl[0]


def V_oath(c):
    """盟約[·<字>]: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    span = _real(c.span)
    if not span:
        return
    gate = _word(c, span)
    T = gate.a
    for g in span:
        g.tint = mix(c.col, WHITE, 0.8)
        g.glow = 1.0
        add(g, (T - 0.02, {}), (T + 0.06, dict(sx=0.06, sy=0.06)), (T + 0.4, {}))

    def late():
        x0, y0, x1, y1 = _block(L, c.P)
        pts = _stadium(x0, y0, x1, y1, 160)
        n = len(pts) - 1
        half = n // 2
        gold = mix(c.col, (255, 236, 190), 0.6)
        draw = 0.45
        nf = int(draw * FPS)
        # the ring starts at the left end (空) and the right end (白) and closes at the top and bottom middles on T
        q1, q2, q3 = n // 4, n // 2, 3 * n // 4
        arcs = (pts[0:q1 + 1], pts[q3:n + 1][::-1], pts[q1:q2 + 1][::-1], pts[q2:q3 + 1])
        for k in range(nf + 1):
            u = 1 - (1 - min(1, (k + 1) / nf)) ** 2
            s0 = T - draw + k / FPS
            s1 = s0 + 1 / FPS if k < nf else T + 1.2
            d = "".join(_stroke(a[:max(2, int(len(a) * u))], 3.0) for a in arcs)
            al = "\\alpha&H18&" if k < nf else ramp([(T, 0x00), (T + 0.3, 0x30), (T + 1.2, 0xFF)], T, T + 1.2, 'alpha')
            L.fx.append(ev(2, s0, s1, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord2\\blur2\\1c{bgr(WHITE)}\\3c{bgr(gold)}{al}{cl}\\p1", d + "{\\p0}"))
        ticks = ""
        for i in range(10):                          # 十の盟約: ten ticks standing out from the closed ring
            j = int(n * (i + 0.5) / 10)
            (xa, ya), (xb, yb) = pts[max(j - 1, 0)], pts[min(j + 1, n)]
            dx, dy = xb - xa, yb - ya
            q = math.hypot(dx, dy) or 1
            ox, oy = dy / q, -dx / q                 # outward normal (clockwise path)
            x, y = pts[j]
            tx, ty = dx / q * 2.2, dy / q * 2.2
            ticks += (f"m {x + tx:.1f} {y + ty:.1f} l {x + ox * 13 + tx:.1f} {y + oy * 13 + ty:.1f} "
                      f"{x + ox * 13 - tx:.1f} {y + oy * 13 - ty:.1f} {x - tx:.1f} {y - ty:.1f} ")
        L.fx.append(ev(3, T, T + 1.2, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord1.2\\blur0.8\\1c{bgr(WHITE)}\\3c{bgr(gold)}"
                       f"{ramp([(T, 0x00), (T + 0.4, 0x20), (T + 1.2, 0xFF)], T, T + 1.2, 'alpha')}{cl}\\p1", ticks + "{\\p0}"))
        L.fx.append(ev(1, T, T + 0.9, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord12\\blur14\\1a&HFF&\\3c{bgr(gold)}"
                       f"{ramp([(T, 0x40), (T + 0.15, 0x58), (T + 0.9, 0xFF)], T, T + 0.9, '3a')}{cl}\\p1", _stroke(pts, 3.0) + "{\\p0}"))
    _late(L, late)


def V_bell(c):
    """鐘: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    span = _real(c.span)
    if not span:
        return
    t0 = span[0].a
    times = [t0] + [t for k, t in beats_in(c.P, t0 + 0.5, L.t_out - 0.6) if is_down(c.P, k)][:2]
    for t in times:
        for g in span:
            add(g, (t - 0.01, {}), (t + 0.06, dict(dy=-3)), (t + 0.32, {}))

    def late():
        x0, y0, x1, y1 = _block(L, c.P)
        light = mix(c.col, WHITE, 0.6)
        for t in times:
            life = 0.9
            n = int(life * FPS)
            for k in range(n):
                u = 1 - (1 - (k + 1) / n) ** 2.2
                g = 4 + 40 * u                       # the ring leaves the block's edge and opens outward
                pts = _stadium(x0 - g * 1.6, y0 - g * 0.9, x1 + g * 1.6, y1 + g * 0.9, 120)
                a = int(0x40 + 0xBF * ((k + 1) / n) ** 1.2)
                L.fx.append(ev(0, t + k / FPS, t + (k + 1) / FPS, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord1.5\\blur2.5\\1c{bgr(light)}"
                               f"\\3c{bgr(light)}\\alpha&H{a:02X}&{cl}\\p1", _stroke(pts, 2.2) + "{\\p0}"))
    _late(L, late)


def V_king(c):
    """王[·黒]: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    allg = _real(L.glyphs)
    if not allg:
        return
    black = '黒' in c.args
    fill, edge = ((40, 34, 54), (236, 232, 244)) if black else ((248, 246, 252), (52, 44, 70))
    last = max(allg, key=lambda g: g.x)
    h = min(66, last.size * 0.85)
    cx, by = last.x + last.w / 2 + 34, last.y + last.size * 0.36
    bars = [t for k, t in beats_in(c.P, L.t_in, L.t_out) if is_down(c.P, k)]
    t_set = bars[0] if bars else L.t_in + 0.3
    t_off = L.t_out

    def path(dy, sq):
        return _king(cx, by + dy, h * (1 - sq))
    keys = [(t_set - 0.18, -26, 0.0), (t_set, 0, 0.12), (t_set + 0.1, 0, -0.04), (t_set + 0.2, 0, 0)]
    for b in bars[1:]:
        if b < t_off - 0.25:
            keys += [(b - 0.12, -4, 0), (b, 0, 0.06), (b + 0.12, 0, 0)]
    keys.append((t_off, 0, 0))
    keys.append((t_off + 0.25, -18, 0))
    seg = []
    t = keys[0][0]
    while t < keys[-1][0]:
        for (ta, ya, qa), (tb, yb, qb) in zip(keys, keys[1:]):
            if ta <= t < tb:
                u = (t - ta) / (tb - ta)
                seg.append((t, ya + (yb - ya) * u, qa + (qb - qa) * u))
                break
        t += 1 / FPS
    for (t, dy, sq), nxt in zip(seg, seg[1:] + [(keys[-1][0], 0, 0)]):
        a = 0xFF if t < keys[0][0] else (int(0xFF * min(1, (t - t_off) / 0.25)) if t >= t_off else 0)
        a = max(a, int(0xFF * max(0, 1 - (t - keys[0][0]) / 0.12))) if t < keys[0][0] + 0.12 else a
        L.fx.append(ev(6, t, nxt[0], 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord2.2\\blur0.8\\1c{bgr(fill)}\\3c{bgr(edge)}"
                       f"\\alpha&H{a:02X}&{cl}\\p1", path(dy, sq) + "{\\p0}"))


NGNL_VERBS = {'零壱': V_binary, '翻棋': V_othello, '盟約': V_oath, '鐘': V_bell, '王': V_king}
