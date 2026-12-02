"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v6 (2026-12-02), song-agnostic, default off.

用户 2026-12-02 02:13: "这种反反复复重复的特效都用烂了 ... 你的特效最多只能重复两次 ... 一般只能出现一次" and "LV 那里不是有
一些皇冠特效 ... 就像几个土星圆环, 双圆环那种" and "你要学着去做不同的形态". New forms, all from Disboard's own things
(the god Tet's crown, dice, the four suits, the chess board, Ex-machina's hex analysis), each a different shape of motion:

    金文环[·冠]   the MV's two rings of golden script (1:04.88, user 02:22 "那些黄色的带状的东西 ... 这个是金文, 就是双环"):
                  two tilted bands of Disboard runes circle the span like Saturn's rings, turning the opposite ways; their
                  far halves pass behind the words, their near halves in front; on every sung glyph the near band
                  flares where it crosses that glyph and the glyph swells. ·冠 = Tet's crown (art/ngnl_crown.png) also
                  comes down onto the span on its first note and the line gives under it.
    骰            a crystal die (art/ngnl_die_<k>.png, 8 pre-rotated frames, nothing scaled) rolls in along the line
                  from the far edge of the box at the line's entrance and stops beside the block; on each sung glyph
                  it rolls once on the spot and a pip of light flies straight from it into that glyph, opening a ring.
    花色          on each sung glyph one of the four suits (art/ngnl_suit_<名>.png, in the order ♠♥♦♣) blooms behind it
                  (pre-rendered 40 / 72 / 56 px steps) and stays there as a faint watermark until the line leaves.
    盘            a two-row chess board strip lies behind the span from the line's entrance (laid from the middle out);
                  as each glyph is sung its squares flip over (squashed to an edge and back) and turn magenta-white.
    解析          Ex-machina's analysis: a column of three hex cells stands at each end of the span; while the span is
                  sung a thin scan bar runs from the left column to the right one, keeping pace with the singing, and
                  each sung glyph gets a hexagon outline that closes round it and fades.
    翻入          entrance: the span's glyphs turn in edge-on like cards being turned, one after another (0.06 s apart),
                  with a thin light edge at the moment each one is side-on.
    落子          entrance: the span's glyphs are put down like chess pieces, one after another: each comes down 40 px,
                  lands with a small squash and a flat ring on the spot.
"""
import math
import os
import random
from kfx_core import ev, bgr, mix
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip

MAGENTA = (255, 79, 192)
WHITE = (255, 255, 255)
CYAN = (110, 230, 255)
FRONT, BACK = 8, 0


def _stroke(pts, w):
    from kfx_ngnl_kit import _stroke as s
    return s(pts, w)


def _img(L, P, layer, a, b, png, x, y, cl, nm, x2=None, y2=None, extra=''):
    from PIL import Image
    w, h = Image.open(os.path.join(P.get('proj', ''), png)).size
    rect = f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"
    pos = (f"\\move({x - w / 2:.1f},{y - h / 2:.1f},{x2 - w / 2:.1f},{y2 - h / 2:.1f})" if x2 is not None
           else f"\\pos({x - w / 2:.1f},{y - h / 2:.1f})")
    L.fx.append(ev(layer, a, b, 'FX', nm, f"\\an7{pos}\\bord0\\shad0\\1img({png}){extra}{cl}\\p1", rect))
    return w, h


def _ring_d(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]


def _hex(cx, cy, r, rot=0.0):
    return [(cx + r * math.cos(math.pi / 3 * k + rot), cy + r * math.sin(math.pi / 3 * k + rot)) for k in range(7)]


def _glow(L, nm, cl, layer, a, b, d, col, w_out=6, al_out=0x50, al_in=0x10, extra=''):
    L.fx.append(ev(layer, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord{w_out}\\blur{w_out}\\1a&HFF&\\3c{bgr(col)}"
                   f"\\3a&H{al_out:02X}&{extra}{cl}\\p1", d + "{\\p0}"))
    L.fx.append(ev(layer, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0.6\\1c{bgr(mix(col, WHITE, 0.6))}"
                   f"\\1a&H{al_in:02X}&{extra}{cl}\\p1", d + "{\\p0}"))


# ---------------------------------------------------------------- 金文环
def V_crown_rings(c):
    """金文环[·冠]: see the module doc."""
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    span = _real(c.span)
    if not span:
        return
    crown = '冠' in c.args
    T = span[0].a
    for g in span:
        add(g, (g.a - 0.01, {}), (g.a + 0.07, dict(sx=0.12, sy=0.12)), (g.a + 0.3, {}))
    if crown:
        for g in _real(L.glyphs):
            add(g, (T - 0.01, {}), (T + 0.06, dict(dy=6)), (T + 0.3, {}))

    def late():
        allg = _real(L.glyphs)                       # the rings go round the whole line, the crown sits on the span
        x0 = min(g.x - g.w / 2 for g in allg)
        x1 = max(g.x + g.w / 2 for g in allg)
        cy = sum(g.y for g in allg) / len(allg)
        sz = max(g.size for g in allg)
        cx = (x0 + x1) / 2
        scx = (min(g.x for g in span) + max(g.x for g in span)) / 2
        t_on = max(L.t_in, T - 0.45)
        t_out = L.t_out - 0.02
        rings = [(-6.0, (x1 - x0) / 2 + 70, 34, 1.0), (7.0, (x1 - x0) / 2 + 110, 42, -0.8)]
        light = mix(c.col, WHITE, 0.6)

        def pt(rx, ry, th, ph):
            x, y = rx * math.cos(ph), ry * math.sin(ph)
            r = math.radians(th)
            return cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)

        from kfx_verbs_ngnl2 import _rune, RUNES
        gold = (255, 226, 92)                    # the MV's rune bands (1:04.88), a clean light yellow, never brown
        gcore = mix(gold, WHITE, 0.55)
        rr = random.Random(int(L.s * 100) + 5)
        dt = 0.1
        for th, rx, ry, sp in rings:            # bands of Disboard script: far half behind the words, near half in front
            per = 2 * math.pi * math.hypot(rx, ry) / math.sqrt(2)
            n = max(18, int(per / 26))
            ks = [rr.randrange(len(RUNES)) for _ in range(n)]
            t = t_on
            while t < t_out - 1e-6:
                b = min(t + dt, t_out)
                off = sp * 0.55 * (t - t_on)
                fr, bk = "", ""
                for j in range(n):
                    ph = 2 * math.pi * j / n + off
                    x, y = pt(rx, ry, th, ph)
                    x2, y2 = pt(rx, ry, th, ph + 0.01)
                    ang = math.atan2(y2 - y, x2 - x)
                    d = _rune(ks[j], x, y, 14, ang)
                    inside = x0 - 6 < x < x1 + 6 and cy - sz * 1.05 < y < cy + sz * 2.0   # the words, their ruby and the Chinese line
                    if math.sin(ph) > 0 and not inside:      # the near half never covers a word (用户 20:24: 有一些东西被遮挡住了)
                        fr += d
                    else:
                        bk += d
                fa = ''
                if t == t_on:
                    fa = f"\\fad({ms(min(0.35, b - t))},0)"
                for lay, d, al in ((FRONT, fr, 0x10), (BACK, bk, 0x60)):
                    if not d:
                        continue
                    L.fx.append(ev(lay, t, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord4\\blur4\\1a&HFF&\\3c{bgr(gold)}"
                                   f"\\3a&H{min(0xF0, al + 0x40):02X}&{fa}{cl}\\p1", d + "{\\p0}"))
                    L.fx.append(ev(lay, t, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0.5\\1c{bgr(gcore)}"
                                   f"\\1a&H{al:02X}&{fa}{cl}\\p1", d + "{\\p0}"))
                t = b
        light = gcore
        # the near ring flares where it crosses each sung glyph
        th, rx, ry, _ = rings[0]
        for g in span:
            u = max(-1.0, min(1.0, (g.x - cx) / rx))
            ph = math.acos(u)
            px, py = pt(rx, ry, th, ph)
            for i in range(5):
                v = (i + 1) / 5
                d = _stroke(_ring_d(px, py, 6 + 26 * v), 2.4 * (1 - v) + 0.8)
                L.fx.append(ev(FRONT, g.a + 0.05 * i, g.a + 0.05 * (i + 1), 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord3\\blur3"
                               f"\\1c{bgr(light)}\\3c{bgr(MAGENTA)}\\alpha&H{0x20 + int(0xC0 * v):02X}&{cl}\\p1", d + "{\\p0}"))
        if crown:
            png = "art/ngnl_crown.png"
            top = cy - sz * 0.95 - 2
            from PIL import Image
            h = Image.open(os.path.join(P.get('proj', ''), png)).size[1]
            yy = top - h / 2 - 2
            box = P.get('box') or (0, 0, 1920, 1080)
            yy = max(box[1] + h / 2 + 2, yy)
            _img(L, P, FRONT + 1, T - 0.3, T, png, scx, yy - 60, cl, nm, scx, yy, "\\fad(120,0)")
            t_b = T
            k = 0
            while t_b < t_out - 0.02:                 # hovers on the beat
                t_c = min(t_b + 0.45, t_out)
                ya, yb = (yy, yy - 5) if k % 2 == 0 else (yy - 5, yy)
                extra = f"\\fad(0,{ms(t_c - t_b)})" if t_c >= t_out - 1e-6 else ''
                _img(L, P, FRONT + 1, t_b, t_c, png, scx, ya, cl, nm, scx, yb, extra)
                t_b = t_c
                k += 1
    _late(L, late)


# ---------------------------------------------------------------- 骰
def V_die(c):
    """骰: see the module doc."""
    from kfx_ngnl_kit import _block
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    span = _real(c.span)
    if not span:
        return
    for g in span:
        add(g, (g.a + 0.12, {}), (g.a + 0.17, dict(dy=-7)), (g.a + 0.32, {}))

    def late():
        x0, y0, x1, y1 = _block(L, P)
        box = P.get('box') or (0, 0, 1920, 1080)
        right = (x1 + 120 < box[2]) if L.idx % 2 == 0 else not (x0 - 120 > box[0])
        rest_x = x1 + 50 if right else x0 - 50
        cy = sum(g.y for g in _real(L.glyphs)) / len(_real(L.glyphs))
        start_x = box[2] - 40 if right else box[0] + 40
        t0, t_out = L.t_in, L.t_out - 0.02
        light = mix(c.col, WHITE, 0.65)
        n = 10
        roll = 0.5
        for q in range(n):                           # rolls in, hopping lower each time
            u0, u1 = q / n, (q + 1) / n
            xa = start_x + (rest_x - start_x) * (1 - (1 - u0) ** 2)
            xb = start_x + (rest_x - start_x) * (1 - (1 - u1) ** 2)
            hop = lambda u: 26 * abs(math.sin(math.pi * 3 * u)) * (1 - u)
            _img(L, P, 2, t0 + roll * u0, t0 + roll * u1, f"art/ngnl_die_{q % 8}.png", xa, cy - hop(u0), cl, nm, xb,
                 cy - hop(u1), "\\fad(80,0)" if q == 0 else "")
        t = t0 + roll
        face = 0
        for g in span:
            tr = g.a - 0.12
            if tr > t:
                _img(L, P, 2, t, tr, f"art/ngnl_die_{face}.png", rest_x, cy, cl, nm)
            for q in range(3):                       # rolls once on the spot
                face = (face + 1) % 8
                _img(L, P, 2, max(t, tr) + 0.04 * q, max(t, tr) + 0.04 * (q + 1), f"art/ngnl_die_{face}.png", rest_x,
                     cy - (8, 12, 5)[q], cl, nm)
            t = max(t, tr) + 0.12
            for i in range(4):                       # a pip of light flies straight into the glyph
                u0, u1 = i / 4, (i + 1) / 4
                ax, ay = rest_x + (g.x - rest_x) * u0, cy + (g.y - cy) * u0
                bx, by = rest_x + (g.x - rest_x) * u1, cy + (g.y - cy) * u1
                d = f"m {bx - 5:.1f} {by:.1f} b {bx - 5:.1f} {by - 7:.1f} {bx + 5:.1f} {by - 7:.1f} {bx + 5:.1f} {by:.1f} " \
                    f"b {bx + 5:.1f} {by + 7:.1f} {bx - 5:.1f} {by + 7:.1f} {bx - 5:.1f} {by:.1f}"
                L.fx.append(ev(FRONT, g.a - 0.12 + 0.03 * i, g.a - 0.12 + 0.03 * (i + 1), 'FX', nm,
                               f"\\an7\\pos(0,0)\\shad0\\bord5\\blur5\\1c{bgr(light)}\\3c{bgr(c.col)}\\3a&H30&{cl}\\p1",
                               _stroke([(ax, ay), (bx, by)], 2.0) + d + "{\\p0}"))
            for i in range(5):                       # opens a ring on it
                v = (i + 1) / 5
                L.fx.append(ev(BACK, g.a + 0.06 * i, g.a + 0.06 * (i + 1), 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord4"
                               f"\\blur4\\1a&HFF&\\3c{bgr(light)}\\3a&H{0x30 + int(0xC0 * v):02X}&{cl}\\p1",
                               _stroke(_ring_d(g.x, g.y, g.size * (0.35 + 0.45 * v)), 1.6) + "{\\p0}"))
        t_go = max(t, t_out - 0.3)
        if t_go > t:
            _img(L, P, 2, t, t_go, f"art/ngnl_die_{face}.png", rest_x, cy, cl, nm)
        out_x = rest_x + (90 if right else -90)
        _img(L, P, 2, t_go, t_out, f"art/ngnl_die_{(face + 2) % 8}.png", rest_x, cy, cl, nm, out_x, cy,
             f"\\fad(0,{ms(t_out - t_go)})")
    _late(L, late)


# ---------------------------------------------------------------- 花色
SUITS = ('spade', 'heart', 'diamond', 'club')


def V_suits(c):
    """花色: see the module doc."""
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    span = _real(c.span)
    if not span:
        return
    for g in span:
        add(g, (g.a - 0.01, {}), (g.a + 0.06, dict(sx=0.08, sy=0.08)), (g.a + 0.22, {}))

    def late():
        from PIL import Image
        t_out = L.t_out - 0.02
        k0 = L.idx % 4
        for j, g in enumerate(span):
            nmz = SUITS[(k0 + j) % 4]
            base = os.path.join(P.get('proj', ''), f"art/ngnl_suit_{nmz}.png")
            src = Image.open(base).convert('RGBA')
            for sz_ in (40, 72, 56):
                f = f"art/ngnl_suit_{nmz}_{sz_}.png"
                p = os.path.join(P.get('proj', ''), f)
                if not os.path.exists(p):
                    w = round(src.size[0] * sz_ / src.size[1])
                    src.resize((w, sz_), Image.LANCZOS).save(p)
            a = g.a
            _img(L, P, BACK, a, a + 0.06, f"art/ngnl_suit_{nmz}_40.png", g.x, g.y, cl, nm, extra="\\alpha&H60&")
            _img(L, P, BACK, a + 0.06, a + 0.14, f"art/ngnl_suit_{nmz}_72.png", g.x, g.y, cl, nm, extra="\\alpha&H40&")
            if t_out > a + 0.14:
                _img(L, P, BACK, a + 0.14, t_out, f"art/ngnl_suit_{nmz}_56.png", g.x, g.y - 2, cl, nm,
                     extra=f"\\alpha&H68&\\fad(120,{ms(min(0.3, t_out - a - 0.14))})")
    _late(L, late)


# ---------------------------------------------------------------- 盘
def V_board(c):
    """盘: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    span = _real(c.span)
    if not span:
        return

    def late():
        x0 = min(g.x - g.w / 2 for g in span) - 8
        x1 = max(g.x + g.w / 2 for g in span) + 8
        cy = sum(g.y for g in span) / len(span)
        S = 30
        n = max(2, int(round((x1 - x0) / S)))
        S = (x1 - x0) / n
        t_in, t_out = L.t_in, L.t_out - 0.02
        dark = mix(c.col, (14, 6, 34), 0.75)
        pale = mix(c.col, WHITE, 0.35)
        hot = mix(MAGENTA, WHITE, 0.45)
        mid = (n - 1) / 2

        def sq(i, r, sy):
            x = x0 + i * S
            y = cy - S + r * S
            h2 = S * sy / 2
            yc = y + S / 2
            return f"m {x + 1:.1f} {yc - h2:.1f} l {x + S - 1:.1f} {yc - h2:.1f} l {x + S - 1:.1f} {yc + h2:.1f} l {x + 1:.1f} {yc + h2:.1f}"

        for i in range(n):
            xc = x0 + (i + 0.5) * S
            g = min(span, key=lambda q: abs(q.x - xc))
            tl = t_in + 0.04 * abs(i - mid)
            for r in range(2):
                col = dark if (i + r) % 2 == 0 else pale
                al = 0x28 if col is dark else 0x58
                ev_on = lambda a, b, d, cc, aa, ex='': L.fx.append(ev(BACK, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0"
                                                                  f"\\blur0.8\\1c{bgr(cc)}\\1a&H{aa:02X}&{ex}{cl}\\p1", d + "{\\p0}"))
                tf = g.a - 0.06 + 0.03 * r
                if tf > tl:
                    ev_on(tl, tf, sq(i, r, 1.0), col, al, "\\fad(140,0)")
                for k, sy in enumerate((0.55, 0.08, 0.55)):
                    ev_on(max(tl, tf) + 0.05 * k, max(tl, tf) + 0.05 * (k + 1), sq(i, r, sy), col if k == 0 else hot,
                          al if k == 0 else 0x50)
                ts = max(tl, tf) + 0.15
                if t_out > ts:
                    ev_on(ts, t_out, sq(i, r, 1.0), hot if (i + r) % 2 == 0 else mix(hot, WHITE, 0.4), 0x48,
                          f"\\fad(0,{ms(min(0.3, t_out - ts))})")
    _late(L, late)


# ---------------------------------------------------------------- 解析
def V_analyse(c):
    """解析: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    span = _real(c.span)
    if not span:
        return
    for g in span:
        add(g, (g.a - 0.01, {}), (g.a + 0.04, dict(dx=3)), (g.a + 0.08, dict(dx=-2)), (g.a + 0.14, {}))

    def late():
        x0 = min(g.x - g.w / 2 for g in span) - 30
        x1 = max(g.x + g.w / 2 for g in span) + 30
        cy = sum(g.y for g in span) / len(span)
        t_on = max(L.t_in, span[0].a - 0.5)
        t_out = L.t_out - 0.02
        col = mix(CYAN, c.col, 0.35)
        R = 13
        fade = f"\\fad(160,{ms(min(0.3, t_out - t_on))})"
        for xc in (x0, x1):                          # the two hex columns
            d = ""
            for k in (-1, 0, 1):
                d += _stroke(_hex(xc + (R * 0.9 if k == 0 else 0) * (1 if xc == x0 else -1), cy + k * R * 1.75, R), 1.6)
            _glow(L, nm, cl, FRONT, t_on, t_out, d, col, 4, 0x50, 0x20, fade)
        a0, a1 = span[0].a, span[-1].b if hasattr(span[-1], 'b') else span[-1].a + 0.3
        dt = 0.04
        t = a0 - 0.08
        while t < a1:                                # the scan bar keeps pace with the singing
            u = (t - (a0 - 0.08)) / max(0.1, a1 - a0 + 0.08)
            xs = x0 + (x1 - x0) * min(1.0, u)
            d = f"m {xs - 1.2:.1f} {cy - 52:.1f} l {xs + 1.2:.1f} {cy - 52:.1f} l {xs + 1.2:.1f} {cy + 52:.1f} l {xs - 1.2:.1f} {cy + 52:.1f}"
            _glow(L, nm, cl, FRONT, t, t + dt, d, col, 5, 0x40, 0x10)
            t += dt
        for g in span:                               # a hexagon closes round each sung glyph
            for i in range(5):
                v = (i + 1) / 5
                r = g.size * (0.95 - 0.33 * v)
                al = 0x20 + int(0x90 * v) if i == 4 else 0x20
                _glow(L, nm, cl, FRONT, g.a + 0.05 * i, g.a + 0.05 * (i + 1), _stroke(_hex(g.x, g.y, r, math.pi / 6), 1.4),
                      col, 3, al + 0x20 if al + 0x20 < 0xFF else 0xF0, al)
    _late(L, late)


# ---------------------------------------------------------------- 翻入 / 落子 (entrances, rule 48.1: done before the note)
def V_turn_in(c):
    """翻入: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    for k, g in enumerate(_real(c.span)):
        t0 = g.t_in + 0.06 * k
        add(g, (g.t_in, dict(sx=-0.97, am=-1)), (t0, dict(sx=-0.97, am=-1)), (t0 + 0.01, dict(sx=-0.97)),
            (t0 + 0.12, dict(sx=0.1)), (t0 + 0.2, {}))
        d = f"m {g.x - 1.5:.1f} {g.y - g.size * 0.5:.1f} l {g.x + 1.5:.1f} {g.y - g.size * 0.5:.1f} " \
            f"l {g.x + 1.5:.1f} {g.y + g.size * 0.5:.1f} l {g.x - 1.5:.1f} {g.y + g.size * 0.5:.1f}"
        _glow(L, nm, cl, FRONT, t0, t0 + 0.08, d, c.col, 5, 0x30, 0x10)


def V_place(c):
    """落子: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    for k, g in enumerate(_real(c.span)):
        t0 = g.t_in + 0.07 * k
        add(g, (g.t_in, dict(dy=-40, am=-1)), (t0, dict(dy=-40, am=-1)), (t0 + 0.01, dict(dy=-40, am=-0.4)),
            (t0 + 0.13, dict(dy=0, sy=-0.12, sx=0.08)), (t0 + 0.24, {}))
        for i in range(4):
            v = (i + 1) / 4
            rx, ry = g.w * (0.3 + 0.4 * v), 6 + 5 * v
            pts = [(g.x + rx * math.cos(2 * math.pi * j / 28), g.y + g.size * 0.48 + ry * math.sin(2 * math.pi * j / 28))
                   for j in range(29)]
            L.fx.append(ev(BACK, t0 + 0.13 + 0.05 * i, t0 + 0.13 + 0.05 * (i + 1), 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord3"
                           f"\\blur3\\1a&HFF&\\3c{bgr(mix(c.col, WHITE, 0.5))}\\3a&H{0x30 + int(0xC0 * v):02X}&{cl}\\p1",
                           _stroke(pts, 1.4) + "{\\p0}"))


NGNL5_VERBS = {'金文环': V_crown_rings, '骰': V_die, '花色': V_suits, '盘': V_board, '解析': V_analyse,
               '翻入': V_turn_in, '落子': V_place}
