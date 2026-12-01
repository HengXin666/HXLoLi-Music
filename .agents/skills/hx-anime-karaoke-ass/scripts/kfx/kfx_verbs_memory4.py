"""kfx memory verbs IV (朝焼けのスターマイン v3, 2026-11-28; generic, no song text inside). See kfx_verbs_memory3.

    (万花筒 moved to kfx_verbs_memory5 and redone, 用户 03:00 "做得很粗糙")
    烛光[·传]   a candle in the word: a small warm light (the glyph's ink at 55 %, blurred) burns at the glyph's
                heart from its note and flickers (12 a second) until the line leaves; ·传 = it passes from glyph
                to glyph, each burning only until the next is sung; ·心 = only the span's glyphs keep their
                light, every other glyph of the line dims to 55 %.
    定格[·黄]   a snapshot: a shutter flash (the line white for 0.12 s) on the span's first note, then every
                glyph of the line turns to an old photograph's sepia; ·黄 = yellowed further and the grain eats
                its corners.
    电量        time running out: from the span's first note every beat takes 5 % of the light out of the
                span's glyphs (at most 7 beats; they stay readable).
    裂面具      a cracked mask: on each note a jagged crack runs down the glyph and its two halves part 1.5 px,
                the gap shows the glyph's own dark underlayer.
    透          seen through: 0.2 s after each note the glyph loses its fill and only its outline stays.
    扫光[·金|·白|·虹|·写]  a band of light passes over the span left to right: ·金 a wide gold ring band (once),
                ·白 a thin slanted gloss, ·虹 bands of rainbow colours one after another, ·写 the glyphs are
                hidden until the band writes them in (its bright edge leads).
    留一[·<字>] all alone: after the span's last note every glyph of the line except <字> (default the span's
                last word) fades and drifts away one by one; it stays.
    沉水        sinking: a waterline crosses the glyphs at their waist; below it they are tinted deep blue and
                waver (+-2 px, 15 a second) until the line leaves.
    缘线[·<字>]  a thread: a thin red thread is drawn from the span's first glyph to its last (or to <字>) as they are sung,
                sagging between them, and stays until the line leaves.
"""
import math, random
from kfx_core import bgr, mix, WHITE, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
import kfx_glyphart as A
from kfx_verbs_memory3 import draw, gl_of, _box
from kfx_verbs_gensokyo import _clip

SEPIA = (240, 228, 208)   # 03:43: softer, the old brown read as dirty
RAINBOW = [(255, 150, 150), (255, 200, 140), (255, 240, 150), (170, 240, 170), (150, 210, 255), (200, 170, 255)]


def _rot(polys, ang, k, ox, oy):
    ca, sa = math.cos(ang), math.sin(ang)
    return [[(ox + (x * ca - y * sa) * k, oy + (x * sa + y * ca) * k) for x, y in p] for p in polys]


# Agent Notes: 朝焼けのスターマイン kfx v3 (每句一个伤感的物象特效, 动作只占一成)
# .agents/notes/implemented/feature/2026-11-28-kfx-starmine-v3.md
def V_candle(c):
    L = c.line
    mode = c.arg(0)
    gl = gl_of(c)
    rnd = random.Random(getattr(L, 'idx', 0) * 13 + 5)
    if mode == '心':
        for g in _real(L.glyphs):
            if g not in gl:
                g.dim.append((g.t_in, mix(L.color, (40, 40, 48), 0.45)))

    def late():
        for k, g in enumerate(gl):
            polys = _ink(g, c.P)
            if not polys:
                continue
            end = gl[k + 1].a if mode == '传' and k + 1 < len(gl) else g.t_out
            small = [[(x * 0.7, y * 0.7 + g.size * 0.04) for x, y in p] for p in polys]
            n = max(1, int((end - g.a) * 12))
            for i in range(n):
                t0 = g.a + i / 12
                a = rnd.choice((0x00, 0x10, 0x28, 0x18))
                A.follow(L.fx, c.name, 6, g, t0, min(end, t0 + 1 / 12), small, f"\\1c&H90D8FF&\\3c&H2080FF&\\bord5\\blur6\\alpha&H{a:02X}&")
    _late(L, late)


def V_snapshot(c):
    L = c.line
    yellow = c.arg(0) == '黄'
    sp = _real(c.span)
    if not sp:
        return
    T = sp[0].a
    col = (236, 222, 186) if yellow else SEPIA
    for g in _real(L.glyphs):
        if g.t_in < T < g.t_out:
            g.dim.append((T + 0.12, col))

    def late():
        for g in _real(L.glyphs):
            polys = _ink(g, c.P)
            if polys and g.t_in < T < g.t_out - 0.2:
                A.follow(L.fx, c.name, 5, g, T, T + 0.25, polys, "\\1c&HFFFFFF&\\3c&HFFFFFF&\\bord12\\blur10", lambda s0, s1: "\\t(120,250,\\alpha&HFF&)")
    _late(L, late)


def V_battery(c):
    sp = _real(c.span)
    if not sp:
        return
    L = c.line
    t_end = min(g.t_out for g in _real(L.glyphs))
    beats = [t for t in (c.P.get('beats') or []) if sp[0].a <= t < t_end]
    for k, t in enumerate(beats[:7]):
        for g in sp:
            g.dim.append((t, mix(mix(L.color, WHITE, 0.5), (30, 30, 36), 0.05 * (k + 1))))


def V_mask(c):
    L = c.line
    gl = gl_of(c, 0.5)
    rnd = random.Random(getattr(L, 'idx', 0) * 17)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            x0, y0, x1, y1 = _box(polys)
            pts = []
            for k in range(7):
                yy = y0 - 4 + (y1 - y0 + 8) * k / 6
                pts.append((rnd.uniform(-0.18, 0.18) * (x1 - x0), yy))
            left = [(x0 - 20, y0 - 20)] + [(x, y) for x, y in pts] + [(x0 - 20, y1 + 20)]
            right = [(x1 + 20, y0 - 20)] + [(x, y) for x, y in pts] + [(x1 + 20, y1 + 20)]
            t0 = g.a + 0.05
            add(g, (t0 - 0.01, {}), (t0, dict(am=-1)), (g.t_end + 0.3, dict(am=-1)))
            v = total(g.tracks, t0)
            ox, oy = g.x + v['dx'], g.y + v['dy']
            col = mix(L.color, WHITE, 0.55)
            for poly, s in ((left, -1), (right, 1)):
                cl = "\\clip(m " + ' '.join(f"{ox + x:.1f} {oy + y:.1f}" if j != 1 else f"l {ox + x:.1f} {oy + y:.1f}" for j, (x, y) in enumerate(poly if s < 0 else poly)) + ")"
                draw(L, c.name, 3, g, t0, g.t_out, polys, f"\\1c{bgr(col)}\\3c{bgr(mix(L.color, (0, 0, 0), .6))}\\bord1.5{cl}", 2.2 * s, 0.8 * s, edge=True)
    _late(L, late)


def V_clear(c):
    L = c.line
    gl = gl_of(c, 0.4)
    for g in gl:
        t = g.a + 0.2
        add(g, (t - 0.01, {}), (t + 0.25, dict(am=-1)), (g.t_end + 0.3, dict(am=-1)))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if polys:
                draw(L, c.name, 4, g, g.a + 0.2, g.t_out, polys, f"\\1c{bgr(mix(L.color, WHITE, .6))}\\3c{bgr(mix(L.color, WHITE, .7))}\\bord1.6\\blur0.6\\1a&HD0&", edge=True)
    _late(L, late)


def V_sweep(c):
    L = c.line
    mode = c.arg(0, '白')
    sp = _real(c.span)
    if not sp:
        return
    xL = min(g.x - g.size * 0.6 for g in sp)
    xR = max(g.x + g.size * 0.6 for g in sp)
    T0 = sp[0].a - (0.15 if mode == '写' else 0)
    T1 = max(T0 + 0.6, sp[-1].a + 0.25)
    bands = {'金': [((255, 200, 100), 80, 0.0)], '白': [((255, 255, 255), 22, 0.0)],
             '虹': [(col, 26, 0.12 * k) for k, col in enumerate(RAINBOW)], '写': [((255, 250, 235), 22, 0.0)]}[mode]
    if mode == '写':
        for g in sp:
            tw = T0 + (T1 - T0) * (g.x - xL) / max(1, xR - xL)
            add(g, (g.t_in, dict(am=-1)), (tw, dict(am=-1)), (tw + 0.12, {}))

    def late():
        n = int((T1 - T0) * 30)
        for g in sp:
            polys = _ink(g, c.P)
            if not polys:
                continue
            for col, w, lag in bands:
                for k in range(n + 1):
                    t0 = T0 + lag + k / 30
                    if t0 >= g.t_out:
                        break
                    xc = xL + (xR - xL) * k / n
                    if abs(xc - g.x) > g.size * 0.7 + w:
                        continue
                    sk = 14 if mode == '白' else 0
                    cl = "\\clip(m %.1f %.1f l %.1f %.1f %.1f %.1f %.1f %.1f)" % (xc - w / 2 + sk, g.y - 80, xc + w / 2 + sk, g.y - 80, xc + w / 2 - sk, g.y + 80, xc - w / 2 - sk, g.y + 80)
                    draw(L, c.name, 6, g, t0, t0 + 1 / 30, polys, f"\\1c{bgr(col)}\\3c{bgr(col)}\\bord1.5\\blur1.5\\alpha&H{0x08 if mode != '金' else 0x18:02X}&{cl}")
    _late(L, late)


def V_alone(c):
    L = c.line
    keep = c.arg(0)
    sp = _real(c.span)
    al = _real(L.glyphs)
    if not sp:
        return
    stay = [g for g in al if keep and g.ch in keep]
    if not stay:
        stay = sp[-2:]
    T = sp[-1].a + 0.3
    others = [g for g in al if g not in stay and g.t_in < T < g.t_out - 0.3]
    for k, g in enumerate(others):
        t = T + 0.12 * k
        if t + 0.6 < g.t_out:
            add(g, (t, {}), (t + 0.7, dict(am=-0.92, dy=4, bl=1.2)), (g.t_out, dict(am=-0.92, dy=4, bl=1.2)))


def V_sink(c):
    L = c.line
    gl = gl_of(c)

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            x0, y0, x1, y1 = _box(polys)
            wl = g.y + (y0 + y1) / 2 + 2
            n = int((g.t_out - g.a) * 15)
            for k in range(n):
                t0 = g.a + k / 15
                dx = 2.0 * math.sin(k * 1.3)
                cl = "\\clip(%d,%.1f,%d,%d)" % (round(g.x + x0 - 8), wl, round(g.x + x1 + 8), round(g.y + y1 + 6))
                draw(L, c.name, 6, g, t0, t0 + 1 / 15, polys, f"\\1c&H905020&\\3c&H703010&\\bord1\\blur0.8\\alpha&H40&{cl}", dx, 0)
    _late(L, late)


def V_thread(c):
    L = c.line
    sp = _real(c.span)
    tgt = c.arg(0)
    if tgt:                                  # 缘线·<字>: from the span's first glyph to that glyph of the line
        to = [g for g in _real(L.glyphs) if g.ch == tgt and g.x > sp[0].x]
        sp = [sp[0]] + to[:1] if to else sp
    if len(sp) < 2:
        return
    a, b = sp[0], sp[-1]
    t1 = min(g.t_out for g in _real(L.glyphs))

    def late():
        n = 10
        for k in range(n):
            u = (k + 1) / n
            t0 = a.a + (b.a - a.a) * k / n
            pts = []
            for j in range(21):
                s = u * j / 20
                x = a.x + (b.x - a.x) * s
                y = a.y + a.size * 0.6 + 16 * math.sin(math.pi * s)
                pts.append((x, y))
            d = 'm ' + ' '.join(f"{x:.1f} {y:.1f}" if j != 1 else f"l {x:.1f} {y:.1f}" for j, (x, y) in enumerate(pts))
            back = ' '.join(f"{x:.1f} {y + 1.6:.1f}" for x, y in reversed(pts))
            end = t1 if k == n - 1 else a.a + (b.a - a.a) * (k + 1) / n
            L.fx.append(ev(2, t0, end, 'FX', c.name, f"\\an7\\pos(0,0)\\bord0.6\\shad0\\1c&H4040FF&\\3c&H6060FF&\\blur1\\alpha&H20&\\p1", d + ' ' + back + "{\\p0}"))
    _late(L, late)


MEMORY4_VERBS = {'烛光': V_candle, '定格': V_snapshot, '电量': V_battery, '裂面具': V_mask,
                 '透': V_clear, '扫光': V_sweep, '留一': V_alone, '沉水': V_sink, '缘线': V_thread}
