"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v5 (2026-12-02), song-agnostic, default off.

用户 2026-12-02 02:05: "你这版高潮部分的动画设计得不错, 但是其他句子还是比较平庸的. 你要把这些特效一路做到最后"; earlier
(02:03) "我只是说你缺少了一些周围的物象". The surrounding objects of the MV's game world, each one working on the words:

    牌[·<n>][·左|·右]   Disboard playing cards (art/ngnl_card_back_<k>.png, ngnl_card_front_<k>.png: k = 0 full width ..
                        3 edge-on, pre-rendered so nothing is scaled, known-gaps 10): <n> cards (1-3, default 2) spin in
                        one after another from the edge of the lyric box at the line's entrance (back side, turning
                        through the edge-on frames) and settle fanned beside the lyric block (side alternates by line, or
                        左 / 右); while the span is sung each of its glyphs turns one card face up (the Ace of Spades) in
                        0.24 s, and a rune shot leaves the turned card along an arc into that glyph, three small runes
                        bursting off it; the glyph dips. Before the line leaves the cards slide out to the side and fade.
"""
import math
import os
import random
from kfx_core import ev, bgr, mix
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip


def _num(s):
    try:
        int(s)
        return True
    except (TypeError, ValueError):
        return False


def _arc(p0, p1, u, lift):
    return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - lift * 4 * u * (1 - u))


def bolt(L, nm, cl, src, dst, t_hit, col, rnd, fly=0.2, size=16):
    """a rune shot from src along an arc into dst, arriving at t_hit, with a light trail; three runes burst off dst."""
    from kfx_verbs_ngnl2 import _rune, RUNES
    from kfx_ngnl_kit import _stroke
    light = mix(col, (255, 255, 255), 0.6)
    lift = 40 + rnd.uniform(0, 30)
    rk = rnd.randrange(len(RUNES))
    n = 6
    for i in range(n):
        a, b = t_hit - fly + fly * i / n, t_hit - fly + fly * (i + 1) / n
        u1 = (i + 1) / n
        hx, hy = _arc(src, dst, u1, lift)
        trail = [_arc(src, dst, max(0.0, u1 - 0.35 * j / 4), lift) for j in range(5)]
        L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord6\\blur6\\1a&HFF&\\3c{bgr(col)}\\3a&H40&{cl}\\p1",
                       _stroke(trail, 3.6) + _rune(rk, hx, hy, size, 0) + "{\\p0}"))
        L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0.6\\1c{bgr(light)}\\1a&H20&{cl}\\p1",
                       _stroke(trail, 2.2) + _rune(rk, hx, hy, size, 0) + "{\\p0}"))
    return light


def burst(L, nm, cl, g, t, col, rnd):
    from kfx_verbs_ngnl2 import _rune, RUNES
    light = mix(col, (255, 255, 255), 0.6)
    for ux, uy in ((-1, -1), (1, -1), (1, 1)):
        rj = rnd.randrange(len(RUNES))
        for i in range(5):
            v = (i + 1) / 5
            px = g.x + ux * (g.w * 0.42 + 36 * v)
            py = g.y + uy * (g.size * 0.42 + 26 * v)
            al = 0x30 + int(0xB0 * v)
            L.fx.append(ev(0, t + 0.07 * i, t + 0.07 * (i + 1), 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord3\\blur3\\1c{bgr(light)}"
                           f"\\3c{bgr(col)}\\alpha&H{al:02X}&{cl}\\p1", _rune(rj, px, py, 12, 0) + "{\\p0}"))


def V_cards(c):
    """牌[·<n>][·左|·右]: see the module doc."""
    from kfx_ngnl_kit import _block
    from PIL import Image
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    span = _real(c.span)
    if not span:
        return
    n = next((max(1, min(3, int(a))) for a in c.args if _num(a)), 2)
    side = -1 if '左' in c.args else 1 if '右' in c.args else (1 if L.idx % 2 == 0 else -1)
    rnd = random.Random(int(L.s * 100) + 61)
    for g in span:                                   # the turned card's shot makes the glyph dip
        add(g, (g.a - 0.01, {}), (g.a + 0.06, dict(dy=6)), (g.a + 0.24, {}))

    def late():
        proj = P.get('proj', '')
        sz = {}
        for f in ('back', 'front'):
            for k in range(4):
                p = f"art/ngnl_card_{f}_{k}.png"
                sz[(f, k)] = (p,) + Image.open(os.path.join(proj, p)).size
        W, H = sz[('back', 0)][1], sz[('back', 0)][2]
        x0, y0, x1, y1 = _block(L, P)
        box = P.get('box') or (0, 0, 1920, 1080)
        cy = (y0 + y1) / 2
        gap = W * 0.62
        base = x1 + 30 + W / 2 if side > 0 else x0 - 30 - W / 2
        spots = []
        for i in range(n):
            cx = base + side * gap * i
            cx = max(box[0] + W / 2 + 24, min(box[2] - W / 2 - 24, cx))
            spots.append((cx, cy + (i - (n - 1) / 2) ** 2 * -10 + (8 if i % 2 else -6)))
        edge_x = box[2] - 10 if side > 0 else box[0] + 10
        t_in = L.t_in
        t_out = L.t_out - 0.02
        t_go = max(t_in + 0.9, t_out - 0.35)
        flips = {}                                    # card i -> times it turns face up
        for j, g in enumerate(span):
            flips.setdefault(j % n, []).append(g)

        def put(layer, a, b, f, k, x, y, x2=None, y2=None, extra=''):
            p, w, h = sz[(f, k)]
            rect = f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"
            pos = (f"\\move({x - w / 2:.1f},{y - h / 2:.1f},{x2 - w / 2:.1f},{y2 - h / 2:.1f})" if x2 is not None
                   else f"\\pos({x - w / 2:.1f},{y - h / 2:.1f})")
            L.fx.append(ev(layer, a, b, 'FX', nm, f"\\an7{pos}\\bord0\\shad0\\1img({p}){extra}{cl}\\p1", rect))

        spin = (0, 1, 2, 3, 2, 1)
        for i, (sx, sy) in enumerate(spots):
            a0 = t_in + 0.12 * i
            fly = 0.42
            nf = 12                                   # flies in from the box edge, spinning through the edge-on frames
            for q in range(nf):
                u0, u1 = q / nf, (q + 1) / nf
                e = lambda u: 1 - (1 - u) ** 3
                xa = edge_x + (sx - edge_x) * e(u0)
                ya = sy - 60 * math.sin(math.pi * u0)
                xb = edge_x + (sx - edge_x) * e(u1)
                yb = sy - 60 * math.sin(math.pi * u1)
                put(2, a0 + fly * u0, a0 + fly * u1, 'back', spin[q % len(spin)], xa, ya, xb, yb,
                    "\\fad(80,0)" if q == 0 else "")
            # resting, turning face up on its glyphs' notes (and back down before the next one)
            t = a0 + fly
            face = 'back'
            for g in flips.get(i, []):
                tf = g.a - 0.24
                if tf > t:
                    put(2, t, tf, face, 0, sx, sy)
                seq = [('back', 1), ('back', 2), ('back', 3), ('front', 3), ('front', 2), ('front', 1)] if face == 'back' else \
                      [('front', 1), ('front', 2), ('front', 3), ('back', 3), ('back', 2), ('back', 1)]
                for q, (f, k) in enumerate(seq):
                    put(2, max(t, tf) + 0.04 * q, max(t, tf) + 0.04 * (q + 1), f, k, sx, sy)
                face = 'front' if face == 'back' else 'back'
                t = max(t, tf) + 0.24
                if face == 'front':
                    bolt(L, nm, cl, (sx, sy - H * 0.2), (g.x, g.y), g.a + 0.2, c.col, rnd, fly=0.2)
                    burst(L, nm, cl, g, g.a + 0.2, c.col, rnd)
            if t_go > t:
                put(2, t, t_go, face, 0, sx, sy)
            out_x = sx + side * 140
            put(2, max(t, t_go), t_out, face, 0, sx, sy, out_x, sy - 20, f"\\fad(0,{ms(t_out - max(t, t_go))})")
    _late(L, late)


NGNL4_VERBS = {'牌': V_cards}
