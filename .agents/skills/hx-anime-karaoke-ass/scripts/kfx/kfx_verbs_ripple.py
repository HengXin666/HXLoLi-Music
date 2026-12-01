"""kfx ripple (东方《果てなき風の軌跡さえ》 v6.1, 2026-11-27; generic, no song text inside).

用户 2026-11-27 22:27: "在穿越所谓的结界或场景切换时, 是不是应该给全部字体做一下波纹之类的变换效果?"

    波纹·<字>      at the note of <字> (its last occurrence in the line) ...
    波纹·<秒>      ... or at that time in the song (a scene change in the MV, e.g. 波纹·205.3) ...
    波纹           ... or at the span's first note:
                  every glyph of the line still on screen goes through one ripple, 0.75 s, travelling left to right.
                  The glyph itself sinks to 35 % and rides the wave (rises and falls, stretches and squeezes, a little
                  blur), and over it its own ink is drawn bent by the water: every point of its outline moves along two
                  sine waves (across: rows of 38 px, along: 90 px) that run through the line, 60 pictures a second, in
                  the colour the glyph has at that moment (sung: the line's colour lifted toward white, else white),
                  with a dark rim. The bend is strongest in the middle of the 0.75 s and gone at both ends, so the
                  hand-back to the real glyph is seamless.
"""
import math
from kfx_core import bgr, mix, WHITE
from kfx_hit import add
from kfx_verbs_pop import _real
from kfx_verbs_mvact import _ink
import kfx_glyphart as A

DUR, FPS = 0.75, 60.0                # 60 pictures a second: 用户 22:56 "给你环境你不发挥"


def _when(c):
    w = c.arg(0)
    if w:
        try:
            return float(w)
        except ValueError:
            k = c.glyph_by_text(w, last=True)
            if k is not None:
                return c.line.glyphs[k].a
    return c.span[0].a


def _dense(poly, step=4.0):
    out = []
    for (xa, ya), (xb, yb) in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(math.hypot(xb - xa, yb - ya) / step))
        out += [(xa + (xb - xa) * k / n, ya + (yb - ya) * k / n) for k in range(n)]
    return out


# Agent Notes: 东方 果てなき風の軌跡さえ kfx v6.1 (连贯大战 波纹 全曲大场面)
# .agents/notes/implemented/feature/2026-11-27-kfx-hatenaki-battle.md
def V_ripple(c):
    """波纹[·<字>|·<秒>]: see the module doc."""
    L = c.line
    T = _when(c)
    gl = [g for g in _real(L.glyphs) if g.t_in + 0.05 < T and T + DUR < g.t_out]
    if not gl:
        return
    x0 = min(g.x for g in gl)
    span = max(1.0, max(g.x for g in gl) - x0)
    for g in gl:
        lag = 0.12 * (g.x - x0) / span
        t0 = T + lag
        add(g, (t0 - 0.01, {}), (t0 + 0.08, dict(am=-0.65)), (t0 + DUR - 0.12, dict(am=-0.65)), (t0 + DUR, {}))
        add(g, (t0, {}), (t0 + DUR * 0.25, dict(dy=-6, sx=0.08, sy=-0.06, bl=0.8)), (t0 + DUR * 0.5, dict(dy=5, sx=-0.07, sy=0.07, bl=0.8)),
            (t0 + DUR * 0.75, dict(dy=-2, sx=0.03)), (t0 + DUR, {}))
    nm, P = c.name, c.P

    def late():
        for g in gl:
            polys = [_dense(p, 2.5) for p in _ink(g, P, tol=0.3)]
            if not polys:
                continue
            lag = 0.12 * (g.x - x0) / span
            n = int(DUR * FPS)
            for k in range(n):
                t = T + lag + k / FPS
                u = (t - T - lag) / DUR
                amp = 6.5 * math.sin(math.pi * u)
                if amp < 0.6:
                    continue
                ph = 2 * math.pi * 2.2 * u
                bent = [[(x + amp * math.sin(2 * math.pi * (y / 38.0) - ph + (g.x + x) / 60.0),
                          y + amp * 0.45 * math.sin(2 * math.pi * ((g.x + x) / 90.0) - ph * 1.1)) for x, y in p] for p in polys]
                col = mix(L.color, WHITE, .35) if t >= g.a else (196, 196, 204)   # unsung: the grey the glyph itself has
                A.follow(L.fx, nm, 6, g, t, t + 1 / FPS, bent, f"\\bord2\\1c{bgr(col)}\\3c&H1E1414&\\blur0.6")
    from kfx_verbs_pop import _late
    _late(L, late)


RIPPLE_VERBS = {'波纹': V_ripple}
