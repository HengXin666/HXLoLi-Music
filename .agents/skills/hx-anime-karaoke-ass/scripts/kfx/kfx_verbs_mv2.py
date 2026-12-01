"""kfx MV-object verbs II (东方《果てなき風の軌跡さえ》 v3, 2026-11-27; generic, no song text inside). Same rules as
kfx_verbs_mv: one object the MV shows, small, inside the lyric box, never a standing background behind the words.

    掌光[·金]     the light in her hands (MV 2:30-2:48, 3:39-4:00 her hands at her chest, a light growing between them):
                  a soft orb of light grows in the seam under the span, swells on the beats, and blooms out and fades
                  when the span is sung.
    霞            すやり霞 (MV 1:35-1:46 and 3:12-3:24, the horizontal cloud bars): short rounded bars slide in from the
                  two ends of the line, stacked, drift slowly outward and fade when the line goes.
    星屑[·一]     falling glitter (MV 3:26-3:36, the starry night): small four-point sparkles drift down around the span and
                  twinkle out; ·一 = one four-point lens sparkle that opens and closes once by the line's end (MV 2:08-2:09,
                  a single star in the dark).
    光芒          rays of light (MV 0:08, praying hands with light bursting out): thin rays open fan-wise from behind the
                  span's middle on its first beat and fade within a beat.
    斜雨          slanting rain (MV 1:47-2:07, the rain across her in the wind): thin slanted streaks fall through the lyric
                  box behind the words for the length of the span.
    纸片          paper strips (MV 2:22, Reimu's paper streamers falling): white paper strips with a red line flutter down
                  past the two ends of the line, tilting as they fall.
"""
import math
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import shape_mv, ms, oval, rect
from kfx_hit import add, poly_d
from kfx_crys_kit import clip, foot

LIGHT = (220, 255, 170)
GOLD = (255, 222, 120)
MIST = (150, 255, 210)


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def _t_off(c):
    return min(g.t_out for g in c.line.glyphs)


def sparkle(r, k=0.16):
    """a four-point lens sparkle, centre (r, r)."""
    q = r * k
    return poly_d([(r, 0), (r + q, r - q), (2 * r, r), (r + q, r + q), (r, 2 * r), (r - q, r + q), (0, r), (r - q, r - q)])


def V_palmlight(c):
    """掌光[·金]: a soft orb of light (pale green-gold, ·金 gold) grows in the seam under the span's middle from half a beat
    before it, swells 10 % on each beat, and when the span's last glyph is sung blooms to twice its size and fades;
    the span's glyphs take a warm glow while it shines."""
    col = GOLD if c.arg(0) == '金' else LIGHT
    sp = c.span
    cx = (sp[0].x + sp[-1].x) / 2
    fy = max(foot(g, c.P) for g in sp) + 12
    t0 = sp[0].a - 0.3
    t1 = min(max(g.b for g in sp) + 0.1, _t_off(c) - 0.2)
    life = t1 - t0
    pulse = ''.join(f"\\t({ms(b - t0)},{ms(b - t0) + 90},\\fscx110\\fscy110)\\t({ms(b - t0) + 90},{ms(b - t0) + 400},\\fscx100\\fscy100)"
                    for b in _beats(c, t0 + 0.3, t1 - 0.2))
    for lay, d, tags in ((0, 130, f"\\1c{bgr(col)}\\blur18\\alpha&H48&"), (0, 44, f"\\1c{bgr(mix(col, WHITE, .6))}\\blur7\\alpha&H00&")):
        c.line.fx.append(ev(lay, t0, t1 + 0.5, 'FX', c.name,
                            f"\\an5\\pos({cx:.1f},{fy:.1f})\\bord0\\shad0{tags}\\fscx0\\fscy0\\t(0,300,\\fscx100\\fscy100){pulse}"
                            f"\\t({ms(life)},{ms(life) + 500},\\fscx200\\fscy200\\alpha&HFF&)" + clip(c, 22) + "\\p1", oval(d, d * 0.7) + "{\\p0}"))
    for g in sp:
        g.glow = max(g.glow, 0.6)


def V_mist(c):
    """霞: three rounded cloud bars (mint, translucent, 60-130 px long, 7 px thick) slide in from each end of the line
    toward it on the span's first beat, stacked 14 px apart at staggered lengths, drift 20 px outward until the line
    goes and fade with it."""
    sp = c.span
    gl = c.line.glyphs
    bts = _beats(c, sp[0].a - 0.2, sp[0].a + 0.5)
    T = bts[0] if bts else sp[0].a
    t_off = _t_off(c)
    y = gl[0].y - 20
    for s, xe in ((-1, gl[0].x - gl[0].w / 2 - 20), (1, gl[-1].x + gl[-1].w / 2 + 20)):
        for k in range(3):
            L = (130, 90, 60)[k] if s < 0 else (70, 120, 95)[k]
            yy = y + 16 * k
            x_rest = xe if s > 0 else xe - L
            x_in = x_rest + s * 90
            t = T + 0.05 * k
            life = t_off - t
            c.line.fx.append(ev(5, t, t_off + 0.4, 'FX', c.name,
                                f"\\an7\\move({x_in:.1f},{yy:.1f},{x_rest:.1f},{yy:.1f},0,350)\\bord0\\shad0\\1c{bgr(mix(MIST, c.col, .25))}\\blur1.5"
                                f"\\alpha&HFF&\\t(0,300,\\alpha&H40&)\\t({ms(life)},{ms(life) + 400},\\alpha&HFF&)" + clip(c, 22) + "\\p1",
                                rect(L, 7, 3.5) + "{\\p0}"))


def V_glitter(c):
    """星屑[·一]: three small four-point sparkles a glyph drift down past the span (beside and between its glyphs, from
    above the ruby to below the line) as it is sung, each opening and closing once; ·一 = one large lens sparkle
    beside the span's end that opens on its last glyph and closes over a second."""
    sp = c.span
    t_lim = _t_off(c) + 0.5
    if c.arg(0) == '一':
        g = sp[-1]
        x, y = g.x + g.w / 2 + 34, g.y - g.size * 0.6
        t = g.a
        for lay, r, tags in ((5, 30, "\\1c&HFFE8C0&\\blur4\\alpha&H50&"), (6, 22, "\\1c&HFFFFFF&\\blur0.8")):
            c.line.fx.append(ev(lay, t, min(t + 1.2, t_lim), 'FX', c.name,
                                f"\\an5\\pos({x:.1f},{y:.1f})\\bord0\\shad0{tags}\\fscx0\\fscy0\\t(0,250,\\fscx100\\fscy100)"
                                f"\\t(450,1200,\\fscx0\\fscy0)" + clip(c, 22) + "\\p1", sparkle(r) + "{\\p0}"))
        return
    for g in sp:
        for k in range(3):
            t = g.a + 0.12 * k
            if t > t_lim - 0.6:
                continue
            x = g.x + g.w * c.rnd.choice((-0.55, 0.55, -0.7, 0.7))
            p0 = (x, g.y - g.size * c.rnd.uniform(0.7, 1.1))
            p1 = (x + c.rnd.uniform(-10, 10), p0[1] + c.rnd.uniform(70, 110))
            life = min(1.1, t_lim - t)
            r = c.rnd.uniform(5, 8)
            c.line.fx.append(shape_mv(6, t, t + life, p0, p1, sparkle(r), f"\\1c&HFFFFFF&\\3c{bgr(mix(c.col, WHITE, .3))}\\bord1\\blur0.6"
                                      f"\\fscx0\\fscy0\\t(0,{ms(life * .3)},\\fscx100\\fscy100)\\t({ms(life * .55)},{ms(life)},\\fscx0\\fscy0)" + clip(c, 22),
                                      (0, ms(life))))


def V_rays(c):
    """光芒: on the span's first beat eleven thin rays open fan-wise (upward half-circle) from a point in the seam under
    the span's middle, reaching 1.6 line heights, revealed outward in 0.15 s, and fade over the next half second."""
    sp = c.span
    bts = _beats(c, sp[0].a - 0.15, sp[0].a + 0.5)
    T = bts[0] if bts else sp[0].a
    cx = (sp[0].x + sp[-1].x) / 2
    cy = max(foot(g, c.P) for g in sp) + 4
    R = sp[0].size * 2.6
    for k in range(11):
        a = math.radians(-180 + 18 * (k + 0.5) + c.rnd.uniform(-4, 4))
        L = R * c.rnd.uniform(0.75, 1.1)
        w = math.radians(1.6)
        pts = [(0, 0), (L * math.cos(a - w), L * math.sin(a - w)), (L * math.cos(a + w), L * math.sin(a + w))]
        c.line.fx.append(ev(0, T, T + 0.7, 'FX', c.name,
                            f"\\an7\\pos({cx:.1f},{cy:.1f})\\org({cx:.1f},{cy:.1f})\\bord0\\shad0\\1c{bgr(mix(GOLD, WHITE, .5))}\\blur2\\alpha&H30&"
                            f"\\fscx20\\fscy20\\t(0,150,\\fscx100\\fscy100)\\t(150,700,\\alpha&HFF&)" + clip(c, 22) + "\\p1", poly_d(pts) + "{\\p0}"))


def V_slantrain(c):
    """斜雨: rain as a particle field (v6, 2026-11-27: the v3 six streaks a second were too thin to read). From the
    line's entrance until it leaves, about 26 drops a second fall behind the whole line, leaning with the wind: each a
    thin streak 14-40 px long (longer = nearer: brighter, faster, 0.28-0.5 s across), at random depth, a few of them
    splashing into a short horizontal flick at the bottom. Heavier (36 a second) while the span is sung."""
    sp = c.span
    L = c.line
    gl = L.glyphs
    t0, t1 = L.t_in, _t_off(c) + 0.2
    s0, s1 = sp[0].a - 0.2, max(g.b for g in sp) + 0.4
    x0, x1 = gl[0].x - gl[0].w / 2 - 110, gl[-1].x + gl[-1].w / 2 + 110
    yt, yb = gl[0].y - gl[0].size * 1.5, gl[0].y + gl[0].size * 1.9
    t = t0
    while t < t1:
        near = c.rnd.random()
        ln = 14 + 26 * near
        life = 0.5 - 0.22 * near
        x = c.rnd.uniform(x0, x1)
        a = int(0xC8 - 0x78 * near)
        c.line.fx.append(shape_mv(0, t, t + life, (x, yt), (x - 46, yb), poly_d([(0, 0), (1.2 + near, 0), (-ln * 0.3, ln), (-ln * 0.3 - 1.2 - near, ln)]),
                                  f"\\1c&HF4ECE4&\\blur{0.5 + 0.6 * (1 - near):.1f}\\alpha&H{a:02X}&" + clip(c, 22), (0, int(life * 1000))))
        if near > 0.75:
            c.line.fx.append(shape_mv(0, t + life, t + life + 0.12, (x - 46, yb), (x - 52, yb - 2), poly_d([(-8, 0), (8, 0), (8, 1.2), (-8, 1.2)]),
                                      f"\\1c&HF4ECE4&\\blur0.6\\alpha&H70&\\t(0,120,\\alpha&HFF&)" + clip(c, 22), (0, 120)))
        t += 1.0 / (36 if s0 <= t <= s1 else 26) * c.rnd.uniform(0.6, 1.4)


def V_paper(c):
    """纸片: on the span's beats (at most four) a white paper strip with a red line flutters down past one end of the
    line (alternating ends), tilting from side to side as it falls 120 px, and fades at the bottom."""
    sp = c.span
    gl = c.line.glyphs
    bts = _beats(c, sp[0].a - 0.1, min(max(g.b for g in sp) + 0.4, _t_off(c)))[:4] or [sp[0].a]
    strip = rect(10, 30, 1) + " m 4 3 l 6 3 6 27 4 27"
    for k, b in enumerate(bts):
        s = -1 if k % 2 == 0 else 1
        x = (gl[0].x - gl[0].w / 2 - 30 - 14 * (k // 2)) if s < 0 else (gl[-1].x + gl[-1].w / 2 + 30 + 14 * (k // 2))
        y0 = gl[0].y - gl[0].size
        tilt = "\\frz-25\\t(0,350,\\frz20)\\t(350,700,\\frz-15)\\t(700,1050,\\frz10)"
        c.line.fx.append(shape_mv(6, b, b + 1.05, (x, y0), (x + s * 20, y0 + 120), strip,
                                  f"\\1c&HFAFAFA&\\3c&H4038D0&\\bord0.8\\blur0.4{tilt}\\t(750,1050,\\alpha&HFF&)" + clip(c, 22), (0, 1050)))


MV2_VERBS = {'掌光': V_palmlight, '霞': V_mist, '星屑': V_glitter, '光芒': V_rays, '斜雨': V_slantrain, '纸片': V_paper}
