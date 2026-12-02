"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v9 (2026-12-02), song-agnostic, default off, for a pixel face.

用户 2026-12-02 21:02: "跟主角相关的元素会不会有点少了? ... 这首歌在原本的 ED 里面, 主要是展示女主, 感觉像是一个角色曲" /
"高潮的时候 ... 给这个字进行变色" / "你要针对现存的每一句都去把它丰富化 ... 有一点艺术字, 给一些专门的特征进行艺术和设计化,
像那种 PV 的艺术字".

白 (Shiro) — the song is hers:
    变色       climax colour: as each glyph is sung its pixels take Shiro's hair, white at the top running down into the
               pink / lavender / sky tips of her hair, poured in from the top in three beats.
    白发       her long white hair streams behind the line in pixel strands, swaying, its tips coloured; it grows across
               the line as it is sung.
    红瞳       her red eyes over the span: shut, half, open on its first note, one blink, shut as the line leaves.
    白后       the white queen (Shiro plays white) beside the line; hops a square on each sung glyph.
    牵手       a pixel hand at each end of the line and a red thread under the words between them; on the span's last
               note the thread pulls taut and a heart pops over it.
    掌机       her handheld: a pixel game console round the span (the words are its screen): D-pad left, buttons right;
               the screen powers on at the span, the A button goes down on each glyph.

PV art lettering (each made of the glyph's own pixels; one per keyword):
    艺·标签    a solid caption block wipes in behind the word (·黒 black block, ·反 white block with the word inverted).
    艺·叠影    two offset copies of the word's pixels stacked behind it (pink, then sky), print-misregistration type.
    艺·切片    the word splits into horizontal slices that jump apart in pink/sky and snap back; a sky ghost stays.
    艺·拉丝    every pixel row of the word arrives trailing a speed line from the left.
    艺·巨字    a giant dotted ghost of the word grows behind it (the PV's background character); the word pops.
    艺·点阵    the word lights up column by column like an LED marquee, each pixel a lit dot.
    艺·镂空    the word stands hollow (only its rim) until sung, then fills from the bottom up.
    艺·下划    a caption bar with end caps and ticks draws itself under the word.
    艺·描边    a second neon outline two pixels out round the word, pulsing.
    艺·网点    a dotted (halftone) drop shadow of the word.
    艺·框字    each glyph stands on its own chess square that turns over as it is sung.
    艺·立体    the word extrudes three pixels deep down-right, block-letter style.
    艺·双色    the word's lower half turns pink as it is sung (two-tone type).
    艺·光栅    CRT type: every other pixel row dims, a bright row runs down the word as it is sung.
"""
import math
import random
import re
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_draw import ms
from kfx_verbs_ngnl6 import (cells, sq, rect, bitmap, put, mv, steps, F, _span_box, _edges, _spot, _line_end, MAG, PINK,
                             PALE, WHITE, INK, FRONT, BACK, HEARTF)

SKY = (140, 215, 255)
LAV = (190, 160, 255)
HAIR = [WHITE, (255, 236, 246), (255, 196, 228), (255, 150, 205), LAV, SKY]
RED = (232, 34, 64)

QUEEN = ["..#.#.#..", "..#####..", "...###...", "..#####..", "...###...", "...###...", "...###...", "..#####..", ".#######.",
         "#########"]
EYE_O = ["..#######..", ".#.......#.", "#.........#", "#.........#", ".#.......#.", "..#######.."]
EYE_I = ["...........", "....###....", "...#####...", "...#####...", "....###....", "..........."]
EYE_H = ["...........", "...........", "....#......", "...........", "...........", "..........."]
EYE_HALF = ["...........", "...........", "###########", "#...###...#", ".#######...", "..........."]
EYE_SHUT = ["...........", "...........", "...........", "#.........#", ".#########.", "..........."]
HAND = ["..##...", ".####..", "######.", "#######", ".#####."]
DPAD = ["..#..", "..#..", "#####", "..#..", "..#.."]


def _grid(g, P):
    """the glyph's lit cells as integer grid keys, plus the map back to screen centres."""
    p, pts = cells(g, P)
    keys = {(round((x - g.x) / p - 0.5), round((y - g.y) / p - 0.5)) for x, y in pts}
    return p, keys, (lambda i, j: (g.x + (i + 0.5) * p, g.y + (j + 0.5) * p))


def _rows(keys):
    js = [j for _, j in keys]
    return min(js), max(js)


def _ring(keys, r):
    """an outline r cells out round the glyph's outer silhouette (the gaps between strokes are closed first, so it
    never runs inside a kanji)."""
    def dil(src, k):
        return {(i + a, j + b) for i, j in src for a in range(-k, k + 1) for b in range(-k, k + 1)}

    def filled(m):
        i0 = min(i for i, _ in m) - 1
        i1 = max(i for i, _ in m) + 1
        j0 = min(j for _, j in m) - 1
        j1 = max(j for _, j in m) + 1
        out, todo = set(), [(i0, j0)]
        while todo:
            i, j = todo.pop()
            if (i, j) in out or (i, j) in m or not (i0 <= i <= i1 and j0 <= j <= j1):
                continue
            out.add((i, j))
            todo += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
        return {(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)} - out
    return filled(dil(keys, r)) - filled(dil(keys, r - 1))


def _path(keys, at, s):
    return ''.join(sq(*at(i, j), s) for i, j in keys)


# ================================================================ 白
def V_shiro_color(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            j0, j1 = _rows(keys)
            n = len(HAIR)
            bands = [set() for _ in range(n)]
            for i, j in keys:
                u = (j - j0) / max(1, j1 - j0)
                bands[min(n - 1, int(u * n))].add((i, j))
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.24, 3)):      # poured in from the top
                lim = (k + 1) / 3
                for q, bd in enumerate(bands):
                    if (q + 0.5) / n <= lim:
                        put(L, c, FRONT, a, b if k < 2 else T1, _path(bd, at, p), HAIR[q],
                            extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if k == 2 else '')
    _late(L, late)


def V_hair(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        gl = _real(L.glyphs)
        x0, x1 = _edges(L)
        cy = sum(g.y for g in gl) / len(gl)
        p = F(gl[0]) / 16
        box = P.get('box') or (0, 0, 1920, 1080)
        mid = (x0 + x1) / 2
        xs = max(box[0] + 30, min(x0 - 60, mid - 380))
        xe = min(box[2] - 30, max(x1 + 60, mid + 380))
        T0, T1 = max(L.t_in, span[0].a - 0.3), _line_end(L)
        A, B = span[0].a, span[-1].b if span[-1].b > span[-1].a else span[-1].a + 0.3
        rr = random.Random(L.idx * 13)
        strands = [(cy + (k - 2.5) * 2.6 * p, rr.uniform(0, 6.28), rr.uniform(0.8, 1.4)) for k in range(6)]
        t = T0
        while t < T1 - 1e-6:
            b = min(t + 0.1, T1)
            prog = min(1.0, max(0.6, 0.6 + 0.4 * (t - A) / max(0.3, B - A)))
            xend = xs + (xe - xs) * prog
            for y0, ph, amp in strands:
                cols = {}
                x = xs
                while x <= xend:
                    u = (x - xs) / max(1, xe - xs)
                    y = y0 + round(amp * 4.5 * math.sin(x / 90 + ph + 4 * t) * (0.2 + u) + 3 * u) * p     # falls softly toward the tips
                    v = (x - xs) / max(1, xend - xs)
                    q = 0 if v < 0.7 else min(len(HAIR) - 1, 1 + int((v - 0.7) / 0.3 * (len(HAIR) - 1)))
                    cols.setdefault(q, []).append(sq(x, y, p))
                    x += p
                for q, ds in cols.items():
                    put(L, c, BACK, t, b, ''.join(ds), HAIR[q], a=0x28, glow=3 if q else 0, gcol=PINK, ga=0x90)
            t = b
    _late(L, late)


def V_eyes(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        s = p * 1.6
        sx = (x0 + x1) / 2
        ey = cy + P['rb_dy'] - P['rb_fs'] * 0.45 - 4 * s
        box = P.get('box') or (0, 0, 1920, 1080)
        ey = max(box[1] + 58, ey)
        A, T1 = span[0].a, _line_end(L)
        t0 = max(L.t_in, A - 0.3)
        mid = A + (T1 - A) * 0.55

        def eyes(t, b, rows, col, a=0, glow=0):
            put(L, c, FRONT, t, b, bitmap(rows, sx - 8 * s, ey, s) + bitmap([r[::-1] for r in rows], sx + 8 * s, ey, s),
                col, a=a, glow=glow, gcol=RED)
        if t0 < A - 0.12:
            eyes(t0, A - 0.12, EYE_SHUT, PALE, glow=3)
        eyes(max(t0, A - 0.12), A, EYE_HALF, PALE, glow=3)
        for a, b in ((A, mid), (mid + 0.1, T1 - 0.12)):
            if b > a:
                eyes(a, b, EYE_O, PALE, glow=4)
                eyes(a, b, EYE_I, RED, glow=6)
                eyes(a, b, EYE_H, WHITE)
        if mid + 0.1 < T1:
            eyes(mid, mid + 0.1, EYE_SHUT, PALE)
        eyes(max(A, T1 - 0.12), T1, EYE_SHUT, PALE)
    _late(L, late)


def V_queen(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        p = F(span[0]) / 16
        s = p * 1.3
        cx, cy = _spot(L, c, span, 9 * s, 10 * s, 'left')
        T0, T1 = L.t_in, _line_end(L)
        put(L, c, FRONT, T0, T1, bitmap(QUEEN, cx, cy, s), WHITE, glow=5, extra=f"\\fad(150,{ms(min(0.25, T1 - T0))})")
        for g in span:
            for j, (a, b) in enumerate(steps(g.a, g.a + 0.24, 3)):
                dy = (2, 3, 1)[j] * p
                put(L, c, FRONT, a, b, bitmap(QUEEN, cx, cy - dy, s), WHITE, glow=9)
                put(L, c, BACK, a, b, rect(cx - 6 * s, cy + 5.5 * s, cx + 6 * s, cy + 6.5 * s), MAG, a=0x20 + 0x30 * j)
    _late(L, late)


def V_hands(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        gl = _real(L.glyphs)
        x0, x1 = _edges(L)
        cy = sum(g.y for g in gl) / len(gl)
        p = F(gl[0]) / 16
        s = p * 1.2
        box = P.get('box') or (0, 0, 1920, 1080)
        xl = max(box[0] + 34, x0 - 6 * s)
        xr = min(box[2] - 34, x1 + 6 * s)
        T0, T1 = L.t_in, _line_end(L)
        B = span[-1].a
        put(L, c, FRONT, T0, T1, bitmap(HAND, xl, cy + 2 * s, s) + bitmap([r[::-1] for r in HAND], xr, cy + 2 * s, s), PALE,
            glow=4, extra=f"\\fad(150,{ms(min(0.25, T1 - T0))})")
        ty = cy + 9.5 * p
        t = T0
        while t < T1 - 1e-6:                                   # the thread, slack until the last note, then taut
            b = min(t + 0.12, T1)
            k = max(0.0, min(1.0, (B - t) / 0.6))
            d = ''
            x = xl + 3 * s
            while x < xr - 3 * s:
                y = ty + round(k * 2 * math.sin((x - xl) / 45 + 6 * t)) * p
                d += sq(x, y, p * 0.9)
                x += p
            put(L, c, BACK, t, b, d, RED, a=0x10, glow=3, gcol=RED)
            t = b
        mx = (xl + xr) / 2
        if B < T1:
            for j, (a, b) in enumerate(steps(B, min(T1, B + 0.45), 3)):
                put(L, c, FRONT, a, b, bitmap(HEARTF, mx, ty - 1 * p - j * p, p * (1.0 + 0.2 * j)), RED, a=0x30 * j, glow=6,
                    gcol=RED)
    _late(L, late)


def V_console(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        T0, T1 = L.t_in, _line_end(L)
        A = span[0].a
        X0, X1 = x0 - 4 * p, x1 + 4 * p
        Y0, Y1 = cy + P['rb_dy'] - P['rb_fs'] * 0.5 - 3 * p, cy + 9.5 * p
        body = (rect(X0 - 11 * p, Y0 - 2 * p, X1 + 11 * p, Y0 - p) + rect(X0 - 11 * p, Y1 + p, X1 + 11 * p, Y1 + 2 * p) +
                rect(X0 - 12 * p, Y0 - p, X0 - 11 * p, Y1 + p) + rect(X1 + 11 * p, Y0 - p, X1 + 12 * p, Y1 + p))
        screen = rect(X0, Y0, X1, Y0 + 0.6 * p) + rect(X0, Y1 - 0.6 * p, X1, Y1) + rect(X0, Y0, X0 + 0.6 * p, Y1) + \
            rect(X1 - 0.6 * p, Y0, X1, Y1)
        put(L, c, BACK, T0, T1, body, PALE, a=0x20, glow=4, extra=f"\\fad(120,{ms(min(0.25, T1 - T0))})")
        put(L, c, BACK, T0, T1, screen, MAG, a=0x10, extra=f"\\fad(120,{ms(min(0.25, T1 - T0))})")
        dx, by = X0 - 6 * p, (Y0 + Y1) / 2
        put(L, c, FRONT, T0, T1, bitmap(DPAD, dx, by, p * 1.2), PALE, glow=3, extra=f"\\fad(120,{ms(min(0.25, T1 - T0))})")
        bx = X1 + 6 * p
        btn = sq(bx + 2 * p, by - 1.5 * p, 2.4 * p) + sq(bx - 2 * p, by + 1.5 * p, 2.4 * p)
        put(L, c, FRONT, T0, T1, btn, PALE, glow=3, extra=f"\\fad(120,{ms(min(0.25, T1 - T0))})")
        for j, (a, b) in enumerate(steps(max(T0, A - 0.12), A + 0.12, 3)):           # the screen powers on
            put(L, c, BACK, a, b, rect(X0, Y0, X1, Y1), WHITE, a=0x80 + 0x28 * j)
        for g in span:                                                             # A goes down on each glyph
            put(L, c, FRONT, g.a, g.a + 0.12, sq(bx + 2 * p, by - 1.0 * p, 2.0 * p), WHITE, glow=8)
    _late(L, late)


# ================================================================ PV art lettering
def V_label(c):
    L, span, P = c.line, _real(c.span), c.P
    inv = '反' in c.args
    col = WHITE if inv else (INK if '黒' in c.args else MAG)

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        A, T1 = span[0].a, _line_end(L)
        t0 = max(L.t_in, A - 0.2)
        X0, X1, Y0, Y1 = x0 - 2 * p, x1 + 2 * p, cy - 8.5 * p, cy + 8.5 * p
        for j, (a, b) in enumerate(steps(t0, A, 4)):
            put(L, c, BACK, a, b, rect(X0, Y0, X0 + (X1 - X0) * (j + 1) / 4, Y1), col, a=0x08)
        tb = max(A, T1 - 0.16)
        put(L, c, BACK, A, tb, rect(X0, Y0, X1, Y1), col, a=0x08, glow=6 if col != INK else 0)
        put(L, c, BACK, A, tb, rect(X0 - p, Y1 + p, X0 + 6 * p, Y1 + 2 * p), WHITE if col == INK else col, a=0x10)
        for j, (a, b) in enumerate(steps(tb, T1, 2)):
            put(L, c, BACK, a, b, rect(X0 + (X1 - X0) * (j + 1) / 3, Y0, X1, Y1), col, a=0x08)
        if inv:
            for g in span:
                q, keys, at = _grid(g, P)
                put(L, c, FRONT, A, tb, _path(keys, at, q), INK)
    _late(L, late)


def V_layers(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            for k, (off, col, a) in enumerate(((1.5, PINK, 0x20), (3.0, SKY, 0x40))):
                t = g.a + 0.08 * k
                if t >= T1:
                    continue
                d = ''.join(sq(at(i, j)[0] + off * p, at(i, j)[1] + off * p, p) for i, j in keys)
                put(L, c, BACK, t, T1, d, col, a=a, extra=f"\\fad(0,{ms(min(0.2, T1 - t))})")
    _late(L, late)


def V_slices(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        p = F(g) / 16
        add(g, (g.a, {}), (g.a + 0.04, dict(dx=2 * p)), (g.a + 0.08, dict(dx=-2 * p)), (g.a + 0.12, {}))

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            j0, j1 = _rows(keys)
            h = (j1 - j0 + 1) / 3
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.3, 4)):
                amp = (3, -2, 1, 0)[k]
                for q in range(3):
                    sel = {(i, j) for i, j in keys if q * h <= j - j0 < (q + 1) * h}
                    off = amp * p * (1 if q % 2 else -1)
                    d = ''.join(sq(at(i, j)[0] + off, at(i, j)[1], p) for i, j in sel)
                    put(L, c, FRONT, a, b, d, SKY if q % 2 else PINK, a=0x30)
            if g.a + 0.3 < T1:
                d = ''.join(sq(at(i, j)[0] - p, at(i, j)[1], p) for i, j in keys)
                put(L, c, BACK, g.a + 0.3, T1, d, SKY, a=0x50)
    _late(L, late)


def V_streak(c):
    L, span, P = c.line, _real(c.span), c.P
    rr = random.Random(L.idx * 7 + 1)

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            left = {}
            for i, j in keys:
                left[j] = min(left.get(j, 99), i)
            lens = {j: rr.uniform(3, 10) for j in left}
            for k, (a, b) in enumerate(steps(g.a - 0.05, g.a + 0.35, 4)):
                d = ''
                for j, i in left.items():
                    x, y = at(i, j)
                    ln = lens[j] * p * (1 - k / 4)
                    d += rect(x - p / 2 - ln, y - p * 0.3, x - p / 2, y + p * 0.3)
                put(L, c, BACK, a, b, d, PINK if k else WHITE, a=0x20 + 0x18 * k, glow=2)
            if g.a + 0.35 < T1:
                d = ''.join(rect(at(i, j)[0] - p / 2 - 1.5 * p, at(i, j)[1] - p * 0.2, at(i, j)[0] - p / 2, at(i, j)[1] + p * 0.2)
                            for j, i in left.items() if j % 2 == 0)
                put(L, c, BACK, g.a + 0.35, T1, d, PINK, a=0x50)
    _late(L, late)


def V_giant(c):
    L, span, P = c.line, _real(c.span), c.P
    A = span[0].a
    for g in span:
        add(g, (A, {}), (A + 0.06, dict(sx=0.18, sy=0.18)), (A + 0.35, {}))

    def late():
        x0, x1, cy, fs = _span_box(span)
        sx = (x0 + x1) / 2
        T1 = _line_end(L)
        for k, (a, b) in enumerate(steps(A, A + 0.24, 3)):
            z = (1.4, 1.75, 2.0)[k]
            d = ''
            for g in span:
                p, keys, at = _grid(g, P)
                d += ''.join(sq(sx + (at(i, j)[0] - sx) * z, cy + (at(i, j)[1] - cy) * z, p * z * 0.45) for i, j in keys)
            put(L, c, BACK, a, b if k < 2 else T1, d, MAG, a=0x58 if k < 2 else 0x88,
                extra=f"\\fad(0,{ms(min(0.25, T1 - a))})" if k == 2 else '')
    _late(L, late)


def V_marquee(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            i0 = min(i for i, _ in keys)
            i1 = max(i for i, _ in keys)
            n = 5
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.25, n)):
                lim = i0 + (i1 - i0 + 1) * (k + 1) / n
                d = ''.join(sq(*at(i, j), p * 0.62) for i, j in keys if i < lim)
                put(L, c, FRONT, a, b if k < n - 1 else T1, d, WHITE, glow=4, gcol=PINK,
                    extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if k == n - 1 else '')
                put(L, c, FRONT, a, b, ''.join(sq(*at(i, j), p) for i, j in keys if lim - 1 <= i < lim), PINK, glow=6)
    _late(L, late)


def V_hollow(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        for g in span:
            p, keys, at = _grid(g, P)
            j0, j1 = _rows(keys)
            t0 = L.t_in
            if g.a > t0:
                put(L, c, FRONT, t0, g.a, _path(keys, at, p * 0.62), INK, a=0x10)
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.24, 4)):      # fills from the bottom up
                lim = j1 - (j1 - j0 + 1) * (k + 1) / 4
                put(L, c, FRONT, a, b, _path({(i, j) for i, j in keys if j <= lim}, at, p * 0.62), INK, a=0x10)
                put(L, c, FRONT, a, b, _path({(i, j) for i, j in keys if lim < j <= lim + 2}, at, p), WHITE, glow=5)
    _late(L, late)


def V_underline(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        A, T1 = span[0].a, _line_end(L)
        y0, y1 = cy + 8.6 * p, cy + 10 * p
        X0, X1 = x0 - 2 * p, x1 + 2 * p
        for k, (a, b) in enumerate(steps(max(L.t_in, A - 0.1), A + 0.2, 5)):
            xe = X0 + (X1 - X0) * (k + 1) / 5
            put(L, c, FRONT, a, b if k < 4 else T1, rect(X0, y0, xe, y1), WHITE, glow=5,
                extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if k == 4 else '')
        t = A + 0.2
        if t < T1:
            caps = sq(X0 - p, (y0 + y1) / 2, 2.4 * p) + sq(X1 + p, (y0 + y1) / 2, 2.4 * p)
            ticks = ''.join(rect(x, y1, x + p * 0.6, y1 + p) for x in [X0 + q * 4 * p for q in range(int((X1 - X0) / (4 * p)) + 1)])
            put(L, c, FRONT, t, T1, caps, MAG, glow=4, extra=f"\\fad(0,{ms(min(0.2, T1 - t))})")
            put(L, c, BACK, t, T1, ticks, PINK, a=0x30, extra=f"\\fad(0,{ms(min(0.2, T1 - t))})")
    _late(L, late)


def V_outline(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            d = _path(_ring(keys, 2), at, p * 0.8)
            put(L, c, FRONT, g.a, g.a + 0.1, d, WHITE, glow=6)
            t, k = g.a + 0.1, 0
            while t < T1 - 1e-6:
                b = min(t + 0.25, T1)
                put(L, c, FRONT, t, b, d, PINK if k % 2 else SKY, a=0x20 + 0x30 * (k % 2), glow=4)
                t, k = b, k + 1
    _late(L, late)


def V_halftone(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            sh = {(i + 2, j + 2) for i, j in keys} - keys
            d = _path({(i, j) for i, j in sh if (i + j) % 2 == 0}, at, p * 0.8)
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.12, 2)):
                put(L, c, BACK, a, b if k else T1, d if k else _path(sh, at, p * 0.5), MAG, a=0x10,
                    extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if not k else '')
    _late(L, late)


def V_tiles(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for q, g in enumerate(span):
            fs = F(g)
            p = fs / 16
            h = 8.5 * p
            col = MAG if (q + L.idx) % 2 else INK
            put(L, c, BACK, L.t_in, g.a, rect(g.x - g.w / 2 - p, g.y - h, g.x + g.w / 2 + p, g.y + h), PALE, a=0xB0)
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.18, 3)):          # the square turns over
                f = (0.15, 0.55, 1.0)[k]
                put(L, c, BACK, a, b if k < 2 else T1, rect(g.x - g.w / 2 - p, g.y - h * f, g.x + g.w / 2 + p, g.y + h * f), col,
                    a=0x20, glow=0 if col == INK else 4, extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if k == 2 else '')
    _late(L, late)


def V_extrude(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        shades = [MAG, (170, 14, 92), (110, 8, 60)]
        for g in span:
            p, keys, at = _grid(g, P)
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.18, 3)):
                for depth in range(k + 1):
                    sh = {(i + depth + 1, j + depth + 1) for i, j in keys} - keys
                    put(L, c, BACK, a, b if k < 2 else T1, _path(sh, at, p), shades[depth],
                        extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if k == 2 else '')
    _late(L, late)


def V_twotone(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            j0, j1 = _rows(keys)
            mid = (j0 + j1) / 2
            low = {(i, j) for i, j in keys if j > mid}
            put(L, c, FRONT, g.a, g.a + 0.08, rect(g.x - g.w / 2, g.y + (mid + 0.5) * p - p * 0.4, g.x + g.w / 2,
                                                  g.y + (mid + 0.5) * p + p * 0.4), WHITE, glow=5)
            put(L, c, FRONT, g.a + 0.08, T1, _path(low, at, p), PINK, extra=f"\\fad(0,{ms(min(0.2, max(0.01, T1 - g.a - 0.08)))})")
    _late(L, late)


def V_raster(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            j0, j1 = _rows(keys)
            put(L, c, FRONT, L.t_in, T1, _path({(i, j) for i, j in keys if j % 2}, at, p), INK, a=0x70,
                extra=f"\\fad(0,{ms(min(0.2, T1 - L.t_in))})")
            n = 5
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.25, n)):
                lo = j0 + (j1 - j0 + 1) * k / n
                put(L, c, FRONT, a, b, _path({(i, j) for i, j in keys if lo <= j < lo + (j1 - j0 + 1) / n + 1}, at, p), WHITE, glow=6)
    _late(L, late)


# ================================================================ 十の盟約 (MV 0:31.1-0:33.6)
# The MV's covenant card: the ten lines of text sit inside a pair of thin pink corner brackets, 「 top-left and 」
# bottom-right. The brackets close in diagonally on the middle, cropping the text as they go, meet as a small 「」, and
# open out again sideways as a thin 「 」 pair that widens and goes. 用户 2026-12-02 21:57: "根本就没有从中间展开又收起来
# 的特效 ... 去学一学 MV 里面《十条盟约》到底怎么做的" / "这个书名号根本就不是原文 MV 的同款".
OATH = (255, 196, 228)
ARM, TH = 30, 3


def _corner(kind, arm=ARM, th=TH):
    """「 drawn about its corner (arms right and down), 」 about its corner (arms left and up)."""
    if kind == 'L':
        return rect(0, 0, arm, th) + rect(0, 0, th, arm)
    return rect(-arm, -th, 0, 0) + rect(-th, -arm, 0, 0)


def _brackets(L, c, keys, layer=FRONT, pad=6, arm=ARM):
    """the two corners riding a rect timeline keys = [(t, (x0, y0, x1, y1))]: one moving event per stretch."""
    for (ta, ra), (tb, rb) in zip(keys, keys[1:]):
        if tb - ta < 0.005:
            continue
        for kind, ia, ja in (('L', 0, 1), ('R', 2, 3)):
            sg = -1 if kind == 'L' else 1
            x0, y0 = ra[ia] + sg * pad, ra[ja] + sg * pad
            x1, y1 = rb[ia] + sg * pad, rb[ja] + sg * pad
            e0 = len(L.fx)
            mv(L, c, layer, ta, tb, _corner(kind, arm), OATH, x0, y0, x1, y1, glow=4)
            for e in L.fx[e0:]:
                e['_nowin'] = True
                e['tx'] = re.sub(r'\\clip\([^)]*\)', '', e['tx'])          # the corners stand on the window's edge
                e['tx'] = e['tx'].replace(f"\\move({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f})",
                                          f"\\move({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f},0,{ms(tb - ta)})")


def _lerp(r0, r1, u):
    return tuple(a + (b - a) * u for a, b in zip(r0, r1))


def _at(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, ra), (tb, rb) in zip(keys, keys[1:]):
        if t <= tb:
            return _lerp(ra, rb, (t - ta) / max(1e-6, tb - ta))
    return keys[-1][1]


def _clip_events(keys, keys_cn=None):
    """wrap a line's events so the words (glyphs, ruby, translation) are cropped by the window as it opens and closes;
    an event gets its rect at its own start, then one \\t per stretch of the timeline it spans. Effects (style FX) are
    not cropped, only kept inside the window's life, so no hard crop edge runs through them (用户 2026-12-02 23:25:
    "收缩边界以及特效的边界也比较明显 ... 外圈的特效或许可以不用关掉"). A karaoke wipe has its own moving clip: it stays
    as it is while it wipes, and what is left of it after that is cropped like the rest."""
    import re
    t_open, t_shut = keys[0][0], keys[-1][0]

    def cl(r):
        return f"\\clip({r[0]:.0f},{r[1]:.0f},{r[2]:.0f},{r[3]:.0f})"

    def crop(e, kk):
        s, f = e['s'], e['e']
        tx = e['tx']
        tags = cl(_at(kk, s))
        for (ta, _), (tb, _) in zip(kk, kk[1:]):
            if tb <= s or ta >= f or tb - ta < 0.005:
                continue
            t1, t2 = max(ta, s) - s, min(tb, f) - s
            tags += f"\\t({ms(t1)},{ms(t2)},{cl(_at(kk, min(tb, f)))})"
        tx = re.sub(r'\\clip\([^)]*\)', '', tx)
        return dict(e, tx='{' + tags + tx[1:])

    def wrap(events):
        out = []
        for e in events:
            tx = e['tx']
            if e.get('_nowin') or not tx.startswith('{'):
                out.append(e)
                continue
            if e.get('st') == 'FX':
                if e['e'] <= t_open or e['s'] >= t_shut + 0.1:
                    continue
                out.append(dict(e, s=max(e['s'], t_open), e=min(e['e'], t_shut + 0.1)) if e['s'] < t_open else e)
                continue
            kk = keys_cn if keys_cn and e.get('st') == 'CN' else keys
            if '\\iclip' in tx or re.search(r'\\t\([^)]*\\clip', tx):
                ends = [int(m.group(1)) for m in re.finditer(r'\\t\(-?\d+,(\d+)[^)]*\\clip', tx)]
                tw = e['s'] + (max(ends) / 1000 if ends else 0)       # the wipe is done here
                if '\\iclip' in tx or tw >= e['e'] - 0.01:
                    if e['s'] >= keys[-1][0] - 0.02:
                        continue
                    out.append(dict(e, e=min(e['e'], keys[-1][0] - 0.02)))
                    continue
                cut = max(e['s'] + 0.01, min(tw, kk[-1][0] - 0.02))
                out.append(dict(e, e=cut))
                rest = re.sub(r'\\t\([^()]*\\clip\([^)]*\)\)', '', tx)
                rest = re.sub(r'\\t\([^()]*\)', '', rest) if False else rest
                out.append(crop(dict(e, s=cut, tx=rest), kk))
                continue
            out.append(crop(e, kk))
        return out
    return wrap


OPEN_D, CLOSE_D, HOLD_D, READY = 0.5, 0.5, 0.25, 0.2       # MV 十の盟約 card, 10 fps: opens ~0.5 s, folds ~1.2 s
SHUT_S, GAP_S, OPEN_S = 0.2, 0.03, 0.24                     # the swap inside the brackets where lines run on


def _oath_plan(P):
    """how each line comes and goes through the 十の盟約 brackets. Where there is room (the last note + HOLD_D + the
    fold + the opening + READY fit before the next first note) the brackets fold into the middle after the line is
    sung, and open out of the middle for the next. Where the singing runs on, the brackets stay: the old words shut
    into a thin slit along the line, the brackets glide to the new line's ends, and the new words open out of the slit,
    done 0.05 s before the first note. Nothing is taken away while it is still being sung, except a last note held
    into the swap (用户 2026-12-02 23:26: "不应该一边去唱, 一边去收缩左边之前的那些歌词 ... 应该换一种结束的解决方案
    ... 不然的话会有一种很空的感觉")."""
    if '_oath' in P:
        return P['_oath']
    lines = P.get('_lines') or []
    fa = [min(g.a for g in _real(L.glyphs)) for L in lines]
    lb = [max(g.b for g in _real(L.glyphs)) for L in lines]
    plan = [dict(T0=0.0, o2=0.0, inn='mid', c1=0.0, c2=0.0, out='mid') for _ in lines]
    for k in range(len(lines)):
        p = plan[k]
        want = fa[k] - READY - OPEN_D
        if k == 0 or lb[k - 1] + HOLD_D + CLOSE_D <= want:
            p['T0'], p['o2'] = want, want + OPEN_D
            if k:
                plan[k - 1].update(c1=lb[k - 1] + HOLD_D, c2=lb[k - 1] + HOLD_D + CLOSE_D, out='mid')
            continue
        s0 = fa[k] - 0.05 - (SHUT_S + GAP_S + OPEN_S)
        plan[k - 1].update(c1=s0, c2=s0 + SHUT_S, out='swap')
        p.update(T0=s0 + SHUT_S + GAP_S, o2=fa[k] - 0.05, inn='swap', b0=s0)
    if lines:
        plan[-1].update(c1=lb[-1] + HOLD_D, c2=lb[-1] + HOLD_D + CLOSE_D, out='mid')
    P['_oath'] = {id(L): plan[k] for k, L in enumerate(lines)}
    P['_oath_prev'] = {id(L): (lines[k - 1] if k else None) for k, L in enumerate(lines)}
    return P['_oath']


def V_oath_window(c):
    """盟窗: the 十の盟約 brackets on the two ends of the line, 「 at its top left and 」 at its bottom right (用户
    2026-12-02 22:48: "书名号应该是在字的两边"). They open out of the middle as a small 「」 and slide to the line's
    ends; the words stay whole while they are sung; how a line leaves is _oath_plan's."""
    L, P = c.line, c.P
    p = _oath_plan(P).get(id(L))
    if not p:
        return
    T0, o2, c1, c2 = p['T0'], p['o2'], p['c1'], p['c2']
    for g in L.glyphs:                                         # the brackets take the line away, not the glyph exit
        g.t_out = max(g.t_out, c2 - 0.03)
        g.t_end = max(g.t_end, c2 + 0.02)
        g.t_in = max(g.t_in, T0)                               # and nothing of it is there before they open
    L.t_in = max(L.t_in, T0)
    L.t_end = max(L.t_end, c2 + 0.02)                         # the line is over when the brackets have met
    L.cn_t = (T0, c2 - 0.03, c2 + 0.02)

    def late():
        gl = _real(L.glyphs)
        x0, x1 = _edges(L)
        cy = sum(g.y for g in gl) / len(gl)
        fs = P['jp_fs']
        box = P.get('box') or (0, 0, 1920, 1080)
        mx = (x0 + x1) / 2
        L0, R0 = x0 - 20, x1 + 20                                  # the brackets: on the line's ends
        top, bot = cy - fs * 0.5 - 2, cy + fs * 0.5 + 2
        L.oath_ends = (L0, top, R0, bot)
        cn = getattr(L, 'cn', '') or ''
        cw = max((R0 - L0) / 2 + 90, P['cn_fs'] * len(cn) * 0.52 + 20)
        Y0 = max(box[1] + 8, cy + P['rb_dy'] - P['rb_fs'] * 0.6 - 52)
        Y1 = min(box[3] - 10, cy + P.get('cn_dy', 76) + P['cn_fs'] * 0.62 + 6)
        wide = (mx - cw, Y0, mx + cw, Y1)
        ends = (L0, top, R0, bot)
        mid = (mx, top, mx, bot)

        def span(u):                                               # brackets u of the way open from the middle
            return (mx - (mx - L0) * u, top, mx + (R0 - mx) * u, bot)

        ease = ((0, 0), (1 / 3, 0.55), (2 / 3, 0.86), (1, 1))    # out fast, settle slow (the MV's corners glide)
        kb, kw = [], []
        if p['inn'] == 'mid':
            for f, u in ease:
                t = T0 + (o2 - T0) * f
                kb.append((t, span(u)))
                kw.append((t, (span(u)[0], Y0, span(u)[2], Y1)))
            kw.append((o2 + 0.03, wide))
        else:                                                      # out of the slit the last line shut into
            prev = P['_oath_prev'].get(id(L))
            start = getattr(prev, 'oath_ends', None) or ends
            b0 = p['b0']
            for f, u in ease:
                kb.append((b0 + (o2 - b0) * f, _lerp(start, ends, u)))
            for f, u in ease:
                t = T0 + (o2 - T0) * f
                kw.append((t, (mx - cw, cy - (cy - Y0) * u - (1 if u else 0), mx + cw, cy + (Y1 - cy) * u + (1 if u else 0))))
        kb.append((c1, ends))
        kw.append((c1, wide))
        if p['out'] == 'mid':                                      # fold into the middle, the words cropped from the ends
            for f, u in ((1 / 3, 0.45), (2 / 3, 0.15), (1, 0)):
                t = c1 + (c2 - c1) * f
                kb.append((t, span(u)))
                kw.append((t, (span(u)[0], Y0, span(u)[2], Y1)))
            meet = mx
        else:                                                      # shut into a slit; the next line's brackets take over
            for f, u in ((1 / 3, 0.7), (2 / 3, 0.3), (1, 0)):
                t = c1 + (c2 - c1) * f
                kw.append((t, (mx - cw, cy - (cy - Y0) * u - (1 if u else 0), mx + cw, cy + (Y1 - cy) * u + (1 if u else 0))))
            meet = None
        kb = sorted(kb, key=lambda k: k[0])
        L.window = _clip_events(kw)
        _brackets(L, c, kb, pad=0, arm=max(14, fs * 0.38))
        marks = ([(T0, mx)] if p['inn'] == 'mid' else []) + ([(c2, meet)] if meet is not None else [])
        for t, xm in marks:                                         # where they meet: a small < > for a moment
            for sg in (-1, 1):
                d = (f"m 0 0 l {6 * sg} -7 {8.5 * sg} -7 {2.5 * sg} 0 {8.5 * sg} 7 {6 * sg} 7")
                e0 = len(L.fx)
                x = xm + 2 * sg
                mv(L, c, FRONT, t - 0.04, t + 0.12, d, OATH, x, cy, x, cy, glow=4)
                for e in L.fx[e0:]:
                    e['_nowin'] = True
                    e['tx'] = re.sub(r'\\clip\([^)]*\)', '', e['tx'])
    _late(L, late)


def V_oath_hug(c):
    """盟括: the covenant brackets on one word: they come in from wide, close tight round it (a hug), and at the end
    run into its middle and go."""
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, fs = _span_box(span)
        p = fs / 16
        tight = (x0 - 2 * p, cy - 9 * p, x1 + 2 * p, cy + 9 * p)
        wide = (x0 - 18 * p, cy - 14 * p, x1 + 18 * p, cy + 14 * p)
        mx = (x0 + x1) / 2
        A = span[0].a
        T1 = _line_end(L)
        t0 = max(L.t_in, A - 0.25)
        hold = max(A + 0.12, T1 - 0.3)
        keys = [(t0, wide), (A + 0.1, tight), (hold, tight), (T1, (mx - 4, cy - 4, mx + 4, cy + 4))]
        _brackets(L, c, keys)
        for g in span:                                                    # each sung glyph squeezes them a pixel
            put(L, c, BACK, g.a, g.a + 0.1, rect(tight[0], tight[1], tight[2], tight[3]), OATH, a=0xC8)
    _late(L, late)


ART = {'标签': V_label, '叠影': V_layers, '切片': V_slices, '拉丝': V_streak, '巨字': V_giant, '点阵': V_marquee,
       '镂空': V_hollow, '下划': V_underline, '描边': V_outline, '网点': V_halftone, '框字': V_tiles, '立体': V_extrude,
       '双色': V_twotone, '光栅': V_raster}


def V_art(c):
    """艺·<style>[·arg]: PV art lettering on the span, see the module doc."""
    for k, fn in ART.items():
        if k in c.args:
            return fn(c)
    raise ValueError(f"艺 needs a style: {'/'.join(ART)}")


NGNL8_VERBS = {'变色': V_shiro_color, '白发': V_hair, '红瞳': V_eyes, '白后': V_queen, '牵手': V_hands, '掌机': V_console,
               '艺': V_art, '盟窗': V_oath_window, '盟括': V_oath_hug}


from kfx_verbs_ngnl9 import NGNL9_VERBS  # noqa: E402  (v11 second-half looks; they borrow this module's helpers)
NGNL8_VERBS.update(NGNL9_VERBS)
from kfx_verbs_ngnl10 import NGNL10_VERBS  # noqa: E402  (v12 per-glyph forms and the 金缘 section layer)
NGNL8_VERBS.update(NGNL10_VERBS)
