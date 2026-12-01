"""kfx memory verbs III (朝焼けのスターマイン v3, 2026-11-28; generic, no song text inside).

用户 2026-11-28 02:34: 字的跳动和移动只是氛围, 特效里只占一成; 每句要有物象或意象特效, 伤感的歌特效本身要伤感.
Every effect here is drawn on the glyph itself (its own ink, its own place): nothing leaves the glyph (坑 55).

    失焦[·<字>]  out of focus: the whole line goes soft (blur 2.6) as it comes in; the glyph <字> (default the
                span's first) pulls into focus on its note, holds 0.5 s, and slips out again with the rest.
    噪蚀         eaten by noise: from 0.2 s after each note, static eats the glyph - holes of 3-6 px open in its
                ink, more every 0.1 s, until a third of it is gone when the line leaves.
    掌温[·<色>]  warmth of a hand: from each note a warm fill spreads out of the glyph's centre (a growing disc,
                0.6 s), its outer strokes stay in the line's cold colour.
    颤影         trembling: three thin outlines of the glyph's own ink shiver on it (+-1.5 px, 20 times a
                second) from its note until the line leaves.
    双色         two hearts: a blue and a pink edge of the glyph, 5 px to either side, slide into it on its note
                (0.6 s) and leave one violet edge.
    倒带         rewind: on each note the glyph is cut into 9 strips that judder sideways (a tape rewinding,
                12 steps a second, at most 10 px) for 0.6 s and stop where they were - it cannot go back.
    红晕         a blush: a pink veil rises on the glyph and fades, twice (·一: once, and it does not come back).
    满溢[·<色>]  brimming: from the span's first note the glyphs fill from the bottom like a glass (level
                rises to the top at the span's last note) and the brim flares; ·晨 = cold first light, slower.
"""
import math, random
from kfx_core import bgr, mix, WHITE, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
import kfx_glyphart as A


def _hex(s, d):
    try:
        s = s.lstrip('#')
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except (ValueError, IndexError, AttributeError):
        return d


def _box(polys):
    xs = [x for p in polys for x, _ in p]
    ys = [y for p in polys for _, y in p]
    return min(xs), min(ys), max(xs), max(ys)


def draw(L, nm, layer, g, t0, t1, polys, tags, dx=0.0, dy=0.0, edge=False):
    """the glyph's ink at the glyph's pose at t0 (for effects that hide the real glyph or clip in screen space).
    edge: also its dark under-edge (the skin's 6 px dark layer), so the stand-in reads on a bright picture too
    (用户 03:00 "配色 ... 会让人看不清楚": 1:25 the cracked glyph had no dark edge and vanished on a white shot)."""
    if t1 - t0 < 0.005:
        return
    v = total(g.tracks, t0)
    if edge:
        cl = ''.join(m for m in __import__('re').findall(r'\\i?clip\([^)]*\)', tags))
        dark = mix(L.color, (0, 0, 0), 0.82)
        L.fx.append(ev(max(0, layer - 1), t0, t1, 'FX', nm, f"\\an7\\pos({g.x + v['dx'] + dx:.1f},{g.y + v['dy'] + dy:.1f})\\shad0"
                       f"\\1c{bgr(dark)}\\3c{bgr(dark)}\\bord5\\blur2\\alpha&H70&{cl}\\p1", A.d_of(polys) + "{\\p0}"))
    L.fx.append(ev(layer, t0, t1, 'FX', nm, f"\\an7\\pos({g.x + v['dx'] + dx:.1f},{g.y + v['dy'] + dy:.1f})\\bord0\\shad0{tags}\\p1",
                   A.d_of(polys) + "{\\p0}"))


def gl_of(c, pad=0.3):
    return [g for g in _real(c.span) if g.a < g.t_out - pad]


def V_defocus(c):
    L = c.line
    tgt = c.arg(0)
    al = _real(L.glyphs)
    gl = _real(c.span)
    focus = next((g for g in gl if g.ch == tgt), gl[0] if gl else None)
    for g in al:
        add(g, (g.t_in, dict(bl=7)), (g.t_out, dict(bl=7)))
    if focus:
        t = focus.a
        add(focus, (t - 0.25, {}), (t, dict(bl=-7)), (t + 0.7, dict(bl=-7)), (t + 0.9, {}))


def V_noise(c):
    L = c.line
    gl = gl_of(c, 0.5)
    rnd = random.Random(len(L.text) * 97 + getattr(L, 'idx', 0))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            x0, y0, x1, y1 = _box(polys)
            t0, t1 = g.a + 0.2, g.t_out
            add(g, (t0 - 0.01, {}), (t0, dict(am=-1)), (g.t_end + 0.3, dict(am=-1)))
            holes = []
            steps = max(1, int((t1 - t0) * 10))
            per = max(3, int((x1 - x0) * (y1 - y0) / 18 / 2 / steps))
            v = total(g.tracks, t0)
            ox, oy = g.x + v['dx'], g.y + v['dy']
            col = mix(L.color, WHITE, 0.55)
            for k in range(steps):
                for _ in range(per):
                    hx, hy, r = rnd.uniform(x0, x1) + ox, rnd.uniform(y0, y1) + oy, rnd.uniform(2, 4.5)
                    holes.append(f"m {hx - r:.1f} {hy - r:.1f} l {hx + r:.1f} {hy - r:.1f} {hx + r:.1f} {hy + r:.1f} {hx - r:.1f} {hy + r:.1f}")
                a, b = t0 + k * 0.1, min(t1, t0 + (k + 1) * 0.1)
                ic = "\\iclip(" + ' '.join(holes) + ")"
                draw(L, c.name, 3, g, a, b, polys, f"\\1c{bgr(col)}\\3c{bgr(L.color)}\\bord1.2{ic}", edge=True)
    _late(L, late)


def V_palm(c):
    L = c.line
    warm = _hex(c.arg(0), (255, 196, 140))
    gl = gl_of(c)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            r1 = g.size * 0.7
            v = total(g.tracks, g.a)
            cx, cy = g.x + v['dx'], g.y + v['dy']
            for k in range(8):
                r = r1 * (k + 1) / 8
                circ = ' '.join(f"{'m' if j == 0 else ('l' if j == 1 else '')} {cx + r * math.cos(j * math.pi / 12):.1f} {cy + r * math.sin(j * math.pi / 12):.1f}" for j in range(24))
                t0 = g.a + 0.075 * k
                t1 = g.a + 0.075 * (k + 1) if k < 7 else g.t_out
                draw(L, c.name, 6, g, t0, t1, polys, f"\\1c{bgr(warm)}\\3c{bgr(warm)}\\bord2\\blur2\\alpha&H08&\\clip({circ})")
    _late(L, late)


def V_tremble(c):
    L = c.line
    gl = gl_of(c)
    rnd = random.Random(getattr(L, 'idx', 0) * 31)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            n = int((g.t_out - g.a) * 20)
            for k in range(n):
                t0 = g.a + k / 20
                for j in range(3):
                    draw(L, c.name, 6, g, t0, t0 + 0.05, polys, f"\\1a&HFF&\\3c{bgr(mix(L.color, WHITE, .4))}\\bord1.6\\blur0.6\\3a&H28&",
                         rnd.uniform(-3.2, 3.2), rnd.uniform(-2.4, 2.4))
    _late(L, late)


def V_twohearts(c):
    L = c.line
    gl = gl_of(c)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            for col, s in (((140, 190, 255), -1), ((255, 160, 200), 1)):
                A.follow(L.fx, c.name, 6, g, g.a, min(g.a + 0.6, g.t_out), [[(x + 9 * s, y) for x, y in p] for p in polys],
                         f"\\1a&HFF&\\3c{bgr(col)}\\bord2.5\\blur2\\3a&H40&",
                         lambda s0, s1, s=s: f"\\t(0,{int((s1 - s0) * 1000)},\\3a&H90&)")
            A.follow(L.fx, c.name, 6, g, g.a + 0.6, g.t_out, polys, f"\\1a&HFF&\\3c{bgr((200, 160, 255))}\\bord2.5\\blur2.5\\3a&H50&")
            n = 6
            for k in range(n):
                t0, t1 = g.a + 0.1 * k, g.a + 0.1 * (k + 1)
                off = 9 * (1 - (k + 1) / n)
                for col, s in (((140, 190, 255), -1), ((255, 160, 200), 1)):
                    draw(L, c.name, 6, g, t0, min(t1, g.t_out), polys, f"\\1a&HFF&\\3c{bgr(col)}\\bord2\\blur1.5\\3a&H30&", s * off, 0)
    _late(L, late)


def V_rewind(c):
    L = c.line
    gl = gl_of(c, 0.8)
    rnd = random.Random(getattr(L, 'idx', 0) * 7 + 3)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            te = g.a + 0.05
            add(g, (te - 0.01, {}), (te, dict(am=-1)), (te + 0.6, dict(am=-1)), (te + 0.61, {}))
            top, h = g.y - g.size * 0.62, g.size * 1.24
            for s in range(9):
                y0, y1 = top + h * s / 9, top + h * (s + 1) / 9
                for k in range(8):
                    t0 = te + k * 0.075
                    off = 0 if k == 7 else rnd.uniform(-20, 20) * (1 - k / 10)
                    cl = "\\clip(%d,%.1f,%d,%.1f)" % (round(g.x - g.size), y0, round(g.x + g.size), y1)
                    col = mix((200, 230, 255), WHITE, 0.3) if k < 7 else mix(L.color, WHITE, .6)
                    draw(L, c.name, 4, g, t0, t0 + 0.075 + (0.01 if k == 7 else 0), polys, f"\\1c{bgr(col)}\\blur0.5{cl}", off, 0, edge=True)
    _late(L, late)


def V_blush(c):
    L = c.line
    once = c.arg(0) == '一'
    gl = gl_of(c)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            for k in range(1 if once else 2):
                t0 = g.a + 0.6 * k
                if t0 + 0.5 > g.t_out:
                    break
                A.follow(L.fx, c.name, 6, g, t0, t0 + 0.55, polys, "\\1c&HA078FF&\\3c&H9060FF&\\bord5\\blur6",
                         lambda s0, s1: "\\alpha&HFF&\\t(0,200,\\alpha&H00&)\\t(250,550,\\alpha&HFF&)")
    _late(L, late)


def V_brim(c):
    L = c.line
    dawn = c.arg(0) == '晨'
    col = (230, 240, 255) if dawn else _hex(c.arg(0), (255, 190, 220))
    gl = gl_of(c)
    if not gl:
        return
    T0, T1 = gl[0].a, max(gl[-1].a + 0.2, gl[-1].b) * (1.0 if not dawn else 1.0)
    if dawn:
        T1 = T1 + 0.6

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            x0, y0, x1, y1 = _box(polys)
            n = 12
            for k in range(n):
                u = (k + 1) / n
                t0 = T0 + (T1 - T0) * k / n
                t1 = T0 + (T1 - T0) * (k + 1) / n if k < n - 1 else g.t_out
                level = g.y + y1 - (y1 - y0) * u
                cl = "\\clip(%d,%.1f,%d,%d)" % (round(g.x + x0 - 4), level, round(g.x + x1 + 4), round(g.y + y1 + 4))
                draw(L, c.name, 6, g, t0, min(t1, g.t_out), polys, f"\\1c{bgr(col)}\\blur0.8\\alpha&H{0x30 if dawn else 0x10:02X}&{cl}")
            if T1 + 0.5 < g.t_out:
                A.follow(L.fx, c.name, 6, g, T1, T1 + 0.5, polys, f"\\1a&HFF&\\3c{bgr(col)}\\bord5\\blur7",
                         lambda s0, s1: "\\3a&H20&\\t(0,500,\\3a&HFF&)")
    _late(L, late)


MEMORY3_VERBS = {'失焦': V_defocus, '噪蚀': V_noise, '掌温': V_palm, '颤影': V_tremble, '双色': V_twohearts,
                 '倒带': V_rewind, '红晕': V_blush, '满溢': V_brim}
