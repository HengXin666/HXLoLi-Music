"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v12 (2026-12-03), song-agnostic, default off, for a pixel face.

用户 2026-12-03 00:07: "现在所有句子的特效都是强烈缺失的. 你只把一些比较外在的物象或意象的字体特效给弄上去 ... 每一个字逐字的
特效 ... 是有所欠缺的" / "一般歌曲的高潮不是连续的几句话都是歌词的高潮吗? ... 后面其他的就索然无味". 00:16 同意: 贯穿整段
副歌的一层算这一段用一次, 三段副歌各用不同的一层.

逐·<式>: every glyph of the line is redrawn from its own font pixels at three moments, one form per line:
    enter  the glyph builds itself out of its pixels while the line opens (it is hidden until built, whole before it is sung)
    sing   on its note the pixels do one thing for about 0.3 s
    after  (some forms) what stays on the glyph until the line leaves
A form = (enter, sing, after); FORMS names one per line. Building blocks of the first half (A) and the second half (B)
are separate sets, so the halves never share a look.

金缘: section layer of the second chorus - each sung glyph keeps a thin gold pixel rim round its outer silhouette.
"""
import math
import random
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_draw import ms
from kfx_verbs_ngnl6 import sq, rect, put, mv, steps, _line_end, MAG, PINK, PALE, WHITE, INK, FRONT, BACK
from kfx_verbs_ngnl8 import _grid, _ring, SKY, LAV, HAIR, RED

GOLD = (255, 222, 150)
CYAN = (120, 235, 255)
GREEN = (150, 255, 170)
DIM = (120, 70, 140)


# ---------------------------------------------------------------- helpers
def hide(g, t0, t1):
    """the glyph is not drawn from t0 to t1 (its pixels are); keys 20 ms apart so they survive centisecond rounding."""
    add(g, (t0 - 0.02, {}), (t0, dict(am=-1)), (t1 - 0.02, dict(am=-1)), (t1, {}))


def _pix(g, P):
    p, keys, at = _grid(g, P)
    return p, sorted(keys), at


def _path(ks, at, p, dx=0.0, dy=0.0, s=1.0, f=None):
    """one path of the cells ks (f(i, j) -> (dx, dy) moves each cell on its own)."""
    out = []
    for i, j in ks:
        x, y = at(i, j)
        if f:
            ex, ey = f(i, j)
            x, y = x + ex, y + ey
        out.append(sq(x + dx, y + dy, p * s * 0.96))
    return ''.join(out)


def _bbox(ks):
    return min(i for i, _ in ks), max(i for i, _ in ks), min(j for _, j in ks), max(j for _, j in ks)


def _cen(ks):
    i0, i1, j0, j1 = _bbox(ks)
    return (i0 + i1) / 2, (j0 + j1) / 2


def _edge(ks):
    s = set(ks)
    return [(i, j) for i, j in ks if any((i + a, j + b) not in s for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]


def _rank(ks, key):
    """split cells into n ordered groups by key (ties kept together)."""
    return sorted(ks, key=key)


def _chunks(seq, n):
    m = len(seq)
    return [seq[m * k // n: m * (k + 1) // n] for k in range(n)]


def _sb(g):
    return g.b if g.b > g.a else g.a + 0.25


class Ctx:
    def __init__(self, L, c, g, P, k):
        self.L, self.c, self.g, self.P, self.k = L, c, g, P, k
        self.p, self.ks, self.at = _pix(g, P)
        self.rr = random.Random(L.idx * 101 + k)
        self.end = _line_end(L)

    def put(self, t0, t1, ks, col, dx=0, dy=0, s=1.0, f=None, a=0, glow=0, layer=FRONT, extra=''):
        if ks and t1 > t0:
            put(self.L, self.c, layer, t0, t1, _path(ks, self.at, self.p, dx, dy, s, f), col, a=a, glow=glow, extra=extra)

    def build(self, t0, t1, groups, col=WHITE, lead=PINK, f=None, glow=2):
        """groups appear one after another between t0 and t1; the newest group is drawn in lead; all stay to t1."""
        n = len(groups)
        sofar = []
        for q, ((a, b), grp) in enumerate(zip(steps(t0, t1, n), groups)):
            if sofar:
                self.put(a, b, sofar, col, f=f)
            self.put(a, b, grp, lead, f=f, glow=glow)
            sofar = sofar + list(grp)


def _win(L, g, k):
    """the enter window: from the line's entrance, staggered by glyph, built 0.05 s before its note."""
    ts = g.t_in + 0.025 * k
    te = min(ts + 0.45, g.a - 0.05)
    if te - ts < 0.16:
        return None
    return ts, te


# ================================================================ enter, first half (A)
def eA_crt(x, ts, te):
    """CRT: a bright middle row, rows open outwards from it."""
    jc = _cen(x.ks)[1]
    order = _rank(x.ks, lambda ij: abs(ij[1] - jc))
    x.build(ts, te, _chunks(order, 6), lead=WHITE)


def eA_dissolve(x, ts, te):
    order = list(x.ks)
    x.rr.shuffle(order)
    x.build(ts, te, _chunks(order, 6), lead=PALE, glow=0)


def eA_rain(x, ts, te):
    """each column drops in from above, columns one after another from the left."""
    i0, i1, _, _ = _bbox(x.ks)
    cols = {}
    for i, j in x.ks:
        cols.setdefault(i, []).append((i, j))
    n = i1 - i0 + 1
    for i, grp in cols.items():
        a = ts + (te - ts) * 0.6 * (i - i0) / max(1, n)
        b = a + (te - ts) * 0.4
        for q, (u, v) in enumerate(steps(a, b, 3)):
            x.put(u, v, grp, PALE if q < 2 else WHITE, dy=-(2 - q) * 10 * x.p / 4)
        x.put(b, te, grp, WHITE)


def eA_stroke(x, ts, te):
    """the glyph is written: pixels grow from the top-left pixel along the strokes, a pink head in front."""
    s = set(x.ks)
    order, seen = [], set()
    for st in sorted(x.ks, key=lambda ij: (ij[1], ij[0])):
        if st in seen:
            continue
        todo = [st]
        seen.add(st)
        while todo:
            cur = todo.pop(0)
            order.append(cur)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    nb = (cur[0] + a, cur[1] + b)
                    if nb in s and nb not in seen:
                        seen.add(nb)
                        todo.append(nb)
    x.build(ts, te, _chunks(order, 8), lead=PINK)


def eA_mosaic(x, ts, te):
    """coarse 4-cell blocks, then 2-cell blocks, then the glyph."""
    p = x.p
    for (a, b), m in zip(steps(ts, te, 3), (4, 2, 1)):
        blocks = {(i // m, j // m) for i, j in x.ks}
        d = ''
        for bi, bj in blocks:
            cx, cy = x.at(bi * m + (m - 1) / 2, bj * m + (m - 1) / 2)
            d += sq(cx, cy, p * m * 0.96)
        put(x.L, x.c, FRONT, a, b, d, WHITE if m == 1 else PALE, a=0 if m == 1 else 0x30)


def eA_outline(x, ts, te):
    """only the outline first (hollow), the inside fills afterwards."""
    e = _edge(x.ks)
    inner = [k for k in x.ks if k not in set(e)]
    m = ts + (te - ts) * 0.55
    x.build(ts, m, _chunks(e, 3), col=PINK, lead=WHITE)
    x.put(m, te, e, WHITE)
    if inner:
        x.build(m, te, _chunks(sorted(inner, key=lambda ij: -ij[1]), 2), lead=PINK)


def eA_interlace(x, ts, te):
    """even rows slide in from the left, odd rows from the right."""
    off = 8 * x.p
    for q, (a, b) in enumerate(steps(ts, te, 5)):
        u = (4 - q) / 4
        x.put(a, b, x.ks, PALE if q < 4 else WHITE, f=lambda i, j: ((-off if j % 2 == 0 else off) * u, 0))


def eA_rise(x, ts, te):
    """rows rise from below the line, the bottom row first, and stack."""
    _, _, j0, j1 = _bbox(x.ks)
    rows = {}
    for i, j in x.ks:
        rows.setdefault(j, []).append((i, j))
    n = j1 - j0 + 1
    for j, grp in rows.items():
        a = ts + (te - ts) * 0.55 * (j1 - j) / max(1, n)
        b = a + (te - ts) * 0.45
        for q, (u, v) in enumerate(steps(a, b, 3)):
            x.put(u, v, grp, PALE, dy=(2 - q) * 3 * x.p)
        x.put(b, te, grp, WHITE)


def eA_dot(x, ts, te):
    """every pixel starts as a pin-point and grows to a full cell."""
    for q, (a, b) in enumerate(steps(ts, te, 5)):
        x.put(a, b, x.ks, WHITE if q == 4 else PALE, s=0.2 + 0.2 * q, glow=2 if q == 4 else 0)


def eA_checker(x, ts, te):
    """the black squares of a chess board first, then the white ones."""
    a_ = [k for k in x.ks if (k[0] + k[1]) % 2 == 0]
    b_ = [k for k in x.ks if (k[0] + k[1]) % 2]
    m = (ts + te) / 2
    x.put(ts, m, a_, PINK, glow=2)
    x.put(m, te, a_, WHITE)
    x.put(m, te, b_, PALE, glow=2)


def eA_radial(x, ts, te):
    """from the glyph's centre outwards in rings, the outer ring pink."""
    ci, cj = _cen(x.ks)
    order = _rank(x.ks, lambda ij: math.hypot(ij[0] - ci, ij[1] - cj))
    x.build(ts, te, _chunks(order, 6), lead=PINK)


def eA_scan(x, ts, te):
    """a bright bar sweeps left to right; the glyph is lit behind it."""
    i0, i1, j0, j1 = _bbox(x.ks)
    n = 6
    for q, (a, b) in enumerate(steps(ts, te, n)):
        lim = i0 + (i1 - i0 + 1) * (q + 1) / n
        x.put(a, b, [k for k in x.ks if k[0] < lim], WHITE)
        bx, _ = x.at(lim - 0.5, 0)
        _, y0 = x.at(0, j0 - 1)
        _, y1 = x.at(0, j1 + 1)
        put(x.L, x.c, FRONT, a, b, rect(bx - x.p * 0.5, y0, bx + x.p * 0.5, y1), PINK, glow=3)


def eA_noise(x, ts, te):
    """noise pixels flicker in the glyph's box and settle into the glyph (binary 0/1 resolving)."""
    i0, i1, j0, j1 = _bbox(x.ks)
    box = [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
    s = set(x.ks)
    for q, (a, b) in enumerate(steps(ts, te, 6)):
        keep = 0.35 + 0.13 * q
        lit = [k for k in box if (k in s and x.rr.random() < keep) or (k not in s and x.rr.random() < 0.22 * (5 - q) / 5)]
        x.put(a, b, lit, WHITE if q == 5 else CYAN)


def eA_halves(x, ts, te):
    """the top half comes down from above, the bottom half up from below; they meet."""
    _, _, j0, j1 = _bbox(x.ks)
    jm = (j0 + j1) / 2
    top = [k for k in x.ks if k[1] <= jm]
    bot = [k for k in x.ks if k[1] > jm]
    for q, (a, b) in enumerate(steps(ts, te, 5)):
        u = (4 - q) / 4 * 6 * x.p
        x.put(a, b, top, WHITE, dy=-u)
        x.put(a, b, bot, PINK if q < 4 else WHITE, dy=u)


def eA_zoomin(x, ts, te):
    """the pixel grid starts spread apart (each cell far from its neighbours) and closes up."""
    ci, cj = _cen(x.ks)
    for q, (a, b) in enumerate(steps(ts, te, 5)):
        k = 1.9 - 0.225 * q
        x.put(a, b, x.ks, WHITE if q == 4 else PALE, f=lambda i, j: ((i - ci) * x.p * (k - 1), (j - cj) * x.p * (k - 1)))


# ================================================================ enter, second half (B)
def eB_level(x, ts, te):
    """the glyph fills from the bottom like a rising water / sunrise level; the level line glows."""
    _, _, j0, j1 = _bbox(x.ks)
    n = 6
    for q, (a, b) in enumerate(steps(ts, te, n)):
        lim = j1 + 1 - (j1 - j0 + 1) * (q + 1) / n
        x.put(a, b, [k for k in x.ks if k[1] >= lim], GOLD if q < n - 1 else WHITE)
        lv = [k for k in x.ks if lim - 1 <= k[1] < lim]
        x.put(a, b, lv, WHITE, glow=3)


def eB_bloomgrow(x, ts, te):
    """each pixel lands as a big bright square that shrinks onto its cell."""
    order = list(x.ks)
    x.rr.shuffle(order)
    grps = _chunks(order, 4)
    for q, grp in enumerate(grps):
        a = ts + (te - ts) * q / 5
        for r, (u, v) in enumerate(steps(a, a + (te - ts) * 0.35, 3)):
            x.put(u, v, grp, WHITE, s=2.4 - 0.6 * r, a=0x60 - 0x20 * r)
        x.put(a + (te - ts) * 0.35, te, grp, WHITE)


def eB_bits(x, ts, te):
    """each pixel first shows as a hollow square, then fills."""
    p = x.p
    order = sorted(x.ks, key=lambda ij: (ij[0] + ij[1]))
    m = ts + (te - ts) * 0.5
    d = ''
    for i, j in order:
        cx, cy = x.at(i, j)
        h, w = p * 0.48, p * 0.16
        d += rect(cx - h, cy - h, cx + h, cy - h + w) + rect(cx - h, cy + h - w, cx + h, cy + h) + \
            rect(cx - h, cy - h, cx - h + w, cy + h) + rect(cx + h - w, cy - h, cx + h, cy + h)
    put(x.L, x.c, FRONT, ts, m, d, SKY)
    x.build(m, te, _chunks(order, 3), lead=SKY, glow=0)


def eB_focusring(x, ts, te):
    """a ring of pixels three cells out tightens onto the glyph, which fades in inside it."""
    for q, (a, b) in enumerate(steps(ts, te, 4)):
        r = 3 - q
        if r > 0:
            x.put(a, b, sorted(_ring(set(x.ks), r)), GOLD, glow=2, a=0x20)
        x.put(a, b, x.ks, WHITE, a=[0xC0, 0x90, 0x50, 0][q])


def eB_lowdim(x, ts, te):
    """the glyph waits sunk and dim (L33: the low point before the climb)."""
    x.put(ts, te, x.ks, DIM, dy=4 * x.p, a=0x40)


def eB_echo3(x, ts, te):
    """three faint copies (left, right, above) slide together into one."""
    off = 7 * x.p
    for q, (a, b) in enumerate(steps(ts, te, 5)):
        u = (4 - q) / 4
        if q < 4:
            for dx, dy in ((-off, 0), (off, 0), (0, -off)):
                x.put(a, b, x.ks, LAV, dx=dx * u, dy=dy * u, a=0x70)
        x.put(a, b, x.ks, WHITE, a=0x80 - 0x20 * q)


def eB_weave(x, ts, te):
    """a needle runs the rows back and forth (serpentine) and leaves the pixels behind it."""
    order = sorted(x.ks, key=lambda ij: (ij[1], ij[0] if ij[1] % 2 == 0 else -ij[0]))
    x.build(ts, te, _chunks(order, 8), lead=GOLD)


def eB_gravity(x, ts, te):
    """the pixels lie as a heap on the baseline and leap up to their places on arcs (gathering the fragments)."""
    _, _, j0, j1 = _bbox(x.ks)
    for q, (a, b) in enumerate(steps(ts, te, 6)):
        u = q / 5

        def f(i, j, u=u):
            h = (j1 + 1 - j) * x.p
            return 0, h * (1 - u) - math.sin(u * math.pi) * 3 * x.p
        x.put(a, b, x.ks, WHITE if q == 5 else PALE, f=f)


def eB_flipcells(x, ts, te):
    """a flip-dot board: each pixel turns over (thin -> square) in a wave from the left."""
    i0, i1, _, _ = _bbox(x.ks)
    for q, (a, b) in enumerate(steps(ts, te, 6)):
        front = i0 + (i1 - i0 + 3) * q / 5
        d = ''
        for i, j in x.ks:
            w = max(0.0, min(1.0, (front - i) / 3))
            if w <= 0:
                continue
            cx, cy = x.at(i, j)
            d += rect(cx - x.p * 0.48 * w, cy - x.p * 0.48, cx + x.p * 0.48 * w, cy + x.p * 0.48)
        put(x.L, x.c, FRONT, a, b, d, WHITE if q == 5 else GOLD)


def eB_tetris(x, ts, te):
    """rows fall in as blocks from the top, the bottom row lands first and the stack builds up."""
    _, _, j0, j1 = _bbox(x.ks)
    rows = sorted({j for _, j in x.ks}, reverse=True)
    n = len(rows)
    landed = []
    for q, j in enumerate(rows):
        grp = [k for k in x.ks if k[1] == j]
        a = ts + (te - ts) * q / (n + 1)
        b = ts + (te - ts) * (q + 1) / (n + 1)
        x.put(a, b, grp, CYAN, dy=-(j - j0 + 2) * x.p * 0.5)
        if landed:
            x.put(a, b, landed, WHITE)
        landed += grp
    x.put(ts + (te - ts) * n / (n + 1), te, landed, WHITE)


def eB_warp(x, ts, te):
    """rows swing on a sine wave that calms down to a straight glyph."""
    for q, (a, b) in enumerate(steps(ts, te, 6)):
        amp = (5 - q) / 5 * 3 * x.p
        x.put(a, b, x.ks, WHITE if q == 5 else LAV, f=lambda i, j, amp=amp, q=q: (amp * math.sin(j * 0.8 + q * 1.3), 0))


def eB_spiral(x, ts, te):
    """pixels appear along a spiral from the centre."""
    ci, cj = _cen(x.ks)
    order = _rank(x.ks, lambda ij: math.hypot(ij[0] - ci, ij[1] - cj) * 0.6 + (math.atan2(ij[1] - cj, ij[0] - ci) + math.pi) * 1.1)
    x.build(ts, te, _chunks(order, 7), lead=GOLD)


def eB_mirror(x, ts, te):
    """the glyph lies flipped under the line like a reflection and folds up into place."""
    _, _, j0, j1 = _bbox(x.ks)
    for q, (a, b) in enumerate(steps(ts, te, 5)):
        u = q / 4
        k = -1 + 2 * u
        base = j1 + 0.5
        x.put(a, b, x.ks, WHITE if q == 4 else SKY, a=0 if q == 4 else 0x50,
              f=lambda i, j, k=k, base=base: (0, (j + 0.5 - base) * (k - 1) * x.p))


def eB_columns(x, ts, te):
    """equaliser bars: each column shoots up from the baseline full height and drops back to its own pixels."""
    i0, i1, j0, j1 = _bbox(x.ks)
    bx = [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
    m = ts + (te - ts) * 0.45
    for q, (a, b) in enumerate(steps(ts, m, 3)):
        h = j1 - (j1 - j0) * (q + 1) / 3
        x.put(a, b, [k for k in bx if k[1] >= h and (k[0] - i0) % 2 == 0], PINK, a=0x40)
    for q, (a, b) in enumerate(steps(m, te, 3)):
        x.put(a, b, x.ks, WHITE)
        if q < 2:
            x.put(a, b, [k for k in bx if k not in set(x.ks) and (k[0] - i0) % 2 == 0 and k[1] > j0 + (j1 - j0) * (q + 1) / 3],
                  PINK, a=0x90)


# ================================================================ sing, first half (A)
def sA_bloom(x, a):
    for q, (u, v) in enumerate(steps(a, a + 0.3, 4)):
        x.put(u, v, x.ks, WHITE, s=1.6 - 0.15 * q, a=0x30 + 0x30 * q, glow=3)


def sA_sparkle(x, a):
    pick = x.rr.sample(list(x.ks), min(6, len(x.ks)))
    for q, (i, j) in enumerate(pick):
        u = a + 0.04 * q
        cx, cy = x.at(i, j)
        d = sq(cx, cy, x.p) + rect(cx - 2.5 * x.p, cy - x.p * 0.25, cx + 2.5 * x.p, cy + x.p * 0.25) + \
            rect(cx - x.p * 0.25, cy - 2.5 * x.p, cx + x.p * 0.25, cy + 2.5 * x.p)
        put(x.L, x.c, FRONT, u, u + 0.16, d, WHITE, glow=3, extra="\\t(80,160,\\alpha&HFF&)")


def sA_fillwave(x, a):
    """a pink colour fills the glyph from the bottom row up and drains."""
    _, _, j0, j1 = _bbox(x.ks)
    for q, (u, v) in enumerate(steps(a, a + 0.32, 5)):
        lim = j1 - (j1 - j0 + 1) * (q + 1) / 5
        x.put(u, v, [k for k in x.ks if k[1] > lim], SKY, glow=2)


def sA_shake(x, a):
    """the pixels jitter apart by a cell (static noise) and come back."""
    for q, (u, v) in enumerate(steps(a, a + 0.22, 4)):
        rr = random.Random(q * 7 + x.k)
        x.put(u, v, x.ks, CYAN if q < 3 else WHITE,
              f=(lambda i, j, rr=rr: (rr.choice((-1, 0, 1)) * x.p, rr.choice((-1, 0, 1)) * x.p)) if q < 3 else None)


def sA_ripple(x, a):
    """a ripple runs through the glyph left to right: columns bob up in turn."""
    i0, i1, _, _ = _bbox(x.ks)
    for q, (u, v) in enumerate(steps(a, a + 0.32, 6)):
        front = i0 + (i1 - i0 + 4) * q / 5
        x.put(u, v, x.ks, CYAN, glow=2, f=lambda i, j, front=front: (0, -2.2 * x.p * max(0.0, 1 - abs(i - front) / 2.5)))


def sA_negative(x, a):
    """negative: the glyph's box flashes solid and the glyph is cut out of it."""
    i0, i1, j0, j1 = _bbox(x.ks)
    s = set(x.ks)
    neg = [(i, j) for i in range(i0 - 1, i1 + 2) for j in range(j0 - 1, j1 + 2) if (i, j) not in s]
    hide(x.g, a, a + 0.2)
    x.put(a, a + 0.2, neg, PALE, extra="\\t(120,200,\\alpha&HC0&)")


def sA_poptop(x, a):
    """the top of the glyph jumps up and snaps back (the bottom stays)."""
    _, _, j0, j1 = _bbox(x.ks)
    jm = j0 + (j1 - j0) * 0.45
    top = [k for k in x.ks if k[1] <= jm]
    for q, (u, v) in enumerate(steps(a, a + 0.24, 4)):
        x.put(u, v, top, GOLD, dy=-(0, 3, 1.8, 0.6)[q] * x.p, glow=2)


def sA_scanbright(x, a):
    """a bright line runs down the glyph."""
    _, _, j0, j1 = _bbox(x.ks)
    rows = sorted({j for _, j in x.ks})
    for q, (u, v) in enumerate(steps(a, a + 0.26, len(rows))):
        x.put(u, v, [k for k in x.ks if abs(k[1] - rows[q]) <= 1], WHITE, glow=3)


def sA_glitch(x, a):
    """rows jump sideways for three frames, cyan and magenta copies split off."""
    rows = sorted({j for _, j in x.ks})
    hide(x.g, a, a + 0.18)
    for q, (u, v) in enumerate(steps(a, a + 0.18, 3)):
        rr = random.Random(q * 31 + x.k)
        sh = {j: rr.choice((-2, -1, 0, 0, 1, 2)) * x.p for j in rows}
        x.put(u, v, x.ks, CYAN, dx=-x.p, f=lambda i, j, sh=sh: (sh[j], 0), a=0x40)
        x.put(u, v, x.ks, MAG, dx=x.p, f=lambda i, j, sh=sh: (sh[j], 0), a=0x40)
        x.put(u, v, x.ks, WHITE, f=lambda i, j, sh=sh: (sh[j], 0))


def sA_heartbeat(x, a):
    ci, cj = _cen(x.ks)
    for q, (u, v) in enumerate(steps(a, a + 0.36, 6)):
        k = (1.18, 1.0, 1.12, 1.0, 1.04, 1.0)[q]
        x.put(u, v, x.ks, GOLD if k > 1.05 else WHITE, glow=2,
              f=lambda i, j, k=k: ((i - ci) * x.p * (k - 1), (j - cj) * x.p * (k - 1)), a=0x20)


def sA_splitopen(x, a):
    """the glyph opens along its waist (top up, bottom down), light in the gap, and closes."""
    _, _, j0, j1 = _bbox(x.ks)
    jm = (j0 + j1) / 2
    top = [k for k in x.ks if k[1] <= jm]
    bot = [k for k in x.ks if k[1] > jm]
    hide(x.g, a, a + 0.24)
    for q, (u, v) in enumerate(steps(a, a + 0.24, 4)):
        g_ = (0, 2, 1.4, 0.5)[q] * x.p
        x.put(u, v, top, WHITE, dy=-g_)
        x.put(u, v, bot, WHITE, dy=g_)
        if g_:
            i0, i1, _, _ = _bbox(x.ks)
            x0, y = x.at(i0, jm + 0.5)
            x1, _ = x.at(i1, jm + 0.5)
            put(x.L, x.c, FRONT, u, v, rect(x0 - x.p, y - g_ * 0.6, x1 + x.p, y + g_ * 0.6), PINK, glow=3)


def sA_stamp(x, a):
    """a big ghost of the glyph comes down and presses onto it."""
    ci, cj = _cen(x.ks)
    for q, (u, v) in enumerate(steps(a - 0.12, a + 0.08, 4)):
        k = 2.0 - 0.33 * q
        x.put(u, v, x.ks, PINK, a=0x60 + 0x10 * q, f=lambda i, j, k=k: ((i - ci) * x.p * (k - 1), (j - cj) * x.p * (k - 1)))
    x.put(a + 0.08, a + 0.2, x.ks, WHITE, glow=3, extra="\\t(0,120,\\alpha&HFF&)")


def sA_reform(x, a):
    """GAME OVER -> CONTINUE: the pixels blow apart and come back together."""
    ci, cj = _cen(x.ks)
    hide(x.g, a, a + 0.36)
    for q, (u, v) in enumerate(steps(a, a + 0.36, 6)):
        k = (0.8, 1.6, 2.0, 1.6, 0.8, 0.0)[q]
        x.put(u, v, x.ks, WHITE if q in (0, 5) else CYAN,
              f=lambda i, j, k=k: ((i - ci) * x.p * k * 0.6 + math.sin(i * 3.1 + j) * x.p * k,
                                     (j - cj) * x.p * k * 0.6 + math.cos(j * 2.3 + i) * x.p * k), glow=2 if q == 2 else 0)


def sA_checkflip(x, a):
    """the chess squares swap colours twice."""
    a_ = [k for k in x.ks if (k[0] + k[1]) % 2 == 0]
    b_ = [k for k in x.ks if (k[0] + k[1]) % 2]
    for q, (u, v) in enumerate(steps(a, a + 0.3, 4)):
        x.put(u, v, a_ if q % 2 == 0 else b_, WHITE, glow=2)
        x.put(u, v, b_ if q % 2 == 0 else a_, INK)


def sA_pulse(x, a):
    """rings of light push outwards from the glyph's outline."""
    s = set(x.ks)
    for q, (u, v) in enumerate(steps(a, a + 0.3, 3)):
        x.put(u, v, sorted(_ring(s, q + 1)), PINK, glow=2, a=0x20 + 0x30 * q)


def sA_extrude(x, a):
    """the glyph pulls a pixel 3D block out behind it, which stays."""
    for q in range(3):
        u = a + 0.05 * q
        x.put(u, x.end, x.ks, (MAG, (150, 20, 90), (90, 10, 60))[q], dx=(q + 1) * x.p * 0.6, dy=(q + 1) * x.p * 0.6,
              layer=BACK, extra=f"\\fad(60,{ms(min(0.2, x.end - u))})")


def sA_squeeze(x, a):
    """hugged tight: the glyph is squeezed together from the sides and lets go."""
    ci, _ = _cen(x.ks)
    hide(x.g, a, a + 0.3)
    for q, (u, v) in enumerate(steps(a, a + 0.3, 5)):
        k = (0.85, 0.72, 0.78, 0.9, 1.0)[q]
        x.put(u, v, x.ks, GOLD if q < 3 else WHITE, f=lambda i, j, k=k: ((i - ci) * x.p * (k - 1), 0), glow=2 if q == 1 else 0)


# ================================================================ sing, second half (B)
def sB_flare(x, a):
    """a long thin lens flare crosses the glyph's middle."""
    ci, cj = _cen(x.ks)
    cx, cy = x.at(ci, cj)
    for q, (u, v) in enumerate(steps(a, a + 0.3, 3)):
        w = (2.5, 5, 3)[q] * x.p * 4
        put(x.L, x.c, FRONT, u, v, rect(cx - w, cy - x.p * 0.3, cx + w, cy + x.p * 0.3), WHITE, glow=4, a=0x20 * q)
    x.put(a, a + 0.2, x.ks, GOLD, glow=2)


def sB_burst(x, a):
    """the outline pixels fly out from the glyph and fade; the glyph stays."""
    ci, cj = _cen(x.ks)
    e = _edge(x.ks)
    for q, (u, v) in enumerate(steps(a, a + 0.32, 4)):
        k = 0.4 + 0.5 * q
        x.put(u, v, e, GOLD if q < 2 else PALE, a=0x30 * q,
              f=lambda i, j, k=k: ((i - ci) * x.p * k, (j - cj) * x.p * k))


def sB_breathe(x, a):
    """every pixel shrinks to a dot and swells back (a little)."""
    for q, (u, v) in enumerate(steps(a, a + 0.3, 5)):
        x.put(u, v, x.ks, SKY if q < 3 else WHITE, s=(0.75, 0.5, 0.6, 0.85, 1.0)[q])
    hide(x.g, a, a + 0.3)


def sB_twinkle(x, a):
    """pixels light up one by one at random, like a field of stars."""
    order = list(x.ks)
    x.rr.shuffle(order)
    for q, ((u, v), grp) in enumerate(zip(steps(a, a + 0.3, 5), _chunks(order, 5))):
        x.put(u, v + 0.1, grp, WHITE, s=1.3, glow=3, extra="\\t(40,160,\\alpha&HFF&)")


def sB_riseup(x, a):
    """L33: the sunk glyph climbs into place row by row from the bottom, a white flash on arrival."""
    _, _, j0, j1 = _bbox(x.ks)
    hide(x.g, x.g.t_in, a + 0.3)
    for q, (u, v) in enumerate(steps(a - 0.02, a + 0.3, 6)):
        lim = j1 + 1 - (j1 - j0 + 1) * (q + 1) / 6
        up = [k for k in x.ks if k[1] >= lim]
        dn = [k for k in x.ks if k[1] < lim]
        x.put(u, v, up, WHITE if q < 5 else PALE, glow=2)
        x.put(u, v, dn, DIM, dy=4 * x.p, a=0x40)


def sB_zoomgrid(x, a):
    """the pixel grid opens apart and closes (the glyph breathes outward)."""
    ci, cj = _cen(x.ks)
    hide(x.g, a, a + 0.28)
    for q, (u, v) in enumerate(steps(a, a + 0.28, 4)):
        k = (1.25, 1.45, 1.2, 1.0)[q]
        x.put(u, v, x.ks, LAV if q < 3 else WHITE, f=lambda i, j, k=k: ((i - ci) * x.p * (k - 1), (j - cj) * x.p * (k - 1)))


def sB_drain(x, a):
    """the glyph lights white from the top and the light drains down out of it."""
    _, _, j0, j1 = _bbox(x.ks)
    for q, (u, v) in enumerate(steps(a, a + 0.32, 5)):
        lo = j0 + (j1 - j0 + 1) * q / 5
        x.put(u, v, [k for k in x.ks if k[1] >= lo], WHITE, glow=3)


def sB_cascade(x, a):
    """dominoes: each column drops a cell in turn and springs back."""
    i0, i1, _, _ = _bbox(x.ks)
    hide(x.g, a, a + 0.3)
    for q, (u, v) in enumerate(steps(a, a + 0.3, 6)):
        front = i0 + (i1 - i0 + 2) * q / 5
        x.put(u, v, x.ks, WHITE, f=lambda i, j, front=front: (0, x.p if 0 <= front - i < 2 else 0))


def sB_bars(x, a):
    """the glyph turns into equaliser bars for a beat: each column's pixels jump to the column's top."""
    cols = {}
    for i, j in x.ks:
        cols.setdefault(i, []).append(j)
    for q, (u, v) in enumerate(steps(a, a + 0.24, 3)):
        rr = random.Random(q + x.k * 3)
        d = []
        for i, js in cols.items():
            h = rr.randint(1, 4)
            d += [(i, min(js) - 1 - t) for t in range(h)]
        x.put(u, v, d, GOLD, a=0x30 * q, glow=2)


def sB_skew(x, a):
    """leaning together: rows slide into an italic and stand up again."""
    _, _, j0, j1 = _bbox(x.ks)
    jm = (j0 + j1) / 2
    hide(x.g, a, a + 0.3)
    for q, (u, v) in enumerate(steps(a, a + 0.3, 5)):
        k = (0.15, 0.3, 0.22, 0.1, 0.0)[q]
        x.put(u, v, x.ks, WHITE, f=lambda i, j, k=k: ((jm - j) * x.p * k, 0))


def sB_hollow(x, a):
    """the inside goes dark for a beat (only the outline glows), then fills from the centre."""
    e = _edge(x.ks)
    hide(x.g, a, a + 0.3)
    x.put(a, a + 0.14, e, GOLD, glow=3)
    ci, cj = _cen(x.ks)
    order = _rank(x.ks, lambda ij: math.hypot(ij[0] - ci, ij[1] - cj))
    sofar = list(e)
    for (u, v), grp in zip(steps(a + 0.14, a + 0.3, 3), _chunks(order, 3)):
        sofar += grp
        x.put(u, v, sofar, WHITE)


def sB_prism(x, a):
    """diagonal bands of Shiro's colours roll through the pixels."""
    for q, (u, v) in enumerate(steps(a, a + 0.3, 5)):
        bands = {}
        for i, j in x.ks:
            bands.setdefault((i + j + q * 2) // 3 % len(HAIR), []).append((i, j))
        for b_, ks in bands.items():
            x.put(u, v, ks, HAIR[b_], glow=1)


def sB_shadowdrop(x, a):
    """a dark copy drops out under the glyph and is pulled back in."""
    for q, (u, v) in enumerate(steps(a, a + 0.3, 4)):
        x.put(u, v, x.ks, (80, 30, 110), dy=(1.5, 3, 2, 0.8)[q] * x.p, layer=BACK, a=0x30)


def sB_trail(x, a):
    """motion trail: three fading copies trail to the left as if the glyph had just arrived."""
    for q, (u, v) in enumerate(steps(a, a + 0.3, 4)):
        for t in range(1, 4 - q):
            x.put(u, v, x.ks, LAV, dx=-t * 2.2 * x.p, a=0x40 + 0x30 * t)


# ================================================================ after
def aft_scanlines(x, b):
    """every other row is dimmed (the CRT keeps running)."""
    x.put(b, x.end, [k for k in x.ks if k[1] % 2], INK, a=0x90, extra=f"\\fad(150,{ms(min(0.2, x.end - b))})")


def aft_halftone(x, b):
    x.put(b, x.end, [k for k in x.ks if (k[0] + k[1]) % 2], INK, a=0xA0, extra=f"\\fad(150,{ms(min(0.2, x.end - b))})")


def aft_drip(x, b):
    """a pixel drips off the bottom of the glyph."""
    _, _, _, j1 = _bbox(x.ks)
    bot = [k for k in x.ks if k[1] == j1] or x.ks
    i, j = x.rr.choice(bot)
    cx, cy = x.at(i, j)
    mv(x.L, x.c, FRONT, b, min(x.end, b + 0.7), sq(0, 0, x.p * 0.9), SKY, cx, cy, cx, cy + 9 * x.p,
       extra="\\t(300,700,\\alpha&HFF&)")


def aft_under(x, b):
    """a pixel underline is drawn under the written glyph."""
    i0, i1, _, j1 = _bbox(x.ks)
    x.put(b, x.end, [(i, j1 + 2) for i in range(i0, i1 + 1)], PINK, glow=2, extra=f"\\fad(120,{ms(min(0.2, x.end - b))})")


def aft_glow(x, b):
    x.g.glow = max(getattr(x.g, 'glow', 0) or 0, 1.2)


def aft_shadow(x, b):
    x.put(b, x.end, x.ks, (80, 20, 70), dx=x.p, dy=x.p, layer=BACK, extra=f"\\fad(150,{ms(min(0.2, x.end - b))})")


ENTER = dict(crt=eA_crt, dissolve=eA_dissolve, rain=eA_rain, stroke=eA_stroke, mosaic=eA_mosaic, outline=eA_outline,
             interlace=eA_interlace, rise=eA_rise, dot=eA_dot, checker=eA_checker, radial=eA_radial, scan=eA_scan,
             noise=eA_noise, halves=eA_halves, zoomin=eA_zoomin,
             level=eB_level, bloomgrow=eB_bloomgrow, bits=eB_bits, focusring=eB_focusring, lowdim=eB_lowdim,
             echo3=eB_echo3, weave=eB_weave, gravity=eB_gravity, flipcells=eB_flipcells, tetris=eB_tetris,
             warp=eB_warp, spiral=eB_spiral, mirror=eB_mirror, columns=eB_columns)
SING = dict(bloom=sA_bloom, sparkle=sA_sparkle, fillwave=sA_fillwave, shake=sA_shake, ripple=sA_ripple,
            negative=sA_negative, poptop=sA_poptop, scanbright=sA_scanbright, glitch=sA_glitch, heartbeat=sA_heartbeat,
            splitopen=sA_splitopen, stamp=sA_stamp, reform=sA_reform, checkflip=sA_checkflip, pulse=sA_pulse,
            extrude=sA_extrude, squeeze=sA_squeeze,
            flare=sB_flare, burst=sB_burst, breathe=sB_breathe, twinkle=sB_twinkle, riseup=sB_riseup,
            zoomgrid=sB_zoomgrid, drain=sB_drain, cascade=sB_cascade, bars=sB_bars, skew=sB_skew, hollow=sB_hollow,
            prism=sB_prism, shadowdrop=sB_shadowdrop, trail=sB_trail)
AFTER = dict(scanlines=aft_scanlines, halftone=aft_halftone, drip=aft_drip, under=aft_under, glow=aft_glow,
             shadow=aft_shadow)

# one form per line: name -> (enter, sing, after)
FORMS = {
    '显像': ('crt', 'bloom', 'scanlines'),        # L00 誰
    '跑马': ('scan', 'sparkle', 'halftone'),      # L01 にも
    '镂空': ('outline', 'fillwave', None),        # L02 言えない
    '孤点': ('dissolve', 'shake', None),          # L03 孤独を抱えたまま
    '泪雨': ('rain', 'ripple', 'drip'),           # L04 1人で泣いてた
    '马赛克': ('mosaic', 'negative', None),       # L05 誰
    '针点': ('dot', 'poptop', None),              # L06 にも
    '笔顺': ('stroke', 'scanbright', 'under'),    # L07 上手に
    '隔行': ('interlace', 'glitch', None),        # L08 笑えない僕ら
    '合拢': ('halves', 'heartbeat', 'glow'),      # L09 2人出会って笑った
    '雪噪': ('noise', 'splitopen', None),         # L10 真夜中過ぎに 想像の奥に
    '收网': ('zoomin', 'shake', None),            # L11 どうしようもない
    '压印': ('radial', 'stamp', None),            # L12 気持ちをただ押しやって
    '续关': ('dissolve', 'reform', None),         # L13 サヨナラ ...
    '浮涟': ('rise', 'ripple', None),             # L14 悲しみに手を振るんでしょう
    '棋面': ('checker', 'checkflip', None),       # L15 そして いつか
    '点灯': ('dot', 'pulse', 'glow'),             # L16 空っぽの ... 灯り
    '断码': ('mosaic', 'glitch', None),           # L17 とぎれとぎれの
    '寻光': ('scan', 'pulse', None),              # L18 言葉を探して繋ぎ止めた
    '世界块': ('halves', 'extrude', None),        # L19 それでもたった二人の世界は
    '祈光': ('radial', 'bloom', None),            # L20 空に祈るように
    '永印': ('zoomin', 'stamp', 'shadow'),        # L21 どうか永遠に
    '黑白': ('noise', 'negative', None),          # L22 白・黒
    '二进': ('crt', 'checkflip', None),           # L23 壱・零
    '逼迫': ('rise', 'poptop', None),             # L24 僕らは選ぶ事を迫られてばかり
    '交错': ('interlace', 'sparkle', None),       # L25 そうして
    '残形': ('outline', 'splitopen', 'halftone'), # L26 残った
    '珍写': ('stroke', 'heartbeat', None),        # L27 大事な物を
    '紧抱': ('checker', 'squeeze', None),         # L28 壊れるほど抱きしめていた
    '晨线': ('level', 'flare', None),             # L29 明け方過ぎの
    '光落': ('bloomgrow', 'burst', None),         # L30 光の先に
    '微位': ('bits', 'breathe', None),            # L31 ほんの少しだけ
    '聚焦': ('focusring', 'twinkle', None),       # L32 未来が見えた気がして
    '回升': ('lowdim', 'riseup', None),           # L33 バカげた夢だって ...
    '近影': ('echo3', 'zoomgrid', None),          # L34 奇跡に近づくんでしょう
    '织光': ('weave', 'drain', None),             # L35 それは君の
    '拾片': ('gravity', 'cascade', None),         # L36 弱さの隣に ... 欠片だって
    '翻点': ('flipcells', 'bars', None),          # L37 とぎれとぎれの
    '落块': ('tetris', 'skew', None),             # L38 言葉を探して繋ぎ止めた
    '水纹': ('warp', 'hollow', None),             # L39 瞼の奥に滲んだ世界を守ってゆくんだ
    '旋祈': ('spiral', 'burst', None),            # L40 空に祈るように
    '倒影': ('mirror', 'prism', None),            # L41 君と誓う明日
    '重叠': ('echo3', 'shadowdrop', None),        # L42 不自由な思いが 重なり合ったら
    '解放': ('columns', 'flare', None),           # L43 そうさ誰より 自由になれた
    '补位': ('bits', 'drain', None),              # L44 足りないものを 埋め合うように
    '支柱': ('columns', 'skew', None),            # L45 疑いもせず 支えあいながら
    '再开': ('tetris', 'trail', None),            # L46 サヨナラ ...
    '挥线': ('weave', 'cascade', None),           # L47 悲しみに手を振るんでしょう
    '翻时': ('flipcells', 'bars', None),          # L48 そして いつか
    '灯位': ('level', 'twinkle', None),           # L49 空っぽの ... 灯り
    '镜断': ('mirror', 'breathe', None),          # L50 とぎれとぎれの
    '寻字': ('bloomgrow', 'zoomgrid', None),      # L51 言葉を探して繋ぎ止めた
    '续行': ('warp', 'trail', None),              # L52 それでもたった二人の世界は続いて行くんだ
    '星旋': ('spiral', 'prism', None),            # L53 空に祈るように
    '归焦': ('focusring', 'shadowdrop', None),    # L54 どうか永遠に…
}


def V_glyph(c):
    """逐·<式>: the line's per-glyph form (see FORMS)."""
    L, P = c.line, c.P
    name = next((a for a in c.args if a in FORMS), None)
    if name is None:
        raise ValueError(f"逐: 未知的式 {c.args}")
    en, si, af = FORMS[name]
    span = _real(c.span)
    allg = _real(L.glyphs)
    for g in span:
        k = allg.index(g) if g in allg else 0
        w = _win(L, g, k)
        if w and en:
            hide(g, g.t_in, w[1])       # from its first frame: a glyph shown until its staggered build starts flashes (issue #10)

    def late():
        for g in span:
            k = allg.index(g) if g in allg else 0
            x = Ctx(L, c, g, P, k)
            if not x.ks:
                continue
            w = _win(L, g, k)
            if w and en:
                ENTER[en](x, *w)
                if en == 'lowdim':
                    eB_lowdim(x, w[1], g.a)
            if si:
                SING[si](x, g.a)
            if af:
                AFTER[af](x, _sb(g) + 0.05)
    _late(L, late)


def V_gold_rim(c):
    """金缘: each sung glyph keeps a thin gold rim round its outer silhouette until the line leaves."""
    L, P = c.line, c.P
    span = _real(c.span)

    def late():
        end = _line_end(L)
        for g in span:
            p, keys, at = _grid(g, P)
            if not keys:
                continue
            ring = sorted(_ring(set(keys), 1))
            t = g.a + 0.12
            if t < end:
                put(L, c, BACK, t, end, ''.join(sq(*at(i, j), p * 0.5) for i, j in ring), GOLD, a=0x30, glow=2, gcol=GOLD,
                    extra=f"\\fad(160,{ms(min(0.2, end - t))})")
    _late(L, late)


NGNL10_VERBS = {'逐': V_glyph, '金缘': V_gold_rim}


# ================================================================ around the line (规则 56): the line's area moves too
from kfx_verbs_ngnl9 import _geo, _side, _T, _once  # noqa: E402
from kfx_verbs_ngnl6 import bitmap  # noqa: E402

D0 = ["###", "#.#", "#.#", "#.#", "###"]
D1 = [".#.", "##.", ".#.", ".#.", "###"]
SHARD = [["#..", "##.", "###"], ["###", ".##", "..#"], [".#.", "###"], ["##", "#."]]


def V_hush(c):
    """噤点 (L02 言えない): a speech bubble beside the 」 fills with one dot per sung glyph and trembles; on the last
    note a slash crosses the dots (the words do not come out)."""
    L, P = c.line, c.P
    first, span = _once(c, '噤点')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.2
        w, h = 13 * p, 7 * p
        x = _side(G, w, right=True, gap=36)
        y = G['cy'] - G['fs'] * 0.15
        rows = ["#############", "#...........#", "#...........#", "#...........#", "#...........#", "#...........#",
                "#############", "..##.........", ".#..........."]
        n = len(span)
        for k, (a, b) in enumerate(steps(T0, T1, max(4, int((T1 - T0) / 0.12)))):
            lit = sum(1 for g in span if g.a <= a)
            jx = (k % 2) * p * 0.4 if lit else 0
            put(L, c, FRONT, a, b, bitmap(rows, x + jx, y, p), PALE, glow=3)
            for q in range(min(lit, 3)):
                put(L, c, FRONT, a, b, sq(x - 3 * p + q * 3 * p + jx, y - p, p * 1.3), PINK, glow=2)
            if span and a >= span[-1].a:
                d = ''.join(sq(x - 5 * p + t * p + jx, y + 1 - t * p * 0.35, p * 0.9) for t in range(11))
                put(L, c, FRONT, a, b, d, RED, glow=2)
        _ = n
    _late(L, late)


def V_chess_cols(c):
    """棋列 (L22 白・黒): a short column of chess tiles beside each end of the line; on every sung glyph the tiles turn
    over in a wave (white <-> ink) and the column steps up a little."""
    L, P = c.line, c.P
    first, span = _once(c, '棋列')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        s = G['p'] * 3.2
        beats = [T0] + [g.a for g in span] + [T1]
        for side in (False, True):
            x = _side(G, 2 * s, right=side, gap=40)
            for k in range(len(beats) - 1):
                a, b = beats[k], beats[k + 1]
                if b - a < 0.03:
                    continue
                lift = min(k, 3) * s * 0.15
                for r in range(4):
                    for q in range(2):
                        white = (r + q + k) % 2 == 0
                        cx = x + (q - 0.5) * s
                        cy = G['cy'] - 1.5 * s + r * s - lift
                        put(L, c, BACK, a, b, sq(cx, cy, s * 0.92), WHITE if white else INK, a=0x30 if white else 0x20,
                            glow=2 if white and k else 0)
    _late(L, late)


def V_bitstream(c):
    """比特流 (L23 壱・零): 1s and 0s stream outwards from both ends of the line, one step per tenth of a second."""
    L, P = c.line, c.P
    first, span = _once(c, '比特流')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 0.9
        rr = random.Random(L.idx * 13)
        bits = [rr.random() < 0.5 for _ in range(64)]
        step = 4.2 * p
        for k, (a, b) in enumerate(steps(T0, T1, max(4, int((T1 - T0) / 0.1)))):
            for side in (-1, 1):
                x0 = (G['x1'] + 30) if side > 0 else (G['x0'] - 30)
                for q in range(7):
                    x = x0 + side * (q * step + (k % 3) * step / 3)
                    if not (G['lo'] < x < G['hi']):
                        continue
                    bit = bits[(q + k * (1 if side > 0 else 3)) % 64]
                    put(L, c, FRONT, a, b, bitmap(D1 if bit else D0, x, G['cy'], p), CYAN if bit else WHITE,
                        a=min(0xC0, 0x18 * q), glow=2 if q < 2 else 0)
    _late(L, late)


def V_onward(c):
    """续点 (L25 そうして): three dots after the 」 hop forward one after another, over and over (and then ...)."""
    L, P = c.line, c.P
    first, span = _once(c, '续点')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.4
        x = _side(G, 14 * p, right=True, gap=34) - 5 * p
        y = G['cy'] + G['fs'] * 0.2
        for k, (a, b) in enumerate(steps(T0, T1, max(6, int((T1 - T0) / 0.12)))):
            for q in range(3):
                up = 1.4 * p if k % 4 == q else 0
                put(L, c, FRONT, a, b, sq(x + q * 3.5 * p + (k % 4) * 0.4 * p, y - up, p * 1.6), WHITE if up else PINK, glow=2)
            put(L, c, FRONT, a, b, bitmap(["#..", "##.", "###", "##.", "#.."], x + 12 * p, y - 0.4 * p, p * 0.8), GOLD,
                a=0x40 if k % 2 else 0)
    _late(L, late)


def V_cracks(c):
    """裂纹 (L28 壊れるほど抱きしめていた): from both ends of the line pixel cracks branch outwards a little further on
    every sung glyph, as if the hug pressed the frame to breaking."""
    L, P = c.line, c.P
    first, span = _once(c, '裂纹')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p']
        rr = random.Random(L.idx * 17)
        for side in (-1, 1):
            x = (G['x1'] + 20) if side > 0 else (G['x0'] - 20)
            branches = []
            for br in range(3):
                pts, cx, cy = [], x, G['cy'] + (br - 1) * 9 * p
                for _ in range(len(span) * 3):
                    cx += side * p
                    cy += rr.choice((-1, 0, 0, 1)) * p
                    pts.append((cx, cy))
                branches.append(pts)
            for k, g in enumerate(span):
                t = g.a
                n = (k + 1) * 3
                d = ''.join(sq(px, py, p) for pts in branches for px, py in pts[:n] if G['lo'] < px < G['hi'])
                put(L, c, FRONT, t, T1, d, WHITE, glow=3, gcol=PINK, extra=f"\\fad(40,{ms(min(0.2, T1 - t))})")
    _late(L, late)


def V_floatshards(c):
    """浮片 (L36): small pixel shards drift slowly round the line in the free bands; when 強さの欠片 is sung they fly
    into the ends of the line and flash (the pieces picked up)."""
    L, P = c.line, c.P
    first, span = _once(c, '浮片')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = L.t_in + 0.2, _line_end(L)
        p = G['p'] * 1.5
        rr = random.Random(L.idx * 19)
        cut = span[0].a if span else T1
        for k in range(14):
            side = -1 if k % 2 else 1
            x = (G['x1'] + rr.uniform(30, 150)) if side > 0 else (G['x0'] - rr.uniform(30, 150))
            x = min(G['hi'] - 10, max(G['lo'] + 10, x))
            y = G['cy'] + rr.uniform(-1, 1) * G['fs'] * 0.9
            sh = SHARD[k % 4]
            col = (WHITE, SKY, LAV, PINK)[k % 4]
            mv(L, c, FRONT, T0, cut, bitmap(sh, 0, 0, p), col, x, y, x + rr.uniform(-24, 24), y + rr.uniform(-14, 14),
               a=0x08, glow=2, extra="\\fad(200,0)")
            tx = (G['x1'] + 8) if side > 0 else (G['x0'] - 8)
            g = span[min(len(span) - 1, k * len(span) // 14)] if span else None
            t1 = g.a if g else cut + 0.3
            mv(L, c, FRONT, cut, t1 + 0.05, bitmap(sh, 0, 0, p), col, x, y, tx, G['cy'], a=0x10,
               extra=f"\\move({x:.1f},{y:.1f},{tx:.1f},{G['cy']:.1f},0,{ms(max(0.05, t1 - cut))})")
            put(L, c, FRONT, t1, t1 + 0.15, sq(tx, G['cy'], p * 3), WHITE, glow=4, extra="\\t(0,150,\\alpha&HFF&)")
    _late(L, late)


NGNL10_VERBS.update({'噤点': V_hush, '棋列': V_chess_cols, '比特流': V_bitstream, '续点': V_onward, '裂纹': V_cracks,
                     '浮片': V_floatshards})


# ================================================================ verbs / adjectives with no imagery yet (v12c)
QMARK = [".###.", "#...#", "...#.", "..#..", ".....", "..#.."]
HANDW = [".#.#.#.", ".#.#.#.", ".#####.", "#######", ".#####.", "..###.."]
UP1 = ["##..#.#", ".#..#.#", ".#..#.#", ".#..#.#", "###.###"]
UP2 = ["###", "#.#", "###", "#..", "#.."]


def V_depth(c):
    """纵深 (L10 想像の奥に): beside each end, pixel frames shrink one after another towards a far point (deep inside
    the imagination)."""
    L, P = c.line, c.P
    first, span = _once(c, '纵深')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.3
        for side in (False, True):
            x = _side(G, 12 * p, right=side, gap=30)
            for k, (a, b) in enumerate(steps(T0, T1, max(5, int((T1 - T0) / 0.1)))):
                for q in range(3):
                    f = ((k * 0.34 + q / 3) % 1.0)
                    n = max(2, int(9 * (1 - f)))
                    rows = ['#' * n] + ['#' + '.' * (n - 2) + '#'] * (n - 2) + ['#' * n]
                    put(L, c, BACK, a, b, bitmap(rows, x, G['cy'], p), SKY if q == 0 else LAV, a=int(0x20 + 0x90 * f), glow=2)
    _late(L, late)


def V_wave_hand(c):
    """挥手 (L14 手を振る): a pixel hand beside the 」 waves on each sung glyph of 手を振る."""
    L, P = c.line, c.P
    first, span = _once(c, '挥手')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        p = G['p'] * 1.3
        x = _side(G, 8 * p, right=False, gap=34)
        beats = [T0] + [g.a for g in span] + [T1]
        for k in range(len(beats) - 1):
            a, b = beats[k], beats[k + 1]
            if b - a < 0.03:
                continue
            for h, (aa, bb) in enumerate(steps(a, b, 2)):
                ang = (14 if (k + h) % 2 else -14) if k else 0
                put(L, c, FRONT, aa, bb, bitmap(HANDW, x, G['cy'], p), PALE, glow=3,
                    extra=f"\\org({x:.1f},{G['cy'] + 4 * p:.1f})\\frz{ang}")
    _late(L, late)


def V_empty_slot(c):
    """空框 (L16 空っぽのままの): an empty dotted pixel slot beside the 「 blinks while 空っぽ is sung; when 灯り is lit it
    fills (the empty heart gets its light)."""
    L, P = c.line, c.P
    first, span = _once(c, '空框')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0 = L.t_in + 0.3
        T1 = _line_end(L)
        light = next((g.a for g in L.glyphs if g.ch == '灯'), T1 - 0.5)
        p = G['p'] * 1.2
        n = 9
        x = _side(G, n * p, right=False, gap=34)
        rows = [''.join('#' if (i in (0, n - 1) or j in (0, n - 1)) and (i + j) % 2 == 0 else '.' for i in range(n)) for j in range(n)]
        for k, (a, b) in enumerate(steps(T0, light, max(3, int((light - T0) / 0.25)))):
            put(L, c, FRONT, a, b, bitmap(rows, x, G['cy'], p), PALE, a=0x10 if k % 2 == 0 else 0x80)
        full = ['#' * n] * n
        put(L, c, FRONT, light, T1, bitmap(full, x, G['cy'], p), GOLD, glow=5, extra="\\fad(120,200)")
    _late(L, late)


def V_qmarks(c):
    """问号 (L38 探して): pixel question marks pop up round the line ends one per sung glyph and fade; on 繋ぎ止めた
    they stop (found)."""
    L, P = c.line, c.P
    first, span = _once(c, '问号')
    if not first:
        return

    def late():
        G = _geo(L, P)
        p = G['p'] * 1.5
        rr = random.Random(L.idx * 23)
        for k, g in enumerate(span):
            side = k % 2 == 0
            x = _side(G, 6 * p, right=side, gap=rr.uniform(26, 90))
            y = G['cy'] + rr.uniform(-0.5, 0.4) * G['fs']
            mv(L, c, FRONT, g.a, g.a + 0.6, bitmap(QMARK, 0, 0, p), CYAN if side else SKY, x, y + 8, x, y - 8, glow=3,
               extra="\\fad(60,260)")
    _late(L, late)


def V_ink_bleed(c):
    """墨渗 (L39 滲んだ): soft pixel blots spread outwards from both ends of the line while 滲んだ is sung and linger
    (a world blurred by tears)."""
    L, P = c.line, c.P
    first, span = _once(c, '墨渗')
    if not first:
        return

    def late():
        G = _geo(L, P)
        a0 = span[0].a if span else L.t_in
        T1 = _line_end(L)
        p = G['p'] * 1.1
        rr = random.Random(L.idx * 29)
        for side in (-1, 1):
            x0 = (G['x1'] + 14) if side > 0 else (G['x0'] - 14)
            for k in range(26):
                dx, dy = rr.gauss(0, 1), rr.gauss(0, 1)
                t = a0 + k * 0.025
                x, y = x0 + side * abs(dx) * 18, G['cy'] + dy * 12
                tx, ty = x0 + side * abs(dx) * 60, G['cy'] + dy * 30
                if not (G['lo'] < tx < G['hi']):
                    continue
                mv(L, c, BACK, t, T1, sq(0, 0, p * rr.uniform(1, 2.2)), (SKY, LAV, PALE)[k % 3], x, y, tx, ty,
                   a=0x40, glow=4, extra="\\fad(80,300)")
    _late(L, late)


def V_overlap(c):
    """叠影 (L42 重なり合ったら): two pixel squares (sky and pink) slide towards each other beside the line and merge
    into one white square on 重なり合ったら."""
    L, P = c.line, c.P
    first, span = _once(c, '叠影')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T0, T1 = _T(L, span)
        a0 = span[0].a if span else T0
        s = G['p'] * 8
        for right in (False, True):
            x = _side(G, 3 * s, right=right, gap=30)
            y = G['cy']
            mv(L, c, FRONT, L.t_in + 0.2, a0, sq(0, 0, s), SKY, x - s, y, x - s * 0.7, y, a=0x50)
            mv(L, c, FRONT, L.t_in + 0.2, a0, sq(0, 0, s), PINK, x + s, y, x + s * 0.7, y, a=0x50)
            end = span[-1].a if span else T1
            mv(L, c, FRONT, a0, end, sq(0, 0, s), SKY, x - s * 0.7, y, x, y, a=0x30)
            mv(L, c, FRONT, a0, end, sq(0, 0, s), PINK, x + s * 0.7, y, x, y, a=0x30)
            put(L, c, FRONT, end, T1, sq(x, y, s * 1.1), WHITE, glow=5, extra="\\fad(60,250)")
    _late(L, late)


def V_oneup(c):
    """1UP (L46 生まれ変われる): on 生まれ変われる a pixel 1UP rises out of the 」 and blinks (a game's new life)."""
    L, P = c.line, c.P
    first, span = _once(c, '1UP')
    if not first:
        return

    def late():
        G = _geo(L, P)
        T1 = _line_end(L)
        g = span[0] if span else None
        a = g.a if g else L.t_in
        p = G['p'] * 1.2
        x = _side(G, 12 * p, right=False, gap=10)
        y = G['cy']
        mv(L, c, FRONT, a, a + 0.5, bitmap(UP1, 0, 0, p), GREEN, x - 2 * p, y + 10, x - 2 * p, y - 10, glow=4, extra="\\fad(60,0)")
        mv(L, c, FRONT, a, a + 0.5, bitmap(UP2, 0, 0, p), GREEN, x + 4 * p, y + 10, x + 4 * p, y - 10, glow=4, extra="\\fad(60,0)")
        for k, (aa, bb) in enumerate(steps(a + 0.5, T1, max(2, int((T1 - a - 0.5) / 0.2)))):
            al = 0 if k % 2 == 0 else 0x70
            put(L, c, FRONT, aa, bb, bitmap(UP1, x - 2 * p, y - 10, p), GREEN, a=al, glow=3)
            put(L, c, FRONT, aa, bb, bitmap(UP2, x + 4 * p, y - 10, p), GREEN, a=al, glow=3)
    _late(L, late)


NGNL10_VERBS.update({'纵深': V_depth, '挥手': V_wave_hand, '空框': V_empty_slot, '问号': V_qmarks, '墨渗': V_ink_bleed,
                     '叠影': V_overlap, '1UP': V_oneup})
