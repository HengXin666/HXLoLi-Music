"""kfx verbs: 華鳥風月 v11 (2026-11-30), drawn scene effects, every one placed by the seconds it lasts, never over the
words, inside the lyric box (kfx_check K2). Song-agnostic, default off. Each occurrence takes its own seed from its
start time, so no two look the same.

    效·<法>·<秒>·<秒>[·<参>...]
      树[·双|左|右][·粉|紫|白]  cherry trees grow up the sides of the line (双 = both sides, each a different tree:
                       upright, spreading or weeping, a different number of boughs), the boughs reach in over the line,
                       blossoms open along them, petals fall across the line; afterwards the crowns only sway.
      絮               dandelion seeds carried across by the wind above the line.
      金瓣             gold petals drift and turn round the line (behind it).
      彼岸             red spider lilies grow up out of the bottom on both sides (stem first, then the curled flower).
      冰               ice crystals fall and turn slowly at the sides.
      斩[·蓝|金]       a sword stroke: a bright crescent cut across the band above the words, its light running off as
                       sparks (蓝 cuts cherry petals, 金 scatters red shards); one per given time, args after 金/蓝 are
                       the times of further strokes.
      炮[·右]          Master Spark (右 = fired from the right edge leftward): a beam with a white core and rainbow edges fires across the band above the words,
                       holds, narrows away; stars shed from it.
      弹幕             a short Touhou fight round the words: the judge's emblem (right) throws random spell patterns
                       (rice-bullet rings, a spiral, aimed knife fans, judgement lasers), the witch (left) weaves,
                       grazes and answers with stars; the spell breaks into point items at the end. Behind the words.
      烟               pink and violet smoke puffs open at the sides and thin away, with a few stars.
      取景             a camera's viewfinder: corner brackets close in on the span, focus, a soft shutter blink.
      飞刀             silver knives fly in streams across the band above the words.
      羽               the tengu's gust: wind ribbons loop round the words carrying crow feathers and maple leaves.
      怀表             a pocket watch beside the words; time stops (grey ripple, hands/gears/petals halt, knives
                       appear round it), then runs again (hands race, knives fly off).
      酒               月見酒: a flask tips and pours into a cup that fills, ripples, shows the moon; a petal lands.
      藤[·樱|玫|葵|蒲|菊|铃|彼岸]  a vine grows along the band under the line, its tip keeping pace with the singing;
                       a flower of the kind buds and opens on it at every sung glyph; leaves unfurl behind the tip.
      灯               a cord sags across the top of the box; paper lanterns hang from it (short over the words, longer
                       and bigger beside them) and light up warm one after another as the line is sung, then sway.
"""
import math
import random
from kfx_core import ev, bgr
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_verbs_kachou4 import _frames, _ease, _cut, _circle, _orient, _ribbon, _petal, _d

FPS = 30.0
PAL = {'粉': ((252, 214, 226), (196, 110, 140), (240, 150, 170)),
       '紫': ((214, 190, 240), (130, 90, 170), (200, 150, 220)),
       '白': ((250, 246, 248), (170, 150, 160), (240, 200, 210))}
BARK, BARK_EDGE = (92, 62, 54), (40, 24, 22)


def _box(P):
    box = P.get('box') or (0, 0, 1920, 1080)
    return box[0] + 6, P.get('y', 905) - 122, box[2] - 6, box[3] - 6


def _geom(L, gl, t):
    allg = _real(L.glyphs)
    em = max(g.w for g in allg) if allg else 60
    xs = [g.x + A.total(g.tracks, t)['dx'] for g in allg]
    ly = sum(g.y for g in allg) / len(allg)
    sx = [g.x + A.total(g.tracks, t)['dx'] for g in gl]
    return dict(em=em, lx0=min(xs) - em * 0.6, lx1=max(xs) + em * 0.6, ly=ly, top=ly - em * 1.05, sx0=min(sx) - em * 0.55,
                sx1=max(sx) + em * 0.55, sy0=ly - em * 0.62, sy1=ly + em * 0.55)


def _put(L, layer, a, b, nm, tags, polys, cl):
    if polys:
        L.fx.append(ev(layer, a, b, 'FX', nm, f"\\an7\\pos(0,0){tags}{cl}\\p1", _d(polys)))


def _star(x, y, r, ang=0.0):
    return _orient([(x + (r if k % 2 == 0 else r * 0.42) * math.cos(ang + math.pi * k / 5 - math.pi / 2),
                     y + (r if k % 2 == 0 else r * 0.42) * math.sin(ang + math.pi * k / 5 - math.pi / 2)) for k in range(10)])


def _rot(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


# ---------------------------------------------------------------- 树

def _make_tree(rng, root, h, inward, room):
    """a tree as (trunk points, boughs [(start u, points)]): style upright / spreading / weeping."""
    style = rng.choice(['upright', 'spreading', 'weeping'])
    lean = inward * rng.uniform(0.05, 0.22)
    trunk = []
    for i in range(13):
        t = i / 12
        trunk.append((root[0] + inward * h * lean * t * t + rng.uniform(-1.5, 1.5) + 7 * math.sin(t * rng.uniform(1.5, 3.5)),
                      root[1] - h * t))
    boughs = []
    n = rng.randint(4, 7)
    for k in range(n):
        u = rng.uniform(0.35, 0.92)
        p0 = trunk[int(u * 12)]
        side = inward if (k % 3 != 2) else -inward
        reach = (room if side == inward else room * 0.35) * rng.uniform(0.45, 1.0)
        rise = {'upright': rng.uniform(0.6, 1.1), 'spreading': rng.uniform(0.1, 0.45), 'weeping': rng.uniform(-0.1, 0.25)}[style]
        pts = [p0]
        for i in range(1, 11):
            t = i / 10
            droop = (t * t * reach * 0.55) if style == 'weeping' else 0.0
            pts.append((p0[0] + side * reach * t,
                        p0[1] - reach * rise * t * (1 - 0.4 * t) + droop + 4 * math.sin(t * 5 + k)))
        boughs.append((u, pts))
        if rng.random() < 0.6:                                     # a twig off the bough
            j = rng.randint(4, 7)
            q0 = pts[j]
            tw = [q0] + [(q0[0] + side * reach * 0.3 * (i / 5), q0[1] - reach * 0.25 * (i / 5) * (1 if style != 'weeping' else -0.6))
                         for i in range(1, 6)]
            boughs.append((u + 0.1, tw))
    return style, trunk, boughs


def E_tree(L, P, nm, gl, t0, t1, args, cl, rng):
    sides = '双'
    pal = '粉'
    for a in args:
        if a in ('双', '左', '右'):
            sides = a
        if a in PAL:
            pal = a
    bloom, edge, core = PAL[pal]
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    trees = []
    for sd in ((-1, 1) if sides == '双' else ((-1,) if sides == '左' else (1,))):
        room = (G['lx0'] - bx0) if sd < 0 else (bx1 - G['lx1'])
        rx = (bx0 + max(30, min(room * 0.45, 150)) * rng.uniform(0.6, 1.0)) if sd < 0 else (bx1 - max(30, min(room * 0.45, 150)) * rng.uniform(0.6, 1.0))
        h = (by1 - by0) * rng.uniform(0.8, 0.97)
        style, trunk, boughs = _make_tree(rng, (rx, by1 - 4), h, -sd, max(60, room * 0.75 + 60))
        keep = []
        for u, pts in boughs:                                     # a bough stops where it would reach the words
            cut = []
            for p in pts:
                if G['lx0'] - 14 < p[0] < G['lx1'] + 14 and p[1] > G['top'] - 16:
                    break
                cut.append(p)
            if len(cut) >= 3:
                keep.append((u, cut))
        boughs = keep
        grow = min(1.8, (t1 - t0) * 0.32) * rng.uniform(0.85, 1.15)
        blooms = []
        for k, (u, pts) in enumerate(boughs):
            for j in range(2, len(pts)):
                if rng.random() < 0.75 and not (G['lx0'] - 24 < pts[j][0] < G['lx1'] + 24 and pts[j][1] > G['top'] - 26):
                    blooms.append((pts[j], t0 + grow * (0.5 + 0.5 * u) + 0.05 * j + rng.uniform(0, 0.25), rng.uniform(9, 15),
                                   rng.uniform(0, 6.3), rng.random() < 0.18))
        trees.append(dict(sd=sd, trunk=trunk, boughs=boughs, grow=grow, blooms=blooms, root=(rx, by1 - 4),
                          ph=rng.uniform(0, 6.3), sw=rng.uniform(0.008, 0.016), w=rng.uniform(10, 15)))
    petals = []
    for T in trees:
        for k in range(rng.randint(7, 12)):
            p, tb, s, ang, bud = rng.choice(T['blooms'])
            petals.append(dict(s=p, t0=tb + rng.uniform(0.4, max(0.5, t1 - tb - 2.5)), ph=rng.uniform(0, 6.3), dur=rng.uniform(2.6, 4.0),
                               dx=-T['sd'] * rng.uniform(150, 420), sd=T['sd']))
    fr = _frames(t0, t1)                                   # a tree sways slowly: 15 fps is plenty, and keeps the file light
    fr = fr[::2] + ([fr[-1]] if (len(fr) - 1) % 2 else [])
    for a, b in zip(fr, fr[1:]):
        out = min(1.0, (t1 - a) / 0.7)
        alf = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        wood, fl, cores, buds, pf = [], [], [], [], []
        for T in trees:
            root = T['root']
            sw = T['sw'] * math.sin(a * 1.4 + T['ph'])

            def bend(p):
                return (p[0] + (root[1] - p[1]) * sw, p[1])
            f = _ease((a - t0) / T['grow'])
            tk = _cut([bend(p) for p in T['trunk']], max(0.02, f))[0]
            if len(tk) >= 2:
                wood += _ribbon(tk, T['w'], T['w'] * 0.35)
            for u, pts in T['boughs']:
                fb = _ease((a - t0 - T['grow'] * u * 0.75) / (T['grow'] * 0.55))
                if fb <= 0:
                    continue
                seg = _cut([bend(p) for p in pts], fb)[0]
                if len(seg) >= 2:
                    wood += _ribbon(seg, T['w'] * 0.45, 1.3)
            for p, tb, s, ang, bud in T['blooms']:
                if a < tb:
                    continue
                q = bend(p)
                k = min(1.0, _ease((a - tb) / 0.3) * 1.1)
                if bud:
                    buds.append(_circle(q[0], q[1], s * 0.28 * k, 8))
                else:
                    fl += [_petal(q[0] + math.cos(ang + 2 * math.pi * j / 5) * s * 0.45 * k, q[1] + math.sin(ang + 2 * math.pi * j / 5) * s * 0.45 * k,
                                  ang + 2 * math.pi * j / 5 + math.pi / 2, 1.0, s * 0.55 * k) for j in range(5)]
                    cores.append(_circle(q[0], q[1], s * 0.2 * k, 8))
        for q in petals:
            v = (a - q['t0']) / q['dur']
            if 0 <= v <= 1:
                x = q['s'][0] + q['dx'] * v + 16 * math.sin(q['ph'] + v * 8)
                y = q['s'][1] + (by1 - 14 - q['s'][1]) * v
                pf.append(_petal(x, y, q['ph'] + v * 4, math.cos(q['ph'] + v * 10) or 0.2, 7))
        _put(L, 0, a, b, nm, f"\\1c{bgr(BARK)}\\3c{bgr(BARK_EDGE)}\\bord0.8\\blur0.5{alf}", wood, cl)
        _put(L, 0, a, b, nm, f"\\1c{bgr(bloom)}\\3c{bgr(edge)}\\bord0.6\\blur0.4{alf}", fl, cl)
        _put(L, 0, a, b, nm, f"\\1c{bgr(core)}\\bord0\\blur0.6{alf}", cores, cl)
        _put(L, 0, a, b, nm, f"\\1c{bgr(core)}\\3c{bgr(edge)}\\bord0.5{alf}", buds, cl)
        _put(L, 27, a, b, nm, f"\\1c{bgr(bloom)}\\3c{bgr(edge)}\\bord0.5\\blur0.4{alf}", pf, cl)


# ---------------------------------------------------------------- small drifting things

def _side_x(rng, G, bx0, bx1):
    if rng.random() < 0.5 and G['lx0'] - bx0 > 40:
        return rng.uniform(bx0 + 10, G['lx0'] - 10)
    if bx1 - G['lx1'] > 40:
        return rng.uniform(G['lx1'] + 10, bx1 - 10)
    return rng.uniform(bx0 + 10, bx1 - 10)


def E_seeds(L, P, nm, gl, t0, t1, args, cl, rng):
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    S = [dict(t=t0 + rng.uniform(0, max(0.2, t1 - t0 - 2.5)), y=rng.uniform(by0 + 8, G['top'] - 4), dur=rng.uniform(2.5, 4.5),
              ph=rng.uniform(0, 6.3), s=rng.uniform(9, 14)) for _ in range(18)]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.5)
        fluff, stalk = [], []
        for q in S:
            v = (a - q['t']) / q['dur']
            if not 0 <= v <= 1:
                continue
            x = bx0 + (bx1 - bx0) * v
            y = q['y'] + 10 * math.sin(q['ph'] + v * 7)
            r = q['s']
            for k in range(9):
                an = -math.pi / 2 + (k - 4) * 0.32 + 0.2 * math.sin(a * 3 + q['ph'])
                fluff.append(_orient([(x, y), (x + math.cos(an - 0.04) * r, y + math.sin(an - 0.04) * r), (x + math.cos(an + 0.04) * r, y + math.sin(an + 0.04) * r)]))
            stalk += [_orient([(x - 0.5, y), (x + 0.5, y), (x + 0.5, y + r * 1.2), (x - 0.5, y + r * 1.2)]), _circle(x, y + r * 1.25, 1.2, 6)]
        al = f"\\alpha&H{int(255 * (1 - out * 0.95)):02X}&"
        _put(L, 0, a, b, nm, f"\\1c&HFFFFFF&\\3c&HFFF0E0&\\bord0.6\\blur0.8{al}", fluff, cl)
        _put(L, 0, a, b, nm, f"\\1c&H5080A0&\\bord0{al}", stalk, cl)


def E_goldpetals(L, P, nm, gl, t0, t1, args, cl, rng):
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    S = [dict(x=_side_x(rng, G, bx0, bx1), y=rng.uniform(by0, by1), vx=rng.uniform(-40, 40), vy=rng.uniform(15, 45),
              ph=rng.uniform(0, 6.3), s=rng.uniform(6, 11), t=t0 + rng.uniform(0, 1.2)) for _ in range(22)]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.6, max(0.0, (a - t0) / 0.4))
        ps = []
        for q in S:
            if a < q['t']:
                continue
            d = a - q['t']
            x = q['x'] + q['vx'] * d + 14 * math.sin(q['ph'] + d * 1.7)
            y = by0 + ((q['y'] - by0 + q['vy'] * d) % (by1 - by0))
            if G['lx0'] < x < G['lx1'] and G['sy0'] - 30 < y < G['sy1'] + 50:
                continue
            ps.append(_petal(x, y, q['ph'] + d * 2, math.cos(q['ph'] + d * 3) or 0.2, q['s']))
        _put(L, 0, a, b, nm, f"\\1c&H40C8F8&\\3c&H1070B0&\\bord0.5\\blur0.5\\alpha&H{int(255 * (1 - out)):02X}&", ps, cl)


def E_ice(L, P, nm, gl, t0, t1, args, cl, rng):
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    S = [dict(x=_side_x(rng, G, bx0, bx1), t=t0 + rng.uniform(0, max(0.2, t1 - t0 - 2)), dur=rng.uniform(2.5, 4), r=rng.uniform(7, 14),
              ph=rng.uniform(0, 6.3)) for _ in range(14)]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.5)
        cr = []
        for q in S:
            v = (a - q['t']) / q['dur']
            if not 0 <= v <= 1:
                continue
            x, y, r = q['x'] + 10 * math.sin(q['ph'] + v * 4), by0 + (by1 - by0) * v, q['r']
            rot = q['ph'] + v * 1.5
            for k in range(6):
                an = rot + math.pi * k / 3
                cr.append(_orient([(x + math.cos(an + 1.57) * 1.3, y + math.sin(an + 1.57) * 1.3), (x + math.cos(an) * r, y + math.sin(an) * r),
                                   (x + math.cos(an - 1.57) * 1.3, y + math.sin(an - 1.57) * 1.3)]))
                bx, byy = x + math.cos(an) * r * 0.6, y + math.sin(an) * r * 0.6
                for s in (0.6, -0.6):
                    cr.append(_orient([(bx, byy), (bx + math.cos(an + s) * r * 0.35, byy + math.sin(an + s) * r * 0.35),
                                       (bx + math.cos(an + s) * r * 0.35 + 1, byy + math.sin(an + s) * r * 0.35 + 1)]))
        _put(L, 0, a, b, nm, f"\\1c&HFFF4D8&\\3c&HD09050&\\bord0.8\\blur0.6\\alpha&H{int(255 * (1 - out)):02X}&", cr, cl)


def E_higan(L, P, nm, gl, t0, t1, args, cl, rng):
    """red spider lilies growing from the bottom on both sides."""
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    F = []
    for sd in (-1, 1):
        room = (G['lx0'] - bx0) if sd < 0 else (bx1 - G['lx1'])
        n = max(2, min(5, int(room / 60)))
        for k in range(n):
            x = (bx0 + 20 + (room - 40) * (k + rng.uniform(0.2, 0.8)) / n) if sd < 0 else (G['lx1'] + 20 + (room - 40) * (k + rng.uniform(0.2, 0.8)) / n)
            F.append(dict(x=x, h=rng.uniform(0.45, 0.85) * (by1 - by0), t=t0 + rng.uniform(0, 1.2), r=rng.uniform(16, 26), ph=rng.uniform(0, 6.3),
                          lean=rng.uniform(-10, 10)))
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.6)
        al = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        stems, pet, sta = [], [], []
        for q in F:
            if a < q['t']:
                continue
            f = _ease((a - q['t']) / 0.9)
            sway = 3 * math.sin(a * 1.6 + q['ph'])
            hgt = q['h'] * f
            st = [(q['x'] + (q['lean'] + sway) * (i / 8) ** 2, by1 - hgt * i / 8) for i in range(9)]
            stems += _ribbon(st, 3.2, 2.2)
            o = _ease((a - q['t'] - 0.7) / 0.6)
            if o <= 0:
                continue
            cx, cy, r = st[-1][0], st[-1][1] - 4, q['r'] * o
            for k in range(6):
                an = q['ph'] + 2 * math.pi * k / 6
                pts = []
                for i in range(9):                                 # a narrow petal curling back at its tip
                    t = i / 8
                    aa = an + 0.9 * t * t
                    pts.append((cx + math.cos(aa) * r * 0.75 * t, cy + math.sin(aa) * r * 0.75 * t - r * 0.25 * t))
                pet += _ribbon(pts, 3.4 * o, 1.0)
                spts = [(cx + math.cos(an + 0.3) * r * 1.25 * (i / 8), cy + math.sin(an + 0.3) * r * 1.25 * (i / 8) - r * 0.55 * (i / 8) ** 2) for i in range(9)]
                sta += _ribbon(spts, 0.9, 0.7)
        _put(L, 0, a, b, nm, f"\\1c&H2E6A2A&\\3c&H102810&\\bord0.5{al}", stems, cl)
        _put(L, 0, a, b, nm, f"\\1c&H1A20E0&\\3c&H101070&\\bord0.6\\blur0.4{al}", pet, cl)
        _put(L, 0, a, b, nm, f"\\1c&H3040F0&\\bord0{al}", sta, cl)


# ---------------------------------------------------------------- battle

def _cres(pts, w):
    """a crescent band along pts: zero at both ends, w in the middle."""
    n = len(pts)
    L_, R_ = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        ww = w * math.sin(math.pi * i / max(1, n - 1)) ** 0.7 / 2 + 0.3
        L_.append((p[0] - dy / d * ww, p[1] + dx / d * ww))
        R_.append((p[0] + dy / d * ww, p[1] - dx / d * ww))
    return [_orient(L_ + R_[::-1])]


def E_slash(L, P, nm, gl, t0, t1, args, cl, rng):
    kind = '金' if '金' in args else '蓝'
    times = [t0] + [float(x) for x in args if x[:1].isdigit()]
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    core, glow = ('&HFFFFFF&', '&HFFB060&') if kind == '蓝' else ('&HD0F8FF&', '&H30B0F0&')
    for k, ts in enumerate(times):
        x0 = rng.uniform(bx0 + 20, G['lx0'] + 60)
        x1 = rng.uniform(G['lx1'] - 60, bx1 - 20)
        ya, yb = by0 + rng.uniform(6, 20), G['top'] - rng.uniform(2, 10)
        if k % 2:
            ya, yb = yb, ya
        bow = rng.uniform(14, 26)

        def arc(f0, f1, w):
            pts = []
            for i in range(25):
                t = f0 + (f1 - f0) * i / 24
                pts.append((x0 + (x1 - x0) * t, ya + (yb - ya) * t - bow * math.sin(math.pi * t)))
            return pts
        sparks = [dict(t=rng.uniform(0, 1), vx=rng.uniform(-60, 60), vy=rng.uniform(-50, 40), s=rng.uniform(2, 4)) for _ in range(26)]
        for a, b in zip(_frames(ts, ts + 1.6), _frames(ts, ts + 1.6)[1:]):
            d = a - ts
            if d < 0.14:
                pts = arc(0, d / 0.14, 1)
                w = 11
            else:
                v = (d - 0.14) / 0.6
                pts = arc(min(0.98, v), 1, 1) if v < 1 else []
                w = 11 * max(0.1, 1 - v)
            if len(pts) >= 2:
                band = []
                for i in range(len(pts)):                        # crescent: widest in the middle
                    pass
                shp = _cres(pts, w * 0.55)
                mid = _cres(pts, w * 1.9)
                _put(L, 1, a, b, nm, f"\\1c{glow}\\bord0\\blur5\\alpha&H30&", mid, cl)
                _put(L, 1, a, b, nm, f"\\1c{core}\\bord0\\blur0.8", shp, cl)
            sp = []
            if d > 0.1:
                for q in sparks:
                    e = d - 0.1
                    if e > 1.2:
                        continue
                    p = arc(q['t'], q['t'], 1)[0]
                    x, y = p[0] + q['vx'] * e, p[1] + q['vy'] * e + 30 * e * e
                    if kind == '金':
                        sp.append(_orient([(x, y - q['s'] * 1.6), (x + q['s'], y), (x, y + q['s'] * 1.2), (x - q['s'] * 0.8, y)]))
                    else:
                        sp.append(_petal(x, y, q['vx'] + e * 4, math.cos(q['vy'] + e * 9) or 0.2, 6))
            if sp:
                col = "\\1c&H3030D8&\\3c&H101070&" if kind == '金' else "\\1c&HE2D6FC&\\3c&H8C6EC4&"
                _put(L, 27, a, b, nm, f"{col}\\bord0.5\\blur0.4\\fad(0,300)", sp, cl)


def E_spark(L, P, nm, gl, t0, t1, args, cl, rng):
    """Master Spark across the band above the words."""
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    yc = (by0 + G['top']) / 2
    H = max(10.0, (G['top'] - by0) * 0.85)
    cols = ['&HFF8040&', '&H40FF80&', '&H40E0FF&', '&HD060FF&', '&HFFFFFF&']
    stars = [dict(x=rng.uniform(bx0, bx1), t=t0 + rng.uniform(0.3, max(0.4, t1 - t0 - 0.8)), vx=rng.uniform(-70, 70), vy=rng.uniform(20, 70),
                  c=rng.choice(cols[:4]), s=rng.uniform(4, 8), ph=rng.uniform(0, 6)) for _ in range(30)]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        d = a - t0
        grow = _ease(d / 0.35)
        shrink = min(1.0, (t1 - a) / 0.5)
        R = '右' in args
        xe = bx0 + (bx1 - bx0) * grow
        h = H * (0.35 + 0.65 * shrink) * (1 + 0.04 * math.sin(d * 21))
        for k, (c, hh, bl, al) in enumerate([('&HD060FF&', 1.0, 6, '60'), ('&H40E0FF&', 0.8, 4, '50'), ('&H40FF80&', 0.62, 3, '50'),
                                             ('&HFF8040&', 0.46, 2, '40'), ('&HFFFFFF&', 0.28, 1, '00')]):
            hy = h * hh / 2
            rect = [(bx0, yc - hy), (xe, yc - hy * 0.9), (xe + hy * 0.6, yc), (xe, yc + hy * 0.9), (bx0, yc + hy)]
            rect = _orient([(bx0 + bx1 - x, y) for x, y in rect] if R else rect)
            _put(L, 1, a, b, nm, f"\\1c{c}\\bord0\\blur{bl}\\alpha&H{al}&", [rect], cl)
        src = ((bx1 - 14) if R else (bx0 + 14), yc)
        burst = H * (0.9 + 0.25 * math.sin(d * 17)) * shrink
        _put(L, 1, a, b, nm, "\\1c&HFFFFFF&\\bord0\\blur9\\alpha&H30&", [_circle(src[0], src[1], burst, 24)], cl)
        _put(L, 1, a, b, nm, "\\1c&HFFFFFF&\\bord0\\blur2", [_star(src[0], src[1], burst * 0.9, d * 4)], cl)
        streak = []
        for k in range(6):
            sx = bx0 + ((d * 900 + k * 260) % max(1.0, (xe - bx0)))
            sk = [(sx, yc - h * 0.12), (sx + 90, yc - h * 0.05), (sx + 90, yc + h * 0.05), (sx, yc + h * 0.12)]
            streak.append(_orient([(bx0 + bx1 - x, y) for x, y in sk] if R else sk))
        _put(L, 1, a, b, nm, "\\1c&HFFFFFF&\\bord0\\blur3\\alpha&H20&", streak, cl)
        ss = {}
        for q in stars:
            e = a - q['t']
            if not 0 <= e <= 1.6:
                continue
            x, y = q['x'] + q['vx'] * e, yc + q['vy'] * e
            if G['lx0'] < x < G['lx1'] and y > G['top']:
                continue
            ss.setdefault(q['c'], []).append(_star(x, y, q['s'] * (1 - e / 2), q['ph'] + e * 3))
        for c, pl in ss.items():
            _put(L, 27, a, b, nm, f"\\1c{c}\\3c&HFFFFFF&\\bord0.6\\blur0.6", pl, cl)


def _rice(x, y, ang, L_, W_):
    """a rice bullet (an ellipse along its flight)."""
    ca, sa = math.cos(ang), math.sin(ang)
    return _orient([(x + L_ * math.cos(u) * ca - W_ * math.sin(u) * sa, y + L_ * math.cos(u) * sa + W_ * math.sin(u) * ca)
                    for u in [2 * math.pi * k / 12 for k in range(12)]])


def E_danmaku(L, P, nm, gl, t0, t1, args, cl, rng):
    """a short Touhou fight round the words (PoFV, 映姫 against 魔理沙): the judge's emblem on the right throws one
    spell pattern after another, chosen at random (rings of rice bullets, a two-armed spiral, aimed fans of knives,
    judgement lasers that warn and then fire); the witch on the left weaves through them, grazing, and answers with
    streams of stars that spark on the emblem; at the end the spell breaks and every bullet turns into a point item
    that flies to her. Nothing is drawn over the words: bullets pass behind the line's own rectangle."""
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    ex0, ex1, ey0, ey1 = G['lx0'] - 6, G['lx1'] + 6, G['top'] - 8, by1 - 44
    zl = (bx0 + 18, max(bx0 + 40, G['lx0'] - 24))
    zr = (min(bx1 - 40, G['lx1'] + 24), bx1 - 18)
    ym = (by0 + 16, by1 - 16)
    boss0 = ((zr[0] + zr[1]) / 2, (by0 + by1) / 2 - 6)
    ph1, ph2, ph3 = rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)

    def player(t):
        u = t - t0
        x = (zl[0] + zl[1]) / 2 + (zl[1] - zl[0]) * 0.32 * (math.sin(u * 1.1 + ph1) * 0.7 + math.sin(u * 2.3 + ph2) * 0.3)
        y = (ym[0] + ym[1]) / 2 + (ym[1] - ym[0]) * 0.36 * (math.sin(u * 0.9 + ph3) * 0.6 + math.sin(u * 2.9 + ph1) * 0.4)
        return x, y

    def boss(t):
        u = t - t0
        return boss0[0] + 10 * math.sin(u * 0.7 + ph2), boss0[1] + 8 * math.sin(u * 1.1 + ph3)
    T_end = t1 - 1.0                                       # the spell breaks here
    pats = ['ring', 'spiral', 'fan', 'laser']
    rng.shuffle(pats)
    seq, t = [], t0 + 0.6
    while t < T_end - 0.8:
        p = pats[len(seq) % len(pats)]
        d = rng.uniform(1.4, 2.1)
        seq.append((p, t, min(T_end, t + d)))
        t += d + 0.2
    shots, lasers = [], []
    cols = ['&H4040F0&', '&HF06040&', '&HF0F0F0&', '&HC050E0&', '&H40C0F0&']
    for p, a, b in seq:
        c = rng.choice(cols)
        if p == 'ring':
            k = a
            while k < b:
                n = rng.choice((14, 18, 22))
                off = rng.uniform(0, 1)
                for j in range(n):
                    an = 2 * math.pi * (j + off) / n
                    shots.append(dict(t=k, ang=an, sp=rng.uniform(95, 120), c=c, kind='rice', src='b'))
                k += rng.uniform(0.35, 0.55)
        elif p == 'spiral':
            k, rot = a, rng.uniform(0, 6)
            w = rng.choice((-1, 1)) * rng.uniform(2.5, 4.0)
            while k < b:
                for arm in range(2):
                    shots.append(dict(t=k, ang=rot + w * (k - a) + math.pi * arm, sp=110, c=c, kind='orb', src='b'))
                k += 0.07
        elif p == 'fan':
            k = a
            while k < b:
                shots.append(dict(t=k, aim=True, n=rng.choice((5, 7)), spread=rng.uniform(0.35, 0.6), sp=rng.uniform(150, 190), c='&HD0D0E0&', kind='knife', src='b'))
                k += rng.uniform(0.3, 0.45)
        else:
            for j in range(3):
                lasers.append(dict(t=a + j * 0.35, ang=math.pi + rng.uniform(-0.55, 0.55), sw=rng.uniform(-0.25, 0.25), d=min(1.3, b - a - j * 0.35)))
    # expand the aimed fans now (the aim is where the witch is when they are thrown)
    ex = []
    for s in shots:
        if s.get('aim'):
            bxp, byp = boss(s['t'])
            px, py = player(s['t'])
            base = math.atan2(py - byp, px - bxp)
            for j in range(s['n']):
                ex.append(dict(t=s['t'], ang=base + s['spread'] * (j / (s['n'] - 1) - 0.5), sp=s['sp'], c=s['c'], kind='knife', src='b'))
        else:
            ex.append(s)
    shots = ex
    mine = []                                              # her stars, thrown at the emblem
    k = t0 + 0.4
    while k < T_end:
        mine.append(dict(t=k, j=rng.uniform(-0.12, 0.12)))
        k += 0.11

    def hidden(x, y):
        return (ex0 < x < ex1 and ey0 < y < ey1) or not (bx0 < x < bx1 and by0 < y < by1)
    fr = _frames(t0, t1)
    for a, b in zip(fr, fr[1:]):
        out = min(1.0, (t1 - a) / 0.5)
        al = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        px, py = player(a)
        bxp, byp = boss(a)
        groups, graze = {}, []
        for s in shots:
            e = a - s['t']
            if e < 0:
                continue
            ox, oy = boss(s['t'])
            x, y = ox + math.cos(s['ang']) * s['sp'] * e, oy + math.sin(s['ang']) * s['sp'] * e
            if not (bx0 - 40 < x < bx1 + 40 and by0 - 40 < y < by1 + 40):
                continue
            if a >= T_end:                                 # spell break: bullets become point items flying to her
                u = min(1.0, (a - T_end) / 0.7)
                if (a - T_end) < 0.12 or u >= 1:
                    continue
                xb_, yb_ = ox + math.cos(s['ang']) * s['sp'] * (T_end - s['t']), oy + math.sin(s['ang']) * s['sp'] * (T_end - s['t'])
                if hidden(xb_, yb_):
                    continue
                x, y = xb_ + (px - xb_) * _ease(u), yb_ + (py - yb_) * _ease(u)
                if hidden(x, y):
                    continue
                groups.setdefault(('&HF08040&', 'item'), []).append(_orient([(x - 3, y - 3), (x + 3, y - 3), (x + 3, y + 3), (x - 3, y + 3)]))
                continue
            if hidden(x, y):
                continue
            if s['kind'] == 'rice':
                pl = _rice(x, y, s['ang'], 7, 3.2)
            elif s['kind'] == 'orb':
                pl = _circle(x, y, 4.2, 10)
            else:
                pl = _rice(x, y, s['ang'], 9, 1.8)
            groups.setdefault((s['c'], s['kind']), []).append(pl)
            if math.hypot(x - px, y - py) < 16 and rng.random() < 0.5:
                graze.append(_star(px + rng.uniform(-10, 10), py + rng.uniform(-10, 10), 3, a * 9))
        for (c, kd), pl in groups.items():
            _put(L, 2, a, b, nm, f"\\1c&HFFFFFF&\\3c{c}\\bord1.8\\blur0.6{al}" if kd != 'item' else f"\\1c{c}\\3c&HFFFFFF&\\bord0.8{al}", pl, cl)
        # lasers: a thin warning line, then the beam
        lw, lb = [], []
        for z in lasers:
            e = a - z['t']
            if e < 0 or e > z['d']:
                continue
            ang = z['ang'] + z['sw'] * e
            pts = []
            for u in range(0, 61):
                x, y = bxp + math.cos(ang) * u * 18, byp + math.sin(ang) * u * 18
                pts.append((x, y, hidden(x, y)))
            segs, cur = [], []
            for x, y, h in pts:
                if h:
                    if len(cur) > 1:
                        segs.append(cur)
                    cur = []
                else:
                    cur.append((x, y))
            if len(cur) > 1:
                segs.append(cur)
            wdt = 0.8 if e < 0.45 else 5.5 * min(1.0, (e - 0.45) / 0.12) * min(1.0, (z['d'] - e) / 0.15)
            for sg in segs:
                (lw if e < 0.45 else lb).extend(_ribbon(sg, max(0.6, wdt), max(0.6, wdt)))
        _put(L, 1, a, b, nm, f"\\1c&H6060F0&\\bord0\\alpha&H60&{al}", lw, cl)
        _put(L, 1, a, b, nm, f"\\1c&HF0F0FF&\\3c&H5050F0&\\bord2.5\\blur2{al}", lb, cl)
        # her stars
        st, sparks = [], []
        for m in mine:
            e = a - m['t']
            if e < 0:
                continue
            sx, sy = player(m['t'])
            tx, ty = boss(m['t'] + 0.5)
            dd = math.hypot(tx - sx, ty - sy)
            tt = dd / 520.0
            if e > tt:
                if e < tt + 0.18 and a < T_end + 0.1:
                    k2 = (e - tt) / 0.18
                    sparks.append(_star(tx + 12 * math.sin(m['t'] * 13), ty + 12 * math.cos(m['t'] * 11), 4 + 8 * k2, a * 5))
                continue
            u = e / tt
            x = sx + (tx - sx) * u
            y = sy + (ty - sy) * u - math.sin(math.pi * u) * dd * 0.18 + m['j'] * dd * math.sin(math.pi * u)
            if not hidden(x, y):
                st.append(_star(x, y, 5, a * 6 + m['t']))
        _put(L, 3, a, b, nm, f"\\1c&H40E8FF&\\3c&HFFFFFF&\\bord0.8\\blur0.5{al}", st, cl)
        _put(L, 3, a, b, nm, f"\\1c&HFFFFFF&\\3c&H40E8FF&\\bord1\\blur1.5{al}", sparks + graze, cl)
        # the witch: hat, broom-light, two option orbs, the hitbox
        if not hidden(px, py):
            hat = _orient([(px - 9, py - 3), (px + 9, py - 3), (px + 2, py - 17), (px + 6, py - 19)])
            brim = _orient([(px - 12, py - 3), (px + 12, py - 3), (px + 12, py - 1), (px - 12, py - 1)])
            bodyp = _circle(px, py + 5, 6, 12)
            opt = [_circle(px + 17 * math.cos(a * 5 + k * math.pi), py + 4 + 9 * math.sin(a * 5 + k * math.pi), 3.5, 8) for k in range(2)]
            _put(L, 4, a, b, nm, f"\\1c&H201818&\\3c&HF0F0F0&\\bord0.8{al}", [hat, brim], cl)
            _put(L, 4, a, b, nm, f"\\1c&H40D8F8&\\3c&HFFFFFF&\\bord1\\blur0.6{al}", [bodyp] + opt, cl)
            _put(L, 4, a, b, nm, f"\\1c&H2020F0&\\bord0{al}", [_circle(px, py + 5, 2, 6)], cl)
        # the judge's emblem: two rings turning against each other, the scales between, a life arc that shrinks
        if a < T_end + 0.5:
            sc = 1.0 if a < T_end else max(0.0, 1 - (a - T_end) / 0.5)
            R = 26 * sc
            rot = (a - t0) * 1.2
            pl = []
            for rr, w, dirn in ((R, 1.6, 1), (R * 0.72, 1.2, -1)):
                o = [(bxp + (rr + w) * math.cos(dirn * rot + 2 * math.pi * k / 40), byp + (rr + w) * math.sin(dirn * rot + 2 * math.pi * k / 40)) for k in range(41)]
                i_ = [(bxp + (rr - w) * math.cos(dirn * rot + 2 * math.pi * k / 40), byp + (rr - w) * math.sin(dirn * rot + 2 * math.pi * k / 40)) for k in range(41)]
                pl.append(_orient(o + i_[::-1]))
            for k in range(8):
                an = rot + math.pi * k / 4
                pl += _ribbon([(bxp + R * 0.72 * math.cos(an), byp + R * 0.72 * math.sin(an)), (bxp + R * math.cos(an), byp + R * math.sin(an))], 1.0, 1.0)
            beam = _ribbon([(bxp - R * 0.5, byp - 2), (bxp + R * 0.5, byp - 2)], 1.2, 1.2) + _ribbon([(bxp, byp - R * 0.5), (bxp, byp + R * 0.3)], 1.2, 1.2)
            pans = [_circle(bxp - R * 0.5, byp + 5, 3.5 * sc + 0.1, 8), _circle(bxp + R * 0.5, byp + 5, 3.5 * sc + 0.1, 8)]
            _put(L, 4, a, b, nm, f"\\1c&H40C0E0&\\3c&H2020A0&\\bord0.8\\blur0.5{al}", pl + beam + pans, cl)
            life = max(0.02, 1 - (a - t0) / (T_end - t0))
            if a < T_end:
                arc = [(bxp + (R + 7) * math.cos(-math.pi / 2 + 2 * math.pi * life * k / 40), byp + (R + 7) * math.sin(-math.pi / 2 + 2 * math.pi * life * k / 40)) for k in range(41)]
                _put(L, 4, a, b, nm, f"\\1c&H5050F0&\\bord0\\alpha&H40&", _ribbon(arc, 1.3, 1.3), cl)


def E_smoke(L, P, nm, gl, t0, t1, args, cl, rng):
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    S = [dict(x=_side_x(rng, G, bx0, bx1), y=rng.uniform(by0 + 30, by1 - 20), t=t0 + rng.uniform(0, max(0.2, t1 - t0 - 2)), dur=rng.uniform(1.8, 3),
              r=rng.uniform(16, 34), c=rng.choice(['&HD070F0&', '&HF070B0&', '&HF0A0E0&'])) for _ in range(12)]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        for q in S:
            v = (a - q['t']) / q['dur']
            if not 0 <= v <= 1:
                continue
            r = q['r'] * (0.5 + 1.0 * _ease(v))
            al = int(255 * (0.2 + 0.8 * v))
            _put(L, 0, a, b, nm, f"\\1c{q['c']}\\bord0\\blur10\\alpha&H{al:02X}&", [_circle(q['x'], q['y'] - 18 * v, r, 20)], cl)
            _put(L, 0, a, b, nm, f"\\1c&HFFE8FF&\\bord0\\blur4\\alpha&H{min(255, al + 60):02X}&", [_circle(q['x'] - r * 0.2, q['y'] - 18 * v - r * 0.2, r * 0.45, 16)], cl)
            if v < 0.6:
                _put(L, 27, a, b, nm, f"\\1c&HFFFFFF&\\3c{q['c']}\\bord1\\blur0.6\\alpha&H{al:02X}&",
                     [_star(q['x'] + r * 1.1 * math.cos(q['r'] + k * 2.1) * (0.3 + v), q['y'] + r * math.sin(q['r'] + k * 2.1) * (0.3 + v), 4, v * 4 + k) for k in range(3)], cl)


def E_viewfinder(L, P, nm, gl, t0, t1, args, cl, rng):
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    x0, x1 = G['sx0'] - 14, G['sx1'] + 14
    y0, y1 = max(by0 + 4, G['top'] - 6), min(by1 - 4, G['sy1'] + 14)
    blink = [t0 + 0.9, t0 + 0.9 + (t1 - t0 - 1.4) * 0.6]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        f = _ease((a - t0) / 0.45)
        out = min(1.0, (t1 - a) / 0.4)
        pad = 40 * (1 - f)
        L_ = 18
        X0, X1, Y0, Y1 = x0 - pad, x1 + pad, y0 - pad * 0.5, y1 + pad * 0.5
        br = []
        for (cx, cy, sx, sy) in ((X0, Y0, 1, 1), (X1, Y0, -1, 1), (X0, Y1, 1, -1), (X1, Y1, -1, -1)):
            br.append(_orient([(cx, cy), (cx + sx * L_, cy), (cx + sx * L_, cy + sy * 2.4), (cx + sx * 2.4, cy + sy * 2.4), (cx + sx * 2.4, cy + sy * L_), (cx, cy + sy * L_)]))
        mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2
        br += [_orient([(mx - 8, my - 0.8), (mx + 8, my - 0.8), (mx + 8, my + 0.8), (mx - 8, my + 0.8)])] if f >= 1 and False else []
        _put(L, 1, a, b, nm, f"\\1c&HFFFFFF&\\3c&H202020&\\bord0.8\\alpha&H{int(255 * (1 - out)):02X}&", br, cl)
        dot = _circle(X1 - 12, Y0 + 10, 3.2, 10)
        if int((a - t0) * 2) % 2 == 0:
            _put(L, 1, a, b, nm, f"\\1c&H3030F0&\\bord0\\alpha&H{int(255 * (1 - out)):02X}&", [dot], cl)
        for tb in blink:
            if tb <= a < tb + 0.18:
                k = 1 - (a - tb) / 0.18
                _put(L, 0, a, b, nm, f"\\1c&HFFFFFF&\\bord0\\blur10\\alpha&H{int(255 - 120 * k):02X}&",
                     [_orient([(X0 + 4, Y0 + 4), (X1 - 4, Y0 + 4), (X1 - 4, Y1 - 4), (X0 + 4, Y1 - 4)])], cl)


def E_knives(L, P, nm, gl, t0, t1, args, cl, rng):
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    K = []
    for k in range(18):
        sd = rng.choice((-1, 1))
        K.append(dict(sd=sd, t=t0 + rng.uniform(0, max(0.2, t1 - t0 - 1.2)), y=rng.uniform(by0 + 6, G['top'] - 4), sp=rng.uniform(700, 1000),
                      ang=rng.uniform(-0.08, 0.08)))
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        kn = []
        for q in K:
            e = a - q['t']
            if e < 0:
                continue
            x = (bx1 + 20 - q['sp'] * e) if q['sd'] < 0 else (bx0 - 20 + q['sp'] * e)
            if not bx0 - 30 < x < bx1 + 30:
                continue
            y = q['y'] + q['sp'] * e * q['ang']
            d = -q['sd']
            blade = [(x, y), (x - d * 34, y - 4), (x - d * 40, y), (x - d * 34, y + 4)]
            hilt = [(x - d * 40, y - 6), (x - d * 43, y - 6), (x - d * 43, y + 6), (x - d * 40, y + 6)]
            grip = [(x - d * 43, y - 2.4), (x - d * 58, y - 2.4), (x - d * 58, y + 2.4), (x - d * 43, y + 2.4)]
            kn += [_orient(_rot(p, x, y, q['ang'] * d)) for p in (blade, hilt, grip)]
            kn += [_orient([(x - d * 60, y - 0.8), (x - d * 160, y - 0.2), (x - d * 160, y + 0.2), (x - d * 60, y + 0.8)])]
        _put(L, 27, a, b, nm, "\\1c&HF0E8E0&\\3c&H404040&\\bord0.6\\blur0.3", kn, cl)


EFFECTS = {'树': E_tree, '絮': E_seeds, '金瓣': E_goldpetals, '冰': E_ice, '彼岸': E_higan, '斩': E_slash, '炮': E_spark,
           '弹幕': E_danmaku, '烟': E_smoke, '取景': E_viewfinder, '飞刀': E_knives}


# Agent Notes: 華鳥風月 kfx v11-v14: 程序绘制的场景特效 效
# .agents/notes/implemented/feature/2026-11-30-kfx-kachou-v11-scene-fx.md
def V_effect(c):
    """效·<法>·<秒>·<秒>[·<参>...]: see the module doc."""
    L, P = c.line, c.P
    kind, t0, t1 = c.arg(0), float(c.arg(1)), float(c.arg(2))
    if kind not in EFFECTS:
        raise ValueError(f'效·{kind}: unknown, one of {"/".join(EFFECTS)}')
    args = list(c.args[3:])
    gl = _real(c.span)
    nm = c.name

    def late():
        bx0, by0, bx1, by1 = _box(P)
        cl = '\\clip(%d,%d,%d,%d)' % (bx0, by0, bx1, by1)
        rng = random.Random(int(t0 * 1000) * 31 + len(kind))
        EFFECTS[kind](L, P, nm, gl, t0, t1, args, cl, rng)
    _late(L, late)


KACHOU6_VERBS = {'效': V_effect}


# ---------------------------------------------------------------- 藤 / 灯: grow with the singing

def _sung_x(gs, t, x_start):
    """where the singing is at t: before the first glyph x_start, inside glyph i its left..right edge across a..b."""
    if t <= gs[0].a:
        return x_start
    x = x_start
    for g in gs:
        if t < g.a:
            return x
        hw = g.w * 0.5
        if t <= g.b:
            return g.x - hw + 2 * hw * (t - g.a) / max(0.05, g.b - g.a)
        x = g.x + hw
    return x


def _flower(kind, x, y, r, o, ph):
    """one opening flower (o 0..1) as {colour: polys}."""
    out = {}
    if r * o < 0.6:
        return out
    if kind == '樱':
        out['&HE2D6FC&'] = [_petal(x + math.cos(ph + 2 * math.pi * j / 5) * r * 0.42 * o, y + math.sin(ph + 2 * math.pi * j / 5) * r * 0.42 * o,
                                   ph + 2 * math.pi * j / 5 + math.pi / 2, 1.0, r * 0.55 * o) for j in range(5)]
        out['&H9A70F0&'] = [_circle(x, y, r * 0.16 * o, 8)]
    elif kind == '玫':
        pl = []
        for j in range(3):                                         # spiralling rings of petals
            rr = r * (1 - 0.28 * j) * o
            pl += [_petal(x + math.cos(ph + j + 2 * math.pi * k / 5) * rr * 0.35, y + math.sin(ph + j + 2 * math.pi * k / 5) * rr * 0.35,
                          ph + j + 2 * math.pi * k / 5 + math.pi / 2, 1.0, rr * 0.6) for k in range(5)]
        out['&H3020C8&'] = pl
        out['&H5050F0&'] = [_circle(x, y, r * 0.18 * o, 8)]
    elif kind in ('葵', '蒲', '菊'):
        n = {'葵': 14, '蒲': 22, '菊': 26}[kind]
        col = {'葵': '&H20C8F8&', '蒲': '&H30D8FF&', '菊': '&HF8F8FF&'}[kind]
        pl = []
        for k in range(n):
            an = ph + 2 * math.pi * k / n
            w = {'葵': 0.16, '蒲': 0.08, '菊': 0.07}[kind] * r
            L_ = r * o
            pl.append(_orient([(x + math.cos(an + 1.57) * w, y + math.sin(an + 1.57) * w), (x + math.cos(an) * L_, y + math.sin(an) * L_),
                               (x + math.cos(an - 1.57) * w, y + math.sin(an - 1.57) * w)]))
        out[col] = pl
        out[{'葵': '&H203860&', '蒲': '&H20A8E8&', '菊': '&H40C8F0&'}[kind]] = [_circle(x, y, r * (0.42 if kind == '葵' else 0.2) * o, 12)]
    elif kind == '铃':
        out['&HF8F8FF&'] = [_orient([(x - r * 0.32 * o + r * 0.32 * o * 2 * k / 8, y + r * 0.5 * o * math.sin(math.pi * k / 8) ** 0.5 - r * 0.1) for k in range(9)]
                                    + [(x, y - r * 0.4 * o)])]
    elif kind == '彼岸':
        pl = []
        for k in range(6):
            an = ph + 2 * math.pi * k / 6
            pts = [(x + math.cos(an + 0.9 * (i / 6) ** 2) * r * 0.75 * o * i / 6, y + math.sin(an + 0.9 * (i / 6) ** 2) * r * 0.75 * o * i / 6) for i in range(7)]
            pl += _ribbon(pts, 2.6 * o, 0.8)
            pl += _ribbon([(x, y), (x + math.cos(an + 0.3) * r * 1.2 * o, y + math.sin(an + 0.3) * r * 1.2 * o - r * 0.3 * o)], 0.7, 0.6)
        out['&H1A20E0&'] = pl
    return out


# ---------------------------------------------------------------- 羽 怀表 酒 (v14, user 2026-11-30 22:43: the camera
# frame and the flying knives added nothing; the sake cup sat still)

def _side_zones(G, P):
    bx0, by0, bx1, by1 = _box(P)
    return (bx0 + 8, G['lx0'] - 14), (G['lx1'] + 14, bx1 - 8), (by0 + 8, by1 - 8)


def _feather(x, y, ang, ln, w):
    """a crow feather: a long vane with a notch, pointed tip; its shaft is drawn separately."""
    pts = []
    for i in range(13):
        u = i / 12
        half = w * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.7 * (0.75 if 0.55 < u < 0.62 else 1.0)
        pts.append((u * ln, -half))
    for i in range(12, -1, -1):
        u = i / 12
        half = w * 0.8 * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.7
        pts.append((u * ln, half))
    ca, sa = math.cos(ang), math.sin(ang)
    return _orient([(x + (px - ln / 2) * ca - py * sa, y + (px - ln / 2) * sa + py * ca) for px, py in pts])


def _maple(x, y, r, ang):
    pts = []
    for k in range(40):
        th = 2 * math.pi * k / 40
        lobe = 0.55 + 0.45 * abs(math.cos(2.5 * th)) ** 2.5
        rr = r * lobe * (1.0 if math.sin(th) < 0.75 else 0.6)
        pts.append((x + rr * math.cos(th + ang), y + rr * math.sin(th + ang)))
    return _orient(pts)


def E_feathers(L, P, nm, gl, t0, t1, args, cl, rng):
    """the tengu's gust (文): ribbons of wind loop round the words; black crow feathers and a few red maple leaves
    ride it, turning over as they go, and settle at the end. Nothing crosses the words."""
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    ex0, ex1, ey0, ey1 = G['lx0'] - 6, G['lx1'] + 6, G['top'] - 6, by1 - 44

    def hidden(x, y):
        return (ex0 < x < ex1 and ey0 < y < ey1) or not (bx0 < x < bx1 and by0 < y < by1)
    gusts = []
    for k in range(5):
        gusts.append(dict(t=t0 + 0.3 + k * (t1 - t0 - 1.5) / 5 + rng.uniform(-0.2, 0.2), y=rng.uniform(by0 + 10, by1 - 10),
                          amp=rng.uniform(14, 40), wl=rng.uniform(260, 420), dur=rng.uniform(1.2, 1.8), dirn=rng.choice((1, -1)), ph=rng.uniform(0, 6)))
    things = []
    for k in range(20):
        things.append(dict(t=t0 + rng.uniform(0, t1 - t0 - 1.2), kind='leaf' if k % 3 == 2 else 'feather', x0=rng.choice((bx0 - 20, bx1 + 20)),
                           y0=rng.uniform(by0, by1), sp=rng.uniform(170, 260), loop=rng.uniform(25, 55), w=rng.uniform(5.5, 8.0),
                           ph=rng.uniform(0, 6), ln=rng.uniform(30, 46), spin=rng.uniform(2, 5) * rng.choice((1, -1))))
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.6)
        al = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        wind = []
        for g in gusts:
            e = (a - g['t']) / g['dur']
            if not 0 <= e <= 1:
                continue
            head, tail = min(1.0, e * 1.6), max(0.0, e * 1.6 - 0.6)
            xa = bx0 if g['dirn'] > 0 else bx1
            span = bx1 - bx0
            pts = []
            for i in range(61):
                u = tail + (head - tail) * i / 60
                x = xa + g['dirn'] * span * u
                y = g['y'] + g['amp'] * math.sin(x / g['wl'] * 2 * math.pi + g['ph'])
                pts.append((x, y))
            seg, segs = [], []
            for x, y in pts:
                if hidden(x, y):
                    if len(seg) > 2:
                        segs.append(seg)
                    seg = []
                else:
                    seg.append((x, y))
            if len(seg) > 2:
                segs.append(seg)
            for sg in segs:
                wind += _ribbon(sg, 0.6, 2.2)
        _put(L, 0, a, b, nm, f"\\1c&HF0F0F0&\\bord0\\blur1.2\\alpha&HA0&", wind, cl) if out >= 1 else _put(L, 0, a, b, nm, f"\\1c&HF0F0F0&\\bord0\\blur1.2\\alpha&H{int(160 + 95 * (1 - out)):02X}&", wind, cl)
        fe, sh, lv = [], [], []
        for q in things:
            e = a - q['t']
            if e < 0:
                continue
            d = 1 if q['x0'] < bx0 else -1
            x = q['x0'] + d * q['sp'] * e + q['loop'] * math.sin(e * 3 + q['ph'])
            y = q['y0'] + q['loop'] * 0.8 * math.cos(e * 3 + q['ph']) + 18 * e
            if hidden(x, y):
                continue
            ang = q['ph'] + q['spin'] * e
            if q['kind'] == 'leaf':
                lv.append(_maple(x, y, 12, ang))
            else:
                flip = math.cos(e * 4 + q['ph'])
                fe.append(_feather(x, y, ang, q['ln'], q['w'] * (0.35 + 0.65 * abs(flip))))
                ca, sa = math.cos(ang), math.sin(ang)
                sh += _ribbon([(x - q['ln'] * 0.62 * ca, y - q['ln'] * 0.62 * sa), (x + q['ln'] * 0.45 * ca, y + q['ln'] * 0.45 * sa)], 0.9, 0.4)
        _put(L, 1, a, b, nm, f"\\1c&H3A3030&\\3c&HC8C0C0&\\bord1{al}", fe, cl)
        _put(L, 1, a, b, nm, f"\\1c&HB0A8A8&\\bord0{al}", sh, cl)
        _put(L, 1, a, b, nm, f"\\1c&H2030D0&\\3c&H101060&\\bord0.6{al}", lv, cl)


def _knife(x, y, ang, s):
    pts = [(-0.55, -0.07), (0.25, -0.1), (0.62, 0.0), (0.25, 0.1), (-0.55, 0.07)]
    ca, sa = math.cos(ang), math.sin(ang)
    return _orient([(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts])


def _gear(x, y, r, n, rot):
    pts = []
    for k in range(n * 4):
        th = rot + 2 * math.pi * k / (n * 4)
        rr = r if (k % 4) in (1, 2) else r * 0.82
        pts.append((x + rr * math.cos(th), y + rr * math.sin(th)))
    return _orient(pts)


def E_clock(L, P, nm, gl, t0, t1, args, cl, rng):
    """咲夜's pocket watch beside the words: its gears turn, its hands sweep; then time stops (a grey ripple runs out
    from the watch, the hands and gears halt, petals hang in the air, silver knives appear one by one in a ring round
    the watch), and time starts again: the hands race to catch up and the knives fly outward off the box."""
    G = _geom(L, gl, t0)
    zl, zr, zy = _side_zones(G, P)
    bx0, by0, bx1, by1 = _box(P)
    side = zr if zr[1] - zr[0] >= zl[1] - zl[0] else zl
    room = side[1] - side[0]
    if room < 90:
        return
    R = min(62.0, room / 2 - 22, (zy[1] - zy[0]) / 2 - 22)
    C = ((side[0] + side[1]) / 2, (zy[0] + zy[1]) / 2 - 4)
    ts = t0 + (t1 - t0) * 0.42
    tr = ts + min(1.8, (t1 - t0) * 0.25)
    ex0, ex1, ey0, ey1 = G['lx0'] - 6, G['lx1'] + 6, G['top'] - 6, by1 - 44

    def hidden(x, y):
        return (ex0 < x < ex1 and ey0 < y < ey1) or not (bx0 < x < bx1 and by0 < y < by1)

    def clock(t):                                          # hand angle time: frozen in the stop, racing after it
        if t < ts:
            return t - t0
        if t < tr:
            return ts - t0
        return (ts - t0) + (t - tr) * (1 + 2.5 * max(0.0, 1 - (t - tr) / 0.8))
    petals = [dict(x=rng.uniform(side[0], side[1]), y0=rng.uniform(by0 - 30, by0 + 40), sp=rng.uniform(22, 40), ph=rng.uniform(0, 6)) for _ in range(7)]
    knives = [dict(k=k, ang=-math.pi / 2 + 2 * math.pi * k / 10) for k in range(10)]
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.6)
        al = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        stop = ts <= a < tr
        grow = _ease((a - t0) / 0.8)
        ct = clock(a)
        cg = '&HA8A8A8&' if stop else '&H58B8E0&'
        rim = []
        for rr, w in ((R, 3.0), (R * 0.9, 1.0)):
            n = max(3, int(64 * grow))
            o = [(C[0] + (rr + w) * math.cos(-math.pi / 2 + 2 * math.pi * k / 64), C[1] + (rr + w) * math.sin(-math.pi / 2 + 2 * math.pi * k / 64)) for k in range(n + 1)]
            i_ = [(C[0] + (rr - w) * math.cos(-math.pi / 2 + 2 * math.pi * k / 64), C[1] + (rr - w) * math.sin(-math.pi / 2 + 2 * math.pi * k / 64)) for k in range(n + 1)]
            rim.append(_orient(o + i_[::-1]))
        rim.append(_circle(C[0], C[1] - R - 9, 6 * grow + 0.1, 10))
        ticks = []
        for k in range(12):
            if k / 12 > grow:
                break
            th = -math.pi / 2 + 2 * math.pi * k / 12
            r0 = R * (0.68 if k % 3 == 0 else 0.76)
            ticks += _ribbon([(C[0] + r0 * math.cos(th), C[1] + r0 * math.sin(th)), (C[0] + R * 0.84 * math.cos(th), C[1] + R * 0.84 * math.sin(th))], 1.6 if k % 3 == 0 else 0.8, 0.8)
        hands = []
        if grow > 0.6:
            for ln, w, sp in ((0.5, 2.2, 0.5), (0.72, 1.4, 3.0), (0.8, 0.6, 12.0)):
                th = -math.pi / 2 + ct * sp
                hands += _ribbon([(C[0] - R * 0.1 * math.cos(th), C[1] - R * 0.1 * math.sin(th)), (C[0] + R * ln * math.cos(th), C[1] + R * ln * math.sin(th))], w, w * 0.5)
        gears = [_gear(C[0] - R * 0.75, C[1] + R * 0.55, R * 0.38 * grow + 0.1, 9, ct * 1.3), _gear(C[0] + R * 0.8, C[1] - R * 0.5, R * 0.3 * grow + 0.1, 7, -ct * 1.7)]
        _put(L, 0, a, b, nm, f"\\1c&H405060&\\3c&H202830&\\bord0.8{al}", gears, cl)
        _put(L, 1, a, b, nm, f"\\1c&H101418&\\bord0\\alpha&H50&", [_circle(C[0], C[1], R * 0.88 * grow + 0.1, 32)], cl)
        _put(L, 2, a, b, nm, f"\\1c{cg}\\3c&H203040&\\bord0.8{al}", rim, cl)
        _put(L, 2, a, b, nm, f"\\1c&HE8E8E8&\\bord0{al}", ticks + hands, cl)
        if ts <= a < ts + 0.7:                             # the stop runs out as a grey ripple
            u = (a - ts) / 0.7
            rr = R + 420 * _ease(u)
            seg, segs = [], []
            for k in range(121):
                th = 2 * math.pi * k / 120
                x, y = C[0] + rr * math.cos(th), C[1] + rr * math.sin(th)
                if hidden(x, y):
                    if len(seg) > 2:
                        segs.append(seg)
                    seg = []
                else:
                    seg.append((x, y))
            if len(seg) > 2:
                segs.append(seg)
            pl = []
            for sg in segs:
                pl += _ribbon(sg, 2.5 * (1 - u) + 0.5, 2.5 * (1 - u) + 0.5)
            _put(L, 3, a, b, nm, f"\\1c&HC0C0C0&\\bord0\\blur1.5\\alpha&H{int(80 + 170 * u):02X}&", pl, cl)
        pt = []
        for p in petals:                                    # petals falling, hanging still in the stop
            tt = min(a, ts) - t0 + max(0.0, a - tr)
            x = p['x'] + 14 * math.sin(tt * 1.5 + p['ph'])
            y = p['y0'] + p['sp'] * tt
            if not hidden(x, y) and by0 < y < by1:
                pt.append(_petal(x, y, tt * 2 + p['ph'], 0.8, 10))
        _put(L, 1, a, b, nm, f"\\1c{'&HB0B0B0&' if stop else '&HD0B8F0&'}\\3c&H604060&\\bord0.5{al}", pt, cl)
        kn = []
        for q in knives:                                   # knives appear in the stop, fly when time runs again
            ta = ts + 0.25 + q['k'] * 0.1
            if a < ta:
                continue
            rr = R + 18
            if a >= tr:
                rr += 520 * ((a - tr - 0.02 * q['k']) ** 1.6) if a > tr + 0.02 * q['k'] else 0
            x, y = C[0] + rr * math.cos(q['ang']), C[1] + rr * math.sin(q['ang'])
            if hidden(x, y):
                continue
            kn.append(_knife(x, y, q['ang'], 26 * min(1.0, (a - ta) / 0.12)))
        _put(L, 3, a, b, nm, f"\\1c&HF0F0F0&\\3c&H605850&\\bord0.8{al}", kn, cl)


def _tokkuri(px, py, h, ang):
    """a sake flask standing on (px, py), tilted by ang about its foot."""
    prof = [(0.0, 0.0), (0.36, 0.02), (0.44, 0.18), (0.42, 0.42), (0.28, 0.6), (0.11, 0.74), (0.1, 0.9), (0.16, 1.0)]
    pts = [(x * h, -y * h) for x, y in prof] + [(-x * h, -y * h) for x, y in reversed(prof)]
    ca, sa = math.cos(ang), math.sin(ang)
    return _orient([(px + x * ca - y * sa, py + x * sa + y * ca) for x, y in pts])


def E_sake(L, P, nm, gl, t0, t1, args, cl, rng):
    """月見酒 at the stall: a flask tips and pours a thin stream into a sake cup; the cup fills, ripples ring out, the
    moon shows in the sake, a petal drifts down onto it, the flask rights itself and a breath of warmth rises."""
    G = _geom(L, gl, t0)
    zl, zr, zy = _side_zones(G, P)
    side = zr                                              # the portrait takes the left
    room = side[1] - side[0]
    if room < 100:
        return
    base = zy[1] - 14
    h = min(92.0, room * 0.62, (zy[1] - zy[0]) * 0.55)
    fx = side[1] - h * 0.42 - 4
    cw = h * 0.42
    cxp = side[0] + cw + 4
    tp0, tp1 = t0 + 0.9, t0 + 1.4
    pe = min(t1 - 1.5, t0 + 3.6)
    tb0, tb1 = pe, pe + 0.5
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.6)
        app = _ease((a - t0) / 0.5)
        al = f"\\alpha&H{int(255 * (1 - out * app)):02X}&"
        if a < tp0:
            tilt = 0.0
        elif a < tp1:
            tilt = _ease((a - tp0) / (tp1 - tp0))
        elif a < tb0:
            tilt = 1.0 + 0.04 * math.sin((a - tp1) * 6)
        else:
            tilt = 1 - _ease(min(1.0, (a - tb0) / (tb1 - tb0)))
        ang = -1.25 * tilt
        fl = _tokkuri(fx, base, h, ang)
        band = _tokkuri(fx, base, h * 0.62, ang)
        _put(L, 1, a, b, nm, f"\\1c&HE8E4E0&\\3c&H50402A&\\bord1{al}", [fl], cl)
        _put(L, 1, a, b, nm, f"\\1c&HA05A28&\\bord0{al}\\alpha&H60&", [band], cl)
        cup = _orient([(cxp - cw, base - cw * 0.55), (cxp + cw, base - cw * 0.55), (cxp + cw * 0.55, base - 2), (cxp + cw * 0.3, base),
                       (cxp - cw * 0.3, base), (cxp - cw * 0.55, base - 2)])
        _put(L, 1, a, b, nm, f"\\1c&HD8D8E8&\\3c&H404050&\\bord1{al}", [cup], cl)
        fill = max(0.0, min(1.0, (a - tp1) / (pe - tp1))) if a > tp1 else 0.0
        if fill > 0:
            sy = base - cw * 0.55 + 3
            rx = cw * (0.6 + 0.35 * fill)
            _put(L, 2, a, b, nm, f"\\1c&HA0D8F0&\\bord0{al}\\alpha&H40&", [_orient([(cxp + rx * math.cos(2 * math.pi * k / 24), sy + rx * 0.22 * math.sin(2 * math.pi * k / 24)) for k in range(24)])], cl)
            if a > pe:
                _put(L, 2, a, b, nm, f"\\1c&HF0F8FF&\\bord0\\blur1.5{al}", [_circle(cxp + rx * 0.3, sy, 3.2, 10)], cl)
            rp = []
            for k in range(3):
                e = (a - tp1 - k * 0.45) % 1.35
                if a - tp1 > k * 0.45 and e < 1.0 and a < pe + 1.2:
                    rr = rx * (0.15 + 0.85 * e)
                    o = [(cxp + rr * math.cos(2 * math.pi * j / 24), sy + rr * 0.22 * math.sin(2 * math.pi * j / 24)) for j in range(25)]
                    rp += _ribbon(o, 0.7, 0.7)
            _put(L, 3, a, b, nm, f"\\1c&HFFFFFF&\\bord0\\alpha&H70&", rp, cl)
        if tp1 - 0.1 < a < tb0 + 0.15:                    # the stream
            ca, sa = math.cos(ang), math.sin(ang)
            sx, sy0 = fx + (0.16 * h) * ca - (-1.0 * h) * sa, base + (0.16 * h) * sa + (-1.0 * h) * ca
            tx, ty = cxp + cw * 0.2, base - cw * 0.5
            pts = []
            for i in range(15):
                u = i / 14
                pts.append((sx + (tx - sx) * u + 2 * math.sin(a * 20 + u * 6), sy0 + (ty - sy0) * u * u))
            _put(L, 2, a, b, nm, f"\\1c&HD0F0FF&\\bord0\\blur0.6{al}\\alpha&H30&", _ribbon(pts, 2.0, 1.2), cl)
        if pe - 0.8 < a:                                   # a petal drifts down to float on it
            u = min(1.0, (a - pe + 0.8) / 1.6)
            x = cxp + 40 * (1 - u) * math.sin(u * 5) - 6
            y = (zy[0] + 10) + (base - cw * 0.55 + 2 - zy[0] - 10) * _ease(u)
            _put(L, 3, a, b, nm, f"\\1c&HD8C0F8&\\3c&H805080&\\bord0.5{al}", [_petal(x, y, u * 4 if u < 1 else 0.6, 0.7, 6)], cl)
        if a > tb1:                                        # warmth rising
            wp = []
            for k in range(2):
                e = (a - tb1 - k * 0.7) % 1.8
                if a - tb1 < k * 0.7:
                    continue
                pts = [(cxp - 6 + k * 10 + 5 * math.sin(e * 3 + j * 0.6), base - cw * 0.7 - j * 5 - e * 18) for j in range(8)]
                wp += _ribbon(pts, 1.2, 0.3)
            _put(L, 3, a, b, nm, f"\\1c&HF0F0F0&\\bord0\\blur1.5\\alpha&HB0&", wp, cl)


def _tint(c, rng, amt=0.18):
    """an ASS &HBBGGRR& colour nudged a little, so no two flowers are the same."""
    v = int(c[2:-1], 16)
    bb, gg, rr = (v >> 16) & 255, (v >> 8) & 255, v & 255
    f = 1 + rng.uniform(-amt, amt)
    w = rng.uniform(0, amt)
    bb, gg, rr = [max(0, min(255, int(x * f + (255 - x) * w))) for x in (bb, gg, rr)]
    return f"&H{bb:02X}{gg:02X}{rr:02X}&"


COMPANION = {'樱': ['樱', '樱', '铃'], '玫': ['玫', '玫', '樱'], '葵': ['葵', '葵', '蒲'], '蒲': ['蒲', '蒲', '菊'],
             '菊': ['菊', '菊', '葵'], '铃': ['铃', '铃', '樱'], '彼岸': ['彼岸', '彼岸', '彼岸']}
VINE = {'彼岸': ('&H2A5A3A&', '&H3A7048&'), '菊': ('&H306A40&', '&H4A8850&'), '葵': ('&H2A6A4A&', '&H3A9A60&')}


def E_vine(L, P, nm, gl, t0, t1, args, cl, rng):
    """a vine grows along the band under the line, its tip keeping pace with the singing; flowers (args[0]: 樱 玫 葵
    蒲 菊 铃 彼岸, with a companion kind now and then) bud and open on it as the line is sung: in ones, pairs or
    threes, each its own size, tint and turn, some staying buds, some shedding a petal; tendrils curl off the stem,
    a thinner second strand winds round it. Fades at the end."""
    kind = args[0] if args else '樱'
    bx0, by0, bx1, by1 = _box(P)
    gs = sorted(_real(L.glyphs), key=lambda q: q.x)
    yb = by1 - 24
    xa, xe = bx0 + 8, bx1 - 8
    amp, wl, ph = rng.uniform(4, 10), rng.uniform(60, 130), rng.uniform(0, 6.3)
    amp2, wl2 = rng.uniform(3, 6), rng.uniform(25, 45)
    stem_c, leaf_c = VINE.get(kind, ('&H3A7A3A&', '&H4A9A50&'))
    leaf_shape = rng.choice((0.7, 0.5, 1.0))

    def path_y(x):
        return yb + amp * math.sin(x / wl * 2 * math.pi + ph)

    def strand_y(x):
        return path_y(x) + amp2 * math.sin(x / wl2 * 2 * math.pi + ph * 2)
    first_x = gs[0].x - gs[0].w * 0.5
    leaves = [(x, rng.choice((-1, 1)), rng.uniform(6, 13)) for x in [xa + 26 * k + rng.uniform(-8, 8) for k in range(int((xe - xa) / 26))]]
    curls = [(xa + rng.uniform(0, xe - xa), rng.choice((-1, 1)), rng.uniform(7, 12)) for _ in range(int((xe - xa) / 110))]
    fl = []
    for k, g in enumerate(gs):
        if rng.random() < 0.22 and k not in (0, len(gs) - 1):
            continue                                       # not every glyph gets one
        m = rng.choice((1, 1, 1, 2, 2, 3))
        for j in range(m):
            kd = rng.choice(COMPANION.get(kind, [kind]))
            base = rng.uniform(8, 17) * (0.6 if j else 1.0)
            fl.append(dict(x=g.x + rng.uniform(-g.w * 0.45, g.w * 0.45), dy=rng.uniform(-14, 10) if j else rng.choice((-6, 6)),
                           t=g.a + 0.12 * j + rng.uniform(0, 0.15), r=base, ph=rng.uniform(0, 6.3), kind=kd,
                           bud=rng.random() < 0.18, open_t=rng.uniform(0.4, 0.9), spin=rng.uniform(-0.8, 0.8),
                           shed=rng.random() < 0.35, seed=rng.random()))
    fr = _frames(t0, t1)
    for a, b in zip(fr, fr[1:]):
        out = min(1.0, (t1 - a) / 0.7)
        al = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        if a < gs[0].a:
            tip = xa + (first_x - xa) * _ease((a - t0) / max(0.3, gs[0].a - t0))
        else:
            tip = _sung_x(gs, a, first_x)
            if a > gs[-1].b:
                tip = tip + (xe - tip) * _ease((a - gs[-1].b) / 0.9)
        xs = [xa + (tip - xa) * i / 40 for i in range(41)]
        stem = _ribbon([(x, path_y(x)) for x in xs], 3.4, 1.4) if tip > xa + 2 else []
        t2 = xa + (tip - xa) * 0.92
        stem2 = _ribbon([(xa + (t2 - xa) * i / 40, strand_y(xa + (t2 - xa) * i / 40)) for i in range(41)], 1.3, 0.6) if t2 > xa + 4 else []
        for (x, s, sz) in curls:
            if x < tip - 10:
                o = min(1.0, (tip - x) / 60)
                pts = [(x + sz * o * (u / 10) * math.cos(u * 0.7) * 0.9, path_y(x) + s * sz * o * (u / 10) * math.sin(u * 0.7)) for u in range(11)]
                stem2 += _ribbon(pts, 1.0, 0.4)
        lv = []
        for (x, s, sz) in leaves:
            if x > tip - 6:
                continue
            o = min(1.0, (tip - x) / 40)
            lv.append(_petal(x, path_y(x), (0.5 if s > 0 else 2.6) + 0.15 * math.sin(a * 1.3 + x), leaf_shape, sz * o))
        _put(L, 0, a, b, nm, f"\\1c{stem_c}\\3c&H143014&\\bord0.6{al}", stem + stem2, cl)
        _put(L, 0, a, b, nm, f"\\1c{leaf_c}\\3c&H143014&\\bord0.5{al}", lv, cl)
        cols = {}
        for q in fl:
            if a < q['t'] - 0.25:
                continue
            u = (a - q['t'] + 0.25) / q['open_t']
            o = _ease(min(1.0, u)) * (0.45 if q['bud'] else 1.0)
            y = path_y(q['x']) + q['dy']
            sway = 1.6 * math.sin(a * 2 + q['ph'])
            fx_, fy_ = q['x'] + sway, y
            if q['bud'] or o < 0.35:                       # a closed bud on a short stalk
                bud = _petal(fx_, fy_ - 2, -math.pi / 2 + q['spin'] * 0.4, 0.55, q['r'] * 0.55 * max(0.3, o / 0.45 if q['bud'] else o / 0.35))
                c = {'樱': '&HC8A8F0&', '玫': '&H2018A0&', '葵': '&H30A0D0&', '蒲': '&H30A0D0&', '菊': '&HD8D8E8&', '铃': '&HE8F0F0&', '彼岸': '&H1818B0&'}[q['kind']]
                cols.setdefault(_tint(c, random.Random(q['seed'])), []).append(bud)
                if not q['bud']:
                    continue
                continue
            for c, pl in _flower(q['kind'], fx_, fy_, q['r'], o, q['ph'] + q['spin'] * min(1.0, u)).items():
                cols.setdefault(_tint(c, random.Random(q['seed'])), []).extend(pl)
            if q['shed'] and a > q['t'] + 0.9:             # a petal comes loose and drifts off
                e = (a - q['t'] - 0.9) % 2.6
                if e < 1.8:
                    px = fx_ + 22 * e + 5 * math.sin(e * 4)
                    py = fy_ - 30 * e + 10 * e * e
                    c = list(_flower(q['kind'], 0, 0, 10, 1, 0).keys())[0]
                    cols.setdefault(_tint(c, random.Random(q['seed'])), []).append(_petal(px, py, e * 3 + q['ph'], 0.7, q['r'] * 0.3))
        for c, pl in cols.items():
            _put(L, 1, a, b, nm, f"\\1c{c}\\3c&H202020&\\bord0.5\\blur0.4{al}", pl, cl)


def E_lanterns(L, P, nm, gl, t0, t1, args, cl, rng):
    """a cord sags across the top of the box, drawn in from the left during the lead-in; paper lanterns hang from it
    (short over the words, longer and bigger beside them) and light up warm one after another as the line is sung,
    then sway."""
    G = _geom(L, gl, t0)
    bx0, by0, bx1, by1 = _box(P)
    gs = sorted(_real(L.glyphs), key=lambda q: q.x)
    y0 = by0 + 3
    sag = 10.0

    def cy(x):
        return y0 + sag * math.sin(math.pi * (x - bx0) / (bx1 - bx0))
    N = 9
    A0, A1 = gs[0].a, gs[-1].b
    lan = []
    for k in range(N):
        x = bx0 + 40 + (bx1 - bx0 - 80) * (k + rng.uniform(0.3, 0.7)) / N
        over = G['lx0'] - 10 < x < G['lx1'] + 10
        h = max(10.0, min(20.0, G['top'] - cy(x) - 10)) if over else rng.uniform(28, 38)
        drop = 4 if over else rng.uniform(14, max(16, min(120, (by1 - by0) * 0.45)))
        lan.append(dict(x=x, h=h, drop=drop, t=A0 + (A1 - A0) * (k + 0.5) / N, ph=rng.uniform(0, 6.3)))
    for a, b in zip(_frames(t0, t1), _frames(t0, t1)[1:]):
        out = min(1.0, (t1 - a) / 0.7)
        al = f"\\alpha&H{int(255 * (1 - out)):02X}&"
        tip = bx0 + (bx1 - bx0) * _ease((a - t0) / max(0.4, min(1.2, A0 - t0 + 0.4)))
        cord = _ribbon([(bx0 + (tip - bx0) * i / 50, cy(bx0 + (tip - bx0) * i / 50)) for i in range(51)], 1.8, 1.8) if tip > bx0 + 2 else []
        _put(L, 0, a, b, nm, f"\\1c&H384858&\\bord0{al}", cord, cl)
        dark, lit, glow, caps, strings = [], [], [], [], []
        for q in lan:
            if q['x'] > tip:
                continue
            hy = cy(q['x'])
            sw = 0.07 * math.sin(a * 1.7 + q['ph'])
            h, w = q['h'], q['h'] * 0.66
            top = hy + q['drop']
            cx = q['x'] + math.sin(sw) * q['drop']
            strings += _ribbon([(q['x'], hy), (cx, top)], 1.0, 1.0)
            body = []
            for k in range(13):
                body.append((cx + math.sin(sw) * h * k / 12 + w * 0.5 * math.sin(math.pi * (0.1 + 0.8 * k / 12)), top + h * k / 12))
            for k in range(12, -1, -1):
                body.append((cx + math.sin(sw) * h * k / 12 - w * 0.5 * math.sin(math.pi * (0.1 + 0.8 * k / 12)), top + h * k / 12))
            body = _orient(body)
            caps += [_orient([(cx - w * 0.28, top - 2), (cx + w * 0.28, top - 2), (cx + w * 0.28, top + 2), (cx - w * 0.28, top + 2)]),
                     _orient([(cx + math.sin(sw) * h - w * 0.28, top + h - 2), (cx + math.sin(sw) * h + w * 0.28, top + h - 2),
                              (cx + math.sin(sw) * h + w * 0.28, top + h + 2), (cx + math.sin(sw) * h - w * 0.28, top + h + 2)])]
            if a >= q['t']:
                lit.append(body)
                k = _ease((a - q['t']) / 0.35)
                if k < 1:
                    glow.append(_circle(cx, top + h / 2, h * (0.6 + 0.5 * k), 16))
            else:
                dark.append(body)
        _put(L, 0, a, b, nm, f"\\1c&H384858&\\bord0{al}", strings, cl)
        _put(L, 0, a, b, nm, f"\\1c&H242460&\\3c&H101030&\\bord0.6{al}", dark, cl)
        _put(L, 0, a, b, nm, f"\\1c&H3A5AF0&\\3c&H80C0FF&\\bord1.2\\blur1.2{al}", lit, cl)
        _put(L, 0, a, b, nm, f"\\1c&H60A0FF&\\bord0\\blur8\\alpha&HB0&", glow, cl)
        _put(L, 0, a, b, nm, f"\\1c&H181818&\\bord0{al}", caps, cl)


EFFECTS.update({'藤': E_vine, '灯': E_lanterns, '羽': E_feathers, '怀表': E_clock, '酒': E_sake})
