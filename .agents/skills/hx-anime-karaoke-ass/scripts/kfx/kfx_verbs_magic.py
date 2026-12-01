"""kfx magic verbs I (东方《果てなき風の軌跡さえ》 v2, 2026-11-27; generic, no song text inside):

    风刃[·大]          a wind blade (学 オンリー 大斩, done as 早苗's wind magic): the span braces, one crescent of wind sweeps
                       across it on the first word sung, with two paler crescents riding behind, every glyph is hacked along the stroke as it
                       passes, leaves of wind spray off the end, the line shakes.
    弹幕[·星|·札|·花|·米]  a Touhou bullet pattern on the beat: fans of small glowing bullets open from the two ends of the
                       line (outward, never across a glyph) and a short fan rises from the span; the next beat's fan is
                       offset by half a step (the pattern reads as a pattern).
    星符[·握|·碎|·捧]   the miracle star (守矢 / 早苗's star spells; MV 2:24 and 3:39 the star she holds): a five-point star
                       blooms behind the span and pulses on the beats; ·握 it is closed into the word (the word lights gold
                       and five sparks leave), ·碎 its five arms break off and fall (a miracle refused), ·捧 it rises
                       above the line and melts into light motes (offered up).

用户 2026-11-27: "每一个动词都要有相应的物象或意象特效"; 高潮学 オンリー 的砍刀, 东方是魔法的世界. Drawn things stay inside
the lyric box (clip), never spin, never flicker, end with the line.
"""
import math
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import shape_mv, ms, petal, rect
from kfx_hit import add, has_pieces, cut_planes, piece, impulse, slash, sparks, flash, shake_line, poly_d
from kfx_crys_kit import clip

WIND = (196, 246, 228)
GOLD = (255, 214, 102)


def star5(r, k=0.42):
    """a five-point star, centre at (r, r) (drawn with \\an7, top-left origin)."""
    pts = []
    for i in range(10):
        a = math.radians(-90 + 36 * i)
        rr = r if i % 2 == 0 else r * k
        pts.append((r + rr * math.cos(a), r + rr * math.sin(a)))
    return poly_d(pts)


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def V_windblade(c):
    """风刃[·大]: a wind blade across the span (学 オンリー 大斩). The span braces, a crescent of wind sweeps it left to right
    when the span's first glyph has been sung (and before the line starts to leave), two paler crescents ride behind it, each glyph is
    hacked along the stroke as the edge passes (upper part knocked along the swing, lower part pushed down, both closing back in 0.38 s: v5, an open cut left a dark seam across the glyph), the line shakes
    (v5: the wind leaves thrown off the end were dropped, 用户 21:36). ·大 = the whole line, thicker, a second cut back the other way."""
    big = c.arg(0) == '大'
    gl = c.line.glyphs
    sp = gl if big else c.span
    t = min(c.span[0].b + 0.02, min(g.t_out for g in gl) - 0.4)   # on the first word sung, never after the line starts to go
    sweep = 0.24 if big else 0.18
    t0 = t - sweep
    x0, x1 = sp[0].x - sp[0].w / 2 - 60, sp[-1].x + sp[-1].w / 2 + 60
    y = sp[0].y
    slope = math.radians(-11 if big else 9)
    d = (math.cos(slope), math.sin(slope))
    for g in sp:
        add(g, (t0 - 0.22, {}), (t0, dict(dx=-6, rz=-2.5, sy=0.05)), (t0 + 0.05, {}))
    S = (x0, y - math.tan(slope) * (x1 - x0) / 2)
    E = (x1, y + math.tan(slope) * (x1 - x0) / 2)
    th = 14 if big else 10   # 用户 23:46: the blade must not cover the words; a thin edge of light
    slash(c.line.fx, c.name, t, S, E, WIND, th=th, bulge=-24, reveal=sweep, life=0.55)
    for j, (dy, k) in enumerate(((-16, 0.55), (18, 0.4))):
        S2, E2 = (S[0] - 20, S[1] + dy), (E[0] - 30, E[1] + dy)
        slash(c.line.fx, c.name, t + 0.05 * (j + 1), S2, E2, mix(WIND, c.col, 0.3), th=th * k, bulge=-18, reveal=sweep, life=0.45,
              glow=False, ghost=False)
    for g in sp:
        tt = max(t0 + sweep * (g.x - x0) / (x1 - x0), g.b)
        yl = S[1] + (E[1] - S[1]) * (g.x - x0) / (x1 - x0) - g.y
        if has_pieces(g):
            for pc in g.pieces:
                pc['trs'].append(impulse(tt, dict(dx=10, dy=3), {}, g.t_end))
            continue
        up, lo = cut_planes(math.degrees(slope), yl * math.cos(slope))
        g.pieces += [piece(tt, [up], [impulse(tt, dict(dx=16, dy=-4, rz=4), {}, g.t_end)], ruby_planes=[up]),
                     piece(tt, [lo], [impulse(tt, dict(dx=-3, dy=7, rz=-1.5), {}, g.t_end)])]
        g.dim.append((tt, mix(c.col, WHITE, 0.45)))
    shake_line(c.line, t, x1, d, amp=12 if big else 8, fall=600)


BULLET = {
    '星': lambda r: star5(r),
    '札': lambda r: rect(r * 1.1, r * 1.9, 1.5),
    '花': lambda r: petal(r * 2.2, r * 1.1),
    '米': lambda r: petal(r * 2.4, r * 1.0),
}


def V_danmaku(c):
    """弹幕[·星|·札|·花|·米]: a Touhou bullet pattern on the beats of the span (at most three): from the two ends of the
    line a fan of seven small bullets opens outward (left fan to the left, right fan to the right) and a fan of five
    rises from above the span; each beat's fans are offset by half a step from the last. Bullets are a white core with a
    coloured rim, never pass over a glyph, and fade before the edge of the lyric box."""
    kind = c.arg(0, '星')
    mk = BULLET.get(kind, BULLET['星'])
    gl = c.line.glyphs
    sp = c.span
    t_lim = min(g.t_out for g in gl) - 0.7
    bts = _beats(c, sp[0].a - 0.05, min(max(g.b for g in sp) + 0.3, t_lim))[:3] or [min(sp[0].a, t_lim)]
    lx, rx = gl[0].x - gl[0].w / 2 - 14, gl[-1].x + gl[-1].w / 2 + 14
    cy = gl[0].y
    top = cy - sp[0].size * 0.95
    mx = (sp[0].x + sp[-1].x) / 2
    rim = mix(c.col, WHITE, 0.15)
    for n, b in enumerate(bts):
        off = 0.5 if n % 2 else 0.0
        fans = [((lx, cy), 180, 120, 7, 125), ((rx, cy), 0, 120, 7, 125), ((mx, top), -90, 80, 5, 70)]
        for (ox, oy), base, spread, cnt, dist in fans:
            for i in range(cnt):
                u = (i + off) / (cnt - 1) - 0.5
                if not -0.5 <= u <= 0.5:
                    continue
                a = math.radians(base + spread * u)
                r = 8.5 if kind != '札' else 7
                dd = dist * c.rnd.uniform(0.55, 1.15)       # a spray, not an arc (an arc of dots reads as a bracket)
                p1 = (ox + math.cos(a) * dd, oy + math.sin(a) * dd)
                life = 0.62 * dd / dist + 0.1
                fz = (math.degrees(a) + 90) if kind in ('札', '米', '花') else 0
                for lay, tags in ((6, f"\\1c{bgr(rim)}\\blur3\\alpha&H40&\\fscx150\\fscy150"),
                                  (7, f"\\1c&HFFFFFF&\\3c{bgr(rim)}\\bord1.4\\blur0.5")):
                    c.line.fx.append(shape_mv(lay, b + 0.03 * ((i * 3) % cnt), b + 0.03 * ((i * 3) % cnt) + life, (ox, oy), p1, mk(r),
                                              f"{tags}\\frz{fz:.0f}\\t({ms(life * 0.55)},{ms(life)},\\alpha&HFF&)" + clip(c, 22),
                                              (0, ms(life)), an=5))
        for g in sp:
            if g.a - 0.05 <= b <= g.b + 0.3:
                add(g, (b, {}), (b + 0.05, dict(sx=0.06, sy=0.06)), (b + 0.2, {}))


def V_star(c):
    """星符[·握|·碎|·捧]: the miracle star. Half a beat before the span a gold five-point star blooms behind it (under the
    glyphs, soft fill, bright rim), overshoots and settles, and swells a little on each beat (scale, never alpha
    flicker). ·握 (default): on the last sung glyph it is closed into the word - it shrinks to the word's centre, the
    glyphs light gold and squeeze once, five small stars leave. ·碎: its five arms break off and fall apart, the word
    shudders (a miracle refused). ·捧: it rises above the line, growing paler, and melts into rising light motes."""
    mode = c.arg(0, '握')
    sp = c.span
    x0, x1 = sp[0].x - sp[0].w / 2, sp[-1].x + sp[-1].w / 2
    cx, cy = (x0 + x1) / 2, sp[0].y
    R = min(max(sp[0].size * 0.95, (x1 - x0) * 0.42), sp[0].size * 1.6)
    t_on = sp[0].a - 0.35
    t_end_sp = max(g.b for g in sp)
    t_go = min(t_end_sp + 0.05, min(g.t_out for g in sp) - 0.35)
    pulse = ''.join(f"\\t({ms(b - t_on)},{ms(b - t_on) + 90},\\fscx108\\fscy108)\\t({ms(b - t_on) + 90},{ms(b - t_on) + 400},\\fscx100\\fscy100)"
                    for b in _beats(c, t_on + 0.4, t_go - 0.3))
    life = t_go - t_on
    base = f"\\an5\\pos({cx:.1f},{cy:.1f})\\bord0\\shad0"
    layers = [(0, f"\\1c{bgr(GOLD)}\\blur14\\alpha&H70&\\fscx120\\fscy120", 1.2), (0, f"\\1c{bgr(mix(GOLD, WHITE, .5))}\\3c{bgr(GOLD)}\\bord3\\blur1.5\\alpha&HA8&", 1.0)]
    for lay, tags, k in layers:
        if mode == '握':
            go = f"\\t({ms(life)},{ms(life) + 220},\\fscx0\\fscy0\\alpha&H20&)"
            tail = 0.22
        elif mode == '捧':
            go = f"\\t({ms(life)},{ms(life) + 900},\\alpha&HFF&\\fscx70\\fscy70)"
            tail = 0.9
        else:
            go = ''
            tail = 0.0
        mv = f"\\move({cx:.1f},{cy:.1f},{cx:.1f},{cy - 70:.1f},{ms(life)},{ms(life) + 900})" if mode == '捧' else ''
        c.line.fx.append(ev(lay, t_on, t_go + tail, 'FX', c.name,
                            (base if not mv else f"\\an5{mv}\\bord0\\shad0") + tags +
                            f"\\fscx0\\fscy0\\t(0,200,\\fscx{118 * k:.0f}\\fscy{118 * k:.0f})\\t(200,380,\\fscx{100 * k:.0f}\\fscy{100 * k:.0f}){pulse}{go}"
                            + clip(c, 22) + "\\p1", star5(R) + "{\\p0}"))
    if mode == '握':
        for g in sp:
            g.tint = mix(GOLD, WHITE, 0.45)
            add(g, (t_go + 0.15, {}), (t_go + 0.22, dict(sx=-0.08, sy=-0.08)), (t_go + 0.4, dict(sx=0.04, sy=0.04)), (t_go + 0.55, {}))
        for i in range(5):
            a = math.radians(-90 + 72 * i)
            p1 = (cx + math.cos(a) * 90, cy + math.sin(a) * 60)
            c.line.fx.append(shape_mv(8, t_go + 0.2, t_go + 0.75, (cx, cy), p1, star5(8), f"\\1c&HFFFFFF&\\3c{bgr(GOLD)}\\bord1.5\\blur0.6"
                                      f"\\t(250,550,\\alpha&HFF&)" + clip(c, 22), (0, 550)))
    elif mode == '碎':
        for i in range(5):
            a = math.radians(-90 + 72 * i)
            arm = poly_d([(0, 0), (R * 0.42 * math.cos(a - 0.63), R * 0.42 * math.sin(a - 0.63)), (R * math.cos(a), R * math.sin(a)),
                          (R * 0.42 * math.cos(a + 0.63), R * 0.42 * math.sin(a + 0.63))])
            p1 = (cx + math.cos(a) * 50, cy + math.sin(a) * 30 + 60)
            c.line.fx.append(ev(2, t_go, t_go + 0.8, 'FX', c.name,
                                f"\\an7\\move({cx:.1f},{cy:.1f},{p1[0]:.1f},{p1[1]:.1f},0,800)\\bord2\\shad0\\1c{bgr(mix(GOLD, WHITE, .5))}\\3c{bgr(GOLD)}"
                                f"\\blur1\\alpha&H90&\\t(300,800,\\alpha&HFF&)" + clip(c, 22) + "\\p1", arm + "{\\p0}"))
        for g in sp:
            add(g, (t_go, {}), (t_go + 0.04, dict(dx=3)), (t_go + 0.08, dict(dx=-3)), (t_go + 0.12, dict(dx=1.5)), (t_go + 0.18, {}))
    else:
        for i in range(8):
            p0 = (cx + c.rnd.uniform(-R * .6, R * .6), cy - 40)
            p1 = (p0[0] + c.rnd.uniform(-10, 10), p0[1] - c.rnd.uniform(40, 70))
            a = t_go + 0.3 + 0.06 * i
            c.line.fx.append(shape_mv(8, a, a + 0.7, p0, p1, star5(4), f"\\1c&HFFFFFF&\\3c{bgr(GOLD)}\\bord1\\blur0.8\\t(300,700,\\alpha&HFF&)" + clip(c, 22), (0, 700)))


MAGIC_VERBS = {'风刃': V_windblade, '弹幕': V_danmaku, '星符': V_star}
