"""kfx fuugetsu verbs: 鳥 風 月 of 華鳥風月 (split from kfx_verbs_kachou to keep files <= 300 lines; see its doc).

    羽 鸟影 风行 月轮: documented in kfx_verbs_kachou.
"""
import math, random
from kfx_core import bgr, mix, WHITE, BLACK, ev
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_verbs_fizz import Frames, circ, FPS
from kfx_verbs_kachou import _pt, _rot, _pairs, _seed


def feather(L, a):
    W = L * 0.22
    p = [_rot(x, y, a) for x, y in ((-L / 2, 0), (-L * 0.1, W), (L * 0.35, W * 0.8), (L / 2, 0), (L * 0.35, -W * 0.7), (-L * 0.1, -W * 0.9))]
    q = [_rot(x, y, a) for x, y in ((-L * 0.62, 0.5), (L * 0.45, 0.5), (L * 0.45, -0.5), (-L * 0.62, -0.5))]
    return (f"m {_pt(p[0])} b {_pt(p[1])} {_pt(p[2])} {_pt(p[3])} b {_pt(p[4])} {_pt(p[5])} {_pt(p[0])} ",
            'm ' + ' '.join((_pt(v) if i != 1 else 'l ' + _pt(v)) for i, v in enumerate(q)) + ' ')


def V_feathers(c):
    """羽: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.6]

    def late():
        rnd = random.Random(_seed(c) + 3)
        F = Frames()
        deep = mix(L.color, BLACK, 0.6)
        for g in gl:
            for k in range(2):
                x0, y0 = g.x + rnd.uniform(-0.3, 0.3) * g.w, g.y - g.size * 0.42
                t0 = g.a + 0.05 + 0.12 * k
                life = min(2.0, L.t_out - t0 - 0.1)
                if life < 0.5:
                    continue
                ph, Lf = rnd.uniform(0, 6.3), rnd.uniform(30, 40) * g.size / 90
                for f in range(int(life * FPS)):
                    tt = f / FPS
                    rock = 0.6 * math.sin(ph + tt * 4.2)
                    x = x0 + 22 * math.sin(ph + tt * 2.1) + 10 * tt
                    y = y0 - 10 * tt + 30 * tt * tt * 0.5 + 6 * abs(math.sin(ph + tt * 4.2))
                    fade = max(0.0, (tt - life + 0.4) / 0.4)
                    vane, shaft = feather(Lf, -0.5 + rock)
                    mv = lambda d: ' '.join(f"{float(v) + (x if i % 2 == 0 else y):.1f}" if i >= 0 else v for i, v in _pairs(d.split())) + ' '
                    a = int(0xEF * fade)
                    F.add(t0 + tt, (6, f"\\bord0.9\\blur0.4\\1c&HFFFFFF&\\3c{bgr(deep)}\\alpha&H{a:02X}&"), mv(vane))
                    F.add(t0 + tt, (7, f"\\bord0\\blur0.3\\1c{bgr(deep)}\\alpha&H{a:02X}&"), mv(shaft))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def swallow(s, flap):
    """a swallow seen from the side-above, facing right; flap in -1..1 lifts the wings."""
    w = s * (0.9 + 0.5 * flap)
    return (f"m {s:.1f} 0 b {s * 0.6:.1f} {-s * 0.18:.1f} {s * 0.2:.1f} {-s * 0.2:.1f} 0 {-s * 0.1:.1f} "
            f"l {-s * 0.5:.1f} {-w:.1f} {-s * 0.15:.1f} {-s * 0.12:.1f} {-s * 0.9:.1f} {-s * 0.35:.1f} {-s * 0.45:.1f} 0 "
            f"{-s * 0.9:.1f} {s * 0.35:.1f} {-s * 0.15:.1f} {s * 0.12:.1f} {-s * 0.5:.1f} {w * 0.6:.1f} 0 {s * 0.1:.1f} "
            f"b {s * 0.2:.1f} {s * 0.2:.1f} {s * 0.6:.1f} {s * 0.18:.1f} {s:.1f} 0 ")


def V_bird(c):
    """鸟影: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    for g in gl:
        add(g, (g.a - 0.02, {}), (g.a + 0.12, dict(dy=-5)), (g.a + 0.4, {}))

    def late():
        s = gl[0].size * 0.6
        y = min(g.y for g in gl) - gl[0].size * 0.62
        keys = [(gl[0].a - 0.5, gl[0].x - gl[0].w * 2)] + [(g.a, g.x + g.w * 0.2) for g in gl]
        keys.append((keys[-1][0] + 0.5, keys[-1][1] + gl[0].w * 2.2))
        F = Frames()
        ink = mix(L.color, BLACK, 0.7)
        t0, t1 = keys[0][0], min(keys[-1][0], L.t_out - 0.05)
        for f in range(int((t1 - t0) * FPS)):
            t = t0 + f / FPS
            k = max(i for i in range(len(keys)) if keys[i][0] <= t) if t >= keys[0][0] else 0
            (ta, xa), (tb, xb) = keys[k], keys[min(k + 1, len(keys) - 1)]
            u = 0 if tb == ta else (t - ta) / (tb - ta)
            x = xa + (xb - xa) * u
            yy = y + 4 * math.sin(t * 9)
            d = swallow(s, math.sin(t * 2 * math.pi * 8))
            d = ' '.join(f"{float(v) + (x if i % 2 == 0 else yy):.1f}" if i >= 0 else v for i, v in _pairs(d.split())) + ' '
            F.add(t, (8, f"\\bord1\\blur0.4\\1c{bgr(ink)}\\3c{bgr(mix(L.color, WHITE, .6))}"), d)
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_wind(c):
    """风行: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    if not gl:
        return
    t0, t1 = gl[0].t_in + 0.1, max(g.t_out for g in gl) - 0.4
    bl = [b for _, b in beats_in(c.P, t0, t1)]
    for b in bl:
        for g in gl:
            d = b + 0.35 * (g.x - gl[0].x) / max(1.0, gl[-1].x - gl[0].x + 1)
            add(g, (d, {}), (d + 0.12, dict(dx=3, rz=-4)), (d + 0.45, {}))

    def late():
        x0 = min(g.x - g.w for g in gl) - 40
        x1 = max(g.x + g.w for g in gl) + 40
        yc = sum(g.y for g in gl) / len(gl)
        sz = gl[0].size
        F = Frames()
        rnd = random.Random(_seed(c) + 11)
        for b in bl:
            for j in range(3):
                yo = yc + (-0.66, 0.6, -0.8)[j] * sz + rnd.uniform(-4, 4)   # v2: above and below the glyphs, never through them (read as strike-through)
                amp = rnd.uniform(6, 12)
                for f in range(11):
                    u = f / 10
                    head = x0 + (x1 - x0) * (1 - (1 - u) ** 2)
                    tail = x0 + (x1 - x0) * max(0.0, u - 0.3) ** 1.2
                    n = 10
                    top = [(tail + (head - tail) * i / n, yo + amp * math.sin((tail + (head - tail) * i / n) * 0.012 + j)) for i in range(n + 1)]
                    wd = [0.3 + 1.6 * math.sin(math.pi * i / n) for i in range(n + 1)]
                    pts = [(x, y - w) for (x, y), w in zip(top, wd)] + [(x, y + w) for (x, y), w in reversed(list(zip(top, wd)))]
                    d = 'm ' + ' '.join((_pt(p) if i != 1 else 'l ' + _pt(p)) for i, p in enumerate(pts)) + ' '
                    F.add(b + 0.035 * f + 0.05 * j, (7, f"\\bord1.2\\blur0.5\\1c&HFFFFFF&\\3c{bgr(L.color)}\\alpha&H{0x20 + 0x18 * max(0, f - 6):02X}&"), d)
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_moon(c):
    """月轮: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    if not gl:
        return

    def late():
        sz = gl[0].size
        cx = (min(g.x - g.w / 2 for g in gl) + max(g.x + g.w / 2 for g in gl)) / 2
        cy = sum(g.y for g in gl) / len(gl) - sz * 0.05
        R = sz * 1.05
        t0, t1 = max(gl[0].t_in, gl[0].a - 0.6), max(g.t_out for g in gl)
        dur = int((t1 - t0) * 1000)
        pale, rim = mix((250, 246, 228), L.color, 0.12), mix(L.color, BLACK, 0.35)
        mv = f"\\an7\\move({cx:.1f},{cy + 40:.1f},{cx:.1f},{cy:.1f},0,900)"
        out = f"\\t({max(0, dur - 250)},{dur},\\alpha&HFF&)"
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{mv}\\shad0\\bord2\\blur0.6\\1c{bgr(pale)}\\3c{bgr(rim)}\\1a&H58&\\3a&H40&\\fade(300,0){out}{cl}\\p1", circ(R, 0, 0) + "{\\p0}"))
        rnd = random.Random(_seed(c) + 5)
        maria = ''.join(circ(R * rnd.uniform(0.12, 0.26), R * rnd.uniform(-0.5, 0.5), R * rnd.uniform(-0.5, 0.45)) for _ in range(5))
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{mv}\\shad0\\bord0\\blur0.6\\1c{bgr(mix(pale, rim, .25))}\\1a&HB0&\\fade(300,0){out}{cl}\\p1", maria + "{\\p0}"))
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            import kfx_glyphart as A
            top = f"\\clip({int(g.x - g.w)},{int(g.y - g.size)},{int(g.x + g.w)},{int(g.y - g.size * 0.05)})"
            A.follow(L.fx, c.name, 5, g, max(g.t_in, t0 + 0.6), g.t_out, polys, f"\\bord0\\blur0.5\\1c{bgr(mix(WHITE, pale, .3))}\\1a&H70&{top}")
    _late(L, late)


FUUGETSU_VERBS = {'羽': V_feathers, '鸟影': V_bird, '风行': V_wind, '月轮': V_moon}
