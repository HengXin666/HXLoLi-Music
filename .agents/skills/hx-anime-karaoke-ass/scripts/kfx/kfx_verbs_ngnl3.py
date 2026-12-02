"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v3 (2026-12-02), song-agnostic, default off.

用户 2026-12-02 01:44: "你可以参考一下 MV 里面的, 它不是有那个十条盟约吗? 你用他们那种字体以及那种颜色, 就很舒服啊.
我就不知道为什么, 你们总是用这种比较偏卡通的文本配色". Both verbs copy the Ten Covenants card of the MV (0:31-0:34): a
light Mincho in pale lavender-white with a soft violet / magenta halo, written in with a short digital glitch (slices
that jump sideways, a red and a cyan copy split off and close), and a pair of pink corner brackets that snap round
the words the card is pointing at ("【六つ】『盟約に誓』").

    显           the span's glyphs are written in like the card's text: for 0.24 s each glyph is cut into three slices
                 that jump sideways (14, 7, 2 px) with a red and a cyan copy 3 px apart, then it stands; done before it is
                 sung (rule 48.1).
    括[·<秒>]    two pink corner brackets (top-left, bottom-right) open 18 px wide round the span on its first note (or
                 at <秒>) and snap onto it in 0.15 s, stay while the line is on, and fade with it.
"""
import random
from kfx_core import ev, bgr, mix
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip

MAGENTA = (255, 79, 192)          # the brackets and halo of the card (measured at 0:32-0:33)
RED, CYAN = (255, 60, 90), (80, 220, 255)


def _num(s):
    try:
        float(s)
        return True
    except (TypeError, ValueError):
        return False


def V_glitch(c):
    """显: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    rnd = random.Random(int(L.s * 100) + 23)
    deep = mix(c.col, (18, 8, 40), 0.72)
    for k, g in enumerate(_real(c.span)):
        t0 = g.t_in
        t1 = t0 + 0.24
        if g.a - t1 < 0.05:
            continue
        add(g, (t0, dict(am=-1)), (t1 - 0.01, dict(am=-1)), (t1, {}))
        x0, x1 = g.x - g.w / 2 - 20, g.x + g.w / 2 + 20
        ya, yb = g.y - g.size * 0.7, g.y + g.size * 0.7
        cuts = [ya + (yb - ya) * f for f in (0, 0.38, 0.62, 1.0)]
        for step, amp in enumerate((14, 7, 2)):
            a, b = t0 + 0.08 * step, t0 + 0.08 * (step + 1)
            for i in range(3):
                dx = rnd.choice((-1, 1)) * amp * rnd.uniform(0.5, 1.0)
                clip = "\\clip(%d,%d,%d,%d)" % (round(x0 + dx), round(cuts[i]), round(x1 + dx), round(cuts[i + 1]) + 1)
                pos = f"\\an5\\pos({g.x + dx:.1f},{g.y:.1f})\\fs{g.size:.0f}\\shad0"
                for lay, col, ox, tags in ((1, RED, -3, "\\bord0\\blur1\\alpha&H70&"), (1, CYAN, 3, "\\bord0\\blur1\\alpha&H70&")):
                    p2 = f"\\an5\\pos({g.x + dx + ox:.1f},{g.y:.1f})\\fs{g.size:.0f}\\shad0"
                    L.fx.append(ev(lay, a, b, g.style, nm, p2 + tags + f"\\1c{bgr(col)}" + clip, g.ch))
                L.fx.append(ev(2, a, b, g.style, nm, pos + f"\\bord1.5\\blur0.5\\1c&HFFEEF6&\\3c{bgr(deep)}" + clip, g.ch))


def _corner(L, n, t0, t1, te, xa, ya, xb, yb, flip, cl, col):
    """one bracket: an L of arm 22 px and stroke 4 px, its corner moving (xa, ya) -> (xb, yb) over t0..t1, held to te."""
    A, s = 22, 4
    d = f"m 0 0 l {A} 0 l {A} {s} l {s} {s} l {s} {A} l 0 {A}" if not flip else \
        f"m {A} {A} l 0 {A} l 0 {A - s} l {A - s} {A - s} l {A - s} 0 l {A} 0"
    off = A if flip else 0
    for lay, tags in ((0, f"\\bord4\\blur5\\1a&HFF&\\3c{bgr(col)}\\3a&H50&"), (1, f"\\bord0\\blur0.6\\1c{bgr(mix(col, (255, 255, 255), 0.25))}")):
        L.fx.append(ev(lay, t0, t1, 'FX', n, f"\\an7\\move({xa - off:.1f},{ya - off:.1f},{xb - off:.1f},{yb - off:.1f})\\shad0{tags}\\fad(60,0){cl}\\p1", d))
        L.fx.append(ev(lay, t1, te, 'FX', n, f"\\an7\\pos({xb - off:.1f},{yb - off:.1f})\\shad0{tags}\\fad(0,250){cl}\\p1", d))


def V_bracket(c):
    """括[·<秒>]: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    span = _real(c.span)
    if not span:
        return
    T = float(c.arg(0)) if _num(c.arg(0)) else span[0].a - 0.05
    col = mix(c.col, MAGENTA, 0.6)

    def late():
        x0 = min(g.x - g.w / 2 for g in span) - 8
        x1 = max(g.x + g.w / 2 for g in span) + 8
        y0 = min(g.y - g.size * 0.6 for g in span)
        y1 = max(g.y + g.size * 0.52 for g in span)
        te = L.t_out
        if te - T < 0.3:
            return
        _corner(L, nm, T, T + 0.15, te, x0 - 18, y0 - 18, x0, y0, False, cl, col)
        _corner(L, nm, T, T + 0.15, te, x1 + 18, y1 + 18, x1, y1, True, cl, col)
    _late(L, late)


NGNL3_VERBS = {'显': V_glitch, '括': V_bracket}


# ---------------------------------------------------------------- 術式 with interaction (v4), 盟約 blacklisted

# 用户 2026-12-02 01:56: "左右的魔法阵虽然做得很好, 但是没有任何交互, 会让人觉得很空虚". So the circle now works on the
# words: on every sung glyph of its line a rune is fired from the circle's rim along a short arc into that glyph (a
# light trail behind it, 0.2 s); where it lands three small runes burst off the glyph's corners and fade. With ·双 the
# two circles take turns.
def _arc(p0, p1, u, lift):
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u - lift * 4 * u * (1 - u)
    return x, y


def V_circle_live(c):
    """術式[·双][·经]: the v2 circle (kfx_verbs_ngnl2) plus runes fired from it into each sung glyph of the line."""
    from kfx_verbs_ngnl2 import V_circle, _rune, RUNES
    from kfx_ngnl_kit import _block, _stroke
    V_circle(c)
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    if getattr(L, '_live_circle', False):
        return
    L._live_circle = True
    rnd = random.Random(int(L.s * 100) + 41)

    def late():
        x0, y0, x1, y1 = _block(L, P)
        box = P.get('box') or (0, 0, 1920, 1080)
        cy = (y0 + y1) / 2 + 6
        R = min(96, (y1 - y0) * 0.55, cy - box[1] - 46, box[3] - 30 - cy)
        sides = (-1, 1) if '双' in c.args else ((1,) if L.idx % 2 else (-1,))
        cxs = {}
        for s in sides:
            cx = x1 + R * 0.55 if s > 0 else x0 - R * 0.55
            cxs[s] = max(box[0] + R + 30, min(box[2] - R - 30, cx))
        glyphs = sorted(_real(L.glyphs), key=lambda q: q.a)
        col = c.col
        light = mix(col, (255, 255, 255), 0.6)
        for k, g in enumerate(glyphs):
            s = sides[k % len(sides)] if len(sides) > 1 else sides[0]
            if len(sides) > 1:                        # the nearer circle fires
                s = -1 if g.x < P.get('cx', 960) else 1
            src = (cxs[s] - s * R * 0.95, cy - R * 0.2 * rnd.uniform(-1, 1))
            dst = (g.x, g.y - g.size * 0.05)
            fly = 0.2
            T0 = g.a - fly
            lift = 40 + rnd.uniform(0, 30)
            rk = rnd.randrange(len(RUNES))
            n = 6
            for i in range(n):
                a, b = T0 + fly * i / n, T0 + fly * (i + 1) / n
                u1 = (i + 1) / n
                hx, hy = _arc(src, dst, u1, lift)
                trail = [_arc(src, dst, max(0.0, u1 - 0.35 * j / 4), lift) for j in range(5)]
                L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord6\\blur6\\1a&HFF&\\3c{bgr(col)}\\3a&H40&{cl}\\p1",
                               _stroke(trail, 3.6) + _rune(rk, hx, hy, 16, 0) + "{\\p0}"))
                L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\blur0.6\\1c{bgr(light)}\\1a&H20&{cl}\\p1",
                               _stroke(trail, 2.2) + _rune(rk, hx, hy, 16, 0) + "{\\p0}"))
            # the burst where it lands: three runes fly off the glyph's corners and fade (0.35 s)
            for j, (ux, uy) in enumerate(((-1, -1), (1, -1), (1, 1))):
                rj = rnd.randrange(len(RUNES))
                for i in range(5):
                    v = (i + 1) / 5
                    px = g.x + ux * (g.w * 0.42 + 36 * v)
                    py = g.y + uy * (g.size * 0.42 + 26 * v)
                    al = 0x30 + int(0xB0 * v)
                    a, b = g.a + 0.07 * i, g.a + 0.07 * (i + 1)
                    L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord3\\blur3\\1c{bgr(light)}\\3c{bgr(col)}"
                                   f"\\alpha&H{al:02X}&{cl}\\p1", _rune(rj, px, py, 12, 0) + "{\\p0}"))
    _late(L, late)


def V_oath_banned(c):
    raise ValueError('盟約 (左右两道半环罩住字幕) 进了黑名单: 用户 2026-12-02 01:56 "这个特效根本就不好看" (shared/rejected.md)')


NGNL3_VERBS.update({'術式': V_circle_live, '盟約': V_oath_banned})
