"""kfx ink verbs (东方《果てなき風の軌跡さえ》 v5, 2026-11-27; generic, no song text inside).

用户 2026-11-27 21:36 看 v4: "你那个什么垃圾特效, 搞几个圆圈走一下, 你就管这个叫特效了?" Every drawn dot, ring,
blob, petal and rectangle was taken out of this song. What is left happens in the words' own ink: every verb here
draws copies of the sung glyph itself (the real font, its own shape), moved, coloured, stretched or blurred.

    墨弹·聚[·<字>]  夢想封印 in ink: seven copies of each word in seven colours close in from seven sides, one a beat,
                    and sink into it (the word is squeezed smaller with each); on <字> they burst back out.
    墨弹·上          the word fires back: three small copies of each sung glyph shoot up from above its ruby in a fan.
    墨弹·击          a volley strikes the word: three red copies of each sung glyph come in from the right, each
                    closer and stronger, hit it, and it is knocked back with a red flush.
    字光[·<#色>]     light in the shape of the word: on its note a glowing outline of the glyph swells out of it and fades.
    洇               the ink weeps: a cold copy of the sung glyph runs down out of it, stretched and blurred.
    传               handed on: a warm copy leaves each sung glyph and flows into the next one, which lights on arrival.
    置               left behind: a grey copy of each sung glyph stays where it was, sinks and fades, while the glyph moves on.
    抹               erased: the sung glyph is smeared to the right in fading copies and turns to ash.
    扬[·大]          the wind lifts the ink: on the beats after a glyph is sung, a pale copy is lifted off it and blown
                    downwind. ·大 = three layers each beat.
"""
import math
from kfx_core import kf, ev, bgr, mix, WHITE, hexrgb
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _real

RAINBOW = [(255, 96, 112), (255, 168, 80), (255, 230, 110), (126, 236, 140), (100, 204, 255), (124, 132, 255), (206, 120, 255)]
RED, MINT, ASH, COLDINK = (230, 40, 60), (140, 255, 206), (150, 150, 160), (150, 176, 236)


# Agent Notes: 东方 果てなき風の軌跡さえ kfx v5 (全曲不画图形, 只用字自己的形)
# .agents/notes/implemented/feature/2026-11-27-kfx-hatenaki-ink.md
def _clip(c, side=24, top=36):
    b = c.P.get('box')
    return '' if not b else '\\clip(%d,%d,%d,%d)' % (round(b[0] + side), round(b[1] + top), round(b[2] - side), round(b[3] - side))


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


# Agent Notes: 东方 果てなき風の軌跡さえ kfx v6.3 (离开字的字影一律撤下, 余韵 不用)
# .agents/notes/implemented/feature/2026-11-27-kfx-hatenaki-nocopy.md
def copy(c, g, layer, t0, t1, p0, p1, tags, m=(0, None), an=5):
    """a copy of glyph g (its own character in its own style) moving p0 -> p1; tags after position."""
    mv = '' if m[1] is None else f",{int(m[0])},{int(m[1])}"
    if max(abs(p0[0] - g.x), abs(p0[1] - g.y), abs(p1[0] - g.x), abs(p1[1] - g.y)) > 3:
        return    # 用户 23:46 "有些字前后两句都重叠在一起了": no copy of a glyph ever stands away from the glyph (even as an outline it reads as text)
    c.line.fx.append(ev(layer, t0, t1, g.style, c.name, f"\\an{an}\\move({p0[0]:.1f},{p0[1]:.1f},{p1[0]:.1f},{p1[1]:.1f}{mv})\\shad0{tags}{_clip(c)}", g.ch))


def glowtag(col, a=0x30, bord=3, blur=3):
    return f"\\1c{bgr(mix(col, WHITE, .55))}\\3c{bgr(col)}\\bord{bord}\\blur{blur}\\alpha&H{a:02X}&"


def _word(c, default):
    w = c.arg(1) or c.arg(0)
    if w and w not in ('聚', '上', '击'):
        k = c.glyph_by_text(w, last=False)
        if k is not None:
            return c.line.glyphs[k]
    return default


def V_inkshot(c):
    """墨弹·聚[·<字>] | 墨弹·上 | 墨弹·击: danmaku made of the words. 聚: from half a beat before the span, seven copies of
    each glyph of the span (rainbow, glowing, 70 % alpha) start 150 px out on seven sides (above, beside, below) and close
    in, one colour a beat (or 0.12 s apart), each sinking into the word as it arrives (0.28 s ease-in) and leaving one more coloured outline of the
    word round it (108 % to 150 %, the seal's layers) until the release; every arrival
    squeezes the span 3 % and presses it down; on <字> (default the glyph after the span) all seven burst back out to
    200 px and fade, and the span springs back past its size. 上: as each glyph is sung it recoils and three copies of
    it at 40 % size shoot from above its ruby straight up in a 40-degree fan, 90 px, fading. 击: as each glyph is sung
    three red copies of it, the nearest the strongest, come in from 230 px to its right in 0.15 s, hit it and vanish; it
    is knocked back (left, down, tilted) and a red copy over it fades in 0.3 s."""
    mode = c.arg(0, '聚')
    L = c.line
    sp = _real(c.span)
    gl = _real(L.glyphs)
    t_off = min(g.t_out for g in gl)
    if mode == '上':
        for g in sp[:6]:
            t = g.a + 0.02
            if t > g.t_out - 0.25:
                continue
            add(g, (t, {}), (t + 0.05, dict(dy=5, sy=-0.08, sx=0.04)), (t + 0.16, dict(dy=-3)), (t + 0.3, {}))
            # (the three small copies shooting up from its ruby read as a doubled ruby: removed 23:46)
            copy(c, g, 0, t, t + 0.4, (g.x, g.y), (g.x, g.y), f"\\1a&HFF&\\3c{bgr(MINT)}\\bord3\\blur4\\3a&H40&\\t(0,400,\\3a&HFF&)")
        return
    if mode == '击':
        for g in sp[:6]:
            th = g.a
            if th > g.t_out - 0.25:
                continue
            for j, (dx, a) in enumerate(((230, 0xA0), (160, 0x70), (100, 0x40))):
                s0 = th - 0.15 + 0.02 * j
                copy(c, g, 5, s0, th + 0.02, (g.x + dx, g.y), (g.x + 18, g.y), glowtag(RED, a, 2.5, 2) + f"\\t({ms(th - s0)},{ms(th - s0) + 20},\\alpha&HFF&)",
                     (0, ms(th - s0)))
            copy(c, g, 5, th, th + 0.3, (g.x - 8, g.y + 2), (g.x - 3, g.y), glowtag(RED, 0x30, 3, 2) + "\\t(0,300,\\alpha&HFF&)", (0, 300))
            add(g, (th, {}), (th + 0.04, dict(dx=-11, dy=3, rz=-4, sx=-0.05)), (th + 0.22, dict(dx=-2)), (th + 0.38, {}))
        return
    nxt = [g for g in gl if g.a > sp[-1].a]
    rel = _word(c, nxt[0] if nxt else sp[-1])
    tr = min(rel.a, t_off - 0.35)
    bts = _beats(c, sp[0].a - 0.3, tr - 0.12)
    if len(bts) < 7:
        st = max(0.06, min(0.12, (tr - 0.2 - (sp[0].a - 0.3)) / 7))
        bts = [sp[0].a - 0.3 + st * i for i in range(7)]
    bts = bts[:7]
    angs = [-90, -150, -30, 180, 0, 150, 30]
    for i, (b, col) in enumerate(zip(bts, RAINBOW)):
        a = math.radians(angs[i])
        ox, oy = math.cos(a) * 150, math.sin(a) * 70
        for g in sp:
            s0 = b - 0.28
            copy(c, g, 5, s0, b + 0.08, (g.x + ox, g.y + oy), (g.x, g.y), glowtag(col, 0x30, 3, 2) + "\\t(280,360,\\alpha&HFF&)", (0, 280))
            if tr - b > 0.1 and i % 3 == 0:             # arrived: a seal layer (every third: 用户 23:46, seven read as mud) stays until it breaks
                k = 106 + 3 * i
                copy(c, g, 0, b, tr, (g.x, g.y), (g.x, g.y), f"\\1a&HFF&\\3c{bgr(col)}\\bord2.2\\blur2\\3a&H40&\\fscx{k}\\fscy{k}")
            if g.t_out > tr + 0.2:
                copy(c, g, 5, tr, tr + 0.45, (g.x, g.y), (g.x + ox * 1.35, g.y + oy * 1.35), glowtag(col, 0x40, 3, 2) + "\\t(150,450,\\alpha&HFF&)", (0, 450))
            add(g, (b, {}), (b + 0.06, dict(sx=-0.03, sy=-0.03, dy=0.8)))
    n = len(bts)
    for g in sp:
        g.tracks.append(kf((tr, {}), (tr + 0.08, dict(sx=0.14 + 0.03 * n, sy=0.14 + 0.03 * n, dy=-0.8 * n)),
                           (tr + 0.3, dict(sx=0.03 * n, sy=0.03 * n, dy=-0.8 * n))))


def V_inklight(c):
    """字光[·<#色>]: on each sung glyph's note an outline of the glyph in light (no fill, a 5 px glowing edge in the
    colour, default the line's light tint), over it, swells out of it from 104 % to 138 % and fades in 0.65 s; a
    second, softer and wider one follows 0.1 s later."""
    col = hexrgb(c.arg(0)) if c.arg(0) else mix(c.col, WHITE, 0.35)
    for g in _real(c.span):
        t = g.a
        if t > g.t_out - 0.3:
            continue
        for j, (k, a, bl) in enumerate(((138, 0x00, 3), (160, 0x40, 7))):
            s0 = t + 0.1 * j
            copy(c, g, 5, s0, s0 + 0.65, (g.x, g.y), (g.x, g.y), f"\\1a&HFF&\\3c{bgr(col)}\\bord{4 - j}\\blur{bl}\\3a&H{a:02X}&\\fscx104\\fscy104"
                 f"\\t(0,650,0.6,\\fscx{k}\\fscy{k}\\3a&HFF&)")


def V_bleed(c):
    """洇: the ink weeps. Just after each glyph is sung a cold blue copy of it, hung from its top, stretches down to
    150 % height, slides 14 px down, blurs and fades in 0.9 s."""
    for g in _real(c.span):
        t = g.b
        if t > g.t_out - 0.3:
            continue
        top = g.y - g.size * 0.5
        copy(c, g, 0, t, t + 0.9, (g.x, top), (g.x, top + 14), f"\\1c{bgr(COLDINK)}\\bord0\\blur1\\alpha&H50&"
             f"\\t(0,900,0.8,\\fscy150\\blur6\\alpha&HFF&)", (0, 900), an=8)


def V_relay(c):
    """传: when each glyph of the span (but the last) has been sung, a warm copy of it flows to the next glyph (shrinking
    to 70 %, 0.15-0.4 s) and sinks into it; the next glyph swells 6 % as it arrives."""
    sp = _real(c.span)
    warm = mix(c.col, (255, 210, 150), 0.5)
    for g, h in zip(sp, sp[1:]):
        t0 = g.b - 0.05
        d = max(0.15, min(0.4, h.a - t0))
        if t0 + d > h.t_out - 0.2:
            continue
        copy(c, g, 5, t0, t0 + d + 0.08, (g.x, g.y), (h.x, h.y), glowtag(warm, 0x18, 3, 2) + f"\\t(0,{ms(d)},\\fscx70\\fscy70)"
             f"\\t({ms(d)},{ms(d) + 80},\\alpha&HFF&)", (0, ms(d)))
        add(h, (t0 + d, {}), (t0 + d + 0.06, dict(sx=0.06, sy=0.06)), (t0 + d + 0.25, {}))


def V_leave(c):
    """置: 0.1 s after each glyph is sung a grey copy of it is left where it stood: it sinks 12 px, drifts 10 px back
    (left) and fades over 1.4 s, while the glyph itself is nudged on (4 px right) and settles."""
    for g in _real(c.span):
        t = g.b + 0.1
        if t > g.t_out - 0.3:
            continue
        copy(c, g, 0, t, t + 1.4, (g.x, g.y), (g.x - 10, g.y + 12), f"\\1c{bgr(ASH)}\\3c{bgr(mix(ASH, (0, 0, 0), .5))}\\bord1.5\\blur1\\alpha&H58&"
             f"\\t(0,1400,\\alpha&HFF&\\blur3)", (0, 1400))
        add(g, (t, {}), (t + 0.08, dict(dx=4)), (t + 0.4, {}))


def V_smear(c):
    """抹: as each glyph is sung it is smeared to the right: four copies at 8-32 px, each paler and blurrier, hold
    0.15 s and fade by 0.55 s; the glyph turns ash and loses 40 % of its strength until the line leaves."""
    for g in _real(c.span):
        t = g.b
        if t > g.t_out - 0.3:
            continue
        for j in range(4):
            dx = 8 * (j + 1)
            copy(c, g, 0, t, t + 0.55, (g.x + dx * 0.3, g.y), (g.x + dx, g.y), f"\\1c{bgr(ASH)}\\bord0\\blur{1 + j:.0f}\\alpha&H{0x60 + 0x20 * j:02X}&"
                 f"\\t(150,550,\\alpha&HFF&)", (0, 150))
        g.dim.append((t + 0.15, ASH))
        g.tracks.append(kf((t, {}), (t + 0.3, dict(am=-0.4))))


def V_lift(c):
    """扬[·大]: on each beat after a glyph of the span is sung (at most four), a pale glowing copy is lifted off it, 30 px up
    and 24 px downwind (right), growing, blurring and fading in 0.75 s; ·大 = three layers each beat (0, 0.06, 0.12 s apart,
    higher and farther), the climax size."""
    big = c.arg(0) == '大'
    col = mix(c.col, WHITE, 0.6)
    for g in _real(c.span):
        for b in _beats(c, g.b, g.t_out - 0.4)[:4]:
            for j in range(3 if big else 1):
                s0 = b + 0.06 * j
                copy(c, g, 5, s0, s0 + 0.75, (g.x, g.y), (g.x + 24 * (1 + j), g.y - 30 * (1 + 0.6 * j)),
                     glowtag(col, 0x38 + 0x18 * j, 2.5, 1.5) + "\\t(0,750,\\alpha&HFF&\\blur5\\fscx112\\fscy112)", (0, 750))


INK_VERBS = {'墨弹': V_inkshot, '字光': V_inklight, '洇': V_bleed, '传': V_relay, '置': V_leave, '抹': V_smear, '扬': V_lift}
