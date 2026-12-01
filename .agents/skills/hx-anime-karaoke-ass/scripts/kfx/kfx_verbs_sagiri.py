"""kfx sagiri verbs (adrenaline!!! v2, 2026-11-28; generic, no song text inside).

Things the song and its ED hand over, drawn as curves at canvas precision, 30 (or 15) frames a second, coloured only in
the line's hue family (kfx_verbs_fizz.fam). Each sits on, behind or right under the words it belongs to.

    笔绘        the illustrator's stylus (エロマンガ先生 is a pen-tablet artist): a slim pen, tilted, whose nib runs along
               the span just as each glyph is drawn - over a glyph from 0.15 s before its note to its note, gliding
               between glyphs - and lifts away 0.25 s after the last note. Use with 下描.
    罗盘        a compass card (羅針盤): behind the span a ring with sixteen ticks and four points; its needle swings
               on every beat (a kick of 24 deg, damped back in 0.5 s, alternating sides) - the heart as a compass.
    冲浪        riding a wave (波に乗っかって): a wave runs along under the span (crest with a white foam line, the body
               in the line colour, phase moving right), the glyphs bob on it beat by beat, left to right.
    架桥        a bridge (願いの架け橋): a three-stripe ribbon in the line's tints is laid under the span as it is sung,
               slightly arched, its end always under the glyph being sung; each glyph steps up onto it (4 px).
"""
import math, random, zlib
from kfx_core import bgr, mix, WHITE, BLACK, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_verbs_fizz import Frames, fam, circ, quad, FPS


def _rot(pts, ang, ox, oy):
    c, s = math.cos(ang), math.sin(ang)
    return [(ox + c * x - s * y, oy + s * x + c * y) for x, y in pts]


def V_stylus(c):
    """笔绘: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return

    def late():
        F = Frames()
        sz = gl[0].size
        keys = []                                     # (t, x, y) of the nib
        for g in gl:
            keys += [(g.a - 0.15, g.x - g.w * 0.38, g.y + sz * 0.05), (g.a, g.x + g.w * 0.38, g.y - sz * 0.05)]
        keys.sort()
        t0, t1 = keys[0][0] - 0.2, keys[-1][0] + 0.35
        body = fam(L.color, 0, 0.82)
        edge = mix(L.color, BLACK, 0.72)
        L_, W_ = sz * 1.3, sz * 0.15
        nib = [(0, 0), (W_ * 0.5, -W_ * 1.3), (-W_ * 0.5, -W_ * 1.3)]
        shaft = [(W_ * 0.5, -W_ * 1.3), (W_ * 0.5, -L_), (-W_ * 0.5, -L_), (-W_ * 0.5, -W_ * 1.3)]
        grip = [(W_ * 0.55, -W_ * 1.4), (W_ * 0.55, -W_ * 3.2), (-W_ * 0.55, -W_ * 3.2), (-W_ * 0.55, -W_ * 1.4)]
        btn = [(W_ * 0.56, -W_ * 4.0), (W_ * 0.56, -W_ * 5.2), (W_ * 0.2, -W_ * 5.2), (W_ * 0.2, -W_ * 4.0)]
        ang = math.radians(68)          # lies low to the right: inside the lyric band, never cut by its top
        for f in range(int((t1 - t0) * FPS)):
            t = t0 + f / FPS
            if t <= keys[0][0]:
                x, y = keys[0][1] - 30 * (keys[0][0] - t) / 0.2, keys[0][2] - 40 * (keys[0][0] - t) / 0.2
            elif t >= keys[-1][0]:
                u = (t - keys[-1][0]) / 0.35
                x, y = keys[-1][1] + 25 * u, keys[-1][2] - 50 * u * u
            else:
                k = max(i for i in range(len(keys)) if keys[i][0] <= t)
                (ta, xa, ya), (tb, xb, yb) = keys[k], keys[min(k + 1, len(keys) - 1)]
                u = 0 if tb == ta else (t - ta) / (tb - ta)
                x, y = xa + (xb - xa) * u, ya + (yb - ya) * u + 3 * math.sin(u * math.pi * 3)
            a = 0 if t < keys[-1][0] + 0.15 else int(0xFF * min(1, (t - keys[-1][0] - 0.15) / 0.2))
            for poly, col, lay in ((shaft, body, 8), (grip, fam(L.color, 0, 0.35), 9), (btn, L.color, 9), (nib, edge, 9)):
                F.add(t, (lay, f"\\bord1.3\\blur0.4\\1c{bgr(col)}\\3c{bgr(edge)}\\alpha&H{a:02X}&"), quad(_rot(poly, ang, x, y)))
            F.add(t, (9, f"\\bord0\\blur0.4\\1c&HFFFFFF&\\alpha&H{min(255, a + 0x50):02X}&"),
                  quad(_rot([(-W_ * 0.3, -W_ * 6), (-W_ * 0.1, -W_ * 6), (-W_ * 0.1, -L_ + 4), (-W_ * 0.3, -L_ + 4)], ang, x, y)))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_compass(c):
    """罗盘: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    if not gl:
        return

    def late():
        sz = gl[0].size
        cx = (min(g.x - g.w / 2 for g in gl) + max(g.x + g.w / 2 for g in gl)) / 2
        cy = sum(g.y for g in gl) / len(gl)
        R = sz * 1.0
        t0, t1 = max(gl[0].t_in, gl[0].a - 0.5), max(g.t_out for g in gl)
        deep, pale = mix(L.color, BLACK, 0.45), fam(L.color, 0, 0.75)
        out = f"\\t({int((t1 - t0 - 0.2) * 1000)},{int((t1 - t0) * 1000)},\\alpha&HFF&)"
        base = f"\\an7\\pos(0,0)\\shad0"
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{base}\\bord2.2\\blur0.5\\1c{bgr(pale)}\\1a&H68&\\3c{bgr(deep)}\\3a&H00&{out}{cl}\\p1", circ(R, cx, cy) + "{\\p0}"))
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{base}\\bord1.2\\blur0.5\\1a&HFF&\\3c{bgr(deep)}\\3a&H60&{out}{cl}\\p1", circ(R * 0.82, cx, cy) + "{\\p0}"))
        ticks = ''
        for k in range(16):
            a = k * math.pi / 8
            r0 = R * (0.84 if k % 4 else 0.70)
            ticks += quad([(cx + math.cos(a) * r0 - math.sin(a) * 1.1, cy + math.sin(a) * r0 + math.cos(a) * 1.1),
                           (cx + math.cos(a) * R * 0.97 - math.sin(a) * 1.1, cy + math.sin(a) * R * 0.97 + math.cos(a) * 1.1),
                           (cx + math.cos(a) * R * 0.97 + math.sin(a) * 1.1, cy + math.sin(a) * R * 0.97 - math.cos(a) * 1.1),
                           (cx + math.cos(a) * r0 + math.sin(a) * 1.1, cy + math.sin(a) * r0 - math.cos(a) * 1.1)])
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{base}\\bord0\\blur0.4\\1c{bgr(deep)}\\1a&H18&{out}{cl}\\p1", ticks + "{\\p0}"))
        F = Frames()
        bl = [b for _, b in beats_in(c.P, t0, t1)]
        for f in range(int((t1 - t0) * FPS)):
            t = t0 + f / FPS
            th = -0.5
            for j, b in enumerate(bl):
                if b <= t:
                    tau = t - b
                    th = -0.5 + math.radians(24) * (1 if j % 2 == 0 else -1) * math.exp(-6 * tau) * math.cos(14 * tau)
            n_ = _rot([(R * 0.88, 0), (0, R * 0.09), (0, -R * 0.09)], th, cx, cy)
            s_ = _rot([(-R * 0.6, 0), (0, R * 0.09), (0, -R * 0.09)], th, cx, cy)
            a = 0 if t < t1 - 0.2 else 0xC0
            F.add(t, (0, f"\\bord0.8\\blur0.4\\1c{bgr(L.color)}\\3c{bgr(deep)}\\alpha&H{max(a, 0x00):02X}&"), quad(n_))
            F.add(t, (0, f"\\bord0.8\\blur0.4\\1c&HFFFFFF&\\3c{bgr(deep)}\\alpha&H{max(a, 0x00):02X}&"), quad(s_))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def _under(gl, L):
    sz = gl[0].size
    return max(g.y for g in gl) + sz * 0.5


def V_surf(c):
    """冲浪: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    t0, t1 = gl[0].a - 0.3, max(g.t_out for g in gl)
    for _, b in beats_in(c.P, t0, t1 - 0.3):
        for k, g in enumerate(gl):
            d = 0.035 * k
            add(g, (b + d, {}), (b + d + 0.12, dict(dy=-6, rz=-3)), (b + d + 0.3, {}))

    def late():
        x0 = min(g.x - g.w / 2 for g in gl) - 14
        x1 = max(g.x + g.w / 2 for g in gl) + 14
        yb = _under(gl, L) + 2
        F = Frames()
        foam = WHITE
        for f in range(int((t1 - t0) * 15)):
            t = t0 + f / 15
            grow = min(1.0, (t - t0) / 0.35)
            xe = x0 + (x1 - x0) * grow
            n = max(4, int((xe - x0) / 9))
            top = [(x0 + (xe - x0) * i / n, yb + 7 * math.sin((x0 + (xe - x0) * i / n) * 0.045 - t * 7)) for i in range(n + 1)]
            body = quad(top + [(xe, yb + 18), (x0, yb + 18)])
            a = 0 if t < t1 - 0.25 else int(0xFF * (t - t1 + 0.25) / 0.25)
            look = (0, f"\\bord0\\blur0.5\\1c{bgr(fam(L.color, 0, 0.25))}\\alpha&H{max(a, 0x18):02X}&")
            F.d[(round(t * FPS), look)] = body
            for dd in (1, 2):
                F.d[(round(t * FPS) + dd, look)] = body
            crest = quad(top + [(p[0], p[1] + 2.2) for p in reversed(top)])
            lk2 = (1, f"\\bord0\\blur0.4\\1c{bgr(foam)}\\alpha&H{max(a, 0x10):02X}&")
            for dd in (0, 1):
                F.d[(round(t * FPS) + dd, lk2)] = crest
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_bridge(c):
    """架桥: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    for g in gl:
        add(g, (g.a - 0.01, {}), (g.a + 0.08, dict(dy=-4)), (g.t_out, dict(dy=-4)))

    def late():
        x0 = min(g.x - g.w / 2 for g in gl) - 10
        x1 = max(g.x + g.w / 2 for g in gl) + 10
        yb = _under(gl, L) + 1
        tints = [fam(L.color, 0, 0.1), fam(L.color, 14, 0.45), fam(L.color, -14, 0.75)]
        F = Frames()
        t0, tE, t1 = gl[0].a - 0.1, gl[-1].a + 0.2, max(g.t_out for g in gl)
        keys = [(t0, x0)] + [(g.a, g.x + g.w / 2) for g in gl] + [(tE, x1)]
        def strip(xe, j):
            n = max(3, int((xe - x0) / 10))
            pts = []
            for i in range(n + 1):
                x = x0 + (xe - x0) * i / n
                u = (x - x0) / max(1, x1 - x0)
                pts.append((x, yb + 6 - 7 * math.sin(math.pi * u) + 4.6 * j))
            return quad(pts + [(p[0], p[1] + 4.6) for p in reversed(pts)])
        for f in range(int((t1 - t0) * FPS)):
            t = t0 + f / FPS
            k = max(i for i in range(len(keys)) if keys[i][0] <= t)
            if k + 1 < len(keys):
                (ta, xa), (tb, xb) = keys[k], keys[k + 1]
                xe = xa + (xb - xa) * (1 - (1 - (t - ta) / max(1e-3, tb - ta)) ** 2)
            else:
                xe = x1
            a = 0 if t < t1 - 0.25 else int(0xFF * (t - t1 + 0.25) / 0.25)
            for j, col in enumerate(tints):
                F.add(t, (0, f"\\bord0.6\\blur0.4\\1c{bgr(col)}\\3c{bgr(mix(L.color, BLACK, .55))}\\3a&H90&\\1a&H{a:02X}&"), strip(xe, j))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


SAGIRI_VERBS = {'笔绘': V_stylus, '罗盘': V_compass, '冲浪': V_surf, '架桥': V_bridge}
