"""kfx fizz verbs (adrenaline!!! v2, 2026-11-28; generic, no song text inside).

用户 23:32 on v1: "特效不够多. 物象, 意象以及粒子相关的特效我感觉都没有, 有点朴素, 没有设计感 ... 这首歌本身也是比较欢快的".
A bright song gets particles - but every particle is born on the glyph's own strokes (坑 55: nothing that is not tied to
the words), drawn as real curves (bezier, 0.1 px) 30 times a second, and coloured only in the line's own hue family
(hue +-18 deg, tints to white), never an opposite colour (用户: 蓝色里面又配个橙色 ... 好难看).

    泡泡[·多]     soap bubbles: on each glyph's note 3 (·多 6) bubbles swell out of points of its ink (0.15 s), rise
                 with a slow sway, a thin rim in a tint of the line's family, a faint film and a white glint; each pops
                 at its end: a ring that opens and is gone in 0.1 s, four drops flung out.
    彩纸[·<秒>]   confetti: at the span's first note (or <秒>) two party poppers at its ends fire 56 paper bits outward;
                 each flips as it falls (its width follows |cos| of its spin, drawn, no rotation tags), drag and
                 gravity, gone in 1.6 s. Colours: the line's family and white.
    爱心         hearts: on each glyph's note two small hearts pop out of its top (biggest on the first frame, settle in
                 3 frames), float up and fade (0.9 s). Pink lines only make sense; the colour is the line's tint.
    星芒         sparkles on the beat: on every beat while the span is shown a four-pointed star opens at the upper
                 corner of the next glyph (left to right, then again), 3 frames open, 6 frames close - predictable
                 卡点. Never on the same glyph twice running.
"""
import colorsys, math, random, zlib
from kfx_core import bgr, mix, WHITE, ev
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in

FPS = 30.0
K = 0.5523


def fam(col, dh=0.0, w=0.0):
    """the line colour turned by dh degrees of hue, mixed w toward white."""
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in col])
    r, g, b = colorsys.hls_to_rgb((h + dh / 360) % 1, l, s)
    return mix((int(r * 255), int(g * 255), int(b * 255)), WHITE, w)


def circ(r, cx, cy):
    k = K * r
    return (f"m {cx + r:.1f} {cy:.1f} b {cx + r:.1f} {cy + k:.1f} {cx + k:.1f} {cy + r:.1f} {cx:.1f} {cy + r:.1f} "
            f"b {cx - k:.1f} {cy + r:.1f} {cx - r:.1f} {cy + k:.1f} {cx - r:.1f} {cy:.1f} "
            f"b {cx - r:.1f} {cy - k:.1f} {cx - k:.1f} {cy - r:.1f} {cx:.1f} {cy - r:.1f} "
            f"b {cx + k:.1f} {cy - r:.1f} {cx + r:.1f} {cy - k:.1f} {cx + r:.1f} {cy:.1f} ")


def heart(s, cx, cy):
    return (f"m {cx:.1f} {cy + 0.9 * s:.1f} b {cx - 1.3 * s:.1f} {cy + 0.1 * s:.1f} {cx - 1.1 * s:.1f} {cy - 0.9 * s:.1f} {cx - 0.5 * s:.1f} {cy - 0.9 * s:.1f} "
            f"b {cx - 0.2 * s:.1f} {cy - 0.9 * s:.1f} {cx:.1f} {cy - 0.6 * s:.1f} {cx:.1f} {cy - 0.4 * s:.1f} "
            f"b {cx:.1f} {cy - 0.6 * s:.1f} {cx + 0.2 * s:.1f} {cy - 0.9 * s:.1f} {cx + 0.5 * s:.1f} {cy - 0.9 * s:.1f} "
            f"b {cx + 1.1 * s:.1f} {cy - 0.9 * s:.1f} {cx + 1.3 * s:.1f} {cy + 0.1 * s:.1f} {cx:.1f} {cy + 0.9 * s:.1f} ")


def star4(r, cx, cy):
    """a four-pointed star with concave sides (each side a curve pulled to the centre)."""
    q = 0.12 * r
    return (f"m {cx:.1f} {cy - r:.1f} b {cx + q:.1f} {cy - q:.1f} {cx + q:.1f} {cy - q:.1f} {cx + r:.1f} {cy:.1f} "
            f"b {cx + q:.1f} {cy + q:.1f} {cx + q:.1f} {cy + q:.1f} {cx:.1f} {cy + r:.1f} "
            f"b {cx - q:.1f} {cy + q:.1f} {cx - q:.1f} {cy + q:.1f} {cx - r:.1f} {cy:.1f} "
            f"b {cx - q:.1f} {cy - q:.1f} {cx - q:.1f} {cy - q:.1f} {cx:.1f} {cy - r:.1f} ")


def quad(pts):
    return 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if i != 1 else f"l {x:.1f} {y:.1f}") for i, (x, y) in enumerate(pts)) + ' '


class Frames:
    """collect drawings per frame and per look, then emit one event per (frame, look): a whole swarm is a few events
    a frame, not one per particle."""

    def __init__(self):
        self.d = {}

    def add(self, t, look, path):
        k = (round(t * FPS), look)
        self.d[k] = self.d.get(k, '') + path

    def emit(self, fx, name, cl, until=None):
        """until: no frame starts after it (the line's own end: nothing outlives its line, kfx_residue)."""
        for (f, (layer, tags)), path in self.d.items():
            t = f / FPS
            if until is not None and t >= until - 1 / FPS:
                continue
            fx.append(ev(layer, t, t + 1 / FPS, 'FX', name, f"\\an7\\pos(0,0)\\shad0{tags}{cl}\\p1", path + "{\\p0}"))


def _pts(g, P, rnd, n, upper=False):
    pts = [(x, y) for p in _ink(g, P) for x, y in p]
    if upper:
        pts = [p for p in pts if p[1] < 0] or pts
    rnd.shuffle(pts)
    return [(g.x + x, g.y + y) for x, y in pts[:n]] if pts else [(g.x, g.y)] * n


def _seed(c):
    return zlib.crc32((c.line.text + c.text).encode()) & 0xffff


def V_bubbles(c):
    """泡泡[·多]: see the module doc."""
    L, cl = c.line, _clip(c)
    n = 6 if c.arg(0) == '多' else 3
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]

    def late():
        rnd = random.Random(_seed(c))
        F = Frames()
        for g in gl:
            for k, (x, y) in enumerate(_pts(g, c.P, rnd, n)):
                r = rnd.uniform(10.0, 21.0) * g.size / 86
                t0 = g.a + 0.05 * k
                life = min(rnd.uniform(0.9, 1.5), L.t_out - t0 - 0.2)
                if life < 0.3:
                    continue
                vy = -rnd.uniform(55, 105)
                sway, ph = rnd.uniform(4, 8), rnd.uniform(0, 6.3)
                rim = fam(L.color, rnd.choice((-18, 0, 18)), 0.35)
                for f in range(int(life * FPS)):
                    tt = f / FPS
                    rr = r * min(1.0, 0.35 + tt / 0.15 * 0.65)
                    cx = x + sway * math.sin(ph + tt * 5.5)
                    cy = y + vy * tt
                    fade = max(0.0, (tt - life + 0.35) / 0.35)
                    a = int(0x00 + 0xD8 * fade)
                    F.add(t0 + tt, (6, f"\\bord2.4\\blur0.5\\1a&HFF&\\3c{bgr(rim)}\\3a&H{a:02X}&"), circ(rr, cx, cy))
                    F.add(t0 + tt, (5, f"\\bord0\\blur0.6\\1c{bgr(fam(L.color, 0, 0.6))}\\1a&H{min(255, a + 0x98):02X}&"), circ(rr * 0.92, cx, cy))
                    gx, gy = cx - rr * 0.42, cy - rr * 0.42
                    F.add(t0 + tt, (7, f"\\bord0\\blur0.4\\1c&HFFFFFF&\\1a&H{min(255, a + 0x10):02X}&"),
                          circ(max(1.5, rr * 0.26), gx, gy))
                tp = t0 + life                       # pop: a ring opens and is gone, four drops flung out
                cx, cy = x + sway * math.sin(ph + life * 5.5), y + vy * life
                for f in range(3):
                    F.add(tp + f / FPS, (6, f"\\bord1.2\\blur0.4\\1a&HFF&\\3c{bgr(rim)}\\3a&H{0x40 + 0x50 * f:02X}&"), circ(r * (1.2 + 0.35 * f), cx, cy))
                    for j in range(4):
                        ang = j * math.pi / 2 + 0.6
                        dd = r * (1.3 + 0.9 * f)
                        F.add(tp + f / FPS, (6, f"\\bord0\\blur0.3\\1c{bgr(rim)}\\1a&H{0x30 + 0x50 * f:02X}&"), circ(1.4, cx + dd * math.cos(ang), cy + dd * math.sin(ang)))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_confetti(c):
    """彩纸[·<秒>]: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = _real(c.span)
    if not gl:
        return
    t0 = float(c.arg(0)) if c.arg(0) else gl[0].a

    def late():
        rnd = random.Random(_seed(c))
        x0 = min(g.x - g.w / 2 for g in gl) - 6        # v2: two party poppers at the span's ends fire outward and a
        x1 = max(g.x + g.w / 2 for g in gl) + 6        # little up (straight up was cut by the lyric band's top)
        y = sum(g.y for g in gl) / len(gl)
        cols = [fam(L.color, 0, 0.15), fam(L.color, 20, 0.3), fam(L.color, -20, 0.3), WHITE, fam(L.color, 0, 0.6)]
        life = 1.2
        bits = []
        for k in range(56):
            side = k % 2
            ang = math.radians(rnd.uniform(-60, -12) if side else rnd.uniform(-168, -120))
            v = rnd.uniform(280, 560)
            bits.append((x1 if side else x0, y + rnd.uniform(-10, 10), math.cos(ang) * v, math.sin(ang) * v, rnd.uniform(8, 12), rnd.uniform(14, 22),
                         rnd.uniform(0, 6.3), rnd.uniform(8, 16), rnd.uniform(0, 6.3), rnd.choice(cols)))
        F = Frames()
        for f in range(int(life * FPS)):
            tt = f / FPS
            dr = math.exp(-2.2 * tt)
            for (bx, by, vx, vy, w, h, ph, spin, tilt, col) in bits:
                px = bx + vx * (1 - dr) / 2.2 + 18 * math.sin(ph + tt * 4)
                py = by + vy * (1 - dr) / 2.2 + 110 * tt * tt
                ww = w * abs(math.cos(ph + spin * tt)) + 0.8
                ca, sa = math.cos(tilt + tt * 2), math.sin(tilt + tt * 2)
                pts = [(px + ca * dx - sa * dy, py + sa * dx + ca * dy) for dx, dy in ((-ww / 2, -h / 2), (ww / 2, -h / 2), (ww / 2, h / 2), (-ww / 2, h / 2))]
                a = int(0xFF * max(0.0, (tt - life + 0.4) / 0.4))
                F.add(t0 + tt, (6, f"\\bord0.8\\blur0.3\\1c{bgr(col)}\\3c{bgr(mix(L.color, (0, 0, 0), 0.6))}\\alpha&H{a:02X}&"), quad(pts))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_hearts(c):
    """爱心: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]

    def late():
        rnd = random.Random(_seed(c))
        F = Frames()
        for g in gl:
            for k in range(2):
                x = g.x + (k - 0.5) * g.w * 0.55 + rnd.uniform(-4, 4)
                y = g.y - g.size * 0.38
                s = rnd.uniform(14, 19) * g.size / 86
                col = fam(L.color, rnd.choice((-12, 6)), 0.2 + 0.2 * k)
                t0 = g.a + 0.06 * k
                for f in range(27):
                    tt = f / FPS
                    sc = (1.45, 1.2, 1.08)[f] if f < 3 else 1.0
                    a = int(0xFF * max(0.0, (tt - 0.5) / 0.4))
                    hx, hy = x + 5 * math.sin(tt * 7 + k), y - 70 * tt
                    F.add(t0 + tt, (6, f"\\bord1.6\\blur0.4\\1c{bgr(col)}\\3c{bgr(mix(L.color, (0, 0, 0), 0.7))}\\alpha&H{a:02X}&"), heart(s * sc, hx, hy))
                    F.add(t0 + tt, (7, f"\\bord0\\blur0.4\\1c&HFFFFFF&\\alpha&H{min(255, a + 0x30):02X}&"), circ(s * sc * 0.18, hx - s * 0.45, hy - s * 0.4))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def V_sparkle(c):
    """星芒: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span)]
    if not gl:
        return

    def late():
        rnd = random.Random(_seed(c))
        t0 = min(g.t_in for g in gl) + 0.1
        t1 = max(g.t_out for g in gl) - 0.3
        F = Frames()
        for j, (_, b) in enumerate(beats_in(c.P, t0, t1)):
            g = gl[j % len(gl)]
            ux = g.x + g.w * rnd.uniform(0.28, 0.42)
            uy = g.y - g.size * rnd.uniform(0.32, 0.45)
            R = g.size * 0.27
            col = fam(L.color, 0, 0.55)
            for f, sc in enumerate((0.5, 1.15, 1.0, 0.85, 0.7, 0.55, 0.4, 0.25, 0.1)):
                F.add(b + f / FPS, (7, f"\\bord1.2\\blur0.5\\1c&HFFFFFF&\\3c{bgr(col)}"), star4(R * sc, ux, uy))
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


FIZZ_VERBS = {'泡泡': V_bubbles, '彩纸': V_confetti, '爱心': V_hearts, '星芒': V_sparkle}
