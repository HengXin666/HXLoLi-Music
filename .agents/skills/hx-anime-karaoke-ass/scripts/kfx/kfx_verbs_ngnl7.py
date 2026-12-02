"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v8 (2026-12-02), song-agnostic, default off. Same pixel language as
kfx_verbs_ngnl6 (made of the glyphs' own pixels, OP title card magenta), for a pixel face.

用户 2026-12-02 20:24: "特效太少了, 交互有点小, 有一些东西被遮挡住了 ... 再设计出一点物象或者意象特效 ... 部分高潮的时候,
你能不能进行某些特化设计 ... 目前整曲的话, 看起来有点平平的". So: set pieces for the climaxes, and things in the scene.
    标题卡     the final climax becomes the OP title card itself: the card's magenta/black checker tiles turn over behind
               the line in a wave from its middle, the card's power button and chess king stand at its two ends and
               light on the span's first note, the tiles flash white on its last note and turn back off as it leaves.
    祈星       praying to the sky: from each sung glyph pixels fly up to one point over the line and build a big pixel
               star there, which grows with each glyph and bursts into rays on the span's last note.
    升格       the prayer goes up: on each sung glyph a ghost of its pixels lifts off it, step by step, and fades.
    像素波     each sung glyph sends out a square wave of pixels and swells.
    震屏       game over: on the span's last note the whole line shakes by whole cells and two tear lines cross it.
    扫描线     a scan bar runs down over the span just before it is sung; the rows it passes light up.
    像素雨     pixel rain falls behind the line (the band only) and splashes on the baseline.
    月         Tet's moon: a pixel crescent beside the line with stars, glowing on the span's last note.
    翼         wings (Jibril / freedom): pixel wings at the two ends of the line open in three beats on the span's
               first note, feathers drift off.
    剑         two pixel swords fly in and cross behind the span on its first note; sparks.
    王像       the chess king of the OP title card beside the line, lights on the span's notes.
"""
import math
import random
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_draw import ms
from kfx_verbs_ngnl6 import (cells, sq, rect, bitmap, put, mv, steps, F, _span_box, _edges, _spot, _line_end, MAG, PINK,
                             PALE, WHITE, INK, FRONT, BACK, POWER, STARB)

KING = ["...#...", "..###..", "...#...", "..###..", ".#####.", "..###..", "..###..", "..###..", ".#####.", "#######"]
MOON = ["....###....", "..####.....", ".####......", ".###.......", "####.......", "####.......", "####.......",
        ".###.......", ".####......", "..####.....", "....###...."]
WING = ["..........##", ".......#####", ".....#######", "...#########", ".##########.", "#########...", ".######.....",
        "..####......", "...##......."]
WING2 = ["............", "............", "........####", "....########", "############", ".#########..", "..######....",
         "...###......", "............"]
SWORD = ["..#..", ".###.", ".###.", ".###.", ".###.", ".###.", ".###.", ".###.", ".###.", "#####", "..#..", "..#..", ".###."]


def _cells_of(rows, ch='#'):
    h, w = len(rows), max(len(r) for r in rows)
    return [(i - (w - 1) / 2, j - (h - 1) / 2) for j, r in enumerate(rows) for i, c in enumerate(r) if c == ch]


def _rot(pts, deg, cx, cy, s):
    r = math.radians(deg)
    return ''.join(sq(cx + (x * math.cos(r) - y * math.sin(r)) * s, cy + (x * math.sin(r) + y * math.cos(r)) * s, s * 0.95)
                   for x, y in pts)


def _band(L):
    gl = _real(L.glyphs)
    x0, x1 = _edges(L)
    cy = sum(g.y for g in gl) / len(gl)
    return gl, x0, x1, cy, F(gl[0])


# ---------------------------------------------------------------- 标题卡
def V_titlecard(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        add(g, (span[0].a, {}), (span[0].a + 0.1, dict(sx=0.1, sy=0.1)), (span[0].a + 0.4, {}))

    def late():
        gl, x0, x1, cy, fs = _band(L)
        box = P.get('box') or (0, 0, 1920, 1080)
        p = fs / 16
        T0, T1 = L.t_in, _line_end(L)
        A, B = span[0].a, span[-1].a
        ts = 8 * p
        s = p * 1.3
        X0, X1 = max(box[0] + 30, x0 - 16 * s), min(box[2] - 30, x1 + 16 * s)
        Y0, Y1 = cy - fs * 1.05, cy + fs * 0.5
        mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2
        nx, ny = int((X1 - X0) / ts) + 1, int((Y1 - Y0) / ts) + 1
        far = max(math.hypot(nx / 2, ny / 2), 1)
        for i in range(nx):                            # the card's checker turns over from the middle out
            for j in range(ny):
                x, y = X0 + i * ts, Y0 + j * ts
                dd = math.hypot(i - nx / 2, j - ny / 2) / far
                ta = T0 + 0.35 * dd
                tb = T1 - 0.3 * (1 - dd)
                dark = (i + j) % 2 == 0
                col, a = ((40, 6, 34), 0x50) if dark else (MAG, 0x88)
                tile = rect(x, y, x + ts, y + ts)
                put(L, c, BACK, ta, ta + 0.06, rect(x, y + ts * 0.4, x + ts, y + ts * 0.6), WHITE, a=0x40)
                put(L, c, BACK, ta + 0.06, tb, tile, col, a=a, extra=f"\\fad(0,{ms(min(0.12, tb - ta - 0.06))})")
                if B + 0.05 < tb:
                    put(L, c, BACK, B, B + 0.06 + 0.1 * dd, tile, WHITE, a=0x60 + int(0x60 * dd))
        for bm, x in ((POWER, max(X0 + 6 * s, x0 - 9 * s)), (KING, min(X1 - 5 * s, x1 + 8 * s))):      # its power button and king at the two ends
            put(L, c, FRONT, T0 + 0.3, A, bitmap(bm, x, cy, s), PALE, a=0x40, glow=3, extra="\\fad(150,0)")
            put(L, c, FRONT, A, T1, bitmap(bm, x, cy, s), WHITE, glow=8, extra=f"\\fad(0,{ms(min(0.25, T1 - A))})")
            for j, (a, b) in enumerate(steps(A, A + 0.3, 3)):
                put(L, c, BACK, a, b, bitmap(bm, x, cy, s * (1.2 + 0.15 * j)), MAG, a=0x20 + 0x40 * j, glow=10)
    _late(L, late)


# ---------------------------------------------------------------- 祈星
def V_prayer_star(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        gl, x0, x1, cy, fs = _band(L)
        box = P.get('box') or (0, 0, 1920, 1080)
        p = fs / 16
        sx = (x0 + x1) / 2
        sy = box[1] + 86
        rr = random.Random(L.idx * 11)
        n = len(span)
        T1 = _line_end(L)
        for k, g in enumerate(span):
            _, pts = cells(g, P)
            for x, y in rr.sample(pts, min(6, len(pts))):        # pixels fly up to the star
                for j, (a, b) in enumerate(steps(g.a, g.a + 0.4, 5)):
                    u = (j + 1) / 5
                    xx = x + (sx - x) * u
                    yy = y + (sy - y) * u - math.sin(math.pi * u) * 30
                    put(L, c, FRONT, a, b, sq(xx, yy, p), WHITE if j > 2 else PALE, glow=3)
            nxt = span[k + 1].a + 0.4 if k + 1 < n else span[-1].a + 0.45
            sc = p * (0.8 + 0.8 * (k + 1) / n)
            put(L, c, FRONT, g.a + 0.4, min(nxt, T1), bitmap(STARB, sx, sy, sc), WHITE, glow=6 + 4 * (k + 1) // n)
        T = span[-1].a + 0.45
        if T < T1:
            put(L, c, FRONT, T, T1, bitmap(STARB, sx, sy, p * 1.6), WHITE, glow=10, extra=f"\\fad(0,{ms(min(0.3, T1 - T))})")
            for j, (a, b) in enumerate(steps(T, min(T1, T + 0.5), 5)):
                r = 10 * p + j * 3 * p
                d = ''.join(sq(sx + round(r * math.cos(math.pi / 6 * q) / p) * p, sy + round(r * math.sin(math.pi / 6 * q) / p) * p * 0.3, p)
                            for q in range(12))
                put(L, c, FRONT, a, b, d, PINK if j > 2 else WHITE, a=0x10 + 0x30 * j, glow=4)
    _late(L, late)


# ---------------------------------------------------------------- 升格
def V_ascend(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, pts = cells(g, P)
            shape = ''.join(sq(x - g.x, y - g.y, p) for x, y in pts)
            for q in range(2):
                t0 = g.a + 0.08 + 0.2 * q
                if t0 > T1 - 0.2:
                    continue
                for j, (a, b) in enumerate(steps(t0, min(T1, t0 + 0.6), 6)):
                    dy = -(j + 1) * 1.6 * p * (1 + 0.3 * q)
                    mv(L, c, BACK, a, b, shape, PINK if q else WHITE, g.x, g.y + dy, g.x, g.y + dy, a=0x18 + 0x26 * j, glow=3)
    _late(L, late)


# ---------------------------------------------------------------- 像素波
def V_wave(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        add(g, (g.a, {}), (g.a + 0.06, dict(sx=0.14, sy=0.14)), (g.a + 0.3, {}))

    def late():
        for g in span:
            p = F(g) / 16
            for j, (a, b) in enumerate(steps(g.a, g.a + 0.4, 5)):
                r = (5 + 2.6 * j) * p
                d = ''
                m = int(2 * r / (2 * p))
                for q in range(m + 1):
                    u = -r + 2 * r * q / max(1, m)
                    d += sq(g.x + u, g.y - r * 0.8, p) + sq(g.x + u, g.y + r * 0.8, p)
                    d += sq(g.x - r, g.y + u * 0.8, p) + sq(g.x + r, g.y + u * 0.8, p)
                put(L, c, FRONT if j > 1 else BACK, a, b, d, WHITE if j < 2 else PINK, a=0x10 + 0x30 * j, glow=4)
    _late(L, late)


# ---------------------------------------------------------------- 震屏
def V_quake(c):
    L, span, P = c.line, _real(c.span), c.P
    T = span[-1].a
    gl = _real(L.glyphs)
    for g in gl:
        p = F(g) / 16
        keys = [(T - 0.001, {})]
        for j, dx in enumerate((2, -2, 1, -1, 0)):
            keys += [(T + 0.05 * j, dict(dx=dx * p)), (T + 0.05 * (j + 1) - 0.001, dict(dx=dx * p))]
        keys.append((T + 0.25, {}))
        add(g, *keys)

    def late():
        _, x0, x1, cy, fs = _band(L)
        p = fs / 16
        for j, (a, b) in enumerate(steps(T, T + 0.3, 6)):
            for k, y in enumerate((cy - fs * 0.95 - j * 2, cy + fs * 0.42 + j * 2)):     # above the ruby, under the words
                off = (2 if (j + k) % 2 else -2) * p
                put(L, c, BACK, a, b, rect(x0 - 10 + off, y, x1 + 10 + off, y + p * 0.8), WHITE, a=0x20, glow=5)
    _late(L, late)


# ---------------------------------------------------------------- 扫描线
def V_scan(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        A = span[0].a
        t0 = max(L.t_in, A - 0.3)
        Y0, Y1 = cy - 8 * p, cy + 7 * p
        n = 8
        for j, (a, b) in enumerate(steps(t0, A, n)):
            y = Y0 + (Y1 - Y0) * (j + 0.5) / n
            put(L, c, FRONT, a, b, rect(x0 - 2 * p, y - p * 0.5, x1 + 2 * p, y + p * 0.5), WHITE, a=0x30, glow=6)
            for g in span:
                _, pts = cells(g, P)
                d = ''.join(sq(x, yy, p) for x, yy in pts if abs(yy - y) < (Y1 - Y0) / n)
                put(L, c, FRONT, a, b + 0.08, d, WHITE, glow=4)
    _late(L, late)


# ---------------------------------------------------------------- 像素雨
def V_rain(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        _, x0, x1, cy, fs = _band(L)
        box = P.get('box') or (0, 0, 1920, 1080)
        p = fs / 16
        rr = random.Random(L.idx * 19 + 2)
        T0, T1 = max(L.t_in, span[0].a - 0.4), _line_end(L)
        top, base = max(box[1] + 44, cy - fs * 1.0), cy + 6 * p
        t = T0
        col = (190, 205, 255)
        while t < T1 - 0.5:
            x = rr.uniform(x0 - 40, x1 + 40)
            for j, (a, b) in enumerate(steps(t, t + 0.45, 5)):
                u = (j + 1) / 5
                y = top + (base - top) * u
                xx = x - 12 * u
                put(L, c, BACK, a, b, sq(xx, y, p) + sq(xx + p * 0.3, y - p, p) + sq(xx + p * 0.6, y - 2 * p, p), col, a=0x50)
            put(L, c, BACK, t + 0.45, t + 0.57, sq(x - 12 - 2 * p, base - p, p) + sq(x - 12 + 2 * p, base - p, p), col, a=0x60)
            t += rr.uniform(0.07, 0.15)
    _late(L, late)


# ---------------------------------------------------------------- 月
def V_moon(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        p = F(span[0]) / 16
        s = p * 1.3
        cx, cy = _spot(L, c, span, 11 * s, 11 * s)
        T0, T1 = L.t_in, _line_end(L)
        B = span[-1].a
        put(L, c, BACK, T0, T1, bitmap(MOON, cx, cy, s), PALE, glow=6, extra=f"\\fad(200,{ms(min(0.3, T1 - T0))})")
        rr = random.Random(L.idx)
        for q in range(5):
            x, y = cx + rr.uniform(-12, 12) * s, cy + rr.uniform(-6, 6) * s
            t = T0 + 0.1 * q
            k = 0
            while t < T1 - 1e-6:
                b = min(t + 0.4, T1)
                put(L, c, BACK, t, b, sq(x, y, s * (0.9 if k % 2 else 0.5)), WHITE, a=0x30, glow=3)
                t, k = b, k + 1
        for j, (a, b) in enumerate(steps(B, B + 0.45, 3)):
            put(L, c, BACK, a, b, bitmap(MOON, cx, cy, s * (1.1 + 0.1 * j)), MAG, a=0x20 + 0x40 * j, glow=12)
    _late(L, late)


# ---------------------------------------------------------------- 翼
def V_wings(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        _, x0, x1, cy, fs = _band(L)
        box = P.get('box') or (0, 0, 1920, 1080)
        p = fs / 16
        s = p * 1.5
        A, T1 = span[0].a, _line_end(L)
        lw = 12 * s
        xl = max(box[0] + 30 + lw / 2, x0 - lw / 2 - 2 * s)
        xr = min(box[2] - 30 - lw / 2, x1 + lw / 2 + 2 * s)
        flip = lambda rows: [r[::-1] for r in rows]
        put(L, c, BACK, L.t_in, A, bitmap(WING2, xl, cy, s * 0.8) + bitmap(flip(WING2), xr, cy, s * 0.8), PALE, a=0x40, glow=3,
            extra="\\fad(150,0)")
        seq = [(WING2, 0.9), (WING, 1.0), (WING2, 1.0), (WING, 1.05)]
        for j, (a, b) in enumerate(steps(A, A + 0.6, 4)):            # opens in beats
            bm, k = seq[j]
            put(L, c, BACK, a, b, bitmap(bm, xl, cy - j * p, s * k) + bitmap(flip(bm), xr, cy - j * p, s * k), WHITE, glow=6)
        put(L, c, BACK, A + 0.6, T1, bitmap(WING, xl, cy - 3 * p, s * 1.05) + bitmap(flip(WING), xr, cy - 3 * p, s * 1.05),
            WHITE, glow=6, extra=f"\\fad(0,{ms(min(0.25, max(0.01, T1 - A - 0.6)))})")
        rr = random.Random(L.idx * 3)
        for q in range(10):                                        # feathers drift off
            side = -1 if q % 2 else 1
            x = (xl if side < 0 else xr) + rr.uniform(-4, 4) * s
            y = cy + rr.uniform(-3, 3) * s
            t0 = A + 0.3 + 0.12 * q
            if t0 > T1 - 0.5:
                break
            for j, (a, b) in enumerate(steps(t0, t0 + 0.6, 4)):
                u = (j + 1) / 4
                put(L, c, BACK, a, b, sq(x + side * 25 * u, y + 30 * u, p) + sq(x + side * 25 * u + p, y + 30 * u - p, p), PALE,
                    a=0x30 + 0x30 * j)
    _late(L, late)


# ---------------------------------------------------------------- 剑
def V_swords(c):
    L, span, P = c.line, _real(c.span), c.P
    A = span[0].a
    for g in span:
        add(g, (A, {}), (A + 0.05, dict(dy=-4)), (A + 0.25, {}))

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        s = p * 1.4
        mx = (x0 + x1) / 2
        T1 = _line_end(L)
        pts = _cells_of(SWORD)
        for side in (-1, 1):
            ang = 40 * side
            for j, (a, b) in enumerate(steps(max(L.t_in, A - 0.24), A, 4)):        # fly in
                u = (j + 1) / 4
                put(L, c, BACK, a, b, _rot(pts, ang, mx - side * 120 * (1 - u), cy - 60 * (1 - u), s), WHITE, glow=4)
            put(L, c, BACK, A, T1, _rot(pts, ang, mx, cy, s), PALE, a=0x50, glow=4, extra=f"\\fad(0,{ms(min(0.25, T1 - A))})")
        rr = random.Random(L.idx * 5)
        for j, (a, b) in enumerate(steps(A, A + 0.35, 4)):                         # sparks where they meet
            d = ''.join(sq(mx + math.cos(t) * (4 + 4 * j) * p, cy - 2 * p + math.sin(t) * (3 + 3 * j) * p, p)
                        for t in [rr.uniform(0, 2 * math.pi) for _ in range(8)])
            put(L, c, FRONT, a, b, d, WHITE if j < 2 else PINK, a=0x10 + 0x38 * j, glow=4)
    _late(L, late)


# ---------------------------------------------------------------- 王像
def V_king_icon(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        p = F(span[0]) / 16
        s = p * 1.4
        cx, cy = _spot(L, c, span, 7 * s, 10 * s)
        T0, T1 = L.t_in, _line_end(L)
        put(L, c, FRONT, T0, T1, bitmap(KING, cx, cy, s), PALE, glow=4, extra=f"\\fad(150,{ms(min(0.25, T1 - T0))})")
        for g in span:
            for j, (a, b) in enumerate(steps(g.a, g.a + 0.24, 3)):
                put(L, c, FRONT, a, b, bitmap(KING, cx, cy - (2 - j) * p, s), WHITE, glow=10 - 2 * j)
    _late(L, late)


NGNL7_VERBS = {'标题卡': V_titlecard, '祈星': V_prayer_star, '升格': V_ascend, '像素波': V_wave, '震屏': V_quake,
               '扫描线': V_scan, '像素雨': V_rain, '月': V_moon, '翼': V_wings, '剑': V_swords, '王像': V_king_icon}
