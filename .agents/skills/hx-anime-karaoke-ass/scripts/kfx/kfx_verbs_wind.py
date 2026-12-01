"""kfx verbs invented for 东方《果てなき風の軌跡さえ》 (2026-11-27), all generic (no song text inside):

    风迹[·大]   the wind's trajectory: a gust runs through the span ahead of the singing, each glyph is lifted and leans
                downwind in turn, and a pale wind copy of it streams in from upwind and settles into it.
    祓          a shrine maiden's gohei: two folded paper streamers (紙垂) hang in the seam under the span, swing a little
                on every beat, and each sung glyph bows and is washed white; the streamers fold away before the line goes.
    开海[·<词>] the sea parts (早苗 spell card 開海「海が割れる日」): the line gathers toward the middle, then at the word
                it bursts apart from there; the two halves stand back like walls of water, a curled crest rises on
                each side of the opened gap and spray leaves it.

Why (用户 2026-11-23 / 2026-11-24): each song invents its own actions from the song and its world; drawn things stay
small, sit on or right under the words, never cross a glyph, never spin, never flicker, and end with the line.
"""
import math
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import shape_mv, ms, drop
from kfx_hit import add
from kfx_crys_kit import clip, seam, seam_box

WIND = (196, 246, 228)        # pale wind green, from the MV title card streaks and 早苗's hair light
SEA = (120, 206, 255)
FOAM = (236, 250, 255)


# Agent Notes: 东方 果てなき風の軌跡さえ kfx (风迹 祓 开海)
# .agents/notes/implemented/feature/2026-11-27-kfx-hatenaki-wind.md
def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def V_gust(c):
    """风迹[·大]: a gust runs through the span just ahead of the singing (left to right): each glyph is lifted and leans
    downwind, overshoots and settles; a pale wind-coloured copy of the glyph streams in from upwind, stretched, and
    melts into it. ·大 = the whole-song climax size (bigger lift, longer stream, two copies)."""
    big = c.arg(0) == '大'
    sp = c.span
    k_amp = 1.9 if big else 1.15
    dur = max(0.25, sp[-1].a - sp[0].a)
    step = min(0.09, dur / max(1, len(sp)))
    t0 = sp[0].a - 0.16
    n_copy = 0   # 用户 23:46: the gust's stretched copies read as doubled words (果果, 超超, そそよ); the wind is the glyphs' own lean
    for k, g in enumerate(sp):
        t = min(t0 + k * step, g.a - 0.04)
        lift, lean, push = 7 * k_amp, 7 * k_amp, 9 * k_amp
        add(g, (t, {}), (t + 0.12, dict(dx=push, dy=-lift, rz=lean, sx=0.05, sy=0.05)),
            (t + 0.3, dict(dx=push * 0.3, dy=-lift * 0.35, rz=lean * 0.3)), (t + 0.42, dict(dx=-push * 0.12, rz=-lean * 0.1)),
            (t + 0.6, {}))
        if big:   # the whole span stays borne up by the wind until it is sung, then sets down
            add(g, (t + 0.6, {}), (t + 0.8, dict(dy=-6)), (max(t + 0.81, g.b), dict(dy=-6)), (max(t + 0.82, g.b) + 0.25, {}))
        g.glow = max(g.glow, 0.6 if big else 0.4)
        for j in range(n_copy):
            a = t + 0.01 + j * 0.06
            life = 0.5 + (0.25 if big else 0) + j * 0.08
            x0 = g.x - (30 + 22 * j) * k_amp
            al = ('60', '80', 'A0')[j]
            c.line.fx.append(ev(4, a, a + life, g.style, c.name,
                                f"\\an5\\move({x0:.1f},{g.y - 5 * k_amp:.1f},{g.x:.1f},{g.y:.1f},0,{ms(life * 0.75)})\\bord4\\shad0"
                                f"\\1a&HFF&\\3c{bgr(mix(WIND, c.col, 0.5))}\\3a&H{al}&\\blur6"
                                f"\\fscx{160 + 30 * j}\\fscy94\\fax-0.22"
                                f"\\t(0,{ms(life * 0.75)},\\fscx100\\fscy100\\fax0\\3a&HC0&)\\t({ms(life * 0.75)},{ms(life)},\\3a&HFF&)"
                                + clip(c, 22), g.ch))


def _shide(w, h):
    """a folded paper streamer (紙垂): four paper steps cut from one strip, each a little lower and shifted sideways in
    turn (the zigzag of a gohei's paper), with small fold gaps between them; origin top-left of the \\an7 drawing."""
    d, sh = [], w * 0.55
    hb = h / 4
    for i in range(4):
        x = sh if i % 2 else 0.0
        y = i * hb
        y1 = y + hb - 1.6
        slant = 2.0 if i % 2 else -2.0
        d.append(f"m {x:.1f} {y:.1f} l {x + w:.1f} {y + slant:.1f} {x + w:.1f} {y1 + slant:.1f} {x:.1f} {y1:.1f}")
    return ' '.join(d)


def V_purify(c):
    """祓: a shrine maiden's gohei purifies the span: two folded paper streamers (紙垂) unfold downward in the seam under
    the span's two ends a beat before it is sung, swing a few degrees on every beat (never more than 10), and each glyph
    bows a little and is washed white as it is sung; the streamers fold back up before the line leaves."""
    L, P, sp = c.line, c.P, c.span
    seam(L, P, 26)
    top, bot, _, _ = seam_box(L, P, L.glyphs)
    h = max(20.0, min(46.0, (bot - top) * 0.86))
    w = 15.0
    t_on = sp[0].a - 0.5
    t_off = min(g.t_out for g in sp) - 0.08
    if t_off - t_on < 0.6:
        t_off = t_on + 0.6
    bts = _beats(c, t_on + 0.15, t_off - 0.2)
    for side, g in ((-1, sp[0]), (1, sp[-1])):
        x = g.x + side * g.w * 0.2
        swing, now = '', 0.0
        for k, b in enumerate(bts):
            d = (8 if k % 2 == 0 else -8) * side
            q = ms(b - t_on)
            swing += f"\\t({q},{q + 180},\\frz{d})\\t({q + 180},{q + 520},\\frz0)"
        life = t_off - t_on
        body = (f"\\an7\\pos({x - w * 0.78:.1f},{top + 1:.1f})\\org({x:.1f},{top:.1f})\\bord0\\shad0\\1c{bgr(WHITE)}\\3c{bgr(mix(c.col, (40, 40, 60), 0.5))}"
                f"\\bord1.6\\blur0.5\\fscy0\\alpha&H10&\\t(0,220,\\fscy100){swing}"
                f"\\t({ms(life - 0.22)},{ms(life)},\\fscy0\\alpha&HFF&)" + clip(c, 22) + "\\p1")
        c.line.fx.append(ev(6, t_on, t_off, 'FX', c.name, body, _shide(w, h) + "{\\p0}"))
    for k, g in enumerate(sp):
        a = g.a
        add(g, (a, {}), (a + 0.08, dict(dy=3, sy=-0.05)), (a + 0.24, {}))
        g.glow = max(g.glow, 0.55)
        g.tint = g.tint or mix(c.col, WHITE, 0.75)


def V_part(c):
    """开海[·<词>]: the sea parts. Two beats before the word (default: the middle of the span) the span leans in toward
    the split as if drawing breath; on the word it bursts apart from there: the left half is thrown left and the
    right half right (farther the closer to the split), the two glyphs at the split tilt outward like walls of water and
    the halves stand open until the line leaves. The two glyphs at the split rise behind themselves as walls of water: three
    blurred sea-blue copies of each, stretched 165 %, 215 % and 260 % tall from its foot, leaning outward, stand until the line goes. The main course of 海を裂いて (MV 1:00-1:06: 早苗's gohei swing in the battle)."""
    L, P, sp = c.line, c.P, c.span
    word = c.arg(0)
    gl = L.glyphs
    if word:
        i = c.glyph_by_text(word)
        k_split = gl.index(sp[0]) + len(sp) // 2 if i is None else i
    else:
        k_split = gl.index(sp[0]) + len(sp) // 2
    T = gl[min(k_split, len(gl) - 1)].a
    bts = [b for b in (P.get('beats') or []) if abs(b - T) < 0.2]
    if bts:
        T = min(bts, key=lambda b: abs(b - T))
    t_end = min(g.t_out for g in gl) - 0.05
    left = gl[:k_split]
    right = gl[k_split:]
    gap_x = (left[-1].x + left[-1].w / 2 + right[0].x - right[0].w / 2) / 2 if left and right else gl[0].x
    open_w = 46.0
    for k, g in enumerate(gl):
        s = -1 if k < k_split else 1
        near = 1.0 - min(1.0, abs(g.x - gap_x) / 420)
        dx = s * open_w * (0.55 + 0.45 * near)
        rz = s * 9 if (k == k_split - 1 or k == k_split) else s * 2 * near
        add(g, (T - 0.45, {}), (T - 0.08, dict(dx=-s * 5, sx=-0.04)), (T + 0.06, dict(dx=dx * 1.15, rz=rz * 1.2, sx=0.05, bl=0.8)),
            (T + 0.22, dict(dx=dx * 0.96, rz=rz)), (T + 0.32, dict(dx=dx, rz=rz)), (max(T + 0.33, t_end), dict(dx=dx, rz=rz)))
        g.glow = max(g.glow, 0.5)
    life = max(0.6, t_end - T)                    # the walls of water are the two glyphs at the split, in ink (用户 v4: no drawn blobs)
    # (the two walls of water drawn as stretched copies of the split glyphs read as a doubled 裂: removed 23:46)

WIND_VERBS = {'风迹': V_gust, '祓': V_purify, '开海': V_part}
