"""kfx eiki verbs: the judge of 華鳥風月 (2026-11-29; generic, no song text inside).

The original tune is 六十年目の東方裁判, the theme of 四季映姫・ヤマザナドゥ, the Yama who "sets black and white
apart" with her 悔悟棒 (a flat wooden rod that grows heavier with each sin) and weighs souls. The lyric argues with
her: is rightness a ruler that changes with the person? is never being stained justice? Each verb acts one of those
things on the words. Drawn as curves in local coordinates, crisp, in the line's hue family.

    尺[·变]      a measuring ruler is laid under the span (ticks every 1/50 of its length, long ones every 10); a
                 small marker slides to each glyph on its note. ·变: on the last note the ticks re-space (the measure
                 changes with the person) over 0.5 s.
    天秤         a balance hangs above the span: beam, post, two pans at the span's ends; on every beat it tips
                 the other way (damped), and the glyphs of the low side sink 4 px with it. Ends level on the last note.
    悔悟棒[·<字>] the Yama's rod swings down onto <字> (default the span's last glyph): 0.18 s before its note the rod
                 appears raised (60 deg), comes down fast then slow, lands on the note; impact lines open for 4
                 frames and the glyph is pressed (squash 10 %); the rod lifts away in 0.3 s.
    黑白         black and white set apart: on each note a hard vertical edge sweeps across the glyph (0.12 s);
                 left of it the glyph turns ink, right of it it stays white - held until the line leaves.
    穢[·花]      a stain: from each note an ink blot spreads inside the glyph from its centre (0.5 s, to 60 % of
                 it); ·花: 0.6 s later a sakura opens on the blot (love that does not fear the stain).
    廻           round and round: each glyph makes one small loop (14 px, 0.5 s) on its note, and a ring of petals
                 is laid round the span one petal per glyph; it closes on the last note.
"""
import math, zlib
from kfx_core import bgr, mix, WHITE, BLACK, ev
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_verbs_fizz import Frames, circ, FPS
from kfx_verbs_kachou import petal, flower, _pairs
import kfx_glyphart as A


def _mv(d, x, y):
    return ' '.join(f"{float(v) + (x if i % 2 == 0 else y):.1f}" if i >= 0 else v for i, v in _pairs(d.split())) + ' '


def _rect(x0, y0, x1, y1):
    return f"m {x0:.1f} {y0:.1f} l {x1:.1f} {y0:.1f} {x1:.1f} {y1:.1f} {x0:.1f} {y1:.1f} "


def V_ruler(c):
    """尺[·变]: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    change = '变' in c.args

    def late():
        x0 = min(g.x - g.w / 2 for g in gl) - 8
        x1 = max(g.x + g.w / 2 for g in gl) + 8
        y = max(g.y for g in gl) + gl[0].size * 0.52
        t0, t1 = max(gl[0].t_in, gl[0].a - 0.4), max(g.t_out for g in gl)
        deep, body = mix(L.color, BLACK, 0.55), mix(L.color, WHITE, 0.82)
        dur = int((t1 - t0) * 1000)
        out = f"\\t({max(0, dur - 200)},{dur},\\alpha&HFF&)"
        base = f"\\an7\\pos(0,0)\\shad0"
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{base}\\bord1.2\\blur0.4\\1c{bgr(body)}\\3c{bgr(deep)}\\1a&H40&\\fad(250,0){out}{cl}\\p1", _rect(x0, y, x1, y + 9) + "{\\p0}"))
        tc = gl[-1].a if change else None

        def ticks(sc):
            d, n = '', 50
            for k in range(n + 1):
                u = (k / n) ** sc
                x = x0 + (x1 - x0) * u
                h = 7 if k % 10 == 0 else (4.5 if k % 5 == 0 else 3)
                d += _rect(x - 0.5, y, x + 0.5, y + h)
            return d
        if not change:
            L.fx.append(ev(1, t0, t1, 'FX', c.name, f"{base}\\bord0\\blur0.3\\1c{bgr(deep)}\\fad(250,0){out}{cl}\\p1", ticks(1.0) + "{\\p0}"))
        else:
            L.fx.append(ev(1, t0, tc, 'FX', c.name, f"{base}\\bord0\\blur0.3\\1c{bgr(deep)}\\fad(250,0){cl}\\p1", ticks(1.0) + "{\\p0}"))
            for f in range(15):
                u = 1 - (1 - (f + 1) / 15) ** 2
                L.fx.append(ev(1, tc + f / FPS, tc + (f + 1) / FPS, 'FX', c.name, f"{base}\\bord0\\blur0.3\\1c{bgr(deep)}{cl}\\p1", ticks(1 + 0.8 * u) + "{\\p0}"))
            L.fx.append(ev(1, tc + 0.5, t1, 'FX', c.name, f"{base}\\bord0\\blur0.3\\1c{bgr(deep)}{out}{cl}\\p1", ticks(1.8) + "{\\p0}"))
        tri = "m 0 0 l 6 -9 -6 -9 "
        keys = [(g.a, g.x) for g in gl]
        for (ta, xa), (tb, xb) in zip(keys, keys[1:] + [(t1, keys[-1][1])]):
            m = int(min(180, (tb - ta) * 1000 * 0.6))
            L.fx.append(ev(2, ta, tb, 'FX', c.name, f"\\an7\\move({xa:.1f},{y - 1:.1f},{xa:.1f},{y - 1:.1f})\\shad0\\bord1\\blur0.4\\1c{bgr(L.color)}\\3c{bgr(deep)}{cl}\\p1", tri + "{\\p0}"))
    _late(L, late)


def V_balance(c):
    """天秤: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    if len(gl) < 2:
        return
    cx = (gl[0].x + gl[-1].x) / 2
    t0, t_end = gl[0].a - 0.3, gl[-1].a
    bl = [b for _, b in beats_in(c.P, t0, t_end)]
    for j, b in enumerate(bl):
        s = 1 if j % 2 == 0 else -1
        for g in gl:
            side = 1 if g.x > cx else -1
            add(g, (b, {}), (b + 0.15, dict(dy=4 * s * side)), (b + 0.42, dict(dy=1.5 * s * side)), (b + 0.44, {}))

    def late():
        sz = gl[0].size
        half = (gl[-1].x - gl[0].x) / 2 + sz * 0.3
        top = min(g.y for g in gl) - sz * 0.78
        deep, gold = mix(L.color, BLACK, 0.6), mix(L.color, (236, 200, 120), 0.5)
        F = Frames()
        t1 = max(g.t_out for g in gl)
        for f in range(int((t1 - t0) * FPS)):
            t = t0 + f / FPS
            th = 0.0
            for j, b in enumerate(bl):
                if b <= t:
                    th = 0.12 * (1 if j % 2 == 0 else -1) * math.exp(-4 * (t - b)) * math.cos(9 * (t - b))
            if t >= t_end:
                th *= math.exp(-10 * (t - t_end))
            ex, ey = math.cos(th) * half, math.sin(th) * half
            beam = f"m {cx - ex:.1f} {top - ey - 1.5:.1f} l {cx + ex:.1f} {top + ey - 1.5:.1f} {cx + ex:.1f} {top + ey + 1.5:.1f} {cx - ex:.1f} {top - ey + 1.5:.1f} "
            d = beam.replace('1.5', '2.5') + _rect(cx - 2.5, top, cx + 2.5, top + sz * 0.4) + circ(6, cx, top)
            for sd in (-1, 1):
                px, py = cx + sd * ex, top + sd * ey
                q = sz * 0.3
                d += f"m {px:.1f} {py:.1f} l {px - q:.1f} {py + q * 1.1:.1f} {px - q + 2:.1f} {py + q * 1.1:.1f} {px:.1f} {py + 3:.1f} "
                d += f"m {px:.1f} {py:.1f} l {px + q:.1f} {py + q * 1.1:.1f} {px + q - 2:.1f} {py + q * 1.1:.1f} {px:.1f} {py + 3:.1f} "
                d += f"m {px - q * 1.15:.1f} {py + q * 1.1:.1f} b {px - q * 0.8:.1f} {py + q * 1.7:.1f} {px + q * 0.8:.1f} {py + q * 1.7:.1f} {px + q * 1.15:.1f} {py + q * 1.1:.1f} "
            a = 0 if t < t1 - 0.2 else int(0xFF * (t - t1 + 0.2) / 0.2)
            F.add(t, (1, f"\\bord1.6\\blur0.4\\1c{bgr(gold)}\\3c{bgr(deep)}\\alpha&H{a:02X}&"), d)
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_rod(c):
    """悔悟棒[·<字>]: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    tg = next((g for a in c.args for g in gl if g.ch == a), gl[-1] if gl else None)
    if tg is None or tg.a > tg.t_out - 0.3:
        return
    T = tg.a
    add(tg, (T - 0.001, {}), (T + 0.03, dict(sy=-0.1, sx=0.06, dy=3)), (T + 0.25, {}))

    def late():
        sz = tg.size
        Lr, Wr = sz * 1.9, sz * 0.2
        lift = -sz * 0.3                      # the tip lands on the glyph's top, not across it          # v2: bigger, it is the judge's rod
        hx, hy = tg.x + sz * 1.55, tg.y - sz * 0.6          # hinge: the hand at the rod's right end
        wood, deep = mix((214, 172, 104), L.color, 0.15), mix(L.color, BLACK, 0.65)
        body = [(-Lr, -Wr), (0, -Wr * 0.8), (0, Wr * 0.8), (-Lr, Wr)]
        F = Frames()
        for f in range(int(0.18 * FPS) + int(0.45 * FPS)):
            t = T - 0.18 + f / FPS
            if t <= T:
                u = 1 - (1 - (t - T + 0.18) / 0.18) ** 2
                a = math.radians(-22 - 55 * (1 - u))      # v2: lands tilted (flat it read as a plank over the words)
            else:
                u = min(1.0, (t - T - 0.15) / 0.3) if t > T + 0.15 else 0.0
                a = math.radians(-22 - 40 * u)
            alpha = 0 if t < T + 0.18 else int(0xFF * min(1, (t - T - 0.18) / 0.15))
            pts = [(hx + math.cos(a) * x - math.sin(a) * y, hy + math.sin(a) * x + math.cos(a) * y + lift) for x, y in body]
            d = 'm ' + ' '.join((f"{p[0]:.1f} {p[1]:.1f}" if i != 1 else f"l {p[0]:.1f} {p[1]:.1f}") for i, p in enumerate(pts)) + ' '
            F.add(t, (8, f"\\bord1.4\\blur0.4\\1c{bgr(wood)}\\3c{bgr(deep)}\\alpha&H{alpha:02X}&"), d)
        for f in range(4):
            d = ''
            for j in range(10):
                a = math.pi * (j / 9) + math.pi
                r0, r1 = sz * (0.6 + 0.14 * f), sz * (1.0 + 0.22 * f)
                nx, ny = -math.sin(a) * 2.6, math.cos(a) * 2.6
                p0 = (tg.x + r0 * math.cos(a), tg.y + r0 * 0.75 * math.sin(a))
                p1 = (tg.x + r1 * math.cos(a), tg.y + r1 * 0.75 * math.sin(a))
                d += f"m {p0[0] + nx:.1f} {p0[1] + ny:.1f} l {p1[0]:.1f} {p1[1]:.1f} {p0[0] - nx:.1f} {p0[1] - ny:.1f} "
            F.add(T + f / FPS, (7, f"\\bord0.8\\blur0.4\\1c&HFFFFFF&\\3c{bgr(deep)}\\alpha&H{0x38 * f:02X}&"), d)
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_blackwhite(c):
    """黑白: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]

    def late():
        ink = mix(L.color, BLACK, 0.8)
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            for f in range(4):
                xe = g.x - g.w / 2 + g.w / 2 * (f + 1) / 4
                clip = f"\\clip({int(g.x - g.w)},{int(g.y - g.size)},{int(xe)},{int(g.y + g.size)})"
                t0 = g.a + f * 0.03
                A.follow(L.fx, c.name, 5, g, t0, g.a + 0.12 if f < 3 else g.t_out, polys, f"\\bord0\\blur0.3\\1c{bgr(ink)}{clip}")
            L.fx.append(ev(6, g.a, g.a + 0.12, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0.4\\1c&HFFFFFF&{cl}\\p1",
                           _rect(g.x - 1, g.y - g.size * 0.55, g.x + 1, g.y + g.size * 0.55) + "{\\p0}"))
    _late(L, late)


def V_stain(c):
    """穢[·花]: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.4]
    bloom = '花' in c.args

    def late():
        ink = mix(L.color, BLACK, 0.7)
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            for f in range(8):
                r = g.size * 0.32 * (1 - (1 - (f + 1) / 8) ** 2)
                cd = circ(r, g.x, g.y).strip()
                t0 = g.a + f / 16
                A.follow(L.fx, c.name, 5, g, t0, g.a + (f + 1) / 16 if f < 7 else g.t_out, polys, f"\\bord0\\blur0.4\\1c{bgr(ink)}\\1a&H30&\\clip({cd})")
            if bloom and g.a + 0.6 < g.t_out - 0.3:
                pet, cen = flower('樱', g.size * 0.26)
                t0, t1 = g.a + 0.6, g.t_out
                dur = int((t1 - t0) * 1000)
                pos = f"\\an7\\pos({g.x:.1f},{g.y:.1f})\\shad0\\fscx20\\fscy20\\t(0,350,0.45,\\fscx100\\fscy100)\\t({max(0, dur - 180)},{dur},\\alpha&HFF&)"
                L.fx.append(ev(7, t0, t1, 'FX', c.name, f"{pos}\\bord1\\blur0.4\\1c{bgr(mix(L.color, WHITE, .55))}\\3c{bgr(ink)}{cl}\\p1", pet + "{\\p0}"))
                L.fx.append(ev(7, t0, t1, 'FX', c.name, f"{pos}\\bord0\\blur0.4\\1c&H90E6FF&{cl}\\p1", cen + "{\\p0}"))
    _late(L, late)


def V_round(c):
    """廻: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.5]
    if not gl:
        return
    for g in gl:
        keys = [(g.a - 0.001, {})]
        for k in range(1, 9):
            u = k / 8
            keys.append((g.a + 0.5 * u, dict(dx=7 * math.sin(2 * math.pi * u), dy=-7 * (1 - math.cos(2 * math.pi * u)))))
        add(g, *keys)

    def late():
        cx = (min(g.x - g.w / 2 for g in gl) + max(g.x + g.w / 2 for g in gl)) / 2
        cy = sum(g.y for g in gl) / len(gl)
        rx = (max(g.x + g.w / 2 for g in gl) - min(g.x - g.w / 2 for g in gl)) / 2 + gl[0].size * 0.35
        ry = gl[0].size * 0.72
        col, deep = mix(L.color, WHITE, 0.5), mix(L.color, BLACK, 0.55)
        t1 = max(g.t_out for g in gl)
        n = len(gl)
        for k, g in enumerate(gl):
            for j in range(2):
                a = math.pi + 2 * math.pi * (k * 2 + j) / (2 * n)
                x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
                t0 = g.a + 0.1 * j
                dur = int((t1 - t0) * 1000)
                d = petal(gl[0].size * 0.16, gl[0].size * 0.07, a + math.pi / 2, notch=0.5)
                L.fx.append(ev(1, t0, t1, 'FX', c.name, f"\\an7\\pos({x:.1f},{y:.1f})\\shad0\\bord0.8\\blur0.4\\1c{bgr(col)}\\3c{bgr(deep)}"
                               f"\\fscx30\\fscy30\\t(0,250,0.5,\\fscx100\\fscy100)\\t({max(0, dur - 200)},{dur},\\alpha&HFF&){cl}\\p1", d + "{\\p0}"))
    _late(L, late)


def V_mirror(c):
    """镜[·<秒>]: the 浄玻璃の鏡, the Yama's mirror that shows every deed: a round mirror rises behind the span (ornate
    rim: two rings and eight lobes; a pale glass); at <秒> (default the span's last note) it flashes once and a crack
    runs across its glass, which stays until the line leaves. The glyphs stay in front of it."""
    L, cl = c.line, _clip(c)
    gl = _real(L.glyphs)                  # the mirror shows the whole line (a deed is the whole sentence)
    if not gl:
        return
    T = next((float(a) for a in c.args if a.replace('.', '', 1).isdigit()), gl[-1].a)

    def late():
        sz = gl[0].size
        cx = (min(g.x - g.w / 2 for g in gl) + max(g.x + g.w / 2 for g in gl)) / 2
        cy = sum(g.y for g in gl) / len(gl) - sz * 0.08
        R = sz * 1.2
        t0, t1 = max(gl[0].t_in, gl[0].a - 0.5), max(g.t_out for g in gl)
        dur = int((t1 - t0) * 1000)
        gold, deep = mix((228, 190, 110), L.color, 0.2), mix(L.color, BLACK, 0.7)
        pos = f"\\an7\\pos({cx:.1f},{cy:.1f})\\shad0\\fscx60\\fscy60\\t(0,500,0.5,\\fscx100\\fscy100)\\t({max(0, dur - 220)},{dur},\\alpha&HFF&)"
        lobes = ''.join(circ(R * 0.16, R * 1.04 * math.cos(math.pi * k / 4), R * 1.04 * math.sin(math.pi * k / 4)) for k in range(8))
        m = int((T - t0) * 1000)
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord2\\blur0.5\\1c{bgr(gold)}\\3c{bgr(deep)}{cl}\\p1", lobes + circ(R, 0, 0) + "{\\p0}"))
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord1.5\\blur0.5\\1c{bgr(mix(L.color, WHITE, .78))}\\3c{bgr(deep)}\\1a&HA8&"
                       f"\\t({m},{m + 1},\\1c&HFFFFFF&\\1a&H50&)\\t({m + 33},{m + 400},\\1c{bgr(mix(L.color, WHITE, .78))}\\1a&HA8&){cl}\\p1", circ(R * 0.86, 0, 0) + "{\\p0}"))
        crack = f"m {-R * 0.7:.1f} {-R * 0.3:.1f} l {-R * 0.2:.1f} {-R * 0.05:.1f} {-R * 0.05:.1f} {-R * 0.4:.1f} {R * 0.25:.1f} {R * 0.1:.1f} {R * 0.7:.1f} {-R * 0.2:.1f} " \
                f"{R * 0.26:.1f} {R * 0.14:.1f} {-R * 0.04:.1f} {-R * 0.34:.1f} {-R * 0.19:.1f} {-R * 0.01:.1f} "
        if T < t1 - 0.1:
            L.fx.append(ev(1, T, t1, 'FX', c.name, f"\\an7\\pos({cx:.1f},{cy:.1f})\\shad0\\bord1\\blur0.4\\1c{bgr(deep)}\\3c&HFFFFFF&\\t({max(0, int((t1 - T) * 1000) - 220)},{int((t1 - T) * 1000)},\\alpha&HFF&){cl}\\p1", crack + "{\\p0}"))
    _late(L, late)


EIKI_VERBS = {'镜': V_mirror, '尺': V_ruler, '天秤': V_balance, '悔悟棒': V_rod, '黑白': V_blackwhite, '穢': V_stain, '廻': V_round}
