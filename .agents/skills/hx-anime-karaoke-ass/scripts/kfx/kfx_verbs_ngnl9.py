"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v11 (2026-12-02), song-agnostic, default off, for a pixel face.

用户 2026-12-02 23:42-23:45: "02:21 这一句缺少了特效 ... 这里明明是一个转折, 是从一个情绪比较低的地方开始, 慢慢回升的状态" /
"后面有好几句都缺少了很多特效, 你可能要去精密地设计一下" / "还是有很多特效是复用的 ... 尤其是后半段, 我不希望跟前半段又复用一次
... 只有 30% 的特效能出现两次, 剩下的就只能出现一次" / "直接全量给我做".

Every verb here is one look, written for one line of the song's second half (L29-L54), so none of them repeats a
first-half look. Decorations stand in the free bands round the line (above the ruby, below the translation, beside the
「」) and never on the words; what touches the words is the glyph's own motion or its own pixels.

    地平   a pixel horizon on both sides of the line; a half sun climbs out of the left one over the span (dawn).
    曙升   each sung glyph rises 5 px and warms (glow) - day breaking.
    光缝   on each sung glyph thin beams shoot up from above its ruby and fade (light through the gaps).
    光尾   from the span's last glyph a light streak runs out to the right past the 」 (the light ahead).
    放大镜 a pixel magnifier hovers above the span, hopping to each glyph as it is sung (just a little).
    微缩   the sung glyph shrinks to 75 % and pops back (ほんの少し).
    光环   a pixel halo (Jibril's) floats above the line, turning, from the span's first note.
    羽落   pixel feathers drift down beside both ends of the line.
    对焦   the glyph stands blurred until it is sung, then snaps sharp (見えた).
    沉升   the line waits low (14 px down, faded); each glyph rises into place as it is sung, overshooting a little.
    蓄力   a game charge gauge above the line, one cell per glyph of the span, lighting brighter as it fills; when full
           it flashes and a ring bursts out round the line (the turn into the last lines of the chorus).
    趋近   the sung glyph comes towards you (grows 22 %, settles at 10 %).
    星芒   a four-point pixel sparkle at the top right of each sung glyph.
    顶光   a pale spotlight falls from the top of the frame onto the span (君).
    暗场   the rest of the line dims while the span is sung.
    颤     the sung glyph trembles (weak).
    拼片   the glyph is not there until its pixels fly in from around it as shards and lock into place.
    信号   a signal-strength icon at the line's right end, its bars dropping out and coming back.
    摩斯   after it is sung the glyph blinks out in a dot-dash rhythm and stays.
    转轮   the glyph rolls in like a slot reel stopping (squashed and dropping into place), reel bars flash.
    锁扣   a pixel padlock at the line's right end; its shackle snaps shut on the span's last note.
    眼睑   two lids (thin lines above the ruby and below the translation) close towards the line and open again.
    墨晕   the sung glyph bleeds: blurs and swells a little, then settles.
    护盾   a row of hexagon cells assembles above the line, one per sung glyph (守る).
    天灯   pixel sky lanterns rise from beside the line, slowly.
    浮游   the sung glyph floats, bobbing slowly.
    双星   two lights circle the line from opposite ends and meet over it on the span's last note.
    晨晕   rays fan out from the line's right end (the dawn of 明日).
    锁链   a pixel chain hangs over the line (above the ruby), swaying.
    合影   two copies of the glyph slide in from left and right and become one as it is sung (重なり合う).
    断链   the chain over the line breaks into links that fly off as the span is sung.
    飞鸟   pixel birds take off from beside the line and fly up and away.
    拼图   a puzzle piece drops into the gap after each sung glyph.
    互倚   neighbouring sung glyphs lean towards each other (支えあう).
    光台   a lit bar under the translation holds the line up, growing with the span.
    洗牌   the sung glyph flips like a card (turns edge-on and back) and cards fan out from the line's ends.
    摆手   the sung glyph waves (swings left and right, settling) - 手を振る.
    泪星   a tear rises off the sung glyph and turns into a star above the line.
    钟面   a pixel clock face beside the line; its hand sweeps a full turn over the span.
    读秒   the sung glyph pops on its note like a counter ticking.
    火苗   a small pixel flame walks along above the line, lighting each glyph as it reaches it.
    余温   the lit glyph keeps a warm glow.
    打字   the glyph is typed: absent until its note, then struck in with a jolt; the line advances like a carriage.
    纸行   ruled paper lines above and below the line, drawn out with the typing.
    气泡   a speech bubble pops above each sung word; the bubbles are strung together by a dotted line.
    地球   a turning pixel globe beside the line.
    远路   a road of pixel dashes runs off into the distance beside the line.
    星座   stars light above each sung glyph and are joined into a constellation.
    虹扫   climax colour of the second half: a band of Shiro's hair colours sweeps across each glyph as it is sung and
           leaves it striped from the top (not poured: swept left to right).
    无限   an infinity sign traced in light beside the line.
    星尘   at the end the glyphs come apart into rising pixel dust.
"""
import math
import random
from kfx_hit import add
from kfx_core import mix
from kfx_verbs_pop import _real, _late
from kfx_draw import ms
from kfx_verbs_ngnl6 import cells, sq, rect, bitmap, put, mv as _mv, steps, F, _edges, _line_end, MAG, PINK, PALE, WHITE, FRONT, BACK
from kfx_verbs_ngnl8 import _grid, SKY, LAV, HAIR, RED, OATH

DAWN = (255, 186, 150)


def mv(L, c, layer, t0, t1, d, col, x0, y0, x1, y1, a=0, extra='', glow=0):
    """ngnl6.mv; an extra carrying its own timed \\move replaces the plain one (libass keeps the first \\move)."""
    n = len(L.fx)
    _mv(L, c, layer, t0, t1, d, col, x0, y0, x1, y1, a=a, extra=extra, glow=glow)
    if '\\move(' in extra:
        for e in L.fx[n:]:
            e['tx'] = e['tx'].replace(f"\\move({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f})", '', 1)


GOLD = (255, 222, 150)


def _geo(L, P):
    gl = _real(L.glyphs)
    x0, x1 = _edges(L)
    cy = sum(g.y for g in gl) / len(gl)
    fs = F(gl[0])
    box = P.get('box') or (0, 0, 1920, 1080)
    rbt = cy + P['rb_dy'] - P['rb_fs'] * 0.6
    cnb = cy + P.get('cn_dy', 76) + P['cn_fs'] * 0.62
    return dict(gl=gl, x0=x0, x1=x1, cy=cy, fs=fs, p=fs / 16, box=box, mx=(x0 + x1) / 2, rbt=rbt, cnb=cnb,
                top=max(box[1] + 46, 812), lo=box[0] + 14, hi=box[2] - 14, bot=min(box[3] - 6, cnb + 6))


def _once(c, key):
    """a look drawn once for the whole line even when the design gives it to several word groups: the groups gather
    on the line, and the first call alone schedules the drawing (over all of them)."""
    L = c.line
    store = L.__dict__.setdefault('_once9', {})
    first = key not in store
    store.setdefault(key, [])
    store[key] += [g for g in _real(c.span) if g not in store[key]]
    return first, store[key]


def _T(L, span):
    return max(L.t_in, span[0].a - 0.3), _line_end(L)


def _sb(g):
    return g.b if g.b > g.a else g.a + 0.25


def _fade(t0, t1, fi=0.12, fo=0.15):
    d = max(0.02, t1 - t0)
    return f"\\fad({ms(min(fi, d / 3))},{ms(min(fo, d / 3))})"


def _side(G, w, right=True, gap=40):
    """x centre of a w-wide icon beside the line (outside the 」 or 「), clamped into the box."""
    if right:
        return min(G['hi'] - w / 2, G['x1'] + gap + w / 2)
    return max(G['lo'] + w / 2, G['x0'] - gap - w / 2)


# ================================================================ L29 明け方過ぎの
SUN = ["...###...", ".#######.", "#########"]


def V_horizon(c):
    L, P = c.line, c.P
    first, span = _once(c, '地平')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p, y = G['p'], G['cy'] + G['fs'] * 0.32
        for xa, xb in ((G['lo'], G['x0'] - 34), (G['x1'] + 34, G['hi'])):
            if xb - xa < 40:
                continue
            for k, (a, b) in enumerate(steps(T0, T0 + 0.4, 4)):            # drawn out from the line, dashed
                u = (k + 1) / 4
                if xa < G['x0']:
                    xs, xe = xb - (xb - xa) * u, xb
                else:
                    xs, xe = xa, xa + (xb - xa) * u
                d = ''.join(rect(x, y, x + 3 * p, y + p) for x in [xs + i * 5 * p for i in range(int((xe - xs) / (5 * p)))])
                put(L, c, BACK, a, b if k < 3 else T1, d, DAWN, a=0x00, glow=3, gcol=GOLD, extra=_fade(a, T1, 0, 0.2) if k == 3 else '')
        sx = _side(G, 9 * p * 1.4, right=False, gap=70)
        A, B = span[0].a, _sb(span[-1])
        for k, (a, b) in enumerate(steps(A - 0.1, B, 6)):                  # the half sun climbs in six steps
            yy = y - (k + 1) * p * 1.1
            put(L, c, BACK, a, b if k < 5 else T1, bitmap(SUN, sx, yy, p * 1.4), GOLD, a=0x18, glow=4, gcol=DAWN,
                extra=f"\\clip({sx - 40:.0f},{G['top']:.0f},{sx + 40:.0f},{y:.0f})")
    _late(L, late)


def V_dawnrise(c):
    for g in _real(c.span):
        add(g, (g.a, {}), (g.a + 0.3, dict(dy=-5)), (g.t_out, dict(dy=-5)))
        g.glow = max(g.glow, 0.7)


# ================================================================ L30 光の先に
def V_rays(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        p = G['p']
        for g in span:
            for k, dx in enumerate((-g.w * 0.3, 0, g.w * 0.3)):
                x = g.x + dx
                h = (G['rbt'] - 8 - G['top']) * (0.6 + 0.2 * (k % 2))
                if h < 10:
                    continue
                y1 = G['rbt'] - 6
                d = rect(x - p * 0.5, y1 - h, x + p * 0.5, y1)
                t = g.a + 0.04 * k
                put(L, c, BACK, t, t + 0.55, d, WHITE, a=0x20, glow=3, gcol=PINK,
                    extra=f"\\org({x:.0f},{y1:.0f})\\fscy20\\t(0,120,\\fscy100)\\t(250,550,\\alpha&HFF&)")
    _late(L, late)


def V_lighttail(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        g = span[-1]
        p, y = G['p'], g.y
        xs, xe = G['x1'] + 30, G['hi']
        if xe - xs < 30:
            return
        for k, (a, b) in enumerate(steps(g.a, g.a + 0.36, 4)):
            u = (k + 1) / 4
            d = rect(xs, y - p, xs + (xe - xs) * u, y + p)
            put(L, c, BACK, a, b if k < 3 else T1, d, WHITE, a=0x30, glow=5, gcol=PINK,
                extra=_fade(a, T1, 0, 0.25) if k == 3 else '')
        for k in range(5):                                                   # bright packets running out along it
            t = g.a + 0.1 * k
            mv(L, c, FRONT, t, t + 0.5, sq(0, 0, p * 2), WHITE, xs, y, xe, y, extra="\\t(300,500,\\alpha&HFF&)", glow=3)
    _late(L, late)


# ================================================================ L31 ほんの少しだけ
LENS = ["..####...", ".#....#..", "#......#.", "#......#.", "#......#.", ".#....#..", "..####...", "......##.", ".......##"]


def V_lens(c):
    L, P = c.line, c.P
    first, span = _once(c, '放大镜')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.2
        y = max(G['top'] - 4 * p, G['rbt'] - 7 * p)
        prev = (span[0].x - 30, y)
        for k, g in enumerate(span):
            a = g.a - 0.08 if k else T0
            b = span[k + 1].a - 0.08 if k + 1 < len(span) else T1
            to = (g.x + g.w * 0.2, y)
            mv(L, c, FRONT, a, b, bitmap(LENS, 0, 0, p), PALE, prev[0], prev[1], to[0], to[1], glow=3,
               extra=f"\\move({prev[0]:.1f},{prev[1]:.1f},{to[0]:.1f},{to[1]:.1f},0,{ms(min(0.12, b - a))})")
            prev = to
    _late(L, late)


def V_shrink(c):
    for g in _real(c.span):
        add(g, (g.a, {}), (g.a + 0.08, dict(sx=-0.25, sy=-0.25)), (g.a + 0.2, dict(sx=0.06, sy=0.06)), (g.a + 0.3, {}))


# ================================================================ L32 未来が見えた気がして
FEATHER = ["...#", "..##", ".###", ".##.", "##..", "#..."]


def V_halo(c):
    L, P = c.line, c.P
    first, span = _once(c, '光环')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        cx = (span[0].x + span[-1].x) / 2
        cy = max(G['top'] - 3 * p, G['rbt'] - 6 * p)
        rx, ry = max(60, (span[-1].x - span[0].x) / 2 + 30), 3.2 * p
        for k, (a, b) in enumerate(steps(span[0].a - 0.1, T1, max(2, int((T1 - span[0].a) / 0.1)))):
            ph = k * 0.35
            d = ''
            for i in range(28):
                th = ph + i * math.tau / 28
                if i % 7 == 0:
                    continue
                d += sq(cx + rx * math.cos(th), cy + ry * math.sin(th), p * (1.3 if math.sin(th) > 0 else 0.9))
            put(L, c, BACK, a, b, d, GOLD if k % 2 else WHITE, a=0x10, glow=4, gcol=PINK)
    _late(L, late)


def V_feathers(c):
    L, P = c.line, c.P
    first, span = _once(c, '羽落')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        rr = random.Random(L.idx * 31)
        for side in (False, True):
            for k in range(4):
                x = _side(G, 40, right=side, gap=40 + rr.uniform(0, 90))
                t = span[0].a + k * 0.45 + rr.uniform(0, 0.2)
                if t > T1 - 0.3:
                    continue
                y0 = G['top']
                y1 = G['cy'] + G['fs'] * 0.5
                mv(L, c, BACK, t, min(T1, t + 1.6), bitmap(FEATHER, 0, 0, p), WHITE, x, y0, x + rr.uniform(-30, 30), y1,
                   a=0x20, extra="\\fad(150,300)\\t(0,1600,\\frz%d)" % rr.choice((-40, 40)), glow=2)
    _late(L, late)


def V_focus(c):
    for g in _real(c.span):
        add(g, (g.t_in, dict(bl=4, am=-0.3)), (g.a - 0.05, dict(bl=4, am=-0.3)), (g.a + 0.08, dict(bl=0.6)), (g.a + 0.16, {}))


# ================================================================ L33 バカげた夢だってきっと願い続けるから
def V_sinkrise(c):
    """沉升: the whole line waits low and faded; each glyph rises as it is sung (the turn after the quiet bars)."""
    L = c.line
    for g in _real(c.span):
        low = dict(dy=14, am=-0.5)
        add(g, (L.t_in, low), (g.a - 0.02, low), (g.a + 0.12, dict(dy=-4)), (g.a + 0.26, {}))


def V_charge(c):
    L, P = c.line, c.P
    first, span = _once(c, '蓄力')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        n = len(span)
        w = min(G['x1'] - G['x0'], 40 * n + 40)
        gx0, gx1 = G['mx'] - w / 2, G['mx'] + w / 2
        y1 = G['rbt'] - 4 * p
        y0 = y1 - 3.2 * p
        if y0 < G['top'] - 6:
            y0, y1 = G['top'] - 6, G['top'] - 6 + 3.2 * p
        frame = rect(gx0 - p, y0 - p, gx1 + p, y0) + rect(gx0 - p, y1, gx1 + p, y1 + p) + \
            rect(gx0 - p, y0, gx0, y1) + rect(gx1, y0, gx1 + p, y1)
        put(L, c, BACK, T0, T1, frame, PALE, a=0x50, extra=_fade(T0, T1))
        cw = (w - p * (n - 1)) / n
        full = _sb(span[-1])
        for k, g in enumerate(span):
            u = k / max(1, n - 1)
            col = mix(PINK, WHITE, u)
            xa = gx0 + k * (cw + p)
            d = rect(xa, y0 + p * 0.5, xa + cw, y1 - p * 0.5)
            put(L, c, FRONT, g.a, T1, d, col, a=0x10, glow=int(2 + 5 * u), gcol=MAG,
                extra=f"\\fad(60,150)")
        put(L, c, FRONT, full, full + 0.25, rect(gx0, y0, gx1, y1), WHITE, a=0, glow=8, gcol=PINK,
            extra="\\t(60,250,\\alpha&HFF&)")
        rx, ry = (G['x1'] - G['x0']) / 2 + 46, (G['cnb'] - G['rbt']) / 2 + 18      # the burst, never on the words
        cyy = (G['cnb'] + G['rbt']) / 2
        d = ''.join(sq(rx * math.cos(i * math.tau / 60), ry * math.sin(i * math.tau / 60), p * 1.4) for i in range(60))
        mv(L, c, FRONT, full, min(T1 + 0.2, full + 0.45), d, WHITE, G['mx'], cyy, G['mx'], cyy, glow=6,
           extra="\\fscx100\\fscy100\\t(0,450,\\fscx125\\fscy135\\alpha&HFF&)")
    _late(L, late)


# ================================================================ L34 奇跡に近づくんでしょう
SPARK = ["...#...", "...#...", "..###..", "#######", "..###..", "...#...", "...#..."]


def V_approach(c):
    for g in _real(c.span):
        add(g, (g.a, {}), (g.a + 0.14, dict(sx=0.22, sy=0.22)), (g.a + 0.4, dict(sx=0.1, sy=0.1)), (g.t_out, dict(sx=0.1, sy=0.1)))


def V_sparkle(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        p = G['p']
        for g in span:
            x, y = g.x + g.w * 0.62, g.y - G['fs'] * 0.42
            mv(L, c, FRONT, g.a + 0.06, g.a + 0.5, bitmap(SPARK, 0, 0, p), WHITE, x, y, x, y, glow=4,
               extra="\\fscx30\\fscy30\\t(0,120,\\fscx110\\fscy110)\\t(120,440,\\fscx60\\fscy60\\frz45\\alpha&HFF&)")
    _late(L, late)


# ================================================================ L35 それは君の
def V_spot(c):
    L, P = c.line, c.P
    first, span = _once(c, '顶光')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        sx0 = min(g.x - g.w / 2 for g in span) - 10
        sx1 = max(g.x + g.w / 2 for g in span) + 10
        mxs = (sx0 + sx1) / 2
        yb = G['rbt'] - 4
        y0 = G['box'][1]
        d = f"m {mxs - 14:.1f} {y0:.1f} l {mxs + 14:.1f} {y0:.1f} {sx1:.1f} {yb:.1f} {sx0:.1f} {yb:.1f} "
        put(L, c, BACK, span[0].a - 0.15, T1, d, WHITE, a=0xB8, extra=f"\\blur6{_fade(span[0].a - 0.15, T1, 0.15, 0.2)}")
        put(L, c, BACK, span[0].a - 0.15, T1, rect(sx0, yb - G['p'], sx1, yb), WHITE, a=0x40, glow=4, gcol=PINK,
            extra=_fade(span[0].a - 0.15, T1, 0.15, 0.2))
    _late(L, late)


def V_dimrest(c):
    L, span = c.line, _real(c.span)
    ids = {id(g) for g in span}
    a, b = span[0].a - 0.1, _sb(span[-1])
    for g in _real(L.glyphs):
        if id(g) not in ids:
            add(g, (a, {}), (a + 0.15, dict(am=-0.45)), (b, dict(am=-0.45)), (b + 0.25, {}))
    for g in span:
        g.glow = max(g.glow, 0.9)


# ================================================================ L36 弱さの隣に見つけた強さの欠片だって
def V_tremble(c):
    for g in _real(c.span):
        a = g.a
        keys = [(a, {})] + [(a + 0.05 * k, dict(dx=1.6 * (-1) ** k, rz=0.8 * (-1) ** k)) for k in range(1, 9)] + [(a + 0.5, {})]
        add(g, *keys)


def V_shards(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        add(g, (g.t_in, dict(am=-1)), (g.a - 0.001, dict(am=-1)), (g.a, {}))

    def late():
        rr = random.Random(L.idx * 7)
        for g in span:
            p, keys, at = _grid(g, P)
            chunks = {}
            for i, j in keys:
                chunks.setdefault((i // 4, j // 4), set()).add((i, j))
            for k, (ck, ks) in enumerate(chunks.items()):
                ang = rr.uniform(0, math.tau)
                r = rr.uniform(26, 60)
                ox, oy = r * math.cos(ang), r * math.sin(ang) * 0.6
                d = ''.join(sq(*at(i, j), p) for i, j in ks)
                t0 = g.a - 0.32 + rr.uniform(0, 0.08)
                mv(L, c, FRONT, t0, g.a + 0.02, d, WHITE, ox, oy, 0, 0, glow=3,
                   extra=f"\\fad(80,0)\\move({ox:.1f},{oy:.1f},0,0,0,{ms(g.a - t0)})")
    _late(L, late)


# ================================================================ L37 とぎれとぎれの
def V_signal(c):
    L, P = c.line, c.P
    first, span = _once(c, '信号')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.3
        x = _side(G, 6 * p * 4, right=True, gap=44)
        yb = G['cy'] + G['fs'] * 0.4
        rr = random.Random(L.idx)
        t = T0
        while t < T1 - 0.02:
            b = min(T1, t + rr.choice((0.1, 0.15, 0.2, 0.3)))
            lvl = rr.choice((0, 1, 1, 2, 3, 4, 4))
            d = ''
            for k in range(4):
                h = (k + 1) * 2.2 * p
                xx = x - 4.5 * p + k * 3 * p
                d += rect(xx, yb - h, xx + 2 * p, yb) if k < lvl else rect(xx, yb - p, xx + 2 * p, yb)
            put(L, c, FRONT, t, b, d, PALE if lvl else RED, a=0x10, glow=3)
            t = b
    _late(L, late)


def V_morse(c):
    rr = random.Random(len(c.span) * 17)
    for g in _real(c.span):
        b = _sb(g)
        t = b + 0.05
        keys = [(t, {})]
        for _ in range(3):
            on = rr.choice((0.08, 0.2))
            keys += [(t + 0.001, dict(am=-0.85)), (t + 0.06, dict(am=-0.85)), (t + 0.061, {}), (t + 0.06 + on, {})]
            t += 0.06 + on
        add(g, *keys)


# ================================================================ L38 言葉を探して繋ぎ止めた
LOCK_O = ["..###....", ".#...#...", ".#...#...", ".#.......", "#######..", "#.....#..", "#..#..#..", "#..#..#..", "#######.."]
LOCK_C = ["..###..", ".#...#.", ".#...#.", ".#...#.", "#######", "#.....#", "#..#..#", "#..#..#", "#######"]


def V_reel(c):
    L, span, P = c.line, _real(c.span), c.P
    for g in span:
        a = g.a
        add(g, (g.t_in, dict(dy=-18, sy=-0.6, am=-0.6)), (a - 0.12, dict(dy=-18, sy=-0.6, am=-0.6)), (a - 0.02, dict(dy=4, sy=0.1)),
            (a + 0.06, dict(dy=-2)), (a + 0.14, {}))

    def late():
        G = _geo(L, P)
        p = G['p']
        for g in span:
            for yy in (G['rbt'] - 3 * p, G['cy'] + G['fs'] * 0.56):
                put(L, c, FRONT, g.a - 0.02, g.a + 0.2, rect(g.x - g.w / 2, yy, g.x + g.w / 2, yy + p), WHITE, glow=3,
                    extra="\\t(60,200,\\alpha&HFF&)")
    _late(L, late)


def V_padlock(c):
    L, P = c.line, c.P
    first, span = _once(c, '锁扣')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.5
        x = _side(G, 9 * p, right=True, gap=44)
        y = G['cy']
        t = span[-1].a
        put(L, c, FRONT, T0, t, bitmap(LOCK_O, x, y, p), PALE, a=0x20, glow=3, extra=_fade(T0, t, 0.12, 0))
        put(L, c, FRONT, t, T1, bitmap(LOCK_C, x, y, p), WHITE, glow=4, extra=_fade(t, T1, 0, 0.15))
        put(L, c, FRONT, t, t + 0.2, rect(x - 6 * p, y - 6 * p, x + 6 * p, y + 6 * p), WHITE, a=0x60, glow=6,
            extra="\\t(0,200,\\alpha&HFF&)")
    _late(L, late)


# ================================================================ L39 瞼の奥に滲んだ世界を守ってゆくんだ
def V_eyelid(c):
    L, P = c.line, c.P
    first, span = _once(c, '眼睑')
    if not first:
        return

    def late():
        G = _geo(L, P)
        p = G['p']
        a, b = span[0].a - 0.1, _sb(span[-1])
        xa, xb = G['x0'] - 10, G['x1'] + 10
        far_t, far_b = G['top'], G['bot']
        near_t, near_b = G['rbt'] - 4, G['cnb'] + 2
        for ya, yb, sg in ((far_t, near_t, 1), (far_b, near_b, -1)):
            d = rect(xa, -p / 2, xb, p / 2)
            mid = (a + b) / 2
            mv(L, c, FRONT, a, mid, d, WHITE, 0, ya, 0, yb, a=0x10, glow=4, extra="\\fad(80,0)")
            mv(L, c, FRONT, mid, b + 0.2, d, WHITE, 0, yb, 0, ya, a=0x10, glow=4, extra="\\fad(0,150)")
    _late(L, late)


def V_bleed(c):
    for g in _real(c.span):
        add(g, (g.a, {}), (g.a + 0.18, dict(bl=2.6, sx=0.06, sy=0.06)), (g.a + 0.6, dict(bl=0.4)), (g.a + 0.8, {}))
        g.glow = max(g.glow, 1.0)


def V_shield(c):
    L, P = c.line, c.P
    first, span = _once(c, '护盾')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        r = 3.4 * p
        y = max(G['top'] + 4, G['rbt'] - 2.6 * r)
        n = len(span)
        w = 1.8 * r * n
        x0 = G['mx'] - w / 2 + 0.9 * r
        for k, g in enumerate(span):
            cx = x0 + k * 1.8 * r
            cy = y + (r * 0.5 if k % 2 else 0)
            d = ''
            for i in range(6):
                th0, th1 = math.pi / 6 + i * math.pi / 3, math.pi / 6 + (i + 1) * math.pi / 3
                for s in range(3):
                    u = s / 3
                    th = th0 + (th1 - th0) * u
                    d += sq(cx + r * math.cos(th), cy + r * math.sin(th), p)
            put(L, c, FRONT, g.a, T1, d, SKY, glow=4, gcol=SKY, extra=f"\\fad(80,150)")
            put(L, c, BACK, g.a, T1, bitmap(["#"], cx, cy, r * 1.1), SKY, a=0xB0, extra=f"\\fad(80,150)")
    _late(L, late)


# ================================================================ L40 空に祈るように
LANTERN = [".###.", "#####", "#####", "#####", ".###.", "..#.."]


def V_lanterns(c):
    L, P = c.line, c.P
    first, span = _once(c, '天灯')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.3
        rr = random.Random(L.idx * 5)
        k = 0
        for g in span:
            for side in (False, True):
                x = _side(G, 30, right=side, gap=40 + (k * 37) % 150)
                k += 1
                t = g.a + rr.uniform(0, 0.15)
                y0 = G['cy'] + G['fs'] * 0.3
                mv(L, c, BACK, t, T1 + 0.1, bitmap(LANTERN, 0, 0, p), GOLD, x, y0, x + rr.uniform(-12, 12), G['top'],
                   a=0x10, extra=f"\\fad(200,250)\\move({x:.1f},{y0:.1f},{x:.1f},{G['top']:.1f},0,{ms(2.6)})", glow=5)
    _late(L, late)


def V_bob(c):
    for g in _real(c.span):
        keys = [(g.a, {})]
        t = g.a
        k = 0
        while t < g.t_out - 0.1:
            t += 0.45
            keys.append((t, dict(dy=-6 if k % 2 == 0 else -2)))
            k += 1
        add(g, *keys)


# ================================================================ L41 君と誓う明日
def V_twinstar(c):
    L, P = c.line, c.P
    first, span = _once(c, '双星')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        rx, ry = (G['x1'] - G['x0']) / 2 + 40, (G['cnb'] - G['rbt']) / 2 + 12
        cy = (G['cnb'] + G['rbt']) / 2
        A, B = span[0].a, _sb(span[-1])
        nst = max(4, int((B - A) / 0.08))
        for k, (a, b) in enumerate(steps(A, B, nst)):
            u = (k + 1) / nst
            for th, col in ((math.pi - 0.5 * math.pi * u, PINK), (0.5 * math.pi * u, SKY)):
                x, y = G['mx'] + rx * math.cos(th), cy - ry * math.sin(th)
                put(L, c, FRONT, a, b + 0.12, sq(x, y, p * 2.2), WHITE, glow=5, gcol=col, extra="\\t(40,200,\\alpha&HC0&)")
        y = cy - ry
        put(L, c, FRONT, B, min(T1, B + 0.6), bitmap(SPARK, G['mx'], y, p * 1.3), WHITE, glow=6,
            extra="\\t(200,600,\\alpha&HFF&)")
    _late(L, late)


def V_dawnfan(c):
    L, P = c.line, c.P
    first, span = _once(c, '晨晕')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        ox, oy = G['x1'] + 30, G['cy']
        for k in range(7):
            th = math.radians(-60 + k * 20)
            ln = 90 if k % 2 else 130
            ln = min(ln, G['hi'] - ox - 4)
            if ln < 20:
                return
            d = ''.join(sq(ox + r * math.cos(th), oy + r * math.sin(th), p) for r in range(20, int(ln), int(max(3, p * 1.6))))
            t = span[0].a + 0.05 * k
            put(L, c, BACK, t, T1, d, DAWN, a=0x20, glow=3, gcol=GOLD, extra=_fade(t, T1, 0.2, 0.2))
    _late(L, late)


# ================================================================ L42 不自由な思いが重なり合ったら
def _chain(cx0, cx1, y, p, sag=0.0):
    d = ''
    n = max(2, int((cx1 - cx0) / (5 * p)))
    for k in range(n):
        u = k / (n - 1)
        x = cx0 + (cx1 - cx0) * u
        yy = y + sag * math.sin(math.pi * u)
        if k % 2:
            d += rect(x - 1.8 * p, yy - 0.5 * p, x + 1.8 * p, yy + 0.5 * p)
        else:
            d += rect(x - 1.8 * p, yy - 1.4 * p, x + 1.8 * p, yy - 0.6 * p) + rect(x - 1.8 * p, yy + 0.6 * p, x + 1.8 * p, yy + 1.4 * p)
    return d


def V_chain(c):
    L, P = c.line, c.P
    first, span = _once(c, '锁链')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        y = max(G['top'], G['rbt'] - 5 * p)
        sx0 = min(g.x - g.w / 2 for g in span) - 8
        sx1 = max(g.x + g.w / 2 for g in span) + 8
        for k, (a, b) in enumerate(steps(T0, T1, max(2, int((T1 - T0) / 0.25)))):
            put(L, c, FRONT, a, b, _chain(sx0, sx1, y, p, sag=(2 if k % 2 else -1) * p), (170, 160, 190), a=0x10, glow=2,
                gcol=LAV)
    _late(L, late)


def V_merge(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        for g in span:
            p, keys, at = _grid(g, P)
            d = ''.join(sq(*at(i, j), p) for i, j in keys)
            for s, col in ((-1, PINK), (1, SKY)):
                ox = s * g.w * 0.45
                t0 = max(L.t_in, g.a - 0.4)
                mv(L, c, BACK, t0, g.a + 0.04, d, col, ox, 0, 0, 0, a=0x50,
                   extra=f"\\fad(100,40)\\move({ox:.1f},0,0,0,0,{ms(g.a - t0)})")
    _late(L, late)


# ================================================================ L43 そうさ誰より自由になれた
BIRD_U = ["#.....#", ".#...#.", "..#.#..", "...#..."]
BIRD_D = [".......", "...#...", ".##.##.", "#.....#"]


def V_chainbreak(c):
    L, P = c.line, c.P
    first, span = _once(c, '断链')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        y = max(G['top'], G['rbt'] - 5 * p)
        sx0, sx1 = G['x0'] + 10, G['x1'] - 10
        A = span[0].a
        put(L, c, FRONT, T0, A, _chain(sx0, sx1, y, p), (170, 160, 190), a=0x10, glow=2, gcol=LAV, extra=_fade(T0, A, 0.12, 0))
        rr = random.Random(L.idx * 3)
        n = int((sx1 - sx0) / (10 * p))
        for k in range(n):
            x = sx0 + (sx1 - sx0) * (k + 0.5) / n
            ang = rr.uniform(-math.pi * 0.9, -math.pi * 0.1)
            r = rr.uniform(40, 110)
            d = rect(-1.8 * p, -1.4 * p, 1.8 * p, 1.4 * p)
            mv(L, c, FRONT, A, A + 0.6, d, (200, 190, 220), x, y, x + r * math.cos(ang), max(G['top'], y + r * math.sin(ang)),
               extra=f"\\t(0,600,\\frz{rr.choice((-75, 75))})\\t(300,600,\\alpha&HFF&)", glow=2)
        put(L, c, FRONT, A, A + 0.15, rect(sx0, y - 3 * p, sx1, y + 3 * p), WHITE, a=0x60, glow=6, extra="\\t(0,150,\\alpha&HFF&)")
    _late(L, late)


def V_birds(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.2
        rr = random.Random(L.idx * 11)
        for k, g in enumerate(span[:6]):
            side = k % 2 == 1
            x0 = _side(G, 20, right=side, gap=34)
            y0 = G['cy']
            x1 = x0 + (60 if side else -60) + rr.uniform(-20, 20)
            y1 = G['top']
            t0 = g.a
            dur = 0.9
            for f, (a, b) in enumerate(steps(t0, t0 + dur, 6)):
                u0, u1 = f / 6, (f + 1) / 6
                mv(L, c, FRONT, a, b, bitmap(BIRD_U if f % 2 == 0 else BIRD_D, 0, 0, p), WHITE,
                   x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1,
                   extra="\\t(%d,%d,\\alpha&HFF&)" % (ms(b - a) // 2, ms(b - a)) if f == 5 else '', glow=2)
    _late(L, late)


def V_drift(c):
    rr = random.Random(len(c.span) * 23)
    for g in _real(c.span):
        dx, dy, rz = rr.uniform(-4, 4), rr.uniform(-9, -4), rr.uniform(-5, 5)
        add(g, (g.a, {}), (g.a + 0.4, dict(dx=dx, dy=dy, rz=rz)), (g.a + 0.9, dict(dx=dx * 0.6, dy=dy * 0.7, rz=-rz * 0.4)),
            (g.t_out, dict(dx=dx * 0.6, dy=dy * 0.7)))


# ================================================================ L44 足りないものを埋め合うように
PIECE = [".##.##.", "#######", "######.", "#######", ".#####.", "##.###.", "#######"]


def V_puzzle(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 0.9
        gl = G['gl']
        for g in span:
            k = gl.index(g)
            if k + 1 >= len(gl):
                continue
            nx = gl[k + 1]
            gx = (g.x + g.w / 2 + nx.x - nx.w / 2) / 2
            gy = G['rbt'] - 3.5 * p
            mv(L, c, FRONT, g.a + 0.02, T1, bitmap(PIECE, 0, 0, p), PINK if k % 2 else SKY, gx, G['top'], gx, gy,
               glow=3, extra=f"\\move({gx:.1f},{G['top']:.1f},{gx:.1f},{gy:.1f},0,160){_fade(g.a, T1, 0.06, 0.15)}")
    _late(L, late)


# ================================================================ L45 疑いもせず支えあいながら
def V_lean(c):
    span = _real(c.span)
    for k, g in enumerate(span):
        sg = 1 if k % 2 == 0 else -1
        add(g, (g.a, {}), (g.a + 0.2, dict(rz=5 * sg, dx=2 * sg)), (g.a + 0.4, dict(rz=3 * sg, dx=1 * sg)), (g.t_out, dict(rz=3 * sg, dx=sg)))


def V_plinth(c):
    L, P = c.line, c.P
    first, span = _once(c, '光台')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        y = G['cnb'] + 3
        if y + 2 * p > G['box'][3] - 2:
            y = G['box'][3] - 2 - 2 * p
        A, B = span[0].a, _sb(span[-1])
        n = max(2, int((B - A) / 0.1))
        for k, (a, b) in enumerate(steps(A, B, n)):
            u = (k + 1) / n
            w = (G['x1'] - G['x0'] + 30) * u / 2
            put(L, c, BACK, a, b if k < n - 1 else T1, rect(G['mx'] - w, y, G['mx'] + w, y + 1.6 * p), WHITE, a=0x30,
                glow=4, gcol=PINK, extra=_fade(a, T1, 0, 0.2) if k == n - 1 else '')
    _late(L, late)


# ================================================================ L46 サヨナラ僕らはきっと生まれ変われるから
CARD = ["#####", "#...#", "#.#.#", "#...#", "#####"]


def V_shuffle(c):
    for g in _real(c.span):
        a = g.a
        add(g, (a, {}), (a + 0.07, dict(sx=-0.95)), (a + 0.14, dict(sx=0.08)), (a + 0.22, {}))


def V_cardfan(c):
    L, P = c.line, c.P
    first, span = _once(c, '牌扇')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.6
        A = span[0].a
        for side in (False, True):
            x0 = _side(G, 10, right=side, gap=30)
            for k in range(5):
                ang = math.radians(-70 + k * 25) if side else math.radians(-110 - k * 25)
                r = 70 + 10 * k
                x1, y1 = x0 + r * math.cos(ang), G['cy'] + r * math.sin(ang) * 0.8
                x1 = max(G['lo'], min(G['hi'], x1))
                y1 = max(G['top'], y1)
                t = A + 0.06 * k
                mv(L, c, BACK, t, t + 0.8, bitmap(CARD, 0, 0, p), WHITE if k % 2 else PINK, x0, G['cy'], x1, y1, glow=3,
                   extra=f"\\frz{(k - 2) * 12}\\t(0,300,\\frz{(k - 2) * 24})\\t(450,800,\\alpha&HFF&)")
    _late(L, late)


# ================================================================ L47 悲しみに手を振るんでしょう
def V_wave(c):
    for g in _real(c.span):
        a = g.a
        add(g, (a, {}), (a + 0.12, dict(rz=-9)), (a + 0.26, dict(rz=7)), (a + 0.4, dict(rz=-4)), (a + 0.52, dict(rz=2)), (a + 0.62, {}))


def V_tearstar(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        p = G['p']
        for g in span:
            y0 = g.y - G['fs'] * 0.3
            y1 = G['top'] - 4
            t = _sb(g)
            mv(L, c, FRONT, t, t + 0.4, bitmap([".#.", "###", ".#."], 0, 0, p), SKY, g.x + g.w * 0.4, y0, g.x + g.w * 0.4, y1,
               glow=3, extra="\\fad(60,0)")
            mv(L, c, FRONT, t + 0.4, min(_line_end(L), t + 1.1), bitmap(SPARK, 0, 0, p), WHITE, g.x + g.w * 0.4, y1,
               g.x + g.w * 0.4, y1, glow=4, extra="\\fscx40\\fscy40\\t(0,100,\\fscx100\\fscy100)\\fad(0,250)")
    _late(L, late)


# ================================================================ L48 そしていつか
def V_clock(c):
    L, P = c.line, c.P
    first, span = _once(c, '钟面')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.1
        r = 6.5 * p
        x = _side(G, 2 * r, right=False, gap=46)
        y = G['cy']
        rim = ''.join(sq(x + r * math.cos(i * math.tau / 32), y + r * math.sin(i * math.tau / 32), p) for i in range(32))
        rim += ''.join(sq(x + (r - 1.6 * p) * math.cos(i * math.tau / 12), y + (r - 1.6 * p) * math.sin(i * math.tau / 12), p * 0.8)
                       for i in range(12))
        put(L, c, FRONT, T0, T1, rim, PALE, a=0x10, glow=3, extra=_fade(T0, T1))
        A, B = span[0].a, _sb(span[-1])
        n = 12
        for k, (a, b) in enumerate(steps(A, B, n)):
            th = -math.pi / 2 + (k + 1) * math.tau / n
            d = ''.join(sq(x + rr * math.cos(th), y + rr * math.sin(th), p) for rr in [i * p for i in range(int(r / p) - 1)])
            put(L, c, FRONT, a if k else T0, b if k < n - 1 else T1, d, WHITE, glow=3)
    _late(L, late)


def V_tick(c):
    for g in _real(c.span):
        a = g.a
        add(g, (a, {}), (a + 0.04, dict(sx=0.16, sy=0.16)), (a + 0.12, {}))


# ================================================================ L49 空っぽのままの心に灯りをともすように
FLAME1 = ["..#..", ".###.", ".###.", "#####", ".###."]
FLAME2 = [".#...", "..##.", ".###.", "#####", ".###."]


def V_flame(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        G = _geo(L, P)
        p = G['p'] * 1.3
        y = max(G['top'] + 3 * p, G['rbt'] - 4 * p)
        for k, g in enumerate(span):
            a = g.a
            b = span[k + 1].a if k + 1 < len(span) else _sb(g) + 0.2
            for f, (ta, tb) in enumerate(steps(a, b, max(1, int((b - a) / 0.08)))):
                put(L, c, FRONT, ta, tb, bitmap(FLAME1 if f % 2 == 0 else FLAME2, g.x, y, p), GOLD, glow=5, gcol=DAWN)
    _late(L, late)


def V_warm(c):
    for g in _real(c.span):
        g.glow = max(g.glow, 1.0)
        add(g, (g.a, {}), (g.a + 0.1, dict(sx=0.05, sy=0.05)), (g.a + 0.3, {}))


# ================================================================ L50 とぎれとぎれの
def V_type(c):
    L = c.line
    for g in _real(c.span):
        a = g.a
        add(g, (g.t_in, dict(am=-1)), (a - 0.03, dict(am=-1)), (a - 0.029, dict(dy=3, sy=0.1)), (a + 0.06, {}))


def V_ruled(c):
    L, P = c.line, c.P
    first, span = _once(c, '纸行')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        xa = G['x0'] - 10
        for k, g in enumerate(span):
            xb = g.x + g.w / 2 + 6
            nxt = span[k + 1].a if k + 1 < len(span) else T1
            for yy in (G['rbt'] - 3 * p, G['cy'] + G['fs'] * 0.56):
                put(L, c, BACK, g.a, nxt if k + 1 < len(span) else T1, rect(xa, yy, xb, yy + p * 0.6), PALE, a=0x60,
                    extra=_fade(g.a, T1, 0, 0.2) if k + 1 == len(span) else '')
    _late(L, late)


# ================================================================ L51 言葉を探して繋ぎ止めた
def V_bubbles(c):
    L, span, P = c.line, _real(c.span), c.P
    words = c.P.setdefault('_bubble', {}).setdefault(id(L), [])

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        sx0 = min(g.x - g.w / 2 for g in span)
        sx1 = max(g.x + g.w / 2 for g in span)
        bw, bh = min(sx1 - sx0, 90), 5 * p
        cx = (sx0 + sx1) / 2
        y1 = G['rbt'] - 4 * p
        y0 = y1 - bh
        if y0 < G['top']:
            y0, y1 = G['top'], G['top'] + bh
        d = rect(cx - bw / 2, y0, cx + bw / 2, y0 + p) + rect(cx - bw / 2, y1 - p, cx + bw / 2, y1) + \
            rect(cx - bw / 2, y0, cx - bw / 2 + p, y1) + rect(cx + bw / 2 - p, y0, cx + bw / 2, y1) + \
            rect(cx - 2 * p, y1, cx, y1 + 2 * p)
        dots = ''.join(sq(cx - bw / 4 + i * bw / 4, (y0 + y1) / 2, p * 1.2) for i in range(3))
        a = span[0].a
        mv(L, c, FRONT, a, T1, d + dots, WHITE, 0, 0, 0, 0, glow=3,
           extra=f"\\org({cx:.0f},{y1:.0f})\\fscx20\\fscy20\\t(0,120,\\fscx100\\fscy100){_fade(a, T1, 0, 0.15)}")
        for (px, py) in words:
            n = max(2, int(abs(cx - px) / (4 * p)))
            dl = ''.join(sq(px + (cx - px) * (i + 0.5) / n, py, p * 0.7) for i in range(n))
            put(L, c, BACK, a + 0.1, T1, dl, PALE, a=0x40, extra=_fade(a, T1, 0.15, 0.15))
        words.append((cx, (y0 + y1) / 2))
    _late(L, late)


# ================================================================ L52 それでもたった二人の世界は続いて行くんだ
def V_globe(c):
    L, P = c.line, c.P
    first, span = _once(c, '地球')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.1
        r = 7 * p
        x = _side(G, 2 * r, right=True, gap=46)
        y = G['cy']
        n = max(2, int((T1 - span[0].a) / 0.12))
        for k, (a, b) in enumerate(steps(span[0].a, T1, n)):
            d = ''
            for i in range(int(-r / p), int(r / p) + 1):
                for j in range(int(-r / p), int(r / p) + 1):
                    if i * i + j * j > (r / p) ** 2:
                        continue
                    lat = j / (r / p)
                    w = math.sqrt(max(0.0, 1 - lat * lat))
                    lon = math.asin(max(-1, min(1, i / (r / p) / max(0.2, w)))) + k * 0.35
                    if math.sin(lon * 2) + 0.5 * math.cos(lat * 4) > 0.4:
                        d += sq(x + i * p, y + j * p, p)
            rim = ''.join(sq(x + r * math.cos(i * math.tau / 30), y + r * math.sin(i * math.tau / 30), p * 0.8) for i in range(30))
            put(L, c, FRONT, a, b, rim, SKY, a=0x20, glow=3, gcol=SKY)
            put(L, c, FRONT, a, b, d, (150, 230, 190), a=0x10)
    _late(L, late)


def V_road(c):
    L, P = c.line, c.P
    first, span = _once(c, '远路')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        vx, vy = _side(G, 10, right=False, gap=150), G['top'] + 6
        ox = G['x0'] - 34
        oy = G['cy'] + G['fs'] * 0.4
        if ox - vx < 40:
            return
        A, B = span[0].a, _sb(span[-1])
        n = 10
        for k in range(n):
            u0, u1 = k / n, (k + 0.5) / n
            for off in (-1, 1):
                xa = ox + (vx - ox) * u0
                ya = oy + (vy - oy) * u0 + off * 10 * (1 - u0)
                xb = ox + (vx - ox) * u1
                yb = oy + (vy - oy) * u1 + off * 10 * (1 - u1)
                d = f"m {xa:.1f} {ya - p * (1 - u0):.1f} l {xb:.1f} {yb - p * 0.5:.1f} {xb:.1f} {yb + p * 0.5:.1f} {xa:.1f} {ya + p * (1 - u0):.1f} "
                t = A + (B - A) * k / n
                put(L, c, BACK, t, T1, d, PALE, a=0x30 + 0x8 * k, extra=_fade(t, T1, 0.15, 0.2))
    _late(L, late)


# ================================================================ L53 空に祈るように
def V_constellation(c):
    L, P = c.line, c.P
    first, span = _once(c, '星座')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        rr = random.Random(L.idx * 19)
        pts = []
        for g in span:
            x = g.x + rr.uniform(-g.w * 0.3, g.w * 0.3)
            y = rr.uniform(G['top'], max(G['top'] + 4, G['rbt'] - 6))
            put(L, c, FRONT, g.a, T1, bitmap(SPARK, x, y, p * 0.9), WHITE, glow=4, extra=f"\\fad(80,200)")
            if pts:
                px, py = pts[-1]
                n = max(2, int(math.hypot(x - px, y - py) / (3 * p)))
                d = ''.join(sq(px + (x - px) * i / n, py + (y - py) * i / n, p * 0.6) for i in range(1, n))
                put(L, c, BACK, g.a, T1, d, PALE, a=0x50, extra=_fade(g.a, T1, 0.15, 0.2))
            pts.append((x, y))
    _late(L, late)


def V_rainbow_sweep(c):
    """虹扫: Shiro's hair colours, as bands across the glyph (top white to sky at the bottom), swept in from the left in
    four steps as the glyph is sung."""
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            j0 = min(j for _, j in keys)
            j1 = max(j for _, j in keys)
            i0 = min(i for i, _ in keys)
            i1 = max(i for i, _ in keys)
            n = len(HAIR)
            for k, (a, b) in enumerate(steps(g.a, g.a + 0.28, 4)):
                lim = i0 + (i1 - i0 + 1) * (k + 1) / 4
                bands = [set() for _ in range(n)]
                for i, j in keys:
                    if i < lim:
                        u = (j - j0) / max(1, j1 - j0)
                        bands[min(n - 1, int(u * n))].add((i, j))
                for q, bd in enumerate(bands):
                    if bd:
                        put(L, c, FRONT, a, b if k < 3 else T1, ''.join(sq(*at(i, j), p) for i, j in bd), HAIR[q],
                            extra=f"\\fad(0,{ms(min(0.2, T1 - a))})" if k == 3 else '')
    _late(L, late)


# ================================================================ L54 どうか永遠に…
def V_infinity(c):
    L, P = c.line, c.P
    first, span = _once(c, '无限')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        a_ = 9 * p
        x = _side(G, 4 * a_, right=True, gap=46)
        y = G['cy']
        A = span[0].a
        n = 40
        for i in range(n):
            th = i * math.tau / n
            den = 1 + math.sin(th) ** 2
            px, py = x + 2 * a_ * math.cos(th) / den, y + 2 * a_ * math.sin(th) * math.cos(th) / den
            t = A + 0.03 * i
            put(L, c, FRONT, t, T1, sq(px, py, p * 1.2), WHITE if i % 3 else PINK, glow=3, extra=_fade(t, T1, 0.05, 0.3))
    _late(L, late)


def V_stardust(c):
    L, span, P = c.line, _real(c.span), c.P

    def late():
        T1 = _line_end(L)
        rr = random.Random(L.idx * 29)
        t0 = max(_sb(span[-1]) + 0.1, T1 - 0.9)
        for g in span:
            add(g, (t0, {}), (t0 + 0.5, dict(am=-1)))
            p, keys, at = _grid(g, P)
            for i, j in keys:
                if rr.random() > 0.5:
                    continue
                x, y = at(i, j)
                s = t0 + rr.uniform(0, 0.4)
                mv(L, c, FRONT, s, min(T1 + 0.3, s + 0.8), sq(0, 0, p), WHITE if rr.random() > 0.3 else PINK, x, y,
                   x + rr.uniform(-10, 10), y - rr.uniform(20, 50), extra="\\t(200,800,\\alpha&HFF&)")
    _late(L, late)


NGNL9_VERBS = {
    '地平': V_horizon, '曙升': V_dawnrise, '光缝': V_rays, '光尾': V_lighttail, '放大镜': V_lens, '微缩': V_shrink,
    '光环': V_halo, '羽落': V_feathers, '对焦': V_focus, '沉升': V_sinkrise, '蓄力': V_charge, '趋近': V_approach,
    '星芒': V_sparkle, '顶光': V_spot, '暗场': V_dimrest, '颤': V_tremble, '拼片': V_shards, '信号': V_signal,
    '摩斯': V_morse, '转轮': V_reel, '锁扣': V_padlock, '眼睑': V_eyelid, '墨晕': V_bleed, '护盾': V_shield,
    '天灯': V_lanterns, '浮游': V_bob, '双星': V_twinstar, '晨晕': V_dawnfan, '锁链': V_chain, '合影': V_merge,
    '断链': V_chainbreak, '飞鸟': V_birds, '飘散': V_drift, '拼图': V_puzzle, '互倚': V_lean, '光台': V_plinth,
    '洗牌': V_shuffle, '牌扇': V_cardfan, '摆手': V_wave, '泪星': V_tearstar, '钟面': V_clock, '读秒': V_tick,
    '火苗': V_flame, '余温': V_warm, '打字': V_type, '纸行': V_ruled, '气泡': V_bubbles, '地球': V_globe,
    '远路': V_road, '星座': V_constellation, '虹扫': V_rainbow_sweep, '无限': V_infinity, '星尘': V_stardust,
}
