"""kfx kachou verbs: 華 鳥 風 月 (華鳥風月, 2026-11-29; generic, no song text inside).

The four things the song calls "the one thing that does not change": flowers, birds, wind, moon. 東方花映塚 is the
flower incident (all four seasons' flowers bloom at once); the PV (満福神社 幻想万華鏡 花の異変の章) cuts through
fields of 彼岸花 菖蒲 向日葵 鈴蘭 桜. Everything here is drawn as bezier curves in local coordinates (\\pos at the
thing's centre, so \\fscx scales about it), crisp (blur <= 0.6), and tied to a glyph or the span.

    开花[·樱|彼岸|葵|铃兰|菖蒲][·<#色>]  a flower opens BEHIND each glyph on its note (one frame at 35 %, then fast
                 then slow to full in 0.4 s), the glyph's size, held until the line leaves; colour = the species' own
                 tint mixed into the line colour.
    落英[·<种>]  petals of that species come off the glyphs' upper strokes after each note and fall, swaying and
                 turning (drawn, 30 fps), gone before the line leaves.
    羽           two white feathers come loose from each glyph's top on its note and drift down, rocking.
    鸟影         a swallow flies along just above the span, its beak reaching each glyph on that glyph's note,
                 wings beating 8 times a second; each glyph lifts 5 px as it passes. Leaves off the right end.
    风行         on every beat three thin curved wind strokes sweep the span left to right (0.35 s, tapering, white
                 core on the line colour), and every glyph leans after them.
    月轮         a full moon rises behind the span (from 40 px lower, fast then slow, 0.9 s): pale disc, crisp rim,
                 faint maria; the glyphs' upper halves take a silver sheen while it is up.
"""
import math, random, zlib
from kfx_core import bgr, mix, WHITE, BLACK, ev
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_verbs_fizz import Frames, circ, FPS

K = 0.5523
SPECIES = {'樱': (255, 196, 214), '彼岸': (222, 40, 52), '葵': (255, 196, 40), '铃兰': (246, 250, 240), '菖蒲': (128, 92, 214)}


def _pt(p):
    return f"{p[0]:.1f} {p[1]:.1f}"


def _rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return (c * x - s * y, s * x + c * y)


def petal(L, W, a, notch=0.0, tip=0.0):
    """one petal from the centre outward along angle a: length L, half width W; notch = sakura cleft depth (0..1)."""
    pts = lambda *xy: [_rot(x, y, a) for x, y in xy]
    if notch:
        p = pts((0, 0), (L * 0.25, W * 1.1), (L * 0.85, W * 1.2), (L, W * 0.5), (L * (1 - notch * 0.25), 0),
                (L, -W * 0.5), (L * 0.85, -W * 1.2), (L * 0.25, -W * 1.1), (0, 0))
        return (f"m {_pt(p[0])} b {_pt(p[1])} {_pt(p[2])} {_pt(p[3])} l {_pt(p[4])} {_pt(p[5])} "
                f"b {_pt(p[6])} {_pt(p[7])} {_pt(p[8])} ")
    q = pts((0, 0), (L * 0.3, W), (L * 0.75, W * (0.9 - tip)), (L, 0), (L * 0.75, -W * (0.9 - tip)), (L * 0.3, -W), (0, 0))
    return f"m {_pt(q[0])} b {_pt(q[1])} {_pt(q[2])} {_pt(q[3])} b {_pt(q[4])} {_pt(q[5])} {_pt(q[6])} "


def flower(kind, R, a0=0.0):
    """(petals, centre) drawings of a flower of radius R in local coordinates."""
    if kind == '樱':
        return ''.join(petal(R, R * 0.42, a0 + 2 * math.pi * k / 5 - math.pi / 2, notch=0.5) for k in range(5)), circ(R * 0.16, 0, 0)
    if kind == '葵':
        outer = ''.join(petal(R, R * 0.17, a0 + 2 * math.pi * k / 16, tip=0.5) for k in range(16))
        return outer, circ(R * 0.42, 0, 0)
    if kind == '彼岸':                               # six slim recurved petals, long stamens arching up
        d = ''
        for k in range(6):
            a = a0 + 2 * math.pi * k / 6
            d += petal(R * 0.62, R * 0.09, a, tip=0.3)
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.32
            x1, y1 = math.cos(a) * R * 1.1, math.sin(a) * R * 1.1 - R * 0.1
            cx, cy = math.cos(a) * R * 0.5, math.sin(a) * R * 0.75
            d += f"m 0 0 b {cx:.1f} {cy:.1f} {cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f} l {x1 + 1.4:.1f} {y1 + 0.6:.1f} b {cx + 1.6:.1f} {cy:.1f} {cx + 1.6:.1f} {cy:.1f} 1.6 0 "
        return d, ''.join(circ(R * 0.05, math.cos(-math.pi / 2 + (k - 3) * 0.32) * R * 1.1,
                               math.sin(-math.pi / 2 + (k - 3) * 0.32) * R * 1.1 - R * 0.1) for k in range(7))
    if kind == '铃兰':                               # an arched stem with four bells
        d = f"m {-R:.1f} {-R * 0.2:.1f} b {-R * 0.4:.1f} {-R * 0.9:.1f} {R * 0.4:.1f} {-R * 0.9:.1f} {R:.1f} {-R * 0.1:.1f} " \
            f"l {R - 2:.1f} {-R * 0.05:.1f} b {R * 0.4:.1f} {-R * 0.8:.1f} {-R * 0.4:.1f} {-R * 0.8:.1f} {-R + 2:.1f} {-R * 0.15:.1f} "
        bells = ''
        for k in range(4):
            u = (k + 0.5) / 4
            x = -R + 2 * R * u
            y = -R * 0.2 - math.sin(math.pi * u) * R * 0.55 + R * 0.38
            r = R * (0.2 + 0.05 * math.sin(math.pi * u))
            bells += (f"m {x - r:.1f} {y + r * 0.9:.1f} b {x - r:.1f} {y - r * 0.9:.1f} {x + r:.1f} {y - r * 0.9:.1f} {x + r:.1f} {y + r * 0.9:.1f} "
                      f"l {x + r * 0.55:.1f} {y + r * 0.6:.1f} {x:.1f} {y + r:.1f} {x - r * 0.55:.1f} {y + r * 0.6:.1f} ")
        return bells, d
    if kind == '菖蒲':                               # three drooping falls, three upright standards
        d = ''.join(petal(R, R * 0.36, a0 + math.pi / 2 + 2 * math.pi * k / 3, tip=0.2) for k in range(3))
        d += ''.join(petal(R * 0.75, R * 0.2, a0 - math.pi / 2 + 2 * math.pi * k / 3, tip=0.4) for k in range(3))
        return d, circ(R * 0.1, 0, 0)
    return flower('樱', R, a0)


def _kind(c, default='樱'):
    return next((a for a in c.args if a in SPECIES), default)


def _seed(c):
    return zlib.crc32((c.line.text + c.text).encode()) & 0xffff


def V_bloom(c):
    """开花[·<种>][·<#色>]: see the module doc."""
    L, cl = c.line, _clip(c)
    kind = _kind(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.3]

    def late():
        rnd = random.Random(_seed(c))
        base = SPECIES[kind]
        for g in gl:
            col = mix(base, L.color, 0.15)
            deep = mix(col, BLACK, 0.72)
            heart = mix(col, (255, 230, 120) if kind != '葵' else (90, 50, 20), 0.6)
            R = g.size * (0.92 if kind not in ('葵', '铃兰') else 0.8)   # v2: bigger than the glyph, so it reads round it
            pet, cen = flower(kind, R, rnd.uniform(0, 1.2))
            t0, t1 = g.a - 0.02, g.t_out
            dur = int((t1 - t0) * 1000)
            pos = f"\\an7\\pos({g.x:.1f},{g.y:.1f})\\shad0"
            grow = "\\fscx35\\fscy35\\t(0,400,0.45,\\fscx100\\fscy100)"
            out = f"\\t({max(0, dur - 180)},{dur},\\alpha&HFF&)"
            # v2: a dark silhouette rim under the petals, so a flower reads on any ground (v1 vanished on red fields)
            L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord4.5\\blur0.6\\1a&HFF&\\3c{bgr(mix(deep, BLACK, .5))}\\3a&H30&{grow}{out}{cl}\\p1", pet + "{\\p0}"))
            L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord2\\blur0.5\\1c{bgr(col)}\\3c{bgr(deep)}\\1a&H20&\\3a&H00&{grow}{out}{cl}\\p1", pet + "{\\p0}"))
            if cen:
                L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{pos}\\bord0.8\\blur0.4\\1c{bgr(heart)}\\3c{bgr(deep)}\\1a&H20&{grow}{out}{cl}\\p1", cen + "{\\p0}"))
    _late(L, late)


def V_petalfall(c):
    """落英[·<种>]: see the module doc."""
    L, cl = c.line, _clip(c)
    kind = _kind(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.6]

    def late():
        rnd = random.Random(_seed(c) + 7)
        F = Frames()
        col = mix(SPECIES[kind], L.color, 0.2)
        deep = mix(col, BLACK, 0.75)
        for g in gl:
            pts = [(x, y) for p in _ink(g, c.P) for x, y in p if y < 0] or [(0, -g.size * 0.3)]
            for k in range(6):
                x0, y0 = rnd.choice(pts)
                x0, y0 = g.x + x0, g.y + y0
                t0 = g.a + 0.08 + 0.09 * k
                life = min(1.6, L.t_out - t0 - 0.1)
                if life < 0.4:
                    continue
                vx, sway, spin, ph = rnd.uniform(-20, 30), rnd.uniform(8, 16), rnd.uniform(3, 6), rnd.uniform(0, 6.3)
                sz = rnd.uniform(8.5, 12.5) * g.size / 90
                for f in range(int(life * FPS)):
                    tt = f / FPS
                    x = x0 + vx * tt + sway * math.sin(ph + tt * 3.2)
                    y = y0 + 34 * tt + 26 * tt * tt
                    a = ph + spin * tt
                    w = abs(math.cos(a * 0.7)) * 0.7 + 0.3
                    fade = max(0.0, (tt - life + 0.35) / 0.35)
                    shape = petal(sz * 1.6, sz * 0.7 * w, a, notch=0.5 if kind == '樱' else 0.0, tip=0.3)
                    pts2 = shape.split()
                    d = ' '.join(f"{float(v) + (x if i % 2 == 0 else y):.1f}" if _isnum(v) else v for i, v in _pairs(pts2))
                    F.add(t0 + tt, (5, f"\\bord1.2\\blur0.4\\1c{bgr(col)}\\3c{bgr(deep)}\\alpha&H{int(0x10 + 0xEF * fade):02X}&"), d + ' ')
        F.emit(L.fx, c.name, cl, L.t_out)
    _late(L, late)


def _isnum(v):
    try:
        float(v)
        return True
    except ValueError:
        return False


def _pairs(tokens):
    """index numbers x,y,x,y... (commands do not advance the parity)."""
    i = 0
    for v in tokens:
        if _isnum(v):
            yield i, v
            i += 1
        else:
            yield -1, v


KACHOU_VERBS = {'开花': V_bloom, '落英': V_petalfall}
