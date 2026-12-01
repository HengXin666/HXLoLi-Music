"""kfx verbs: the glyph's own surface takes the light / texture of the shot it is sung in (v9, 2026-11-26). Song-agnostic;
default off (only a design that names them uses them). Everything is drawn *on the ink* of the glyph (clipped to its own
outline by construction), rides the glyph's pose (kfx_glyphart.follow) and goes when the glyph starts to leave.

Why (用户 2026-11-26, 罪恶王冠 v9 D): "给目前效果偏平的句子补字本身的特效 (字形/描边/光/质感/登场方式随画面)" - lines that only
had the small shared verbs (起 抱 心跳 ...) read flat next to the ones acting out their shot.

    点阵[·<#色>]      the shot is a data screen of glowing dots (罪恶王冠 3:12.7-3:18 genome interface): on each glyph's
                      note its ink fills with a fine grid of light points (every 5 px, 1.8 px), lit from the top down
                      over 0.25 s, then held (no twinkle). A texture, not a pattern beside the word.
    逆光[·<#色>]      the shot is lit by a low sun from behind / one side (4:05-4:09 harbour at sunset): every glyph gets
                      a warm light edge on its sun side (a copy of its ink in the light colour, 3.5 px toward the light,
                      under the fill) lit on its note. Only from the note: the unsung fill is translucent, so a copy
                      under it would tint the whole unsung glyph and read as already sung.
    (下光 - a cold under-light for 1:19.5 - was tried and dropped in v9: on the pale-blue line in a white shot it did
    not read at 1:1. 做不精就删.)
"""
from kfx_core import bgr, mix, hexrgb, WHITE
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip


def _inside(x, y, polys):
    c = False
    for p in polys:
        n = len(p)
        j = n - 1
        for i in range(n):
            xi, yi = p[i]
            xj, yj = p[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
                c = not c
            j = i
    return c


def _col(c, k, d):
    a = c.arg(k)
    return hexrgb(a) if a and a.startswith('#') else d


def V_dots(c):
    """点阵[·<#色>]: see the module doc."""
    from kfx_verbs_mvact import _ink
    L, P = c.line, c.P
    col = _col(c, 0, (18, 64, 112))      # a dot-matrix screen on a pale glyph: deep cyan points (light on light is lost)
    gl = _real(c.span)

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        for g in gl:
            polys = _ink(g, P, tol=0.4)
            if not polys:
                continue
            xs = [x for p in polys for x, _ in p]
            ys = [y for p in polys for _, y in p]
            rows = {}
            y = min(ys) + 2.5
            while y < max(ys):
                x = min(xs) + 2.5
                while x < max(xs):
                    if _inside(x, y, polys):
                        rows.setdefault(round(y, 1), []).append(x)
                    x += 5
                y += 5
            if not rows:
                continue
            t0 = max(g.a, g.t_in + 0.1)
            t1 = g.t_out
            if t1 - t0 < 0.15:
                continue
            ys_ = sorted(rows)
            # the grid lights from the top down: three bands, each its own event so the light runs down the glyph
            for k in range(3):
                band = ys_[k * len(ys_) // 3:(k + 1) * len(ys_) // 3]
                sq = [[(x - 1.1, y - 1.1), (x + 1.1, y - 1.1), (x + 1.1, y + 1.1), (x - 1.1, y + 1.1)] for y in band for x in rows[y]]
                if not sq:
                    continue
                ton = round(t0 + 0.08 * k, 2)
                A.follow(fx, nm, 5, g, ton, t1, sq, f"\\bord0\\1c{bgr(col)}\\blur0.3{cl}",
                         lambda s0, s1, ton=ton: ramp([(ton, 255), (ton + 0.12, 0x20), (ton + 0.5, 0x40)], s0, s1, '1a'))
    _late(L, late)


def V_backlight(c):
    """逆光[·<#色>]: see the module doc."""
    from kfx_verbs_mvact import _ink
    L, P = c.line, c.P
    col = _col(c, 0, (255, 190, 112))
    gl = _real(c.span)
    off = (3.6, -3.2)            # toward the light: right and up; past the fill's 2.6 px edge or it is hidden under it

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        for g in gl:
            polys = [[(x + off[0], y + off[1]) for x, y in p] for p in _ink(g, P)]
            t0 = max(g.a, g.t_in + 0.1)
            if not polys or g.t_out - t0 < 0.2:
                continue
            A.follow(fx, nm, 3, g, t0, g.t_out, polys, f"\\bord0.8\\1c{bgr(col)}\\3c{bgr(mix(col, WHITE, .3))}\\blur0.9{cl}",
                     lambda s0, s1, t0=t0: ramp([(t0, 255), (t0 + 0.25, 0x08)], s0, s1, '1a')
                     + ramp([(t0, 255), (t0 + 0.25, 0x40)], s0, s1, '3a'))
    _late(L, late)


GLYPHFX_VERBS = {'点阵': V_dots, '逆光': V_backlight}
