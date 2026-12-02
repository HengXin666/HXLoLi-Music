"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v7 (2026-12-02), song-agnostic, default off.

用户 2026-12-02 19:51: "字体不统一 ... 别人做的是类似于像素方块风格的字体, 应该是在 OP 里面出过" / "字体风格包括阴影, 描边,
炫光等效果, 好像都不像" / "不要去复用我们之前其他歌曲的某些特效" / "特效要有原创性, 并且要能让人知道你想表达什么".
The OP's title card (ノーゲーム・ノーライフ, p96 0:12 and 1:28) is pixel blocks: white blocks in a thin magenta rim with a
magenta bloom, a power button, a chess king. So every verb here is made of the same pixels the words are made of
(the song's JP face is a 12 px pixel face, so a glyph IS a grid of cells, cells() gives them on screen), and says
one thing from the game Disboard is: a screen that boots, a text window, a cursor, a heart container, a save slot.

Each verb is meant for one or two lines of a song (用户 02:13: 同一特效最多两次). What each one says:
    开机      the line boots: the OP's power button draws itself beside the line, every glyph comes on as a CRT line
              that opens to full height; the button pulses on each sung glyph.
    光标      a block cursor: the sung glyph stands in an inverse block (the selection), the cursor blinks after the
              last sung glyph while the line waits.
    对话框    an RPG text window opens round the line (stepped, from the middle out), its ▼ prompt blinks after the
              last sung glyph - and nothing else is said; it closes stepped.
    像素坠    the glyphs are falling: on each sung glyph a handful of its own pixels come loose and drop away.
    像素泪    tears: pixel drops form at the bottom of the span, fall and splash into four pixels on the baseline.
    雪花屏    a dead channel: the span's own pixels flicker as static until each is sung, when its picture locks.
    表情·平/笑 a pixel face next to the span; ·平 keeps a flat mouth (can't smile), ·笑 turns into a smile on the
              span's last note with a burst.
    双人      1P / 2P: two pixel pointers come from the two ends of the line and meet on the span's first note.
    夜空      pixel stars come out round the line, one over each sung glyph brightens.
    报错      on each sung glyph an error ✕ stamps over it and the glyph jumps a whole cell; the line tears once.
    推门      a pixel double door shuts behind the span, opens stepped on its first note; light floods behind.
    重生·散/聚 game over / respawn: ·散 = each glyph bursts into its pixels a beat after it is sung and is gone;
              ·聚 = the glyphs are loose pixels from the start and snap together on their notes.
    心格      an empty pixel heart container beside the span fills row by row as the span is sung, then beats.
    断格      broken signal: rows of the span's pixels drop out and come back, whole while a glyph is sung.
    连线      the words are tied: a pixel chain grows from glyph to glyph under the line as each is sung.
    读取      a loading bar: a segment behind each glyph fills when it is sung, the bar flashes when full.
    存档      a save slot: a pixel floppy beside the span writes while the span is sung and gets a tick.
    选项      a menu: a ▶ pointer hops from glyph to glyph as they are sung (underlining the choice).
    宝箱      a treasure chest under the span opens on its last note, a column of light rises.
    双括      the show's 『　』 (Blank) as two big pixel brackets that close in on the span step by step,
              squeezing the words together.
    像素光    light: on each sung glyph eight pixel rays step outward from it and fade.
    升星      stars stack above the span, one more per sung glyph, each higher (getting closer).
    结界      a pixel barrier builds cell by cell round the line and seals on the span's last note.
    重叠      two ghost copies of the span (left and right) slide onto the words on their notes and become one.
    解锁      a pixel chain locks the span; on its first note the padlock springs open and the chain falls apart.
    补格      the span's glyphs are missing pixels; the holes fill one by one as the span is sung.
    支柱      pixel blocks stack under each sung glyph and hold it up a cell.
"""
import math
import os
import random
from kfx_core import ev, bgr, mix
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip

MAG = (232, 21, 125)          # the OP title card's rim and bloom
PINK = (255, 120, 190)
PALE = (255, 232, 246)
WHITE = (255, 255, 255)
INK = (34, 6, 30)
FRONT, BACK = 8, 0
_CELLS = {}


# ---------------------------------------------------------------- pixels
def cells(g, P):
    """the glyph's pixels on screen: (p, [(x, y)]) - p = one font pixel in screen px, (x, y) = each lit cell's centre.
    For a pixel face (Fusion Pixel 12px: em 12 px; Unifont: em 16 px); fs = winAscent + winDescent = 16 pixels."""
    from PIL import Image, ImageDraw, ImageFont
    from fontTools.ttLib import TTFont
    st = 'JP' if g.style in ('JP', 'RB') else g.style
    fn = P['fonts'][st][0]
    path = os.path.join(P['fontdir'], fn)
    key = (path, g.ch)
    if key not in _CELLS:
        t = TTFont(path)
        o = t['OS/2']
        upem = t['head'].unitsPerEm
        em = 16 if 'unifont' in fn.lower() else 12
        px = upem / em
        tall = round((o.usWinAscent + o.usWinDescent) / px)
        asc = round(o.usWinAscent / px)
        gn = t.getBestCmap().get(ord(g.ch[0]))
        adv = t['hmtx'][gn][0] / px if gn else 12
        im = Image.new('L', (int(adv) + 6, tall + 4))
        ImageDraw.Draw(im).text((0, 0), g.ch[0], font=ImageFont.truetype(path, em), fill=255)
        # PIL puts the font's ascender at y=0 (anchor 'la'); the box top is the win ascent
        top_off = asc - ImageFont.truetype(path, em).getmetrics()[0]
        pts = [(i, j + top_off) for j in range(im.size[1]) for i in range(im.size[0]) if im.getpixel((i, j)) > 127]
        _CELLS[key] = (adv, tall, pts)
    adv, tall, pts = _CELLS[key]
    p = F(g) / tall
    return p, [(g.x - adv * p / 2 + (i + 0.5) * p, g.y - tall * p / 2 + (j + 0.5) * p) for i, j in pts]


def F(g):
    """the glyph's font size (g.size is its ink size, 0.69 of it)."""
    return getattr(g, 'fs', None) or g.size / 0.69


def sq(x, y, s):
    h = s / 2
    return f"m {x - h:.1f} {y - h:.1f} l {x + h:.1f} {y - h:.1f} {x + h:.1f} {y + h:.1f} {x - h:.1f} {y + h:.1f} "


def rect(x0, y0, x1, y1):
    return f"m {x0:.1f} {y0:.1f} l {x1:.1f} {y0:.1f} {x1:.1f} {y1:.1f} {x0:.1f} {y1:.1f} "


def bitmap(rows, cx, cy, s, ch='#'):
    """a pixel-art picture (list of strings) centred on (cx, cy), cell size s: one path of its cells marked ch."""
    h, w = len(rows), max(len(r) for r in rows)
    d = ''
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == ch:
                d += sq(cx + (i - (w - 1) / 2) * s, cy + (j - (h - 1) / 2) * s, s * 0.92)
    return d


def put(L, c, layer, t0, t1, d, col, a=0, extra='', glow=0, gcol=MAG, ga=0x40):
    """one drawn path; glow > 0 adds a bloom of gcol behind it (the title card's)."""
    if not d or t1 <= t0:
        return
    cl = _clip(c)
    if glow:
        L.fx.append(ev(layer, t0, t1, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord{glow}\\blur{glow}\\1c{bgr(gcol)}\\3c{bgr(gcol)}"
                       f"\\1a&H{max(a, ga):02X}&\\3a&H{max(a, ga):02X}&{extra}{cl}\\p1", d + "{\\p0}"))
    L.fx.append(ev(layer, t0, t1, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0\\1c{bgr(col)}\\1a&H{a:02X}&{extra}{cl}\\p1",
                   d + "{\\p0}"))


def mv(L, c, layer, t0, t1, d, col, x0, y0, x1, y1, a=0, extra='', glow=0):
    """a path drawn about (0,0) moved from (x0,y0) to (x1,y1)."""
    if t1 <= t0:
        return
    cl = _clip(c)
    if glow:
        L.fx.append(ev(layer, t0, t1, 'FX', c.name, f"\\an7\\move({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f})\\shad0\\bord{glow}"
                       f"\\blur{glow}\\1c{bgr(MAG)}\\3c{bgr(MAG)}\\1a&H40&\\3a&H40&{extra}{cl}\\p1", d + "{\\p0}"))
    L.fx.append(ev(layer, t0, t1, 'FX', c.name, f"\\an7\\move({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f})\\shad0\\bord0\\blur0"
                   f"\\1c{bgr(col)}\\1a&H{a:02X}&{extra}{cl}\\p1", d + "{\\p0}"))


def steps(t0, t1, n):
    """n equal steps from t0 to t1 (the pixel look moves in steps, not glides)."""
    return [(t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n) for k in range(n)]


def hide(g, t0, t1):
    """the glyph is not drawn from t0 to t1 (its pixels are)."""
    add(g, (t0 - 0.001, {}), (t0, dict(am=-1)), (t1 - 0.001, dict(am=-1)), (t1, {}))


def _span_box(span):
    x0 = min(g.x - g.w / 2 for g in span)
    x1 = max(g.x + g.w / 2 for g in span)
    cy = sum(g.y for g in span) / len(span)
    return x0, x1, cy, max(F(g) for g in span)


def _edges(L):
    gl = _real(L.glyphs)
    return min(g.x - g.w / 2 for g in gl), max(g.x + g.w / 2 for g in gl)


def _spot(L, c, span, w, h, prefer='right'):
    """where an icon w x h goes: beside the line (prefer side first) when the kept area has room, else above the span."""
    box = c.P.get('box') or (0, 0, 1920, 1080)
    lo, hi = box[0] + 28, box[2] - 28
    x0, x1 = _edges(L)
    gl = _real(L.glyphs)
    cy = sum(g.y for g in gl) / len(gl)
    sides = [('right', x1 + 10 + w / 2), ('left', x0 - 10 - w / 2)]
    if prefer == 'left':
        sides.reverse()
    for _, x in sides:
        if lo <= x - w / 2 and x + w / 2 <= hi:
            return x, cy
    sx = (min(g.x for g in span) + max(g.x for g in span)) / 2
    top = cy - F(gl[0]) * 0.86
    return sx, max(box[1] + 44 + h / 2, top - h / 2)


def _line_end(L):
    return L.t_out - 0.02


def _nexta(span, k, L):
    return span[k + 1].a if k + 1 < len(span) else max(span[k].b, span[k].a + 0.25)


POWER = ["....#....", ".#..#..#.", "#...#...#", "#...#...#", "#.......#", "#.......#", ".#.....#.", "..#####.."]
HEART = [".##...##.", "#..#.#..#", "#...#...#", "#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#...."]
HEARTF = [".##...##.", "####.####", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."]
FACE = ["..#####..", ".#.....#.", "#.......#", "#.#...#.#", "#.......#", "#.......#", "#.#####.#", ".#.....#.", "..#####.."]
SMILE = ["..#####..", ".#.....#.", "#.......#", "#.#...#.#", "#.......#", "#.#...#.#", "#..###..#", ".#.....#.", "..#####.."]
CROSS = ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"]
STAR = ["..#..", "..#..", "##.##", "..#..", "..#.."]
STARB = ["...#...", "...#...", "..###..", "###.###", "..###..", "...#...", "...#..."]
PTR_R = ["#...", "##..", "###.", "####", "###.", "##..", "#..."]
PTR_L = ["...#", "..##", ".###", "####", ".###", "..##", "...#"]
TRI = ["#####", ".###.", "..#.."]
FLOPPY = ["#######.", "#.###.##", "#.###..#", "#......#", "#.####.#", "#.#..#.#", "#.####.#", "########"]
TICK = [".......#", "......##", "#....##.", "##..##..", ".####...", "..##...."]
CHEST = ["..######..", ".#......#.", "##########", "#....##..#", "#...#..#.#", "#....##..#", "##########"]
CHESTO = [".########.", "#........#", "..........", "..........", "##########", "#....##..#", "#...#..#.#", "#....##..#",
          "##########"]
LOCK = ["..###..", ".#...#.", ".#...#.", "#######", "##...##", "###.###", "###.###", "#######"]
LOCKO = ["..###..", ".#...#.", ".#.....", ".#.....", "#######", "##...##", "###.###", "###.###", "#######"]
BRL = ["#####", "#....", "#.###", "#.#..", "#.#..", "#.#..", "#.#..", "#.#..", "#.#..", "#.#..", "#.#..", "#.#.."]
BRR = ["..#.#", "..#.#", "..#.#", "..#.#", "..#.#", "..#.#", "..#.#", "..#.#", "..#.#", "###.#", "....#", "#####"]


def _flip(rows):
    return [r[::-1] for r in rows]


# ---------------------------------------------------------------- 开机
def V_boot(c):
    L, span, P = c.line, _real(c.span), c.P
    if not span:
        return
    for k, g in enumerate(span):                       # every glyph comes on as a CRT line that opens
        t0 = g.t_in + 0.05 * k
        add(g, (g.t_in, dict(sy=-0.94, sx=0.25)), (t0, dict(sy=-0.94, sx=0.25)), (t0 + 0.06, dict(sy=-0.55, sx=0.1)),
            (t0 + 0.12, dict(sy=0.08)), (t0 + 0.18, {}))

    def late():
        gl = _real(L.glyphs)
        x0 = min(g.x - g.w / 2 for g in gl)
        cy = sum(g.y for g in gl) / len(gl)
        p = F(gl[0]) / 16
        s = p * 1.5
        cx, cy = _spot(L, c, gl, 9 * s, 8 * s, 'left')
        t0, t1 = L.t_in, _line_end(L)
        ring = [(i, j) for j, r in enumerate(POWER) for i, ch in enumerate(r) if ch == '#']
        ring.sort(key=lambda q: math.atan2(q[1] - 4, q[0] - 4))
        n = len(ring)
        for k in range(n):                             # the button draws itself round
            i, j = ring[k]
            ta = t0 + 0.3 * k / n
            put(L, c, FRONT, ta, t1, sq(cx + (i - 4) * s, cy + (j - 3.5) * s, s * 0.92), WHITE, glow=4,
                extra=f"\\fad(0,{ms(min(0.25, t1 - ta))})")
        for g in span:                                 # and pulses on every sung glyph
            for a, b in steps(g.a, g.a + 0.24, 3):
                k = int((a - g.a) / 0.08)
                put(L, c, BACK, a, b, bitmap(POWER, cx, cy, s * (1.25 - 0.08 * k)), MAG, a=0x30 + 0x40 * k, glow=8)
    _late(L, late)


# ---------------------------------------------------------------- 光标
def V_cursor(c):
    L, span = c.line, _real(c.span)
    if not span:
        return

    def late():
        t1 = _line_end(L)
        for k, g in enumerate(span):
            p = F(g) / 16
            a, b = g.a, min(_nexta(span, k, L), t1)
            put(L, c, BACK, a, b, rect(g.x - g.w / 2 + p * 0.5, g.y - 6.5 * p, g.x + g.w / 2 - p * 0.5, g.y + 6.5 * p), MAG,
                a=0x18, glow=5)
        gl = _real(L.glyphs)
        g = span[-1]
        p = F(g) / 16
        x = g.x + g.w / 2 + p * 2.5
        if g is not gl[-1]:
            t1 = -1
        t = max(g.b, g.a + 0.25)
        on = True
        while t < t1 - 0.01:                            # blinks while the line waits
            if on:
                put(L, c, FRONT, t, min(t + 0.26, t1), rect(x, g.y - 6 * p, x + p * 2, g.y + 6 * p), WHITE, glow=4)
            on = not on
            t += 0.26
        t1 = _line_end(L)
        if span[0] is gl[0] and span[0].a > L.t_in + 0.1:     # before the first note it blinks where the typing starts
            g0 = span[0]
            x = g0.x - g0.w / 2 - p * 3
            t, on = L.t_in, True
            while t < g0.a - 0.01:
                if on:
                    put(L, c, FRONT, t, min(t + 0.26, g0.a), rect(x, g0.y - 6 * p, x + p * 2, g0.y + 6 * p), WHITE, glow=4)
                on = not on
                t += 0.26
    _late(L, late)


# ---------------------------------------------------------------- 对话框
def V_window(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        gl = _real(L.glyphs)
        p = F(gl[0]) / 16
        x0 = min(g.x - g.w / 2 for g in gl) - 4 * p
        x1 = max(g.x + g.w / 2 for g in gl) + 7 * p
        cy = sum(g.y for g in gl) / len(gl)
        y0, y1 = cy - F(gl[0]) * 1.02, cy + 9.2 * p
        t0, t1 = L.t_in, _line_end(L)
        mid = (x0 + x1) / 2
        def frame(f):
            ax0, ax1 = mid - (mid - x0) * f, mid + (x1 - mid) * f
            outer = rect(ax0, y0, ax1, y0 + p) + rect(ax0, y1 - p, ax1, y1) + rect(ax0, y0, ax0 + p, y1) + rect(ax1 - p, y0, ax1, y1)
            inner = (rect(ax0 + 2 * p, y0 + 2 * p, ax1 - 2 * p, y0 + 2.6 * p) + rect(ax0 + 2 * p, y1 - 2.6 * p, ax1 - 2 * p, y1 - 2 * p)
                     + rect(ax0 + 2 * p, y0 + 2 * p, ax0 + 2.6 * p, y1 - 2 * p) + rect(ax1 - 2.6 * p, y0 + 2 * p, ax1 - 2 * p, y1 - 2 * p))
            return outer, inner, rect(ax0 + p, y0 + p, ax1 - p, y1 - p)
        opening = steps(t0, t0 + 0.24, 4)
        closing = steps(t1 - 0.2, t1, 3)
        seq = [((k + 1) / 4, a, b) for k, (a, b) in enumerate(opening)]
        seq.append((1.0, opening[-1][1], closing[0][0]))
        seq += [(1 - (k + 1) / 4, a, b) for k, (a, b) in enumerate(closing)]
        for f, a, b in seq:
            o, i, fill = frame(max(0.05, f))
            put(L, c, BACK, a, b, fill, (40, 8, 46), a=0x60)
            put(L, c, FRONT, a, b, o, WHITE, glow=5)
            put(L, c, FRONT, a, b, i, PINK, a=0x20)
        last = span[-1] if span else gl[-1]
        t, on, k = max(last.b, last.a + 0.3), True, 0
        while t < t1 - 0.22:                            # the prompt waits for words that never come
            put(L, c, FRONT, t, min(t + 0.3, t1 - 0.2), bitmap(TRI, x1 - 3.8 * p, y1 - 4.2 * p + (p * 0.6 if k % 2 else 0), p * 0.8),
                WHITE, glow=3)
            t += 0.3
            k += 1
    _late(L, late)


# ---------------------------------------------------------------- 像素坠
def V_fall(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        add(g, (g.a, {}), (g.a + 0.1, dict(dy=6)), (g.a + 0.4, dict(dy=3)))

    def late():
        rr = random.Random(L.idx * 31 + 3)
        box = P.get('box') or (0, 0, 1920, 1080)
        for g in span:
            p, pts = cells(g, P)
            low = sorted(pts, key=lambda q: -q[1])[:max(4, len(pts) // 5)]
            for x, y in rr.sample(low, min(8, len(low))):
                t0 = g.a + rr.uniform(0.02, 0.25)
                fall = rr.uniform(40, 90)
                yb = min(box[3] - 50, y + fall)
                n = 5
                for k, (a, b) in enumerate(steps(t0, t0 + 0.5, n)):
                    yy = y + (yb - y) * ((k + 1) / n) ** 2
                    put(L, c, FRONT, a, b, sq(x, yy, p * 0.9), PALE if k < 3 else PINK, a=0x10 + 0x30 * k, glow=3)
    _late(L, late)


# ---------------------------------------------------------------- 像素泪
def V_tears(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        box = P.get('box') or (0, 0, 1920, 1080)
        t_end = _line_end(L)
        for k, g in enumerate(span):
            p = F(g) / 16
            base = g.y + 5.5 * p
            for q in range(2):
                x = g.x + (-1.5 + 3 * q) * p
                t0 = g.a + 0.12 + 0.22 * q
                if t0 > t_end - 0.4:
                    continue
                drop = sq(x, 0, p) + sq(x, p, p) + sq(x - p, 2 * p, p) + sq(x + p, 2 * p, p) + sq(x, 2 * p, p) + sq(x, 3 * p, p)
                y_a, y_b = g.y - 1 * p, min(box[3] - 60, base + 6 * p)
                for j, (a, b) in enumerate(steps(t0, t0 + 0.4, 5)):
                    yy = y_a + (y_b - y_a) * ((j + 1) / 5) ** 2
                    mv(L, c, FRONT, a, b, drop, (200, 220, 255), 0, yy, 0, yy, glow=3)
                ys = y_b + 3 * p
                for j, (a, b) in enumerate(steps(t0 + 0.4, t0 + 0.64, 3)):
                    sp = (j + 1) * p * 1.5
                    d = sq(x - sp, ys - p * (1 - j * 0.3), p) + sq(x + sp, ys - p * (1 - j * 0.3), p) + sq(x - sp * 2, ys, p) + sq(x + sp * 2, ys, p)
                    put(L, c, FRONT, a, b, d, (200, 220, 255), a=0x20 + 0x40 * j, glow=2)
    _late(L, late)


# ---------------------------------------------------------------- 雪花屏
def V_static(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        rr = random.Random(L.idx * 17 + 5)
        dt = 0.06
        for g in span:
            p, pts = cells(g, P)
            t, t1 = g.t_in, g.a
            while t < t1 - 1e-6:
                b = min(t + dt, t1)
                dark = ''.join(sq(x, y, p * 1.02) for x, y in pts if rr.random() < 0.45)
                lite = ''.join(sq(x + rr.choice((-1, 1)) * p * rr.randint(1, 3), y, p) for x, y in pts if rr.random() < 0.12)
                put(L, c, FRONT, t, b, dark, INK, a=0x18)
                put(L, c, FRONT, t, b, lite, (210, 200, 230), a=0x50)
                t = b
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.15, 3)):     # the picture locks: a white flash shrinking
                put(L, c, FRONT, a, b, ''.join(sq(x, y, p) for x, y in pts), WHITE, a=0x20 + 0x50 * k, glow=6 - 2 * k)
    _late(L, late)


# ---------------------------------------------------------------- 表情
def V_face(c):
    L, span, P = c.line, _real(c.span), c.P
    smile = '笑' in c.args

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        s = p * 1.5
        cx, cy = _spot(L, c, span, 9 * s, 9 * s)
        t0, t1 = L.t_in, _line_end(L)
        tt = span[-1].a if smile else t1
        k = 0
        t = t0
        while t < tt - 1e-6:                           # blinks now and then (eyes shut one step)
            b = min(t + 0.9, tt)
            put(L, c, FRONT, t, b, bitmap(FACE, cx, cy, s), PALE, glow=4)
            if b < tt:
                put(L, c, FRONT, b, min(b + 0.1, tt), bitmap(FACE, cx, cy, s), PALE, glow=4)
                put(L, c, FRONT, b, min(b + 0.1, tt), sq(cx - 2 * s, cy - 0.5 * s, s * 1.05) + sq(cx + 2 * s, cy - 0.5 * s, s * 1.05), INK)
            t = b + (0.1 if b < tt else 0)
            k += 1
        if smile:
            put(L, c, FRONT, tt, t1, bitmap(SMILE, cx, cy, s), WHITE, glow=6, extra=f"\\fad(0,{ms(min(0.25, t1 - tt))})")
            for j, (a, b) in enumerate(steps(tt, tt + 0.3, 3)):      # a burst of eight pixels
                r = (j + 1) * 3.2 * s
                d = ''.join(sq(cx + r * math.cos(math.pi / 4 * q), cy + r * math.sin(math.pi / 4 * q), s) for q in range(8))
                put(L, c, FRONT, a, b, d, PINK, a=0x10 + 0x50 * j, glow=3)
    _late(L, late)


# ---------------------------------------------------------------- 双人
def V_two(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        add(g, (span[0].a, {}), (span[0].a + 0.08, dict(sx=0.12, sy=0.12)), (span[0].a + 0.3, {}))

    def late():
        gl = _real(L.glyphs)
        p = F(gl[0]) / 16
        s = p * 1.5
        X0 = min(g.x - g.w / 2 for g in gl) - 6 * s
        X1 = max(g.x + g.w / 2 for g in gl) + 6 * s
        x0, x1, cy, sz = _span_box(span)
        meet = (x0 + x1) / 2
        y = cy + 9 * p
        T = span[0].a
        t0, t1 = L.t_in, _line_end(L)
        n = 6
        for k, (a, b) in enumerate(steps(t0, max(t0 + 0.2, T), n)):        # hop toward each other, stepped
            u = (k + 1) / n
            xl = X0 + (meet - 3 * s - X0) * u
            xr = X1 + (meet + 3 * s - X1) * u
            hop = -s * (1 if k % 2 == 0 else 0)
            put(L, c, FRONT, a, b, bitmap(PTR_R, xl, y + hop, s), WHITE, glow=4)
            put(L, c, FRONT, a, b, bitmap(PTR_L, xr, y + hop, s), PINK, glow=4)
        put(L, c, FRONT, T, t1, bitmap(PTR_R, meet - 3 * s, y, s), WHITE, glow=4, extra=f"\\fad(0,{ms(min(0.25, t1 - T))})")
        put(L, c, FRONT, T, t1, bitmap(PTR_L, meet + 3 * s, y, s), PINK, glow=4, extra=f"\\fad(0,{ms(min(0.25, t1 - T))})")
        for j, (a, b) in enumerate(steps(T, T + 0.32, 4)):              # where they meet, pixels go up
            d = ''.join(sq(meet + dx * s * (j + 1), y - (j + 1) * 1.6 * s - abs(dx) * s, s) for dx in (-2, -1, 0, 1, 2))
            put(L, c, FRONT, a, b, d, PALE, a=0x10 + 0x38 * j, glow=4)
    _late(L, late)


# ---------------------------------------------------------------- 夜空
def V_night(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        rr = random.Random(L.idx * 7 + 1)
        gl = _real(L.glyphs)
        p = F(gl[0]) / 16
        X0 = min(g.x - g.w / 2 for g in gl) - 60
        X1 = max(g.x + g.w / 2 for g in gl) + 60
        cy = sum(g.y for g in gl) / len(gl)
        box = P.get('box') or (0, 0, 1920, 1080)
        t0, t1 = L.t_in, _line_end(L)
        spots = []
        for q in range(12):
            side = q % 3
            if side == 0:
                x, y = X0 + rr.uniform(0, 40), cy + rr.uniform(-60, 40)
            elif side == 1:
                x, y = X1 - rr.uniform(0, 40), cy + rr.uniform(-60, 40)
            else:
                x, y = rr.uniform(X0, X1), max(box[1] + 44, cy - F(gl[0]) * 0.865 - rr.uniform(0, 12))
            spots.append((x, y, t0 + 0.06 * q))
        for x, y, ta in spots:                          # come out one by one, a pixel cross that blinks small/big
            t, k = ta, 0
            while t < t1 - 1e-6:
                b = min(t + rr.uniform(0.35, 0.7), t1)
                put(L, c, BACK, t, b, bitmap(STAR if k % 2 == 0 else ["#"], x, y, p * 0.7), PALE, a=0x30, glow=3)
                t, k = b, k + 1
        for g in span:                                  # one over each sung glyph brightens
            y = max(box[1] + 44, g.y - F(g) * 0.9)
            for j, (a, b) in enumerate(steps(g.a, g.a + 0.36, 3)):
                put(L, c, FRONT, a, b, bitmap(STARB, g.x, y, p * 1.1), WHITE, a=0x10 + 0x40 * j, glow=6)
    _late(L, late)


# ---------------------------------------------------------------- 报错
def V_error(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        p = F(g) / 16
        add(g, (g.a - 0.001, {}), (g.a, dict(dx=p)), (g.a + 0.06, dict(dx=p)), (g.a + 0.061, dict(dx=-p)),
            (g.a + 0.12, dict(dx=-p)), (g.a + 0.121, {}))

    def late():
        for g in span:
            p = F(g) / 16
            put(L, c, FRONT, g.a, g.a + 0.14, bitmap(CROSS, g.x, g.y, p * 2.6), (255, 60, 120), glow=5)
        g = span[-1]
        t = g.a + 0.2
        if t < _line_end(L) - 0.1:                       # the line tears once: its rows shift
            for q in range(2):
                gl = _real(L.glyphs)
                for h in gl:
                    p, pts = cells(h, P)
                    rows = sorted(set(round(y, 1) for _, y in pts))
                    cut = rows[len(rows) // 3: len(rows) // 3 + 3] if q == 0 else rows[-5:-2]
                    d = ''.join(sq(x + (2 if q == 0 else -2) * p, y, p) for x, y in pts if round(y, 1) in cut)
                    put(L, c, FRONT, t + 0.05 * q, t + 0.05 * (q + 1), d, PALE, glow=2)
    _late(L, late)


# ---------------------------------------------------------------- 推门
def V_door(c):
    L, span, P = c.line, _real(c.span), c.P
    T = span[0].a
    for g in span:
        add(g, (T, {}), (T + 0.1, dict(sx=0.1, sy=0.1)), (T + 0.35, {}))

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        mid = (x0 + x1) / 2
        y0, y1 = cy - 8.5 * p, cy + 7.5 * p
        w = (x1 - x0) / 2 + 3 * p
        t0, t1 = L.t_in, _line_end(L)
        def panels(open_):
            off = w * open_
            l = rect(mid - w - off, y0, mid - off, y1)
            r = rect(mid + off, y0, mid + w + off, y1)
            edge = rect(mid - off - p, y0, mid - off, y1) + rect(mid + off, y0, mid + off + p, y1)
            return l + r, edge
        d, e = panels(0)
        put(L, c, BACK, t0, T, d, (50, 14, 70), a=0x18)
        put(L, c, BACK, t0, T, e, PINK, a=0x10, glow=3)
        for k, (a, b) in enumerate(steps(T, T + 0.4, 5)):
            u = (k + 1) / 5
            d, e = panels(u)
            put(L, c, BACK, a, b, d, (50, 14, 70), a=0x30 + 0x30 * k)
            put(L, c, BACK, a, b, e, PINK, a=0x10 + 0x30 * k, glow=3)
            put(L, c, BACK, a, b, rect(mid - w * u, y0, mid + w * u, y1), WHITE, a=0x38, glow=14)
        n = int((w * 2) / (2 * p))
        for k in range(n):                                  # the light stays behind as columns
            x = mid - w + (k + 0.5) * 2 * p
            put(L, c, BACK, T + 0.4, t1, rect(x - p * 0.5, y0, x + p * 0.5, y1), PALE, a=0x60 if k % 2 else 0x90,
                extra=f"\\fad(120,{ms(min(0.25, t1 - T - 0.4))})")
    _late(L, late)


# ---------------------------------------------------------------- 重生
def V_respawn(c):
    L, span, P = c.line, _real(c.span), c.P
    gather = '聚' in c.args
    rr = random.Random(L.idx * 13 + (7 if gather else 3))
    for g in span:
        if gather:
            hide(g, g.t_in, g.a + 0.12)
        else:
            hide(g, g.a + 0.3, g.t_end + 0.5)

    def late():
        t1 = _line_end(L)
        for g in span:
            p, pts = cells(g, P)
            if gather:                                  # loose pixels from the start, snap together on the note
                home = [(x + rr.uniform(-3, 3) * p, y + rr.uniform(-2.5, 2.5) * p) for x, y in pts]
                put(L, c, FRONT, g.t_in, g.a - 0.12, ''.join(sq(x, y, p * 0.8) for x, y in home), PALE, a=0x50, glow=3,
                    extra="\\fad(150,0)")
                for k, (a, b) in enumerate(steps(g.a - 0.12, g.a + 0.12, 4)):
                    u = (k + 1) / 4
                    d = ''.join(sq(hx + (x - hx) * u, hy + (y - hy) * u, p) for (x, y), (hx, hy) in zip(pts, home))
                    put(L, c, FRONT, a, b, d, WHITE, glow=4 + 2 * k)
            else:                                       # bursts into its pixels and is gone
                ta = g.a + 0.3
                if ta > t1 - 0.05:
                    continue
                vec = [((x - g.x) / max(1, F(g)) * 3 + rr.uniform(-1, 1), (y - g.y) / max(1, F(g)) * 2 - rr.uniform(0.5, 2))
                       for x, y in pts]
                for k, (a, b) in enumerate(steps(ta, min(t1, ta + 0.6), 6)):
                    u = (k + 1) * 14
                    d = ''.join(sq(x + vx * u, y + vy * u + 0.6 * u * u / 14, p * (1 - k * 0.1)) for (x, y), (vx, vy) in zip(pts, vec))
                    put(L, c, FRONT, a, b, d, PALE if k < 2 else PINK, a=0x10 + 0x28 * k, glow=3)
    _late(L, late)


# ---------------------------------------------------------------- 心格
def V_heart(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        s = p * 1.7
        cx, cy = _spot(L, c, span, 9 * s, 8 * s)
        t0, t1 = L.t_in, _line_end(L)
        put(L, c, FRONT, t0, t1, bitmap(HEART, cx, cy, s), PALE, glow=4, extra=f"\\fad(150,{ms(min(0.25, t1 - t0))})")
        rows = len(HEARTF)
        n = len(span)
        for k, g in enumerate(span):                    # fills from the bottom, row by row, as the span is sung
            r_to = rows - round(rows * (k + 1) / n)
            part = [r if j >= r_to else '.' * len(r) for j, r in enumerate(HEARTF)]
            nxt = span[k + 1].a if k + 1 < n else span[-1].a + 0.2
            put(L, c, FRONT, g.a, min(nxt, t1), bitmap(part, cx, cy, s), MAG, glow=6)
        T = span[-1].a + 0.2
        if T < t1:
            for j, (a, b) in enumerate(steps(T, min(t1, T + 0.48), 4)):     # beats
                put(L, c, FRONT, a, b, bitmap(HEARTF, cx, cy, s * (1.18 if j % 2 == 0 else 1.0)), MAG, glow=10 if j % 2 == 0 else 6)
            if T + 0.48 < t1:
                put(L, c, FRONT, T + 0.48, t1, bitmap(HEARTF, cx, cy, s), MAG, glow=6, extra=f"\\fad(0,{ms(min(0.25, t1 - T - 0.48))})")
    _late(L, late)


# ---------------------------------------------------------------- 断格
def V_dropout(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        rr = random.Random(L.idx * 5 + 9)
        dt = 0.08
        t1 = _line_end(L)
        for k, g in enumerate(span):
            p, pts = cells(g, P)
            rows = sorted(set(round(y, 1) for _, y in pts))
            whole = (g.a, min(t1, g.a + 0.22))
            t = g.t_in
            while t < t1 - 1e-6:
                b = min(t + dt, t1)
                if not (whole[0] - 1e-6 <= t < whole[1]):
                    cut = set(rr.sample(rows, max(1, len(rows) // 3)))
                    d = ''.join(rect(g.x - g.w / 2, y - p / 2, g.x + g.w / 2, y + p / 2) for y in cut)
                    put(L, c, FRONT, t, b, d, (20, 4, 26), a=0x10)
                t = b
    _late(L, late)


# ---------------------------------------------------------------- 连线
def V_link(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        t1 = _line_end(L)
        gl = _real(L.glyphs)
        for g in span:
            i = gl.index(g)
            if i == 0:
                continue
            a = gl[i - 1]
            p = F(g) / 16
            y = g.y + 6.6 * p
            xa, xb = a.x, g.x
            n = max(1, int(abs(xb - xa) / (2 * p)))
            for j in range(n + 1):                      # the chain grows link by link to the glyph being sung
                x = xa + (xb - xa) * j / n
                tj = g.a - 0.1 + 0.12 * j / max(1, n)
                put(L, c, FRONT, tj, t1, sq(x, y, p * (1.0 if j % 2 == 0 else 0.6)), PINK if j % 2 else WHITE, glow=3,
                    extra=f"\\fad(0,{ms(min(0.2, t1 - tj))})")
        g = span[-1]
        p = F(g) / 16
        for j, (a, b) in enumerate(steps(g.a + 0.1, g.a + 0.4, 3)):      # tied: the whole chain flashes
            g0 = gl[max(0, gl.index(span[0]) - 1)]
            d = ''.join(sq(g0.x + (g.x - g0.x) * q / 24, g.y + 6.6 * p, p * 1.3) for q in range(25))
            put(L, c, FRONT, a, b, d, WHITE, a=0x20 + 0x40 * j, glow=6)
    _late(L, late)


# ---------------------------------------------------------------- 读取
def V_load(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        t0, t1 = L.t_in, _line_end(L)
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        y0, y1 = cy + 7 * p, cy + 8.2 * p
        put(L, c, BACK, t0, t1, rect(x0 - p, y0 - p * 0.5, x1 + p, y1 + p * 0.5), (40, 8, 46), a=0x40,
            extra=f"\\fad(120,{ms(min(0.25, t1 - t0))})")
        for g in span:
            a = g.a
            put(L, c, FRONT, a, t1, rect(g.x - g.w / 2 + p * 0.4, y0, g.x + g.w / 2 - p * 0.4, y1), MAG, glow=4,
                extra=f"\\fad(0,{ms(min(0.25, t1 - a))})")
            put(L, c, FRONT, a, a + 0.1, rect(g.x - g.w / 2, y0 - p * 0.4, g.x + g.w / 2, y1 + p * 0.4), WHITE, glow=6)
        T = span[-1].a + 0.15
        for j, (a, b) in enumerate(steps(T, T + 0.36, 3)):
            put(L, c, FRONT, a, b, rect(x0 - p, y0 - p * 0.4, x1 + p, y1 + p * 0.4), WHITE, a=0x10 + 0x50 * j, glow=8)
    _late(L, late)


# ---------------------------------------------------------------- 存档
def V_save(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        s = p * 1.6
        cx, cy = _spot(L, c, span, 14 * s, 8 * s, 'right' if '右' in c.args else 'left')
        t0, t1 = L.t_in, _line_end(L)
        fad = f"\\fad(150,{ms(min(0.25, t1 - t0))})"
        put(L, c, FRONT, t0, t1, bitmap(FLOPPY, cx, cy, s), PALE, glow=4, extra=fad)
        A, B = span[0].a, max(span[-1].a + 0.2, span[-1].b)
        n = 6
        for k, (a, b) in enumerate(steps(A, B, n)):     # writing: the label fills cell by cell
            d = ''.join(sq(cx + (i - 3.5) * s, cy + (j - 3.5) * s, s * 0.92) for j in (4,) for i in range(1, 1 + k + 1))
            put(L, c, FRONT, a, t1 if k == n - 1 else b, d, MAG, glow=4)
        if B < t1:
            put(L, c, FRONT, B, t1, bitmap(TICK, cx + 6 * s, cy - 4 * s, s * 0.8), WHITE, glow=6,
                extra=f"\\fad(0,{ms(min(0.25, t1 - B))})")
            for j, (a, b) in enumerate(steps(B, B + 0.3, 3)):
                put(L, c, BACK, a, b, bitmap(FLOPPY, cx, cy, s * (1.15 + 0.1 * j)), MAG, a=0x30 + 0x40 * j, glow=8)
    _late(L, late)


# ---------------------------------------------------------------- 选项
def V_menu(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        t1 = _line_end(L)
        for k, g in enumerate(span):
            p = F(g) / 16
            a, b = g.a, min(_nexta(span, k, L), t1)
            x = g.x - g.w / 2 - 1.8 * p
            hop = [(a, a + 0.06, -p), (a + 0.06, b, 0)]
            for ta, tb, dy in hop:
                if tb > ta:
                    put(L, c, FRONT, ta, tb, bitmap(PTR_R, x - p, g.y + dy, p * 1.1), WHITE, glow=4)
            put(L, c, FRONT, a, t1, rect(g.x - g.w / 2, g.y + 6.4 * p, g.x + g.w / 2, g.y + 7.2 * p), PINK, a=0x30,
                extra=f"\\fad(0,{ms(min(0.25, t1 - a))})")
    _late(L, late)


# ---------------------------------------------------------------- 宝箱
def V_chest(c):
    L, span, P = c.line, _real(c.span), c.P
    T = span[-1].a
    for g in span:
        add(g, (T, {}), (T + 0.1, dict(dy=-6)), (T + 0.4, {}))

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        s = p * 1.4
        cx, by = _spot(L, c, span, 10 * s, 9 * s)
        by += s
        t0, t1 = L.t_in, _line_end(L)
        put(L, c, FRONT, t0, T, bitmap(CHEST, cx, by, s), PALE, glow=4, extra="\\fad(150,0)")
        put(L, c, FRONT, T, t1, bitmap(CHESTO, cx, by - s, s), PALE, glow=4, extra=f"\\fad(0,{ms(min(0.25, t1 - T))})")
        for j, (a, b) in enumerate(steps(T, min(t1, T + 0.6), 5)):          # a column of light rises out of it
            h = (j + 1) * 3 * s
            d = ''.join(sq(cx + dx * s, by - 4 * s - q * s * 1.2, s * 0.8) for dx in (-2, 0, 2) for q in range(int(h / s)))
            put(L, c, FRONT, a, b, d, WHITE, a=0x10 + 0x30 * j, glow=6)
    _late(L, late)


# ---------------------------------------------------------------- 双括
def V_brackets(c):
    L, span, P = c.line, _real(c.span), c.P
    n = len(span)
    for g in span:                                       # squeezed a little more on every note
        add(g, (span[0].a, {}), (span[-1].a + 0.1, dict(sx=-0.12)))

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        s = p * 1.2
        t0, t1 = L.t_in, _line_end(L)
        far = 6 * s
        def at(u):
            off = far * (1 - u)
            return bitmap(BRL, x0 - 3 * s - off, cy, s) + bitmap(BRR, x1 + 3 * s + off, cy, s)
        put(L, c, FRONT, t0, span[0].a, at(0), WHITE, glow=5, extra="\\fad(150,0)")
        for k, g in enumerate(span):
            nxt = span[k + 1].a if k + 1 < n else t1
            put(L, c, FRONT, g.a, nxt, at((k + 1) / n), WHITE if k < n - 1 else PALE, glow=5 if k < n - 1 else 9,
                extra=f"\\fad(0,{ms(min(0.25, nxt - g.a))})" if k == n - 1 else '')
    _late(L, late)


# ---------------------------------------------------------------- 像素光
def V_rays(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        for g in span:
            p = F(g) / 16
            for j, (a, b) in enumerate(steps(g.a, g.a + 0.42, 6)):
                r0 = 6 * p + j * 2 * p
                d = ''
                for q in range(8):
                    ang = math.pi / 4 * q
                    for m in range(2):
                        r = r0 + m * 2 * p
                        d += sq(g.x + round(r * math.cos(ang) / p) * p, g.y + round(r * math.sin(ang) / p) * p, p)
                put(L, c, FRONT, a, b, d, WHITE if j < 3 else PINK, a=0x10 + 0x24 * j, glow=4)
    _late(L, late)


# ---------------------------------------------------------------- 升星
def V_stars_up(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        box = P.get('box') or (0, 0, 1920, 1080)
        t1 = _line_end(L)
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        n = len(span)
        bx, _ = _spot(L, c, span, n * 4.6 * p, 12 * p)
        for k, g in enumerate(span):
            x = bx - n * 4.6 * p / 2 + (k + 0.5) * 4.6 * p
            y = max(box[1] + 48, cy + 4 * p - k * 2.2 * p)
            for j, (a, b) in enumerate(steps(g.a, g.a + 0.18, 3)):
                put(L, c, FRONT, a, b, bitmap(STARB, x, y + (2 - j) * p, p * (0.6 + 0.15 * j)), WHITE, glow=4 + 2 * j)
            put(L, c, FRONT, g.a + 0.18, t1, bitmap(STARB, x, y, p * 0.9), PALE if k < n - 1 else WHITE, glow=4 if k < n - 1 else 8,
                extra=f"\\fad(0,{ms(min(0.25, max(0.01, t1 - g.a - 0.18)))})")
    _late(L, late)


# ---------------------------------------------------------------- 结界
def V_barrier(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        gl = _real(L.glyphs)
        p = F(gl[0]) / 16
        X0 = min(g.x - g.w / 2 for g in gl) - 4 * p
        X1 = max(g.x + g.w / 2 for g in gl) + 4 * p
        cy = sum(g.y for g in gl) / len(gl)
        Y0, Y1 = cy - F(gl[0]) * 1.02, cy + 8.6 * p
        s = 2 * p
        ring = []
        x = X0
        while x <= X1:
            ring.append((x, Y0)); x += s
        y = Y0 + s
        while y <= Y1:
            ring.append((X1, y)); y += s
        x = X1 - s
        while x >= X0:
            ring.append((x, Y1)); x -= s
        y = Y1 - s
        while y > Y0:
            ring.append((X0, y)); y -= s
        t0, t1 = L.t_in, _line_end(L)
        T = span[-1].a
        n = len(ring)
        for k, (x, y) in enumerate(ring):              # laid cell by cell, clockwise, sealed on the span's last note
            tk = t0 + (T - t0) * k / n
            put(L, c, FRONT, tk, t1, sq(x, y, p * 1.4), PALE if k % 2 else WHITE, glow=3,
                extra=f"\\fad(0,{ms(min(0.25, t1 - tk))})")
        for j, (a, b) in enumerate(steps(T, T + 0.45, 3)):
            d = ''.join(sq(x, y, p * 1.4) for x, y in ring)
            put(L, c, BACK, a, b, d, MAG, a=0x10 + 0x40 * j, glow=10)
            put(L, c, BACK, a, b, rect(X0, Y0, X1, Y1), MAG, a=0xA0 + 0x18 * j)
    _late(L, late)


# ---------------------------------------------------------------- 重叠
def V_overlap(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        t0 = L.t_in
        for g in span:
            p, pts = cells(g, P)
            far = 3 * p
            shape = ''.join(sq(x - g.x, y - g.y, p) for x, y in pts)
            a0 = g.a - 0.16
            put_ = [(-far, WHITE), (far, PINK)]
            for off, col in put_:
                if a0 > t0:
                    mv(L, c, BACK, t0, a0, shape, col, g.x + off, g.y, g.x + off, g.y, a=0x70, extra="\\fad(150,0)")
                for k, (a, b) in enumerate(steps(max(t0, a0), g.a, 3)):
                    o = off * (1 - (k + 1) / 3)
                    mv(L, c, BACK, a, b, shape, col, g.x + o, g.y, g.x + o, g.y, a=0x50 + 0x20 * k, glow=3)
            mv(L, c, FRONT, g.a, g.a + 0.12, shape, WHITE, g.x, g.y, g.x, g.y, a=0x20, glow=8)
    _late(L, late)


# ---------------------------------------------------------------- 解锁
def V_unlock(c):
    L, span, P = c.line, _real(c.span), c.P
    T = span[0].a
    for g in span:
        add(g, (T, {}), (T + 0.08, dict(dy=-4, sx=0.08, sy=0.08)), (T + 0.35, {}))

    def late():
        x0, x1, cy, sz = _span_box(span)
        p = sz / 16
        t0, t1 = L.t_in, _line_end(L)
        y = cy - 0.5 * p
        links = []
        x = x0 - 2 * p
        k = 0
        while x < x1 + 2 * p:
            links.append((x, k))
            x += 2.4 * p
            k += 1
        chain = ''.join((rect(x - p, y - 0.4 * p, x + p, y + 0.4 * p) if k % 2 else rect(x - 0.4 * p, y - p, x + 0.4 * p, y + p))
                        for x, k in links)
        put(L, c, FRONT, t0, T, chain, (200, 190, 220), a=0x30, glow=2, extra="\\fad(150,0)")
        lx, ly = _spot(L, c, span, 7 * p * 1.5, 9 * p * 1.5)
        put(L, c, FRONT, t0, T, bitmap(LOCK, lx, ly, p * 1.5), PALE, glow=4, extra="\\fad(150,0)")
        put(L, c, FRONT, T, min(t1, T + 0.5), bitmap(LOCKO, lx, ly - p, p * 1.5), WHITE, glow=8,
            extra=f"\\fad(0,{ms(min(0.25, max(0.01, t1 - T)))})")
        rr = random.Random(L.idx)
        for x, k in links:                             # the chain comes apart and falls
            dx = rr.uniform(-1, 1) * p * 2
            for j, (a, b) in enumerate(steps(T, min(t1, T + 0.5), 5)):
                u = (j + 1) / 5
                d = (rect(-p, -0.4 * p, p, 0.4 * p) if k % 2 else rect(-0.4 * p, -p, 0.4 * p, p))
                mv(L, c, FRONT, a, b, d, (200, 190, 220), x + dx * u, y + 60 * u * u, x + dx * u, y + 60 * u * u, a=0x30 + 0x28 * j)
    _late(L, late)


# ---------------------------------------------------------------- 补格
def V_fill(c):
    L, span, P = c.line, _real(c.span), c.P
    holes_of = c.args[0] if c.args else ''

    def late():
        rr = random.Random(L.idx * 3 + 1)
        t0, t1 = L.t_in, _line_end(L)
        fills = [g for g in _real(L.glyphs) if g.a >= span[-1].a + 0.01] or span
        A, B = fills[0].a, max(fills[-1].a + 0.2, fills[-1].b)
        for g in span:
            p, pts = cells(g, P)
            hs = rr.sample(pts, max(2, len(pts) // 3))
            order = list(range(len(hs)))
            rr.shuffle(order)
            for q, i in enumerate(order):               # each hole is filled at its own moment while 埋め合う is sung
                x, y = hs[i]
                tq = A + (B - A) * q / len(hs)
                put(L, c, FRONT, t0, tq, sq(x, y, p * 1.02), (24, 6, 30), a=0x10, extra="\\fad(0,0)")
                src = fills[min(len(fills) - 1, int(len(fills) * q / len(hs)))]
                for k, (a, b) in enumerate(steps(tq - 0.15, tq, 3)):
                    u = (k + 1) / 3
                    put(L, c, FRONT, a, b, sq(src.x + (x - src.x) * u, src.y + (y - src.y) * u - 20 * math.sin(math.pi * u), p),
                        WHITE, glow=3)
    _late(L, late)


# ---------------------------------------------------------------- 支柱
def V_prop(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        p = F(g) / 16
        add(g, (g.a + 0.1, {}), (g.a + 0.18, dict(dy=-p)))

    def late():
        t1 = _line_end(L)
        for g in span:
            p = F(g) / 16
            base = g.y + 7.6 * p
            cols = [g.x - 2 * p, g.x, g.x + 2 * p]
            for j, (a, b) in enumerate(steps(g.a - 0.05, g.a + 0.15, 3)):     # blocks drop in under it, one row a step
                d = ''.join(sq(x, base - r * 1.2 * p, p * 1.1) for x in cols for r in range(j + 1) if r < 2)
                put(L, c, BACK, a, b, d, PALE if j < 2 else MAG, glow=3)
            put(L, c, BACK, g.a + 0.15, t1, ''.join(sq(x, base - r * 1.2 * p, p * 1.1) for x in cols for r in range(2)), MAG,
                a=0x20, glow=4, extra=f"\\fad(0,{ms(min(0.25, max(0.01, t1 - g.a - 0.15)))})")
    _late(L, late)


NGNL6_VERBS = {'开机': V_boot, '光标': V_cursor, '对话框': V_window, '像素坠': V_fall, '像素泪': V_tears,
               '雪花屏': V_static, '表情': V_face, '双人': V_two, '夜空': V_night, '报错': V_error, '推门': V_door,
               '重生': V_respawn, '心格': V_heart, '断格': V_dropout, '连线': V_link, '读取': V_load, '存档': V_save,
               '选项': V_menu, '宝箱': V_chest, '双括': V_brackets, '像素光': V_rays, '升星': V_stars_up,
               '结界': V_barrier, '重叠': V_overlap, '解锁': V_unlock, '补格': V_fill, '支柱': V_prop}
