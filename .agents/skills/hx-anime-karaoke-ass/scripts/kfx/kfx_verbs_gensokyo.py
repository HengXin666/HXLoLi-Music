"""kfx Gensokyo verbs I (东方《果てなき風の軌跡さえ》 v4, 2026-11-27; generic, no song text inside).

用户 2026-11-27 21:17: "去学一下他的场景变换, 以及跟灵梦他们大战时扔的那些弹幕, 拿这些作为物象特效背景和意象的字体动画.
比如说, 我进入这个结界, 我全部的字体是不是也可以跟着那种动?" The battle is 早苗 against 灵梦, the keeper of the barrier
and of Gensokyo's common sense; these verbs put that battle on the words themselves:

    越界[·<字>]   the whole line passes through the barrier: a membrane sweeps it left to right from the span's first
                  note, each glyph is squeezed and refracted as it goes through (a violet and a green copy of its ink
                  split off and close back in); inside, the whole line sways in one slow wave on the beats; on <字>
                  (default the span's last glyph) the line breaks out: every glyph lunges and the copies fly apart.
    (v4 的 符札 封印 还击 由 kfx_verbs_ink 的 墨弹 取代: 用户 21:36 否了画出来的圆点光玉和纸片.)
"""
from kfx_core import bgr
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _late, _real
from kfx_verbs_mvact import _ink
import kfx_glyphart as A


# Agent Notes: 东方 果てなき風の軌跡さえ kfx v4 (越界 弹幕战 换景 开创; 伞 鸟居 御柱 字瞳 撤下)
# .agents/notes/implemented/feature/2026-11-27-kfx-hatenaki-gensokyo.md
def _clip(c, side=24, top=40):   # 36 -> 40 (2026-11-28: allowed box top can sit 1 px under box + 36)
    """P['box'] less a margin: kfx_check K2 allows the lyric ink box + 5 %, which sits ~30 px under P['box'] at the top."""
    b = c.P.get('box')
    return '' if not b else '\\clip(%d,%d,%d,%d)' % (round(b[0] + side), round(b[1] + top), round(b[2] - side), round(b[3] - side))


VIOLET, MINT = (186, 120, 255), (120, 255, 196)


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def _at(c, default):
    """the glyph named by the verb's argument (its last occurrence in the line), else default."""
    w = c.arg(0)
    if w:
        k = c.glyph_by_text(w, last=False)
        if k is not None:
            return c.line.glyphs[k]
    return default


def _ghosts(fx, name, g, wins, P, cl):
    """violet / green copies of g's ink at the given (t0, t1, px, alpha) windows, split to either side."""
    polys = _ink(g, P)
    if not polys:
        return
    for col, sgn in ((VIOLET, -1), (MINT, 1)):
        for w0, w1, px, a0, a1 in wins:
            if w1 - w0 < 0.03:
                continue
            ps = [[(x + sgn * px, y) for x, y in p] for p in polys]
            A.follow(fx, name, 5, g, w0, w1, ps, f"\\bord0\\1c{bgr(col)}\\blur5{cl}",
                     lambda s0, s1, a0=a0, a1=a1, w0=w0, w1=w1: f"\\1a&H{a0:02X}&\\t(0,{ms(s1 - s0)},\\1a&H{a1:02X}&)")


def V_crossing(c):
    """越界[·<字>]: the line goes through the barrier. From the span's first note a membrane crosses the whole line in
    0.45 s; each glyph squeezes (narrow, tall, a little blurred) as it passes and springs back, a violet and a green copy
    of its ink split 12 px to the sides and close in. Inside, the whole line sways in one wave on the beats (each beat
    a ripple left to right). On <字> (default the span's last glyph) the line breaks out: every glyph lunges right and
    back, the copies fly apart 36 px and fade (no ring: 用户 21:36 否了画出来的圆)."""
    L, sp = c.line, c.span
    gl = _real(L.glyphs)
    t_off = min(g.t_out for g in gl)
    br = _at(c, sp[-1])
    T0 = sp[0].a - 0.08
    tb = min(max(br.a, T0 + 0.6), t_off - 0.35)
    x0, x1 = gl[0].x, gl[-1].x
    span_x = max(1.0, x1 - x0)
    for g in gl:
        tp = T0 + 0.45 * (g.x - x0) / span_x
        add(g, (tp - 0.1, {}), (tp, dict(sx=-0.45, sy=0.18, dy=-4, bl=1.6)), (tp + 0.1, dict(sx=0.1, sy=-0.05)), (tp + 0.24, {}))
        for n, b in enumerate(_beats(c, tp + 0.25, tb - 0.15)):     # inside: one slow ripple a beat
            d = 0.05 * (g.x - x0) / span_x * 4
            s = 1 if n % 2 == 0 else -1
            add(g, (b + d, {}), (b + d + 0.12, dict(dy=-7 * s, rz=2 * s, sx=-0.04)), (b + d + 0.3, {}))
        lag = 0.02 * (g.x - br.x) / 60 if g.x > br.x else 0
        add(g, (tb + lag, {}), (tb + lag + 0.05, dict(dx=16, sx=0.12, sy=-0.05)), (tb + lag + 0.2, dict(dx=-2)), (tb + lag + 0.34, {}))
    cl = _clip(c)

    def late():
        for g in gl:
            tp = T0 + 0.45 * (g.x - x0) / span_x
            _ghosts(L.fx, c.name, g, [(tp - 0.04, tp + 0.08, 18, 0x28, 0x38), (tp + 0.08, tp + 0.2, 10, 0x38, 0x70),
                                      (tp + 0.2, tp + 0.36, 4, 0x70, 0xFF)], c.P, cl)
            if g.t_out > tb + 0.3:
                _ghosts(L.fx, c.name, g, [(tb, tb + 0.1, 16, 0x28, 0x50), (tb + 0.1, tb + 0.26, 16, 0x70, 0xFF)], c.P, cl)
    _late(L, late)


GENSOKYO_VERBS = {'越界': V_crossing}
