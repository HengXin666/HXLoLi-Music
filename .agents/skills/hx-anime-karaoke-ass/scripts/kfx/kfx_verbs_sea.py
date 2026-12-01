"""kfx verbs: 物象字 of water - the water radical (氵) becomes the sea. (2026-11-25, first used on 罪恶王冠 OP2 v5)

    字浪   海 波 洋 ...  storm: on the note the parts of 氵 (the left components, chosen by shape) rise one after another
           as three small breaking waves - a curling crest of deep water, a lighter inner face, a white foam lip - and
           on each beat they roll a little forward and back; before the line leaves they sink back into the radical.
    字凪   海 湖 ...     calm: the same parts first rock as small wavelets; on ·<字> (the word that says calm, e.g. ·静)
           each one stretches into a level stroke of still water, a light glides along the three of them once, and
           they lie there until they settle back into the radical before the line leaves.

    字涸   涙 泣 ...     dried up: on ·<字> (e.g. ·枯) the parts of 氵 turn to dry sand and crumble away one a half beat;
           the word stands without its water (涙 -> 戻) until the line breaks.

字浪 / 字凪 are used as a pair on the song's two lines about the stormy sea (嵐の海を行く / 嵐の海は静まった): the second answers the
first. Each shape once per song. The waves stay where the radical is (inside the glyph's box), drawn with the skin's
layers so the swap of the real glyph does not show; the word must not be moved by another verb while it is swapped."""
import math, random
from kfx_core import bgr, mix, WHITE, BLACK, clip_poly
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
from kfx_verbs_form import _beat, _beats, _layers, ICE
import kfx_glyphart as A
import kfx_formkit as K

DEEP_SEA = (34, 92, 170)


def _water(cs):
    """the parts of the water radical: components in the left third of the ink, top first."""
    return sorted(A.left(cs, 0.3), key=lambda x: x.c[1])


def wave(w, h):
    """a breaking wave seen from the side, standing on (0, 0) .. (w, 0): a slope up to a crest that curls over to the
    right into a hook. Returns (body, inner face, foam lip)."""
    back = K.bez((0, 0), (w * 0.18, -h * 0.15), (w * 0.3, -h * 1.05), (w * 0.62, -h))
    curl = K.bez((w * 0.62, -h), (w * 0.92, -h * 0.96), (w * 1.02, -h * 0.5), (w * 0.8, -h * 0.42), 8)
    hook = K.bez((w * 0.8, -h * 0.42), (w * 0.7, -h * 0.4), (w * 0.66, -h * 0.62), (w * 0.76, -h * 0.66), 5)
    face = K.bez((w * 0.76, -h * 0.66), (w * 0.62, -h * 0.5), (w * 0.72, -h * 0.12), (w, 0), 8)
    body = back + curl[1:] + hook[1:] + face[1:]
    inner = K.bez((w * 0.3, -h * 0.2), (w * 0.4, -h * 0.75), (w * 0.62, -h * 0.82), (w * 0.72, -h * 0.66), 8) + \
        K.bez((w * 0.72, -h * 0.66), (w * 0.6, -h * 0.4), (w * 0.66, -h * 0.1), (w * 0.86, 0), 6)[1:] + [(w * 0.3, 0)]
    lip = K.ribbon(K.bez((w * 0.36, -h * 0.82), (w * 0.55, -h * 1.06), (w * 0.9, -h * 0.98), (w * 0.86, -h * 0.52), 10), 2.2, 0.4)
    return body, inner, lip


def _swap_window(c, g, a):
    bt = _beat(c)
    t_back = g.t_out - 0.14
    if t_back - a < 0.8:
        return None
    A.swap(g, a - 0.02, t_back)
    return bt, t_back


def V_glyph_wave(c):
    """字浪: the water radical rises as three small breaking waves on the note and rolls on the beats (storm sea)."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    ws = _water(cs)
    if len(ws) < 2:
        return
    rest = [x for x in cs if x not in ws]
    L = c.line
    a = g.a
    sw = _swap_window(c, g, a)
    if not sw:
        return
    bt, t_back = sw

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        at = A.pos(g, a - 0.07)
        lay = _layers(c, g)
        K.draw_rest(fx, nm, c, g, a - 0.08, t_back + 0.06, at, rest, lay, cl)
        water = mix(mix(c.col, DEEP_SEA, 0.3), ICE, 0.2)                 # the line's own blue, a shade deeper
        light = mix(mix(c.col, ICE, 0.5), WHITE, 0.45)
        bs = _beats(c, a + 0.35, t_back - 0.3)
        for k, x in enumerate(ws):
            w = max(21.0, (x.box[2] - x.box[0]) * 2.0) * (1.15 if k == len(ws) - 1 else 1.0)
            h = w * 0.62
            foot = (at[0] + x.c[0] - w * 0.5, at[1] + x.box[3] + (1 if k < len(ws) - 1 else -2))
            body, inner, lip = wave(w, h)
            t0 = a + 0.07 * k
            roll = ''
            for j, b in enumerate(bs):                       # forward on the beat, back between: a sea that breathes
                s = 1 if (j + k) % 2 == 0 else -1
                roll += (f"\\t({ms(b - 0.18 - t0)},{ms(b + 0.06 - t0)},0.6,\\fax{-0.14 * s:.2f}\\fscy{104 if s > 0 else 96})"
                         f"\\t({ms(b + 0.06 - t0)},{ms(b + 0.4 - t0)},1.5,\\fax0\\fscy100)")
            grow = f"\\fscx60\\fscy0\\t(0,240,0.55,\\fscx100\\fscy100)"
            sink = f"\\t({ms(t_back - 0.28 - t0)},{ms(t_back - t0)},1.5,\\fscy0\\alpha&HFF&)"
            for lay_, tags, poly in ((0, K.glow(mix(water, c.col, .5), 3, 4, 0xA0, 0xB8), body),
                                     (4, K.body(water, mix(DEEP_SEA, BLACK, .35), 0.9, 0.45), body),
                                     (5, K.flat(light, 0x50, 0.9), inner),
                                     (6, K.flat(WHITE, 0x10, 0.45), lip)):
                K.put(fx, nm, lay_, t0, t_back, foot, [poly], tags + grow + roll + sink + cl)
            # the radical part itself, back as the waves sink (so the hand-back to the real glyph is seamless)
            loc = [[(px - x.c[0], py - x.c[1]) for px, py in p] for p in x.polys()]
            for lay_, tags in lay:
                K.put(fx, nm, lay_, t_back - 0.22, t_back + 0.06, (at[0] + x.c[0], at[1] + x.c[1]), loc,
                      tags + f"\\fscx0\\fscy0\\t(0,220,0.7,\\fscx100\\fscy100){cl}")
            for lay_, tags in lay:                           # ... and gone into the wave at the note
                K.put(fx, nm, lay_, a - 0.08, a + 0.1, (at[0] + x.c[0], at[1] + x.c[1]), loc,
                      tags + f"\\t(60,180,\\fscx0\\fscy0){cl}")
    _late(L, late)


def V_glyph_calm(c):
    """字凪: the water radical rocks as small wavelets on the note, lies down as three level strokes of still water on
    ·<字> (default: two beats after the note), a light glides along them once, and they settle back before the exit."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    ws = _water(cs)
    if len(ws) < 2:
        return
    rest = [x for x in cs if x not in ws]
    L = c.line
    a = g.a
    sw = _swap_window(c, g, a)
    if not sw:
        return
    bt, t_back = sw
    t_calm = K.word_time(c, c.arg(0), a + 2 * bt)
    t_calm = max(a + 0.35, min(t_calm, t_back - 0.6))

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        at = A.pos(g, a - 0.07)
        lay = _layers(c, g)
        K.draw_rest(fx, nm, c, g, a - 0.08, t_back + 0.06, at, rest, lay, cl)
        water = mix(DEEP_SEA, c.col, 0.35)                       # deeper than the line, so the still water reads on it
        for k, x in enumerate(ws):
            cy = x.c[1] if k < len(ws) - 1 else x.box[3] - 5
            yy = at[1] + cy
            W = max(17.0, (x.box[2] - x.box[0]) * 1.6)
            x_left = x.c[0] - W * 0.55
            # wavelets: a short ripple (one and a half humps) rocking, then pulled level into a still stroke of water
            rip = [(W * u / 18, -2.6 * math.sin(u / 18 * 3 * math.pi + k)) for u in range(19)]
            ripple = K.ribbon(rip, 4.2, 2.8)
            still = [(W * u / 20, -2.8 * (math.sin(math.pi * u / 20) ** 0.5)) for u in range(21)] + \
                    [(W * u / 20, 2.4 * (math.sin(math.pi * u / 20) ** 0.5)) for u in range(20, -1, -1)]
            pos = (at[0] + x_left, yy)
            t0 = a + 0.06 * k
            rock = ''.join(f"\\t({ms(b - 0.2 - t0)},{ms(b + 0.1 - t0)},0.7,\\fax{0.18 if (j + k) % 2 else -0.18})"
                           for j, b in enumerate(_beats(c, a + 0.2, t_calm - 0.2)))
            for lay_, tags in ((0, K.glow(mix(water, c.col, .5), 2.5, 3, 0xA0, 0xB8)), (4, K.body(water, mix(DEEP_SEA, BLACK, .3), 0.8, 0.45))):
                K.put(fx, nm, lay_, t0, t_calm, pos, [ripple], tags + f"\\fscx40\\fscy0\\t(0,200,0.6,\\fscx100\\fscy100){rock}"
                      f"\\t({ms(t_calm - 0.18 - t0)},{ms(t_calm - t0)},\\fax0\\fscy30){cl}")
                K.put(fx, nm, lay_, t_calm, t_back, pos, [still], tags + f"\\fscx92\\fscy60\\t(0,260,0.5,\\fscx100\\fscy100)"
                      f"\\t({ms(t_back - 0.26 - t_calm)},{ms(t_back - t_calm)},1.5,\\fscx30\\alpha&HFF&){cl}")
            hi = K.ribbon([(W * (0.12 + 0.66 * u / 8), -1.1) for u in range(9)], 1.4, 0.4)
            K.put(fx, nm, 5, t_calm + 0.1, t_back - 0.1, pos, [hi], K.flat(WHITE, 0x18, 0.4) + f"\\fad(150,120){cl}")
            # the light gliding along the still water, once, left to right (the next stroke a little later)
            tg = t_calm + 0.3 + 0.08 * k
            if tg + 0.5 < t_back:
                sheen = K.ribbon([(u * 1.6, 0) for u in range(9)], 1.3, 0.2)
                K.put_mv(fx, nm, 6, tg, tg + 0.55, (pos[0], yy - 0.6), (pos[0] + W - 10, yy - 0.6), [sheen],
                         f"\\bord0\\1c{bgr(WHITE)}\\blur0.7\\alpha&HFF&\\t(0,120,\\alpha&H20&)\\t(380,550,\\alpha&HFF&){cl}")
            loc = [[(px - x.c[0], py - x.c[1]) for px, py in p] for p in x.polys()]
            for lay_, tags in lay:
                K.put(fx, nm, lay_, t_back - 0.22, t_back + 0.06, (at[0] + x.c[0], at[1] + x.c[1]), loc,
                      tags + f"\\fscx0\\fscy0\\t(0,220,0.7,\\fscx100\\fscy100){cl}")
                K.put(fx, nm, lay_, a - 0.08, a + 0.1, (at[0] + x.c[0], at[1] + x.c[1]), loc,
                      tags + f"\\t(60,180,\\fscx0\\fscy0){cl}")
    _late(L, late)


def V_glyph_dry(c):
    """字涸: the water radical dries up. On ·<字> (the word that says it, e.g. ·枯; default two beats after the note) the
    parts of 氵 lose their water - they turn the colour of dry sand and dull - and from the next beat they crack and
    crumble one by one (a half beat apart), top first, into dust that falls a little and is gone. What is left of the word stands without
    its water (涙 -> 戻) until the line breaks; the verb breaks it then (the glyph stays swapped to the end)."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    ws = _water(cs)
    if len(ws) < 2:
        return
    rest = [x for x in cs if x not in ws]
    L = c.line
    bt = _beat(c)
    t_dry = K.word_time(c, c.arg(0), g.b + 2 * bt)
    t_dry = max(g.a + 0.3, min(t_dry, g.t_out - 2 * bt - 0.3))
    A.swap(g, t_dry - 0.04, g.t_end + 1)
    bs = _beats(c, t_dry + 0.35, g.t_out - 0.4)
    t0c = bs[0] if bs else t_dry + 0.5
    t_crack = [t0c + k * bt / 2 for k in range(len(ws))]        # one a half beat: the word is 戻 for most of the hold

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        at = A.pos(g, t_dry - 0.08)
        lay = _layers(c, g)
        n0 = len(fx)
        K.draw_rest(fx, nm, c, g, t_dry - 0.1, g.t_end, at, rest, lay, cl, fade=(60, 0))
        held = fx[n0:]
        sand = mix((206, 190, 158), c.col, 0.15)
        rnd = random.Random(L.idx * 43 + 1)
        for k, (x, tc) in enumerate(zip(ws, t_crack)):
            loc = [[(px - x.c[0], py - x.c[1]) for px, py in p] for p in x.polys()]
            p0 = (at[0] + x.c[0], at[1] + x.c[1])
            dry = f"\\t(0,{ms(min(0.45, tc - t_dry - 0.05))},\\1c{bgr(sand)}\\3c{bgr(mix(sand, BLACK, .5))})"
            for lay_, tags in lay:
                held.append(K.put(fx, nm, lay_, t_dry - 0.1, tc, p0, loc, tags + (dry if lay_ >= 4 else f"\\t(0,400,\\alpha&HFF&)") + cl))
            # it cracks into three and crumbles: each piece drops and fades, a few grains of dust fall after it
            bx = x.box
            cx, cy = x.c
            ang = rnd.uniform(-0.6, 0.6)
            cuts = [(math.cos(ang), math.sin(ang)), (math.cos(ang + 1.9), math.sin(ang + 1.9))]
            for sx in (1, -1):
                for sy in (1, -1):
                    piece = []
                    for poly in [x.outer]:
                        q = poly
                        for (nx, ny), sg in zip(cuts, (sx, sy)):
                            q = clip_poly(q, sg * nx, sg * ny, sg * (nx * cx + ny * cy))
                            if len(q) < 3:
                                break
                        if len(q) >= 3:
                            piece.append(q)
                    if not piece:
                        continue
                    pc = K.center(piece[0])
                    ploc = [[(px - pc[0], py - pc[1]) for px, py in piece[0]]]
                    a0 = (at[0] + pc[0], at[1] + pc[1])
                    dx, dy = rnd.uniform(-5, 5), rnd.uniform(14, 24)
                    life = rnd.uniform(0.55, 0.8)
                    K.put_mv(fx, nm, 4, tc, tc + life, a0, (a0[0] + dx, a0[1] + dy), ploc,
                             K.body(sand, mix(sand, BLACK, .5), 0.6, 0.4) + f"\\t({ms(life * 0.3)},{ms(life)},\\alpha&HFF&){cl}")
            for j in range(7):
                gx, gy = at[0] + rnd.uniform(bx[0], bx[2]), at[1] + rnd.uniform(cy, bx[3])
                life = rnd.uniform(0.6, 0.9)
                K.put_mv(fx, nm, 5, tc + 0.05 * j, tc + 0.05 * j + life, (gx, gy), (gx + rnd.uniform(-3, 3), gy + rnd.uniform(14, 24)),
                         [K.circle(rnd.uniform(0.7, 1.2), n=6)], K.flat(sand, 0x20, 0.3) + f"\\t({ms(life * 0.4)},{ms(life)},\\alpha&HFF&){cl}")

        def breakup():
            t = getattr(L, 'shatter_t0', None) or g.t_out
            K.drop_events(fx, held, t, rnd)
        L.after_shatter = getattr(L, 'after_shatter', []) + [breakup]
    _late(L, late)


SEA_VERBS = {'字浪': V_glyph_wave, '字凪': V_glyph_calm, '字涸': V_glyph_dry}
