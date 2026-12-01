"""kfx laundry verbs (adrenaline!!!, エロマンガ先生 ED, 2026-11-28; generic, no song text inside).

The ED (竹下良平 监督访谈, animatetimes 2017-06-24): 纱雾 stands in front of a washing machine whose drum keeps turning,
and little by little catches the rhythm and dances; a one-colour milky background. The first plan was 正宗 showing
her the world outside; the last shot of the cut is her running out of the door. 纱雾 draws (pen tablet). Each verb
acts that out on the words themselves; nothing leaves the glyph (坑 55), nothing turns more than 15 degrees (K1).

    洗          washed: until its note the glyph sits under soap foam (a soft white film on its own ink and a few
               small rings on its strokes); on the note the foam slides off downward in 0.3 s and the clean glyph
               gets one sheen across it (0.25 s).
    滚筒        drum window: 0.45 s before the span's first note a washing-machine window opens BEHIND
               the span (rim lands one frame big, settles in 3 frames: cream rim, dark gasket, glass); v2 2026-11-28: one
               round-ended window around the whole span (v2 2026-11-28: one round-ended window around the whole span, not one per glyph - a small circle
               behind one glyph read as a circled character). Water sloshes the other way on every beat; every glyph
               tumbles on every beat, the one just sung hardest.
    耶[·<#色>]  the ED's "Yeah!" cut-in: on the span's first note a comic burst balloon pops behind the span (biggest on
               the first frame, settles in 4), the glyphs turn the call colour (default orange-red), tilt -6 deg and
               stay so until the line leaves.
    下描        drawn by an illustrator: before its note the glyph is only a pencil rough (three light blue outlines of
               its own ink, redrawn 8 times a second); 0.15 s before the note the ink line is drawn left to right;
               on the note the colour fills in at once.
    越境        see kfx_verbs_door.py (the door's light).
"""
import math, random, zlib
from kfx_core import bgr, mix, WHITE, BLACK, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_verbs_memory3 import draw, _hex
from kfx_verbs_door import DOOR_VERBS
from kfx_ice_base import ramp
import kfx_glyphart as A

K = 0.5523
CREAM, GASKET, GLASS, WATER = (244, 238, 228), (96, 90, 104), (214, 236, 244), (150, 210, 232)
PENCIL, INKC, CALL, SEAM, OUTSIDE = (120, 172, 232), (58, 48, 70), (255, 92, 60), (255, 226, 170), (200, 232, 255)
FPS = 15.0
CLOTHES = [[(-14, -16), (-4, -16), (-4, 6), (14, 6), (14, 16), (-14, 16)],                           # a sock
           [(-18, -14), (-8, -18), (8, -18), (18, -14), (24, -4), (14, 0), (12, 18), (-12, 18), (-14, 0), (-24, -4)]]   # a tee


def circ(r, cx=0.0, cy=0.0):
    """a true circle as four bezier arcs (no polygon facets at any size)."""
    k = K * r
    return (f"m {cx + r:.1f} {cy:.1f} b {cx + r:.1f} {cy + k:.1f} {cx + k:.1f} {cy + r:.1f} {cx:.1f} {cy + r:.1f} "
            f"b {cx - k:.1f} {cy + r:.1f} {cx - r:.1f} {cy + k:.1f} {cx - r:.1f} {cy:.1f} "
            f"b {cx - r:.1f} {cy - k:.1f} {cx - k:.1f} {cy - r:.1f} {cx:.1f} {cy - r:.1f} "
            f"b {cx + k:.1f} {cy - r:.1f} {cx + r:.1f} {cy - k:.1f} {cx + r:.1f} {cy:.1f} ")


def beats(c, t0, t1):
    return [b for b in (c.P.get('beats') or []) if t0 <= b < t1]


def _pop(t, big=1.18, n=3):
    """scale keys: biggest on the first frame, settles in n frames (出现即最大再退; no overshoot back)."""
    return f"\\fscx{big * 100:.0f}\\fscy{big * 100:.0f}\\t(0,{int(n * 1000 / 30)},\\fscx100\\fscy100)"


# Agent Notes: adrenaline!!! kfx (洗 滚筒 耶 下描 越境: エロマンガ先生 ED 洗衣机与房门)
# .agents/notes/implemented/feature/2026-11-28-kfx-adrenaline-laundry.md
def V_wash(c):
    """洗: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a - g.t_in > 0.12 and g.a < g.t_out - 0.3]
    for g in gl:
        add(g, (g.a - 0.01, {}), (g.a + 0.06, dict(dy=-3)), (g.a + 0.25, {}))

    def late():
        rnd = random.Random(zlib.crc32(L.text.encode()) & 0xffff)
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            foam = f"\\bord2\\1c{bgr(WHITE)}\\3c{bgr(WHITE)}\\blur1.2{cl}"
            A.follow(L.fx, c.name, 5, g, g.t_in, g.a, polys, foam, lambda s0, s1: "\\1a&H78&\\3a&HA0&")
            for k in range(5):                      # the foam slides down off the glyph, 0.3 s
                u = (k + 1) / 5
                ps = [[(x, y + 14 * u * u) for x, y in p] for p in polys]
                A.follow(L.fx, c.name, 5, g, g.a + 0.06 * k, g.a + 0.06 * (k + 1), ps, foam,
                         lambda s0, s1, u=u: f"\\1a&H{int(0x78 + 0x87 * u):02X}&\\3a&H{int(0xA0 + 0x5F * u):02X}&")
            pts = [(x, y) for p in polys for x, y in p]
            rnd.shuffle(pts)
            for x, y in pts[:6]:                    # small rings sitting on the strokes, dropping with the foam
                r = rnd.uniform(2.6, 5.2)
                d = circ(r)
                v = total(g.tracks, g.t_in)
                at = (g.x + v['dx'] + x, g.y + v['dy'] + y)
                L.fx.append(ev(6, g.t_in, g.a, 'FX', c.name, f"\\an7\\pos({at[0]:.1f},{at[1]:.1f})\\bord1.1\\shad0\\1a&HFF&"
                               f"\\3c{bgr(mix(WHITE, PENCIL, .25))}\\3a&H30&\\blur0.4{cl}\\p1", d + "{\\p0}"))
                L.fx.append(ev(6, g.a, g.a + 0.3, 'FX', c.name, f"\\an7\\move({at[0]:.1f},{at[1]:.1f},{at[0]:.1f},{at[1] + 22:.1f})"
                               f"\\bord1.1\\shad0\\1a&HFF&\\3c{bgr(WHITE)}\\3a&H30&\\blur0.4\\t(\\3a&HFF&){cl}\\p1", d + "{\\p0}"))
            x0, y0 = min(x for p in polys for x, _ in p), min(y for p in polys for _, y in p)
            x1, y1 = max(x for p in polys for x, _ in p), max(y for p in polys for _, y in p)
            for k in range(8):                      # one sheen across the clean glyph, 0.25 s
                u = k / 7
                sx = x0 - 20 + (x1 - x0 + 40) * u
                A.follow(L.fx, c.name, 6, g, g.a + 0.3 + k / 32, g.a + 0.3 + (k + 1) / 32, polys,
                         f"\\bord0\\1c{bgr(WHITE)}\\blur1.2\\1a&H60&\\clip({int(g.x + sx - 16)},{int(g.y + y0 - 6)},{int(g.x + sx + 9)},{int(g.y + y1 + 6)})")
    _late(L, late)


def _water(r, tilt, lvl=0.18):
    """the water body inside a window of radius r: surface through height lvl*r, tilted, bounded by the circle."""
    top, bot = [], []
    n = 16
    for k in range(n + 1):
        x = -r + 2 * r * k / n
        h = math.sqrt(max(0.0, r * r - x * x))
        ys = lvl * r + tilt * x + 2.2 * math.sin(k * 0.9)
        top.append((x, max(-h, min(h, ys))))
        bot.append((x, h))
    pts = top + bot[::-1]
    return 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(pts)) + ' '


def _capsule(x0, y0, x1, y1):
    """a rounded rectangle whose ends are half circles (bezier), local px."""
    r = (y1 - y0) / 2
    k = K * r
    cy = (y0 + y1) / 2
    return (f"m {x0 + r:.1f} {y0:.1f} l {x1 - r:.1f} {y0:.1f} b {x1 - r + k:.1f} {y0:.1f} {x1:.1f} {cy - k:.1f} {x1:.1f} {cy:.1f} "
            f"b {x1:.1f} {cy + k:.1f} {x1 - r + k:.1f} {y1:.1f} {x1 - r:.1f} {y1:.1f} l {x0 + r:.1f} {y1:.1f} "
            f"b {x0 + r - k:.1f} {y1:.1f} {x0:.1f} {cy + k:.1f} {x0:.1f} {cy:.1f} b {x0:.1f} {cy - k:.1f} {x0 + r - k:.1f} {y0:.1f} {x0 + r:.1f} {y0:.1f} ")


def _slosh(x0, y0, x1, y1, tilt, lvl, ph):
    """the water inside the window: a wavy surface (two sines) tilted by `tilt` px end to end, at height lvl (0 top, 1 bottom)."""
    n = 28
    top = []
    for k in range(n + 1):
        u = k / n
        x = x0 + (x1 - x0) * u
        y = y0 + (y1 - y0) * lvl + tilt * (u - 0.5) + 3.2 * math.sin(u * 9.4 + ph) + 1.6 * math.sin(u * 23 + 2 * ph)
        top.append((x, max(y0 + 2, min(y1 - 2, y))))
    pts = top + [(x1, y1), (x0, y1)]
    return 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(pts)) + ' '


def V_drum(c):
    """滚筒: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    t_open = max(gl[0].t_in, gl[0].a - 0.45)
    t_end = max(g.t_out for g in gl)
    for g in gl:
        for j, b in enumerate(beats(c, g.a, t_end - 0.2)):
            s = 1 if j % 2 == 0 else -1
            hit = 1.0 if b - g.a < 0.6 else 0.55            # the glyph just sung tumbles hardest
            add(g, (b, {}), (b + 0.11, dict(dy=-9 * hit, rz=11 * s * hit)), (b + 0.24, dict(dy=2 * hit, sy=-0.05 * hit, rz=-3 * s * hit)), (b + 0.33, {}))

    def late():
        sz = gl[0].size
        x0 = min(g.x - g.w / 2 for g in gl) - sz * 0.42
        x1 = max(g.x + g.w / 2 for g in gl) + sz * 0.42
        cy = sum(g.y for g in gl) / len(gl) + sz * 0.04
        h = sz * 0.66
        y0, y1 = cy - h, cy + h
        cx = (x0 + x1) / 2
        dur = t_end - t_open
        out = f"\\t({int((dur - 0.14) * 1000)},{int(dur * 1000)},\\alpha&HFF&)"
        pop = f"\\org({cx:.1f},{cy:.1f})"
        base = f"\\an7\\pos(0,0)\\shad0{pop}"
        rim = _capsule(x0, y0, x1, y1)
        glass = _capsule(x0 + 7, y0 + 7, x1 - 7, y1 - 7)
        L.fx.append(ev(0, t_open, t_end, 'FX', c.name, f"{base}\\bord13\\blur1\\1a&HFF&\\3c{bgr(CREAM)}\\3a&H10&{out}{cl}\\p1", rim + "{\\p0}"))
        L.fx.append(ev(0, t_open, t_end, 'FX', c.name, f"{base}\\bord3.5\\blur0.8\\1a&HFF&\\3c{bgr(mix(L.color, BLACK, .55))}\\3a&H30&{out}{cl}\\p1", glass + "{\\p0}"))
        L.fx.append(ev(0, t_open, t_end, 'FX', c.name, f"{base}\\bord0\\blur1\\1c{bgr(mix(L.color, WHITE, .72))}\\1a&H58&{out}{cl}\\p1", glass + "{\\p0}"))
        # the opening: the rim lands one frame big (出现即最大), settles in 3 frames
        for k, sc in enumerate((1.10, 1.05, 1.02)):
            ww, hh = (x1 - x0) * sc / 2, (y1 - y0) * sc / 2
            L.fx.append(ev(1, t_open + k / 30, t_open + (k + 1) / 30, 'FX', c.name, f"{base}\\bord6\\blur2\\1a&HFF&\\3c{bgr(WHITE)}\\3a&H40&{cl}\\p1",
                           _capsule(cx - ww, cy - hh, cx + ww, cy + hh) + "{\\p0}"))
        bl = beats(c, t_open, t_end)
        n = int(dur * FPS)
        gi0, gi1 = x0 + 9, x1 - 9
        clipd = _capsule(gi0, y0 + 8, gi1, y1 - 8).strip()
        for k in range(n):                               # water sloshes the other way on every beat (eased), 15 fps
            t = t_open + k / FPS
            j = sum(1 for b in bl if b <= t)
            last = max([t_open] + [b for b in bl if b <= t])
            u = min(1.0, (t - last) / 0.3)
            tgt = 0.22 * (gi1 - gi0) * 0.25 * (1 if j % 2 == 0 else -1)
            tilt = -tgt + 2 * tgt * (1 - (1 - u) ** 2)
            fade = '' if t < t_end - 0.15 else '\\alpha&HFF&'
            wash = ''                                # v2: two pieces of laundry tumble round the drum, a few suds rise
            for j, shp in enumerate(CLOTHES):
                th = t * 2.6 + j * math.pi
                ox, oy = cx + (gi1 - gi0) * 0.36 * math.cos(th), cy + (y1 - y0) * 0.22 * math.sin(th)
                rr = th * 0.9
                cs, sn = math.cos(rr), math.sin(rr)
                sc = (y1 - y0) / 110
                pts = [(ox + sc * (cs * px - sn * py), oy + sc * (sn * px + cs * py)) for px, py in shp]
                wash += 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(pts)) + ' '
            if not fade:
                L.fx.append(ev(0, t, min(t_end, t + 1 / FPS), 'FX', c.name, f"{base}\\bord1\\blur0.5\\1c{bgr(mix(L.color, WHITE, .7))}\\3c{bgr(mix(L.color, (0, 0, 0), .5))}\\1a&H18&\\3a&H30&\\clip({clipd})\\p1", wash + "{\\p0}"))
                suds = ''.join(circ(2.2 + 1.6 * ((q * 7) % 3), gi0 + (gi1 - gi0) * ((q * 0.37 + 0.11) % 1), y1 - 10 - ((t * 40 + q * 23) % (y1 - y0 - 20))) for q in range(9))
                L.fx.append(ev(0, t, min(t_end, t + 1 / FPS), 'FX', c.name, f"{base}\\bord1\\blur0.4\\1a&HFF&\\3c&HFFFFFF&\\3a&H10&\\clip({clipd})\\p1", suds + "{\\p0}"))
            L.fx.append(ev(0, t, min(t_end, t + 1 / FPS), 'FX', c.name,
                           f"{base}\\bord0\\blur1.5\\1c{bgr(mix(L.color, WHITE, .3))}\\1a&H40&{fade}\\clip({clipd})\\p1",
                           _slosh(gi0, y0 + 8, gi1, y1 - 8, tilt, 0.68, t * 7) + "{\\p0}"))
        hl = (f"m {x0 + 22:.1f} {y0 + 16:.1f} l {x0 + 22 + (x1 - x0) * 0.32:.1f} {y0 + 16:.1f} {x0 + 14 + (x1 - x0) * 0.30:.1f} {y0 + 22:.1f} {x0 + 18:.1f} {y0 + 22:.1f} ")
        L.fx.append(ev(1, t_open, t_end, 'FX', c.name, f"{base}\\bord0\\blur1.8\\1c{bgr(WHITE)}\\1a&H50&{out}{cl}\\p1", hl + "{\\p0}"))
    _late(L, late)


def _burst_path(w, h, n=14, rnd=None):
    pts = []
    for k in range(2 * n):
        a = math.pi * k / n
        rr = 1.0 if k % 2 == 0 else 0.72 + (rnd.uniform(-0.05, 0.05) if rnd else 0)
        pts.append((w * rr * math.cos(a), h * rr * math.sin(a)))
    return 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(pts)) + ' '


def V_yeah(c):
    """耶[·<#色>]: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    col = _hex(c.arg(0), CALL) if c.arg(0) else L.color         # v2: the line's own colour (no opposite hues)
    t = gl[0].a
    for g in gl:
        g.dim.append((t, col))
        add(g, (t - 0.01, {}), (t + 0.03, dict(sx=0.3, sy=0.3, rz=-6)), (t + 0.15, dict(rz=-6)), (g.t_out, dict(rz=-6)))

    def late():
        rnd = random.Random(int(t * 100))
        x0 = min(g.x - g.w / 2 for g in gl)
        x1 = max(g.x + g.w / 2 for g in gl)
        cx, cy = (x0 + x1) / 2, sum(g.y for g in gl) / len(gl)
        w, h = (x1 - x0) / 2 + 26, gl[0].size * 0.62
        d = _burst_path(w, h, 14, rnd)
        t1 = max(g.t_out for g in gl)
        tail = f"\\t({int((t1 - t - 0.1) * 1000)},{int((t1 - t) * 1000)},\\fscx10\\fscy10\\alpha&HFF&)"
        base = f"\\an7\\pos({cx:.1f},{cy:.1f})\\frz6\\shad0"
        ink = mix(L.color, (0, 0, 0), 0.75)
        L.fx.append(ev(0, t, t1, 'FX', c.name, f"{base}\\bord6\\1c{bgr(ink)}\\3c{bgr(ink)}\\blur0.6{_pop(t, 1.3, 4)}{tail}{cl}\\p1", d + "{\\p0}"))
        L.fx.append(ev(0, t, t1, 'FX', c.name, f"{base}\\bord0\\1c{bgr(mix(L.color, WHITE, 0.86))}\\blur0.5{_pop(t, 1.3, 4)}{tail}{cl}\\p1", d + "{\\p0}"))
        lines = ''                                  # manga action lines round the balloon, 4 frames, opening out
        for f in range(4):
            lines = ''
            for k in range(14):
                a = 2 * math.pi * k / 14 + 0.2
                r0, r1 = 1.05 + 0.12 * f, 1.35 + 0.2 * f
                w0 = 0.05
                pts = [(cx + w * r0 * math.cos(a - w0), cy + h * r0 * math.sin(a - w0)), (cx + w * r1 * math.cos(a), cy + h * r1 * math.sin(a)),
                       (cx + w * r0 * math.cos(a + w0), cy + h * r0 * math.sin(a + w0))]
                lines += 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(pts)) + ' '
            L.fx.append(ev(0, t + f / 30, t + (f + 1) / 30, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0.4\\1c{bgr(ink)}\\alpha&H{0x20 + 0x30 * f:02X}&{cl}\\p1", lines + "{\\p0}"))
    _late(L, late)


def V_sketch(c):
    """下描: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a - g.t_in > 0.25 and g.a < g.t_out - 0.2]
    for g in gl:
        add(g, (g.t_in, dict(am=-1)), (g.a - 0.01, dict(am=-1)), (g.a, {}))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            t_line = g.a - 0.15
            n = max(1, int((t_line - g.t_in) * 8))
            rnd = random.Random(int(g.x) + int(g.a * 100))
            for k in range(n):                      # the rough: three pencil outlines, redrawn 8 times a second
                s0 = g.t_in + (t_line - g.t_in) * k / n
                s1 = g.t_in + (t_line - g.t_in) * (k + 1) / n
                for j in range(3):
                    draw(L, c.name, 5, g, s0, s1, polys, f"\\1a&HFF&\\bord1.1\\3c{bgr(mix(L.color, WHITE, .35))}\\3a&H48&\\blur0.5{cl}",
                         dx=rnd.uniform(-1.4, 1.4), dy=rnd.uniform(-1.4, 1.4))
            x0 = min(x for p in polys for x, _ in p)
            x1 = max(x for p in polys for x, _ in p)
            v = total(g.tracks, t_line)
            gx, gy = g.x + v['dx'], g.y + v['dy']
            for k in range(5):                      # the ink line, drawn left to right in 0.15 s
                u = (k + 1) / 5
                clip = f"\\clip({int(gx + x0 - 3)},{int(gy - g.size)},{int(gx + x0 + (x1 - x0 + 6) * u)},{int(gy + g.size)})"
                draw(L, c.name, 5, g, t_line + 0.03 * k, g.a if k == 4 else t_line + 0.03 * (k + 1), polys,
                     f"\\1a&HFF&\\bord1.7\\3c{bgr(mix(L.color, BLACK, .7))}\\3a&H00&\\blur0.4{clip}")
            A.follow(L.fx, c.name, 5, g, g.a, min(g.a + 0.3, g.t_out), polys, f"\\bord0\\1c{bgr(WHITE)}\\blur1{cl}",
                     lambda s0, s1: ramp([(g.a, 0x30), (g.a + 0.3, 0xFF)], s0, s1, '1a'))
    _late(L, late)


LAUNDRY_VERBS = {'洗': V_wash, '滚筒': V_drum, '耶': V_yeah, '下描': V_sketch, **DOOR_VERBS}
