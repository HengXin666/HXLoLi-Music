"""kfx verbs: 物象字 from 罪恶王冠's own world - the genome of the King's power and the snow of the Lost Christmas.
(2026-11-25, first used on 罪恶王冠 OP2 v5; the shapes are generic: a line of dashes, a glyph with dots)

    字纹   ―― … ー  a long dash unwinds into a double helix (the Void Genome that wakes the King's power): as each dash
           is sung it unzips from the left - the bar ahead, two strands crossing behind it, front strand bright and
           thick, back strand dim and thin, faint rungs between - and on ·<字> (the word that says it starts, e.g. ·始)
           a light runs along the helix once. When the line breaks, the strands break into pieces and fall.
    字雪   終 冬 ...     the dots of 冬 (in 終: the end of the world came in winter) turn to snow crystals on the note
           and the next beat: each dot is the heart of a six-armed dendrite that grows out of it (thin arms, two side
           branches each, a cold glow), and they stay until the word breaks, then fall.

The dashes are swapped for the rest of the line (the helix is drawn instead of them and breaks by itself); the snow is
drawn on the real glyph's dots (the glyph is not swapped). Neither is moved by another verb on the same word."""
import math, random
from kfx_core import bgr, mix, WHITE, BLACK
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
from kfx_verbs_form import _beat, _beats, _layers, VIOLET, ICE
import kfx_glyphart as A
import kfx_formkit as K
from kfx_ice_base import _fall

GENOME = (178, 140, 255)
RUNG = (150, 230, 255)


def helix(x0, x1, ym, amp, lam, phase0=0.0, step=1.5):
    """two strands over [x0, x1]: [(strand, front?, polyline)] runs split where they pass behind; rungs [(x, y0, y1)]."""
    xs = [x0 + step * k for k in range(int((x1 - x0) / step) + 1)] + [x1]
    runs = []
    for s in (1, -1):
        cur, front = [], None
        for x in xs:
            ph = phase0 + 2 * math.pi * (x - x0) / lam
            y = ym + s * amp * math.sin(ph)
            f = s * math.cos(ph) > 0
            if front is not None and f != front:
                cur.append((x, y))
                runs.append((s, front, cur))
                cur = [(x, y)]
            else:
                cur.append((x, y))
            front = f
        if len(cur) > 1:
            runs.append((s, front, cur))
    rungs = []
    x = x0 + lam / 10
    while x < x1:
        ph = phase0 + 2 * math.pi * (x - x0) / lam
        y = amp * math.sin(ph)
        if abs(y) > amp * 0.25:
            rungs.append((x, ym - abs(y) + 0.8, ym + abs(y) - 0.8))
        x += lam / 5
    return runs, rungs


# Agent Notes: 物象字 (罪恶王冠): 字纹 = 破折号解成双螺旋 (基因组), 字雪 = 冬 的两点结成雪晶; 只用在这两句
# .agents/notes/implemented/feature/2026-11-25-kfx-glyph-things-v5.md
def V_glyph_helix(c):
    """字纹: the dashes of the span unwind into a double helix as they are sung, a light runs along it on ·<字>, and it
    breaks and falls with the line."""
    gl = [g for g in _real(c.span) if A.comps(g, c.P)]
    if not gl:
        return
    L = c.line
    for g in gl:
        A.swap(g, g.a - 0.02, g.t_end + 1)
    t_run = K.word_time(c, c.arg(0), gl[-1].b + 0.2)

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        rnd = random.Random(L.idx * 13 + 9)
        lay = _layers(c, gl[0])
        bxs = [A.ink_box(A.comps(g, c.P)) for g in gl]
        at0 = A.pos(gl[0], gl[0].a)
        ym = at0[1] + (bxs[0][1] + bxs[0][3]) / 2
        X0 = A.pos(gl[0], gl[0].a)[0] + bxs[0][0]
        X1 = A.pos(gl[-1], gl[-1].a)[0] + bxs[-1][2]
        amp, lam = 8.0, 36.0
        front_c = mix(mix(GENOME, c.col, 0.3), WHITE, 0.35)
        back_c = mix(mix(GENOME, VIOLET, 0.5), BLACK, 0.3)
        evs, falls = [], []
        for k, (g, bx) in enumerate(zip(gl, bxs)):
            at = A.pos(g, g.a)
            gx0 = X0 if k == 0 else at[0] - g.w / 2
            gx1 = X1 if k == len(gl) - 1 else at[0] + g.w / 2
            dur = ms(max(0.12, min(0.45, g.b - g.a + 0.04)))
            y0, y1 = ym - amp - 6, ym + amp + 6
            open_ = f"\\clip({gx0:.0f},{y0:.0f},{gx0:.0f},{y1:.0f})\\t(0,{dur},\\clip({gx0:.0f},{y0:.0f},{gx1 + 1:.0f},{y1:.0f}))"
            # the bar still ahead of the unzipping point
            Y0, Y1 = ym - 30, ym + 30                       # tall: the glow of the bar must not show the clip's edge
            for lay_, tags in lay:
                K.put(fx, nm, lay_, g.a - 0.08, g.a + dur / 1000 + 0.02, at, [p for x in A.comps(g, c.P) for p in x.polys()],
                      tags + f"\\fad(60,0)\\clip({gx0 - 1:.0f},{Y0:.0f},{gx1 + 14:.0f},{Y1:.0f})\\t(80,{dur + 80},\\clip({gx1 + 1:.0f},{Y0:.0f},{gx1 + 14:.0f},{Y1:.0f}))")
            runs, rungs = helix(gx0, gx1, ym, amp, lam, 2 * math.pi * (gx0 - X0) / lam)
            for x, ya, yb in rungs:
                r = [(x - 0.5, ya), (x + 0.5, ya), (x + 0.5, yb), (x - 0.5, yb)]
                evs.append(K.put(fx, nm, 5, g.a, g.t_end, (0, 0), [r], K.flat(mix(RUNG, c.col, .3), 0x68, 0.5) + open_))
            for s, front, pts in runs:
                band = K.ribbon(pts, 3.0 if front else 1.6)
                col = front_c if front else back_c
                mid = sum(p[0] for p in pts) / len(pts)
                tg = t_run + 0.5 * (mid - X0) / max(1.0, X1 - X0)
                run = (f"\\t({ms(tg - g.a)},{ms(tg - g.a + 0.1)},\\1c{bgr(WHITE)}\\3c{bgr(WHITE)})"
                       f"\\t({ms(tg - g.a + 0.1)},{ms(tg - g.a + 0.5)},\\1c{bgr(col)}\\3c{bgr(mix(col, WHITE, .5))})") if front and tg > g.a + 0.2 else ''
                if front:
                    evs.append(K.put(fx, nm, 4, g.a, g.t_end, (0, 0), [band], K.glow(mix(GENOME, c.col, .4), 2.2, 2.6, 0x80, 0x98) + open_))
                evs.append(K.put(fx, nm, 5 if not front else 6, g.a, g.t_end, (0, 0), [band],
                                 f"\\bord{0.5 if front else 0.3}\\1c{bgr(col)}\\3c{bgr(mix(col, WHITE, .5))}\\3a&H40&\\blur0.4" + run + open_))
                falls.append((band, front))

        def breakup():
            t = round(min([getattr(g, 'shatter_at', None) or getattr(L, 'shatter_t0', None) or g.t_out for g in gl]), 2)
            for e in evs:
                if e['e'] > t:
                    e['e'] = max(e['s'], t)
            for band, front in falls:
                _fall(fx, nm, t, rnd.uniform(0.4, 0.6), [band], (6 if front else 5, f"\\bord0.4\\1c{bgr(front_c if front else back_c)}"
                      f"\\3c{bgr(WHITE)}\\3a&H50&\\blur0.4"), rnd, cl, drop=(8, 22), side=rnd.choice((-1, 1)))
            fx[:] = [e for e in fx if e['e'] - e['s'] > 0.005]
        L.after_shatter = getattr(L, 'after_shatter', []) + [breakup]
    _late(L, late)


def snowflake(R):
    """a six-armed dendrite of radius R around (0, 0): thin arms, two pairs of side branches, a small hexagonal heart."""
    ps = []
    for i in range(6):
        th = math.radians(60 * i - 90)
        d = (math.cos(th), math.sin(th))
        ps.append(K.rot(K.ribbon([(0, 0), (R, 0)], 1.7, 0.5), math.degrees(th)))
        for f, ln in ((0.45, 0.36), (0.72, 0.24)):
            q = (d[0] * R * f, d[1] * R * f)
            for sg in (-1, 1):
                br = K.rot(K.ribbon([(0, 0), (R * ln, 0)], 1.1, 0.3), math.degrees(th) + sg * 58)
                ps.append(K.move(br, *q))
    ps.append([(R * 0.24 * math.cos(math.radians(60 * k)), R * 0.24 * math.sin(math.radians(60 * k))) for k in range(6)])
    return ps


def V_glyph_snow(c):
    """字雪: the two dots of the glyph's right-hand part (冫 in 冬 / 終: the ice radical) freeze into one snow crystal on
    the note - arms first, side branches on the next beat - and it stays in their place; before the line leaves it
    melts back into the two dots, and the real glyph breaks with the line."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    bx = A.ink_box(cs)
    mid = (bx[0] + bx[2]) / 2
    ds = sorted([d for d in A.dots(cs, 0.08) if d.c[0] > mid], key=lambda d: d.c[1])[:2]
    if not ds:
        return
    rest = [x for x in cs if x not in ds]
    L = c.line
    a = g.a
    t_back = g.t_out - 0.14
    if t_back - a < 1.0:
        return
    A.swap(g, a - 0.02, t_back)
    bs = _beats(c, a + 0.3, t_back - 0.6)
    t2 = bs[0] if bs else a + 0.45

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        at = A.pos(g, a - 0.07)
        lay = _layers(c, g)
        K.draw_rest(fx, nm, c, g, a - 0.08, t_back + 0.06, at, rest, lay, cl)
        cx = sum(d.c[0] for d in ds) / len(ds)
        cy = sum(d.c[1] for d in ds) / len(ds)
        span = max(max(d.box[3] for d in ds) - min(d.box[1] for d in ds), max(d.box[2] for d in ds) - min(d.box[0] for d in ds))
        R = max(13.0, min(17.0, span * 0.75))
        p = (at[0] + cx, at[1] + cy)
        arms = [x for k, x in enumerate(snowflake(R)) if k % 5 == 0 or k == 30]
        full = snowflake(R)
        edge = mix(mix(c.col, VIOLET, .25), BLACK, .45)
        d1, d2 = ms(t2 - a), ms(t_back - a)
        for lay_, tags in ((0, K.glow(mix(ICE, c.col, .3), 2.4, 3.4, 0x68, 0x88)),
                           (6, f"\\bord0.7\\1c{bgr(mix(ICE, WHITE, .35))}\\3c{bgr(edge)}\\3a&H18&\\blur0.3")):
            K.put(fx, nm, lay_, a, t2 + 0.05, p, arms, tags + f"\\fscx0\\fscy0\\t(0,300,0.5,\\fscx100\\fscy100){cl}")
            K.put(fx, nm, lay_, t2, t_back, p, full, tags + f"\\fscx92\\fscy92\\t(0,260,0.6,\\fscx100\\fscy100)"
                  f"\\t({d2 - d1 - 300},{d2 - d1},1.5,\\fscx20\\fscy20\\alpha&HFF&){cl}")
        for d in ds:                                     # the dots: into the crystal at the note, back out of it at the end
            loc = [[(px - d.c[0], py - d.c[1]) for px, py in q] for q in d.polys()]
            dp = (at[0] + d.c[0], at[1] + d.c[1])
            for lay_, tags in lay:
                K.put(fx, nm, lay_, a - 0.08, a + 0.12, dp, loc, tags + f"\\t(60,200,\\fscx0\\fscy0){cl}")
                K.put(fx, nm, lay_, t_back - 0.22, t_back + 0.06, dp, loc, tags + f"\\fscx0\\fscy0\\t(0,220,0.7,\\fscx100\\fscy100){cl}")
    _late(L, late)


GENE_VERBS = {'字纹': V_glyph_helix, '字雪': V_glyph_snow}
