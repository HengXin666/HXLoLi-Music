"""kfx magic verbs II (东方《果てなき風の軌跡さえ》 v2, 2026-11-27; generic, no song text inside):

    御柱          two sacred pillars (守矢神社的御柱, 神奈子) fall out of the sky at the two ends of the span, plant on its
                  first beat with a thud (dust, the line jolts down) and stand guard until the line goes, then sink.
    结界[·<词>]   a barrier (幻想乡的大结界 / 博丽结界): a thin double frame with four paper talismans at its corners closes
                  round the span; the glyphs inside are pressed; on the word (default the last glyph) it cracks, its
                  pieces burst outward, a pale ring (the gate it opens, MV 0:48) expands, the glyphs spring free.
    风生[·大]     wind grows out of the words (the growing kind of climax, like 罪恶王冠's crystals, here 早苗's wind):
                  as each glyph is sung, curling ribbons of wind grow up from its foot behind it on the beat, sway a few
                  degrees, and at the end of the span are torn off into leaves that blow away downwind. ·大 = more and
                  taller ribbons, and the release is a gust that throws every leaf at once.
"""
import math
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import shape_mv, ms, petal, rect
from kfx_hit import add, impulse, shake_line, dust, poly_d, flash
from kfx_crys_kit import clip, foot

WIND = (196, 246, 228)
WOOD = (168, 112, 70)
ROPE = (238, 226, 190)
SEAL = (196, 120, 255)


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def V_pillar(c):
    """御柱: two log pillars with a rope band fall from above the line at the span's two ends, land on the span's first
    beat (on or after its first note - 0.1 s), throw dust and jolt the whole line down; they stand until the line
    leaves and then sink into the ground. Never over a glyph: they stand 26 px outside the span."""
    sp, P = c.span, c.P
    bts = _beats(c, sp[0].a - 0.12, sp[0].a + 0.6)
    T = bts[0] if bts else sp[0].a
    t_off = min(g.t_out for g in c.line.glyphs)
    hgt = sp[0].size * 1.45
    w = 20.0
    base_y = max(foot(g, P) for g in sp) + 4
    gl = c.line.glyphs
    for s, g in ((-1, gl[0]), (1, gl[-1])):          # outside the whole line: never over a glyph
        x = g.x + s * (g.w / 2 + 30)
        body = (f"m 0 6 b 0 2 {w:.1f} 2 {w:.1f} 6 l {w:.1f} {hgt:.1f} l 0 {hgt:.1f} "
                f"m {w*0.3:.1f} 10 l {w*0.38:.1f} 10 {w*0.38:.1f} {hgt-6:.1f} {w*0.3:.1f} {hgt-6:.1f}")
        band = rect(w + 6, 7, 2)
        y_top = base_y - hgt
        for lay, d, tags, dx, dy in ((3, body, f"\\1c{bgr(WOOD)}\\3c{bgr(mix(WOOD, (40, 20, 10), .6))}\\bord1.6\\blur0.5", 0, 0),
                                     (4, band, f"\\1c{bgr(ROPE)}\\3c{bgr(mix(ROPE, (90, 70, 40), .6))}\\bord1\\blur0.4", -3, hgt * 0.26)):
            c.line.fx.append(ev(lay, T - 0.22, t_off + 0.4, 'FX', c.name,
                                f"\\an7\\move({x - w/2 + dx:.1f},{y_top + dy - 150:.1f},{x - w/2 + dx:.1f},{y_top + dy:.1f},0,220)\\bord0\\shad0{tags}"
                                f"\\alpha&H20&\\t({ms(t_off - T + 0.22)},{ms(t_off - T + 0.62)},\\alpha&HFF&\\fscy40)" + clip(c, 22) + "\\p1", d + "{\\p0}"))
        dust(c.line.fx, c.name, c.rnd, T, x, base_y, n=5, spread=34)
    flash(c.line.fx, c.name, T, ((sp[0].x + sp[-1].x) / 2, base_y), (1, 0), mix(c.col, WHITE, .5), size=40, life=0.14)
    for g in c.line.glyphs:
        add(g, (T, {}), (T + 0.05, dict(dy=6, sy=-0.06)), (T + 0.2, dict(dy=-2)), (T + 0.32, {}))


def _ofuda(w, h):
    return rect(w, h, 1.5) + f" m {w*0.42:.1f} {h*0.15:.1f} l {w*0.58:.1f} {h*0.15:.1f} {w*0.58:.1f} {h*0.85:.1f} {w*0.42:.1f} {h*0.85:.1f}"


def V_barrier(c):
    """结界[·<词>]: a barrier closes round the span half a second before it: a thin double frame (outer purple, inner
    white) with a paper talisman at each corner, drawn in from the middle. The glyphs inside are squeezed a little. On
    the word (default the span's last glyph, at its first note) the frame cracks: it flashes white and its pieces (the
    four sides cut in three, and the talismans) burst outward and fall; the glyphs spring free."""
    sp, P = c.span, c.P
    word = c.arg(0)
    gl = c.line.glyphs
    i = c.glyph_by_text(word) if word else gl.index(sp[-1])
    T = gl[i].a if i is not None else sp[-1].a
    x0 = sp[0].x - sp[0].w / 2 - 14
    x1 = sp[-1].x + sp[-1].w / 2 + 14
    y0 = sp[0].y - sp[0].size * 0.62
    y1 = sp[0].y + sp[0].size * 0.58
    t_on = sp[0].a - 0.5
    W, H = x1 - x0, y1 - y0
    inner = ' '.join(f"{float(v) + 3:.1f}" if v.replace('.', '').replace('-', '').isdigit() else v for v in rect(W - 6, H - 6, 4).split())
    for lay, d, tags in ((5, rect(W, H, 6), f"\\1a&HFF&\\3c{bgr(SEAL)}\\bord3\\blur2"),
                         (6, inner, f"\\1a&HFF&\\3c&HFFFFFF&\\3a&H40&\\bord1.2\\blur0.6")):
        c.line.fx.append(ev(lay, t_on, T + 0.02, 'FX', c.name,
                            f"\\an7\\pos({x0:.1f},{y0:.1f})\\shad0{tags}\\clip({x0 + W/2:.0f},{y0 - 20:.0f},{x0 + W/2:.0f},{y1 + 20:.0f})"
                            f"\\t(0,300,\\clip({x0 - 20:.0f},{y0 - 20:.0f},{x1 + 20:.0f},{y1 + 20:.0f}))\\p1", d + "{\\p0}"))
    for k, (px, py) in enumerate(((x0, y0), (x1, y0), (x0, y1), (x1, y1))):
        tag = f"\\1c&HF4F8FF&\\3c{bgr(mix(SEAL, (120, 20, 40), .5))}\\bord1\\blur0.4"
        s = -1 if px == x0 else 1
        far = (px + s * 60, py + (40 if py == y1 else -10) + 50)
        c.line.fx.append(shape_mv(7, t_on + 0.25, T + 0.02, (px, py), (px, py), _ofuda(12, 22), tag + clip(c, 22), an=5))
        c.line.fx.append(shape_mv(7, T, T + 0.7, (px, py), far, _ofuda(12, 22), tag + f"\\frz{s * 25}\\t(250,700,\\alpha&HFF&)" + clip(c, 22), (0, 700), an=5))
    pieces = []
    for side in range(4):
        for j in range(3):
            if side < 2:
                yy = y0 if side == 0 else y1
                a, b = (x0 + W * j / 3, yy), (x0 + W * (j + 1) / 3, yy)
            else:
                xx = x0 if side == 2 else x1
                a, b = (xx, y0 + H * j / 3), (xx, y0 + H * (j + 1) / 3)
            pieces.append((a, b))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for a, b in pieces:
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        vx, vy = mx - cx, my - cy
        n = math.hypot(vx, vy) or 1
        dist = c.rnd.uniform(40, 80)
        to = (mx + vx / n * dist, my + vy / n * dist + 30)
        seg = poly_d([(a[0] - mx, a[1] - my - 1.5), (b[0] - mx, b[1] - my - 1.5), (b[0] - mx, b[1] - my + 1.5), (a[0] - mx, a[1] - my + 1.5)])
        c.line.fx.append(ev(6, T, T + 0.6, 'FX', c.name,
                            f"\\an7\\move({mx:.1f},{my:.1f},{to[0]:.1f},{to[1]:.1f},0,600)\\bord1\\shad0\\1c&HFFFFFF&\\3c{bgr(SEAL)}\\blur0.8"
                            f"\\t(200,600,\\alpha&HFF&)" + clip(c, 22) + "\\p1", seg + "{\\p0}"))
    flash(c.line.fx, c.name, T, (cx, cy), (1, 0), SEAL, size=W * 0.5, life=0.2)
    # the gate it opens (MV 0:48, the ring that lets her through): a pale ring expands from the break and fades
    c.line.fx.append(ev(6, T, T + 0.6, 'FX', c.name, f"\\an5\\pos({cx:.1f},{cy:.1f})\\shad0\\1a&HFF&\\3c{bgr((190, 255, 220))}\\bord5\\blur3"
                        f"\\fscx30\\fscy30\\t(0,450,\\fscx180\\fscy180)\\t(200,600,\\alpha&HFF&)" + clip(c, 22) + "\\p1", rect(H * 1.3, H * 1.3, H * 0.65) + "{\\p0}"))
    for g in sp:
        add(g, (t_on + 0.2, {}), (t_on + 0.45, dict(sx=-0.05, sy=-0.05)), (T - 0.01, dict(sx=-0.05, sy=-0.05)),
            (T + 0.06, dict(sx=0.1, sy=0.1, dy=-4)), (T + 0.3, {}))
    shake_line(c.line, T, cx, (1, 0), amp=8, fall=500)


def _ribbon(h, s, w=13.0):
    """a curling ribbon of wind from (0, h) up to its tip, bowed to side s; thick at the root, sharp at the tip."""
    pts_l, pts_r = [], []
    for k in range(9):
        u = k / 8
        x = s * (math.sin(u * math.pi * 0.9) * h * 0.22 + u * u * h * 0.18)
        y = h - u * h
        ww = w * (1 - u) ** 0.8 / 2
        pts_l.append((x - ww, y))
        pts_r.append((x + ww, y))
    return poly_d(pts_l + pts_r[::-1])


def V_windgrow(c):
    """风生[·大]: wind grows out of the words. On the beat nearest each glyph's note, two (·大: four) curling ribbons of
    wind grow up from the glyph's foot behind it (under the glyph's layers), bowed left and right, to 1.1 (·大 1.6)
    times the glyph's height; they sway a few degrees on each following beat; at the end of the span (·大: of the line)
    they are torn off into leaves that blow away downwind, with a gust that leans the glyphs."""
    big = c.arg(0) == '大'
    sp, P = c.span, c.P
    beats = c.P.get('beats') or []
    t_rel = (min(g.t_out for g in c.line.glyphs) - 0.3) if big else max(g.b for g in sp) + 0.25
    t_rel = min(t_rel, min(g.t_out for g in c.line.glyphs) - 0.3)
    for k, g in enumerate(sp):
        bt = [b for b in beats if g.a - 0.3 <= b <= g.a + 0.2]
        t = min(bt, key=lambda b: abs(b - g.a)) if bt else g.a
        if t >= t_rel - 0.2:
            t = max(g.a - 0.15, t_rel - 0.45)
        fy = foot(g, P) + 2
        n = 4 if big else 2
        for j in range(n):
            s = -1 if j % 2 == 0 else 1
            h = g.size * (1.9 if big else 1.25) * (1 - 0.18 * (j // 2))
            x = g.x + s * g.w * (0.12 + 0.12 * (j // 2))
            col = mix(WIND, WHITE, 0.15 * (j // 2))
            sway = ''.join(f"\\t({ms(b - t)},{ms(b - t) + 300},\\frz{s * 4})\\t({ms(b - t) + 300},{ms(b - t) + 650},\\frz0)"
                           for b in _beats(c, t + 0.3, t_rel - 0.1))
            life = t_rel - t
            for lay, tags in ((0, f"\\1c{bgr(col)}\\blur7\\alpha&HA8&"), (0, f"\\1c{bgr(mix(col, WHITE, .5))}\\3c{bgr(mix(WIND, c.col, .5))}\\bord1.6\\blur0.8\\alpha&H90&")):
                c.line.fx.append(ev(lay, t, t_rel + 0.12, 'FX', c.name,
                                    f"\\an2\\pos({x:.1f},{fy:.1f})\\org({x:.1f},{fy:.1f})\\bord0\\shad0{tags}\\fscy0\\t(0,260,\\fscy112)\\t(260,420,\\fscy100)"
                                    f"{sway}\\t({ms(life)},{ms(life) + 120},\\alpha&HFF&)" + clip(c, 22) + "\\p1", _ribbon(h, s) + "{\\p0}"))
        add(g, (t, {}), (t + 0.08, dict(dy=-3, sy=0.04)), (t + 0.25, {}))
        g.glow = max(g.glow, 0.5)
        for q in range(4 if big else 2):
            a = t_rel + 0.02 * q
            p0 = (g.x + c.rnd.uniform(-g.w * .4, g.w * .4), fy - c.rnd.uniform(10, g.size * (1.4 if big else 0.9)))
            p1 = (p0[0] + c.rnd.uniform(50, 110), p0[1] - c.rnd.uniform(-20, 40))
            c.line.fx.append(shape_mv(8, a, a + 0.65, p0, p1, petal(14, 6), f"\\1c{bgr(mix(WIND, WHITE, .3))}\\3c{bgr(mix(WIND, c.col, .4))}\\bord0.8"
                                      f"\\blur0.5\\frz{c.rnd.uniform(-30, 30):.0f}\\t(300,650,\\alpha&HFF&)" + clip(c, 22), (0, 650)))
    for g in (c.line.glyphs if big else sp):
        add(g, (t_rel, {}), (t_rel + 0.1, dict(dx=6, rz=5)), (t_rel + 0.35, {}))


MAGIC2_VERBS = {'御柱': V_pillar, '结界': V_barrier, '风生': V_windgrow}
