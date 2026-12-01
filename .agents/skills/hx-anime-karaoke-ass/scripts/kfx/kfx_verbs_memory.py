"""kfx memory verbs (今井麻美《朝焼けのスターマイン》, プラスティック・メモリーズ ED, 2026-11-28; generic, no song text inside).

The song is a Giftia's last night of fireworks: a kaleidoscope sky, light that melts away, every second burnt into memory,
a starmine (a barrage of fireworks) seen once. Every copy of a glyph drawn here stays on the glyph itself (坑 55: a copy
that leaves the glyph reads as a second, overlapping word); nothing is drawn that is not the glyph's own ink.

    万华[·<色>]   kaleidoscope: as each glyph of the span is sung, its own ink is mirrored into four (as is, left-right,
                 up-down, both) behind it in four pale colours, which fade in
                 0.7 s. ·<色> = the first of the colours (#RRGGBB).
    溶            light melting: 0.1 s after each note the glyph swells with light (a white copy of its ink over it,
                 blur 0 -> 6, fading in 0.6 s) and sags 4 px as if softening; it is back in shape 0.6 s later.
    连发          starmine: each sung glyph flashes in the next firework colour (gold, pink, cyan, lime, violet) - its
                 fill and a glow on its own outline - and pops up 6 px; on the span's last note every sung glyph of the
                 span flashes again, left to right 0.07 s apart, like the last volley of a starmine.
    烙            burnt in: as each glyph is sung its fill goes white-hot and cools to deep gold over 0.5 s, and a faint
                 gold outline of its own ink stays on it until the line leaves.
"""
import math
from kfx_core import bgr, mix, WHITE
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
import kfx_glyphart as A

KALEI = [(255, 176, 206), (168, 216, 255), (196, 255, 196), (255, 228, 150)]
FIRE = [(255, 214, 120), (255, 150, 200), (130, 230, 255), (190, 255, 130), (200, 160, 255)]
GOLD = (255, 196, 92)


def _hex(s, default):
    try:
        s = s.lstrip('#')
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except (ValueError, IndexError, AttributeError):
        return default


def _fade(a0, dur_ms):
    return lambda s0, s1: f"\\alpha&H{a0:02X}&\\t(0,{dur_ms},\\alpha&HFF&)"


# Agent Notes: 朝焼けのスターマイン kfx (万华 溶 连发 烙: 字影只贴在字上)
# .agents/notes/implemented/feature/2026-11-28-kfx-starmine.md
def V_kaleido(c):
    """万华[·<色>]: see the module doc."""
    L, cl = c.line, _clip(c)
    cols = [_hex(c.arg(0), KALEI[0])] + KALEI[1:]
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            t = g.a
            for (mx, my), col in zip(((1, 1), (-1, 1), (1, -1), (-1, -1)), cols):
                ps = [[(x * mx, y * my) for x, y in p] for p in polys]
                A.follow(L.fx, c.name, 0, g, t, min(t + 0.7, g.t_out), ps,
                         f"\\bord0\\1c{bgr(col)}\\blur1.6{cl}", _fade(0x70, 700))
    _late(L, late)


def V_melt(c):
    """溶: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a + 0.1 < g.t_out - 0.4]
    for g in gl:
        t = g.a + 0.1
        add(g, (t, {}), (t + 0.25, dict(dy=4, sy=0.05, bl=0.6)), (t + 0.6, dict(dy=3, sy=0.04, bl=0.4)), (t + 1.2, {}))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if polys:
                t = g.a + 0.1
                A.follow(L.fx, c.name, 7, g, t, min(t + 0.6, g.t_out), polys,
                         f"\\bord0\\1c{bgr(WHITE)}\\blur0\\t(0,600,\\blur6){cl}", _fade(0x40, 600))
    _late(L, late)


def V_starmine(c):
    """连发: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]
    if not gl:
        return
    fin = gl[-1].a
    shots = []
    for k, g in enumerate(gl):
        col = FIRE[k % len(FIRE)]
        shots.append((g, g.a, col))
        add(g, (g.a, {}), (g.a + 0.06, dict(dy=-6, sx=0.1, sy=0.1)), (g.a + 0.3, {}))
    for k, g in enumerate(gl):
        t = fin + 0.12 + 0.07 * k
        if t + 0.3 < g.t_out:
            shots.append((g, t, FIRE[(k + 2) % len(FIRE)]))
            add(g, (t, {}), (t + 0.05, dict(dy=-4, sx=0.06, sy=0.06)), (t + 0.25, {}))
    for g, t, col in sorted(shots, key=lambda s: s[1]):
        base = g.tint or WHITE
        g.dim.append((t, mix(col, WHITE, 0.25)))
        g.dim.append((t + 0.32, base))

    def late():
        for g, t, col in shots:
            polys = _ink(g, c.P)
            if polys:
                A.follow(L.fx, c.name, 2, g, t, min(t + 0.5, g.t_out), polys,
                         f"\\1a&HFF&\\bord5\\3c{bgr(col)}\\blur7{cl}", lambda s0, s1: "\\3a&H30&\\t(0,500,\\3a&HFF&)")
    _late(L, late)


def V_burn(c):
    """烙: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]
    for g in gl:
        g.dim.append((g.a, (255, 250, 236)))
        g.dim.append((g.a + 0.5, mix(GOLD, WHITE, 0.35)))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if polys:
                A.follow(L.fx, c.name, 2, g, g.a + 0.3, g.t_out, polys,
                         f"\\1a&HFF&\\bord2\\3c{bgr(GOLD)}\\blur2.5\\3a&H90&{cl}")
    _late(L, late)


MEMORY_VERBS = {'万华': V_kaleido, '溶': V_melt, '连发': V_starmine, '烙': V_burn}
