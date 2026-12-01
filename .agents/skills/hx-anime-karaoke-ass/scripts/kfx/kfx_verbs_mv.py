"""kfx MV-object verbs I (东方《果てなき風の軌跡さえ》 v3, 2026-11-27; generic, no song text inside).

用户 2026-11-27: "尽可能地贴合这个 MV ... 去取一些物来量化成为物象的特效". Each verb draws one object the MV shows,
small, outside the glyphs (beside the line, above the ruby or behind it only while it moves), inside the lyric box:

    伞           colourful umbrellas (MV 0:33-0:46 and 2:01-2:07, a crowd of flat pastel umbrellas in the rain) open on
                 the beats at the two ends of the line, one after another, and close and sink when the line goes.
    阴阳玉       yin-yang orbs (MV 0:59, 3:02 Reimu's orbs) cross above the line on the beats, each with a red glow.
    红线         red laser streaks (MV 0:51-0:58, 2:55-2:58 Reimu's lasers): long curved red-gold bands sweep behind the
                 line from one side to the other and fade.
    蛙           Suwako's frog (MV 1:15-1:16 the frog hat, Sanae's frog hair ornament) hops along above the ruby from
                 the first glyph of the span to the last, one hop a beat; each landing nudges the glyph below.
    鸟居         a torii (MV 1:10-1:11, 1:19, 1:24 the path through torii at sunset): its two pillars rise at the line's
                 ends and the top beam drops onto them above the ruby on the beat; the line stands inside the gate.
    萤[·金]      fireflies (MV 1:31-1:32 the grass at dusk, 2:30-2:48 and 3:39-4:00 the light around her): soft motes
                 rise around the span, each fading in and out once (never a flicker).
"""
import math
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import shape_mv, ms, oval, rect
from kfx_hit import add, poly_d
from kfx_crys_kit import clip, foot

UMB = [(255, 160, 196), (255, 226, 120), (150, 236, 170), (196, 160, 255), (130, 220, 255), (255, 186, 120)]
VERMIL = (232, 72, 48)


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def _top(sp):
    return min(g.y for g in sp) - sp[0].size * 0.98      # above the ruby


def _t_off(c):
    return min(g.t_out for g in c.line.glyphs)


def umbrella(w):
    """a flat side-view umbrella: a dome with a scalloped rim and a thin crooked handle; origin top-left."""
    h = w * 0.42
    k = w / 4
    dome = f"m 0 {h:.1f} b 0 {-h*0.25:.1f} {w:.1f} {-h*0.25:.1f} {w:.1f} {h:.1f} "
    dome += ' '.join(f"b {w - k*i - k*0.25:.1f} {h - k*0.35:.1f} {w - k*i - k*0.75:.1f} {h - k*0.35:.1f} {w - k*(i+1):.1f} {h:.1f}" for i in range(4))
    hx = w / 2
    handle = f" m {hx-1.2:.1f} {h:.1f} l {hx+1.2:.1f} {h:.1f} l {hx+1.2:.1f} {h+w*0.5:.1f} b {hx+1.2:.1f} {h+w*0.62:.1f} {hx-7:.1f} {h+w*0.62:.1f} {hx-7:.1f} {h+w*0.52:.1f} l {hx-5:.1f} {h+w*0.52:.1f} b {hx-5:.1f} {h+w*0.58:.1f} {hx-1.2:.1f} {h+w*0.58:.1f} {hx-1.2:.1f} {h+w*0.5:.1f}"
    return dome + handle


def V_umbrella(c):
    """伞: up to six pastel umbrellas open, one a beat, alternately at the left and right ends of the line (outside it,
    at staggered heights); each pops open (width from a closed sliver to full, a small overshoot), sways 4 degrees on
    the beats, and when the line goes it closes and sinks."""
    gl = c.line.glyphs
    sp = c.span
    bts = _beats(c, sp[0].a - 0.2, _t_off(c) - 0.4)[:6] or [sp[0].a]
    lx, rx = gl[0].x - gl[0].w / 2 - 30, gl[-1].x + gl[-1].w / 2 + 30
    y = gl[0].y
    t_end = _t_off(c)
    for k, b in enumerate(bts):
        s = -1 if k % 2 == 0 else 1
        w = 46 - 6 * (k // 2)
        x = (lx - (k // 2) * 34) if s < 0 else (rx + (k // 2) * 34)
        yy = y - 30 + (k // 2) * 22
        col = UMB[(k + c.line.idx) % len(UMB)]
        sway = ''.join(f"\\t({ms(q - b)},{ms(q - b) + 300},\\frz{s * 4})\\t({ms(q - b) + 300},{ms(q - b) + 650},\\frz0)" for q in _beats(c, b + 0.4, t_end - 0.2))
        life = t_end - b
        c.line.fx.append(ev(5, b, t_end + 0.5, 'FX', c.name,
                            f"\\an8\\move({x:.1f},{yy:.1f},{x:.1f},{yy + 40:.1f},{ms(life)},{ms(life) + 500})\\org({x:.1f},{yy + w:.1f})\\bord1.2\\shad0"
                            f"\\1c{bgr(col)}\\3c{bgr(mix(col, (40, 40, 70), .55))}\\blur0.5\\alpha&H18&\\fscx8\\t(0,160,\\fscx112)\\t(160,300,\\fscx100){sway}"
                            f"\\t({ms(life)},{ms(life) + 300},\\fscx15)\\t({ms(life) + 200},{ms(life) + 500},\\alpha&HFF&)" + clip(c, 22) + "\\p1",
                            umbrella(w) + "{\\p0}"))


def yinyang(r):
    """a yin-yang orb of radius r, two shapes: (red half with its dot, white half with its dot); origin top-left."""
    d = 2 * r
    red = (f"m {r:.1f} 0 b {d*1.05:.1f} 0 {d*1.05:.1f} {d:.1f} {r:.1f} {d:.1f} b {r*1.55:.1f} {d:.1f} {r*1.55:.1f} {r:.1f} {r:.1f} {r:.1f} "
           f"b {r*0.45:.1f} {r:.1f} {r*0.45:.1f} 0 {r:.1f} 0 ")
    white = (f"m {r:.1f} 0 b {-r*0.05:.1f} 0 {-r*0.05:.1f} {d:.1f} {r:.1f} {d:.1f} b {r*1.55:.1f} {d:.1f} {r*1.55:.1f} {r:.1f} {r:.1f} {r:.1f} "
             f"b {r*0.45:.1f} {r:.1f} {r*0.45:.1f} 0 {r:.1f} 0 ")
    return red, white


def V_yinyang(c):
    """阴阳玉: on each beat of the span (at most three) a red-and-white yin-yang orb crosses above the ruby from one end
    of the box to the other (alternating direction, different heights), trailing a red glow; the glyph it passes over
    ducks a little."""
    sp = c.span
    gl = c.line.glyphs
    bts = _beats(c, sp[0].a - 0.1, min(max(g.b for g in sp) + 0.3, _t_off(c) - 0.5))[:3] or [sp[0].a]
    top = _top(gl)
    x0, x1 = gl[0].x - gl[0].w / 2 - 80, gl[-1].x + gl[-1].w / 2 + 80
    r = 13
    red, white = yinyang(r)
    for k, b in enumerate(bts):
        a, e = (x0, x1) if k % 2 == 0 else (x1, x0)
        y = top - 8 - 14 * (k % 2)
        for lay, d, tags in ((5, oval(2 * r, 2 * r), f"\\1c{bgr(VERMIL)}\\blur8\\alpha&H50&\\fscx170\\fscy130"),
                             (6, red, f"\\1c{bgr(VERMIL)}\\3c{bgr((60, 20, 20))}\\bord1"),
                             (6, white, f"\\1c&HF4F4F4&\\3c{bgr((60, 20, 20))}\\bord1")):
            c.line.fx.append(shape_mv(lay, b, b + 0.7, (a, y), (e, y + 6), d, tags + "\\t(500,700,\\alpha&HFF&)" + clip(c, 22), (0, 700)))
        for g in gl:
            tt = b + 0.7 * abs(g.x - a) / abs(e - a)
            add(g, (tt - 0.04, {}), (tt + 0.03, dict(dy=3, sy=-0.04)), (tt + 0.2, {}))


def _band(S, E, bulge, th):
    pts_t, pts_b = [], []
    dx, dy = E[0] - S[0], E[1] - S[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    for k in range(17):
        u = k / 16
        cx = S[0] + dx * u + nx * bulge * math.sin(math.pi * u)
        cy = S[1] + dy * u + ny * bulge * math.sin(math.pi * u)
        w = th * math.sin(math.pi * u) ** 0.5 / 2
        pts_t.append((cx + nx * w, cy + ny * w))
        pts_b.append((cx - nx * w, cy - ny * w))
    return poly_d(pts_t + pts_b[::-1])


def V_laser(c):
    """红线: on the span's first beat three long curved laser bands (red, with a gold core) sweep behind the line from one
    side of the box to the other in 0.25 s, crossing each other once, and fade over half a second."""
    sp = c.span
    gl = c.line.glyphs
    bts = _beats(c, sp[0].a - 0.15, sp[0].a + 0.5)
    T = bts[0] if bts else sp[0].a
    x0, x1 = gl[0].x - gl[0].w / 2 - 90, gl[-1].x + gl[-1].w / 2 + 90
    y = gl[0].y
    rev = 0.25
    for k, (dy0, dy1, bul) in enumerate(((-50, 30, -26), (40, -40, 20), (-10, 55, 34))):
        S, E = (x0, y + dy0), (x1, y + dy1)
        t = T + 0.06 * k
        for lay, th, tags in ((0, 16, f"\\1c{bgr(VERMIL)}\\blur7\\alpha&H40&"), (0, 4, f"\\1c{bgr((255, 220, 140))}\\blur1\\alpha&H10&")):
            c.line.fx.append(ev(lay, t, t + rev + 0.55, 'FX', c.name,
                                f"\\an7\\pos(0,0)\\bord0\\shad0{tags}\\clip({x0:.0f},{y - 120:.0f},{x0:.0f},{y + 120:.0f})"
                                f"\\t(0,{ms(rev)},\\clip({x0:.0f},{y - 120:.0f},{x1:.0f},{y + 120:.0f}))\\t({ms(rev)},{ms(rev + 0.55)},\\alpha&HFF&)\\p1",
                                _band(S, E, bul, th) + "{\\p0}"))
    for g in gl:
        tt = T + rev * (g.x - x0) / (x1 - x0)
        add(g, (tt, {}), (tt + 0.04, dict(dx=3, rz=-1.5)), (tt + 0.22, {}))


def ov(x, y, w, h):
    """an ellipse with its top-left corner at (x, y)."""
    k = 0.552
    rx, ry = w / 2, h / 2
    cx, cy = x + rx, y + ry
    return (f"m {cx:.1f} {y:.1f} b {cx + rx*k:.1f} {y:.1f} {x + w:.1f} {cy - ry*k:.1f} {x + w:.1f} {cy:.1f} "
            f"b {x + w:.1f} {cy + ry*k:.1f} {cx + rx*k:.1f} {y + h:.1f} {cx:.1f} {y + h:.1f} "
            f"b {cx - rx*k:.1f} {y + h:.1f} {x:.1f} {cy + ry*k:.1f} {x:.1f} {cy:.1f} "
            f"b {x:.1f} {cy - ry*k:.1f} {cx - rx*k:.1f} {y:.1f} {cx:.1f} {y:.1f}")


def frog(w):
    """Suwako's frog seen from the front: a round body with two eye bumps on top, and dark pupils. Returns (body, pupils)."""
    e = w * 0.36
    body = ov(0, e * 0.5, w, w * 0.62) + ' ' + ov(w * 0.06, 0, e, e) + ' ' + ov(w - w * 0.06 - e, 0, e, e)
    p = e * 0.42
    pupils = ov(w * 0.06 + (e - p) / 2, (e - p) / 2, p, p) + ' ' + ov(w - w * 0.06 - e + (e - p) / 2, (e - p) / 2, p, p)
    return body, pupils


def V_frog(c):
    """蛙: Suwako's frog hops along above the ruby, one hop a beat, from over the span's first glyph to over the line's last
    (a parabola of 26 px, squashing on each landing); each landing nudges the glyph below down a little. It jumps off
    the line's end and away when the span is over."""
    gl = c.line.glyphs
    sp = gl[gl.index(c.span[0]):]                        # from the span's first glyph to the line's end
    top = _top(gl) - 14
    beats = _beats(c, sp[0].a - 0.2, min(sp[-1].b + 0.2, _t_off(c) - 0.5)) or [g.a for g in sp]
    w = 30
    body, pupils = frog(w)
    pts = [sp[min(int(k * len(sp) / max(len(beats), 1)), len(sp) - 1)].x for k in range(len(beats))]
    end_x = sp[-1].x + sp[-1].w / 2 + 60
    hops = list(zip(beats, pts)) + [(beats[-1] + 0.45, end_x)]
    cur_x = pts[0]
    t_in = beats[0] - 0.3
    col = (150, 210, 120)
    for k, (t, x) in enumerate(hops):
        t0 = t_in if k == 0 else hops[k - 1][0] + 0.12      # after the last landing's squash
        x0 = cur_x if k == 0 else hops[k - 1][1]
        if t - t0 < 0.1:
            t = t0 + 0.1
        d = t - t0
        last = k == len(hops) - 1
        for lay, shp, tags in ((6, body, f"\\1c{bgr(col)}\\3c{bgr((50, 80, 40))}\\bord1.2"), (7, pupils, "\\1c&H302020&")):
            mid = (x0 + x) / 2
            c.line.fx.append(ev(lay, t0, t0 + d / 2, 'FX', c.name,
                                f"\\an2\\move({x0:.1f},{top:.1f},{mid:.1f},{top - 26:.1f},0,{ms(d / 2)})\\bord0\\shad0{tags}"
                                + (f"\\t({ms(d/2)},{ms(d)},\\alpha&HFF&)" if last else '') + clip(c, 22) + "\\p1", shp + "{\\p0}"))
            c.line.fx.append(ev(lay, t0 + d / 2, t, 'FX', c.name,
                                f"\\an2\\move({mid:.1f},{top - 26:.1f},{x:.1f},{top:.1f})\\bord0\\shad0{tags}"
                                + (f"\\t(0,{ms(d/2)},\\alpha&HFF&)" if last else '') + clip(c, 22) + "\\p1", shp + "{\\p0}"))
        if not last:
            for lay, shp, tags in ((6, body, f"\\1c{bgr(col)}\\3c{bgr((50, 80, 40))}\\bord1.2"), (7, pupils, "\\1c&H302020&")):
                c.line.fx.append(ev(lay, t, t + 0.12, 'FX', c.name, f"\\an2\\pos({x:.1f},{top:.1f})\\bord0\\shad0{tags}\\fscx122\\fscy80"
                                    f"\\t(0,120,\\fscx100\\fscy100)" + clip(c, 22) + "\\p1", shp + "{\\p0}"))
            g = min(sp, key=lambda q: abs(q.x - x))
            add(g, (t, {}), (t + 0.05, dict(dy=4, sy=-0.05)), (t + 0.2, {}))


def V_torii(c):
    """鸟居: a vermilion torii frames the whole line. Its two pillars rise out of the ground at the line's two ends (30 px
    outside), the top beam (kasagi, curved up at its tips) with the tie beam drops onto them above the ruby on the
    span's first beat, and the line jolts once; it stands until the line goes and fades with it."""
    sp = c.span
    gl = c.line.glyphs
    bts = _beats(c, sp[0].a - 0.15, sp[0].a + 0.6)
    T = bts[0] if bts else sp[0].a
    t_off = _t_off(c)
    xl, xr = gl[0].x - gl[0].w / 2 - 34, gl[-1].x + gl[-1].w / 2 + 34
    fy = max(foot(g, c.P) for g in gl) + 6
    ty = _top(gl) - 30                                  # the beams sit clear above the ruby
    pw = 13
    dark = mix(VERMIL, (40, 10, 10), 0.5)
    tags = f"\\1c{bgr(VERMIL)}\\3c{bgr(dark)}\\bord1.2\\blur0.5"
    fade = f"\\t({ms(t_off - T - 0.1)},{ms(t_off - T + 0.15)},\\alpha&HFF&)"
    for x in (xl, xr):
        c.line.fx.append(ev(4, T - 0.35, t_off + 0.2, 'FX', c.name,
                            f"\\an2\\pos({x:.1f},{fy:.1f})\\shad0{tags}\\fscy0\\t(0,300,\\fscy100)\\t({ms(t_off - T + 0.25)},{ms(t_off - T + 0.5)},\\alpha&HFF&)"
                            + clip(c, 22) + "\\p1", rect(pw, fy - ty, 2) + "{\\p0}"))
    W = xr - xl + 70
    kasagi = (f"m 0 0 b {W*0.25:.1f} 9 {W*0.75:.1f} 9 {W:.1f} 0 l {W - 8:.1f} 14 b {W*0.75:.1f} 20 {W*0.25:.1f} 20 8 14")
    nuki = rect(W - 50, 8, 1)
    for dy, shp, off in ((0, kasagi, 0), (24, nuki, 25)):
        c.line.fx.append(ev(5, T - 0.12, t_off + 0.2, 'FX', c.name,
                            f"\\an7\\move({xl - 35 + pw / 2 + off:.1f},{ty - 70 + dy:.1f},{xl - 35 + pw / 2 + off:.1f},{ty - 14 + dy:.1f},0,120)"
                            f"\\shad0{tags}" + fade + clip(c, 22) + "\\p1", shp + "{\\p0}"))
    for g in gl:
        add(g, (T, {}), (T + 0.05, dict(dy=4)), (T + 0.25, {}))


def V_firefly(c):
    """萤[·金]: about three motes a glyph (pale green-gold, ·金 gold) rise slowly around the span from its sung glyphs'
    edges (never from a glyph's middle), each fading in, drifting 40-70 px up with a little sideways sway, and fading
    out over about 1.4 s."""
    gold = c.arg(0) == '金'
    col = (255, 220, 120) if gold else (210, 255, 150)
    t_lim = _t_off(c) + 0.6
    for g in c.span:
        for k in range(3):
            s = -1 if k % 2 == 0 else 1
            t = g.a + c.rnd.uniform(0, 0.45)
            if t > t_lim - 0.6:
                continue
            p0 = (g.x + s * g.w * c.rnd.uniform(0.45, 0.7), g.y + c.rnd.uniform(-g.size * .3, g.size * .4))
            p1 = (p0[0] + c.rnd.uniform(-16, 16), p0[1] - c.rnd.uniform(40, 70))
            life = min(1.4, t_lim - t)
            for lay, sz, tags, al in ((5, 26, f"\\1c{bgr(col)}\\blur6", '38'), (6, 8, f"\\1c{bgr(mix(col, WHITE, .6))}\\blur1.2", '00')):
                c.line.fx.append(shape_mv(lay, t, t + life, p0, p1, oval(sz, sz), tags + f"\\alpha&HFF&\\t(0,300,\\alpha&H{al}&)"
                                          f"\\t({ms(life * .6)},{ms(life)},\\alpha&HFF&)" + clip(c, 22), (0, ms(life))))


MV_VERBS = {'伞': V_umbrella, '阴阳玉': V_yinyang, '红线': V_laser, '蛙': V_frog, '鸟居': V_torii, '萤': V_firefly}
