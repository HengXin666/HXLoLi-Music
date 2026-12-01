"""kfx shatter: every line change breaks the old line into shards cut out of its own glyphs, differently every time.
(song-agnostic; on only with the design global `离场: 碎`, so a song without it renders byte-identical)

Why (用户 2026-11-25, 罪恶王冠 v3): "每一次换句都改用碎片" - the old line leaves by breaking, and no two breaks may look like
the same template: the cut direction, how many shards and how big, which way they fly, how they spin and fall, and in what
order they go all change from line to line (fixed seed, so a rebuild is the same). The shards are the glyph itself: its
outline is read from the font file (kfx_glyphart) and clipped by convex cells, so a shard is a piece of the stroke, never a
triangle pasted over the word. The CN line breaks with it (fewer, wider shards, falling out of the way of the next line).

How it stays cheap enough for a player (octopus must play it live): one drawing event per shard per skin layer. The shard
moves with \\move and falls on an arc: it turns about a far \\org with an accelerating \\t, so one event gives a curved,
speeding-up fall with a matching tumble. A line has at most `cap` shards (default 44), so a long line gets fewer per glyph.

Rules it keeps: the old glyph vanishes on the frame its shards appear, at the same pose (no jump); every shard has faded by
the glyph's t_end (the hand-over already computed by kfx_song: the next line comes in after it); shards end inside the box the
user keeps (P['box']); a glyph that a verb has hidden at that moment (it is drawn by the verb) is left to the verb.
"""
import math, random

from kfx_core import ev, bgr, mix, ahex, total, kf, clip_poly, WHITE, BLACK
from kfx_glyph import _xf
import kfx_glyphart as A
from kfx_ink import _font

CUTS = ('slash', 'cross', 'radial', 'shards', 'strata', 'columns')     # how the cut lines run
MOTIONS = ('burst', 'wind', 'fall', 'rise', 'split', 'scatter')         # where the shards go
ORDERS = ('l2r', 'r2l', 'center', 'edges', 'random', 'impact', 'together')


# ---------------------------------------------------------------- the plan of one line's break

# Agent Notes: 离场 碎 默认关 (金样不变); 碎片必须是字形轮廓裁出的, 每行随机且相邻两行不同; 中文行同碎; t_end 前淡完
# .agents/notes/implemented/feature/2026-11-25-kfx-random-shatter-exit.md
def plan(idx, seed, prev=None, used=None, n=10):
    """the random parameters of line idx; differs from the previous line in at least two of (cut, motion, order) and
    never repeats a (cut, motion, order) triple already used in the song."""
    r = random.Random(seed * 7919 + idx * 104729)
    used = used if used is not None else set()
    for _ in range(200):
        cut, mo, od = r.choice(CUTS), r.choice(MOTIONS), r.choice(ORDERS)
        same = 0 if prev is None else sum(a == b for a, b in zip((cut, mo, od), (prev['cut'], prev['motion'], prev['order'])))
        if same <= 1 and (cut, mo, od) not in used:
            break
    used.add((cut, mo, od))
    k = r.choice(((2, 3), (3, 4), (3, 5), (4, 6)))
    return dict(cut=cut, motion=mo, order=od, k=k, angle=r.uniform(-65, 65), even=r.uniform(0.15, 0.45),
                speed=r.uniform(40, 95) * (1.25 if mo in ('burst', 'scatter') else 1.0),
                grav=r.uniform(10, 46) * (1.6 if mo == 'fall' else 0.35 if mo == 'rise' else 1.0),
                spin=r.choice((28.0, 55.0, 85.0)),          # most a shard turns (deg); kfx_check K1: one \\t never turns >= 90
                side=r.choice((-1, 1)), stagger=r.uniform(0.0, 0.5), fade=r.uniform(0.3, 0.6),
                impact=r.uniform(0.1, 0.9), jit=r.uniform(8, 35), seed=r.randrange(1 << 30))


# ---------------------------------------------------------------- geometry

def _split(poly, nx, ny, c):
    return [p for p in (clip_poly(poly, nx, ny, c), clip_poly(poly, -nx, -ny, -c)) if len(p) >= 3]


def _line(theta, px, py):
    r = math.radians(theta)
    nx, ny = -math.sin(r), math.cos(r)
    return nx, ny, nx * px + ny * py


def _area(p):
    return abs(A.area(p)) if len(p) >= 3 else 0.0


def cells(pl, r, n, box, apex):
    """convex cells covering box (local px), about n of them, by the line's cut family. apex: local point the radial
    cracks start from (the side facing the impact)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    B = [(x0 - 4, y0 - 4), (x1 + 4, y0 - 4), (x1 + 4, y1 + 4), (x0 - 4, y1 + 4)]
    cs = [B]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a = pl['angle'] + r.uniform(-pl['jit'], pl['jit'])

    def cut_all(theta, px, py):
        nonlocal cs
        cs = [q for p in cs for q in _split(p, *_line(theta, px, py))]

    def along(theta, m):            # m parallel cuts across the box, uneven spacing
        nx, ny, _ = _line(theta, 0, 0)
        span = abs(nx) * w + abs(ny) * h
        ts = sorted((k + 1) / (m + 1) + r.uniform(-pl['even'], pl['even']) / (m + 1) for k in range(m))
        for t in ts:
            d = (t - 0.5) * span
            cut_all(theta, cx + nx * d, cy + ny * d)

    kind = pl['cut']
    if kind == 'slash':
        along(a, n - 1)
    elif kind == 'strata':
        along(r.uniform(-14, 14), n - 1)
    elif kind == 'columns':
        along(90 + r.uniform(-16, 16), n - 1)
    elif kind == 'cross':
        m1 = max(1, (n - 1) // 2)
        along(a, m1)
        along(a + r.choice((-1, 1)) * r.uniform(65, 115), max(1, round(n / (m1 + 1)) - 1))
    elif kind == 'radial':
        m = max(1, round(n / 2))
        base = r.uniform(0, 180)
        for k in range(m):
            cut_all(base + 180 * k / m + r.uniform(-12, 12), apex[0], apex[1])
    else:                           # shards: split the biggest cell at a random point, random angle, until n
        while len(cs) < n:
            cs.sort(key=_area)
            big = cs.pop()
            px = sum(p[0] for p in big) / len(big) + r.uniform(-0.2, 0.2) * w
            py = sum(p[1] for p in big) / len(big) + r.uniform(-0.2, 0.2) * h
            parts = _split(big, *_line(r.uniform(0, 180), px, py))
            cs += parts if len(parts) == 2 else [big]
            if len(parts) < 2:
                break
    return cs


def clip_convex(contour, cell):
    """contour clipped by a convex cell (Sutherland-Hodgman, one half-plane per cell edge, inside = the cell's centre side)."""
    mx = sum(p[0] for p in cell) / len(cell)
    my = sum(p[1] for p in cell) / len(cell)
    out = contour
    n = len(cell)
    for k in range(n):
        (ax, ay), (bx, by) = cell[k], cell[(k + 1) % n]
        nx, ny = (by - ay), -(bx - ax)
        if nx == 0 and ny == 0:
            continue
        c = nx * ax + ny * ay
        if nx * mx + ny * my > c:
            nx, ny, c = -nx, -ny, -c
        out = clip_poly(out, nx, ny, c)
        if len(out) < 3:
            return []
    return out


def pieces_of(contours, cs):
    """the ink inside each cell: [(polys, centroid, ink area)] for cells that hold ink."""
    out = []
    for cell in cs:
        polys, ax, ay, aw = [], 0.0, 0.0, 0.0
        for c in contours:
            q = clip_convex(c, cell)
            if len(q) >= 3:
                polys.append(q)
                sa = A.area(q)
                aw += sa
                ax += sa * sum(p[0] for p in q) / len(q)
                ay += sa * sum(p[1] for p in q) / len(q)
        if polys and abs(aw) > 1.0:
            out.append((polys, (ax / aw, ay / aw), abs(aw)))
    return out


def _dp(pts, tol):
    """Douglas-Peucker on an open polyline."""
    if len(pts) < 3:
        return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    L = math.hypot(bx - ax, by - ay) or 1e-9
    k, dm = 0, -1.0
    for i in range(1, len(pts) - 1):
        d = abs((bx - ax) * (ay - pts[i][1]) - (ax - pts[i][0]) * (by - ay)) / L
        if d > dm:
            k, dm = i, d
    if dm <= tol:
        return [pts[0], pts[-1]]
    return _dp(pts[:k + 1], tol)[:-1] + _dp(pts[k:], tol)


def simplify(p, tol):
    """closed polygon simplified to tol px (a shard is drawn small and moving: half a pixel is invisible)."""
    if len(p) < 5 or tol <= 0:
        return p
    far = max(range(len(p)), key=lambda i: (p[i][0] - p[0][0]) ** 2 + (p[i][1] - p[0][1]) ** 2)
    q = _dp(p[:far + 1], tol)[:-1] + _dp(p[far:] + [p[0]], tol)[:-1]
    return q if len(q) >= 3 else p


def _d(polys, ox, oy, tol=0.0):
    s = []
    for p in polys:
        p = simplify(p, tol)
        s.append('m ' + ' '.join((f"{x - ox:.0f} {y - oy:.0f}" if j != 1 else f"l {x - ox:.0f} {y - oy:.0f}")
                                 for j, (x, y) in enumerate(p)))
    return ' '.join(s)


# ---------------------------------------------------------------- motion

def _rank(order, x, xs, ix, r):
    lo, hi = min(xs), max(xs)
    u = 0.5 if hi - lo < 1 else (x - lo) / (hi - lo)
    if order == 'l2r':
        return u
    if order == 'r2l':
        return 1 - u
    if order == 'center':
        return abs(u - 0.5) * 2
    if order == 'edges':
        return 1 - abs(u - 0.5) * 2
    if order == 'impact':
        return min(1.0, abs(x - ix) / max(1.0, hi - lo))
    if order == 'random':
        return r.random()
    return 0.0


def _motion(pl, r, c, gc, imp, apex_s):
    """end displacement (dx, dy) of a shard whose centroid is c (screen), glyph centre gc, impact imp."""
    mo, sp = pl['motion'], pl['speed'] * r.uniform(0.6, 1.25)
    def unit(vx, vy):
        L = math.hypot(vx, vy) or 1.0
        return vx / L, vy / L
    if mo == 'burst':
        ux, uy = unit(c[0] - imp[0], (c[1] - imp[1]) * 2.2 - 6)
        near = math.exp(-abs(c[0] - imp[0]) / 420)
        sp *= 0.55 + 0.9 * near
    elif mo == 'wind':
        ux, uy = unit(pl['side'], r.uniform(-0.55, 0.15))
    elif mo == 'fall':                      # collapse: down, but the pieces of a glyph also part sideways
        ux, uy = unit((c[0] - gc[0]) / 18 + r.uniform(-0.3, 0.3), 1)
        sp *= 0.8
    elif mo == 'rise':
        ux, uy = unit((c[0] - gc[0]) / 18 + r.uniform(-0.4, 0.4), -1)
        sp *= 0.8
    elif mo == 'split':
        ux, uy = unit(c[0] - apex_s[0] + r.uniform(-2, 2), c[1] - apex_s[1] + r.uniform(-2, 2))
    elif mo == 'dir':                       # 离场 碎·画面: the way the picture's pieces fly (kfx_mvlink), a glyph's pieces fanning a little
        ux, uy = unit(pl['dir'][0] + (c[0] - gc[0]) / 70 + r.uniform(-0.22, 0.22),
                      pl['dir'][1] + (c[1] - gc[1]) / 90 + r.uniform(-0.22, 0.22))
    else:
        a = r.uniform(0, 2 * math.pi)
        ux, uy = math.cos(a), math.sin(a) * 0.7
    a = math.radians(r.uniform(-14, 14))
    ux, uy = ux * math.cos(a) - uy * math.sin(a), ux * math.sin(a) + uy * math.cos(a)
    return ux * sp, uy * sp


def _clamp(x, y, box, m=24):
    return min(max(x, box[0] + m), box[2] - m), min(max(y, box[1] + m), box[3] - m)


def _emit(fx, name, lay, st, t0, t1, at, end, polys_d, tags, al, blur, pl, r, grav, rb_text=None, wait=0.0):
    """one shard (or ruby) event: held `wait`, then \\move from at to end (+ the fall), spinning about its own centre
    (no \\org: libass turns a drawing about its \\an7 point, which is the shard's centroid and travels with \\move)."""
    w = int(round(wait * 1000))                    # held in place this long first (staggered order)
    dur = max(w + 1, int(round((t1 - t0) * 1000)))
    spin = r.uniform(0.35, 1.0) * pl.get('spin_cap', pl['spin']) * r.choice((-1, 1))
    acc = 1.6 if pl['motion'] in ('fall', 'burst', 'split') or (pl['motion'] == 'dir' and pl['dir'][1] > 0.5) else 0.8
    f0 = w + int((dur - w) * pl['fade'])
    fade = f"\\t({f0},{dur},\\1a&HFF&\\3a&HFF&\\blur{blur + 1.2:.1f})"
    ex, ey = end[0], end[1]                        # the fall (grav) is already in end, clamped to the box
    body = (f"\\move({at[0]:.0f},{at[1]:.0f},{ex:.0f},{ey:.0f}" + (f",{w},{dur})" if w else ")") +
            f"\\t({w},{dur},{acc},\\frz{spin:.0f})\\shad0{tags}{al}\\blur{blur:.1f}{fade}")
    if rb_text is None:
        fx.append(ev(lay, t0, t1, 'FX', name, "\\an7" + body + "\\p1", polys_d + "{\\p0}"))
    else:
        fx.append(ev(lay, t0, t1, st, name, "\\an5" + body, rb_text))


# ---------------------------------------------------------------- the line

def shatter_line(L, P, skin, pl, name, cap=44):
    """break the old line L into glyph shards at each glyph's t_out; they are gone by its t_end."""
    r = random.Random(pl['seed'])
    gl = [g for g in L.glyphs if g.kind != 'space' and g.ch.strip()]
    if not gl:
        return
    n = max(2, min(pl['k'][1], int(cap / len(gl))))
    nlo = max(2, min(pl['k'][0], n))
    xs = [g.x for g in gl]
    imp = (min(xs) + (max(xs) - min(xs)) * pl['impact'], gl[0].y - 10)
    box = P.get('box', (0, 0, 1920, 1080))
    box = (box[0], box[1], box[2], min(box[3], L.cn_y + 40))     # JP shards stay above the CN line's middle (K2 box)
    box = getattr(L, 'shard_box', None) or box                   # 换句滚动: no lower than the old foot (kfx_scroll.plan)
    for g in gl:
        t0, t1 = g.t_out, g.t_end
        v = total(g.tracks, t0)
        if v['am'] <= -0.5 or t1 - t0 < 0.12:
            continue                                             # hidden by a verb at this moment: the verb owns it
        cs0 = A.comps(g, P)
        if not cs0:
            continue
        rk = _rank(pl['order'], g.x, xs, imp[0], r)
        if pl.get('t_sync'):                                     # 碎·画面: the break starts on the picture's break / cut
            t0 = max(t0, min(pl['t_sync'], t1 - 0.25))
        start = round(t0 + rk * pl['stagger'] * (t1 - t0) * 0.6, 2)
        bx = A.ink_box(cs0)
        # the regions the glyph is already in (a verb may have split it: 裂, 虚空): each sub-shatters at its own pose
        regions = [(None, g.tracks)] if not g.pieces else [(pc['poly'], g.tracks + pc['trs']) for pc in g.pieces]
        for poly, trs in regions:
            vv = total(trs, start)
            if vv['am'] <= -0.6:
                continue
            sx, sy, rz = 1 + vv['sx'], 1 + vv['sy'], vv['rz']
            cx, cy = g.x + vv['dx'], g.y + vv['dy']
            contours = [p for c in cs0 for p in c.polys()]
            if poly is not None:
                contours = [q for q in (clip_convex(c, poly) for c in contours) if len(q) >= 3]
            apex = ((imp[0] - cx) * 0.25 + (bx[0] + bx[2]) / 2 * 0.75, (bx[1] + bx[3]) / 2 + r.uniform(-8, 8))
            apex = (min(max(apex[0], bx[0] + 6), bx[2] - 6), apex[1])
            ps = pieces_of(contours, cells(pl, r, r.randint(nlo, n), bx, apex))
            apex_s = (cx + _xf(*apex, sx, sy, rz)[0], cy + _xf(*apex, sx, sy, rz)[1])
            layers = skin.glyph_layers(g, L)(False)
            fill = g.tint or WHITE
            for t_, c_ in g.dim:
                if start >= t_ - 1e-6:
                    fill = c_
            for polys, cen, aw in ps:
                spts = [[(cx + _xf(x, y, sx, sy, rz)[0], cy + _xf(x, y, sx, sy, rz)[1]) for x, y in p] for p in polys]
                c = (cx + _xf(*cen, sx, sy, rz)[0], cy + _xf(*cen, sx, sy, rz)[1])
                dd = {}
                dx, dy = _motion(pl, r, c, (cx, cy), imp, apex_s)
                grav = pl['grav'] * r.uniform(0.7, 1.3)
                end = _clamp(c[0] + dx, c[1] + dy + grav, box, 30)
                s0 = start - 0.01
                for (lay, base, kind) in layers:
                    if kind == 'pale':
                        continue
                    a1, a3 = skin.alphas(lay, False)
                    al = f"\\1a{ahex(a1)}\\3a{ahex(a3)}"
                    st = random.Random(hash((L.idx, g.x, cen)) & 0xffff)       # same arc for every layer of this shard
                    bl = skin.blur(lay, False)
                    tol = 0.45 if bl < 2 else 1.6
                    if tol not in dd:
                        dd[tol] = _d(spts, *c, tol)
                    _emit(L.fx, name, lay, 'FX', s0, t1, c, end, dd[tol], base(s0, fill), al, bl, pl, st, grav)
                for (lay, tags, al, bl) in getattr(g, 'shard_skin', ()):   # a verb's material on the glyph (kfx_verbs_ice)
                    st = random.Random(hash((L.idx, g.x, cen)) & 0xffff)
                    if 0.45 not in dd:
                        dd[0.45] = _d(spts, *c, 0.45)
                    _emit(L.fx, name, lay, 'FX', s0, t1, c, end, dd[0.45], tags, al, bl, pl, st, grav)
        # ruby: each kana flies as text from where it is (the glyph's own pose)
        vg = total(g.tracks, start)
        sx, sy, rz = 1 + vg['sx'], 1 + vg['sy'], vg['rz']
        cx, cy = g.x + vg['dx'], g.y + vg['dy']
        fill = g.tint or WHITE
        for t_, c_ in g.dim:
            if start >= t_ - 1e-6:
                fill = c_
        for rb in g.rubies:
            p0 = (cx + _xf(rb.ox, rb.oy, sx, sy, rz)[0], cy + _xf(rb.ox, rb.oy, sx, sy, rz)[1])
            dx, dy = _motion(pl, r, p0, (cx, cy), imp, (cx, cy + 30))
            end = _clamp(p0[0] + dx * 0.8, p0[1] + dy * 0.8 + pl['grav'] * 0.8, box, 20)
            for (lay, base, kind) in skin.glyph_layers(g, L)(True):
                if kind == 'pale':
                    continue
                a1, a3 = skin.alphas(lay, True)
                st = random.Random(hash((L.idx, g.x, rb.ox)) & 0xffff)
                _emit(L.fx, name, lay + 20, 'RB', start - 0.01, t1, p0, end, '', base(start, fill),
                      f"\\1a{ahex(a1)}\\3a{ahex(a3)}", skin.blur(lay, True), pl, st, pl['grav'] * 0.8, rb_text=rb.ch)
        L.shatter_t0 = min(getattr(L, 'shatter_t0', 1e9), start - 0.01)
        g.shatter_at = start - 0.01                              # verbs drawing on the glyph end here (L.after_shatter)
        # the real glyph holds still until its shards take over, then is gone on that frame
        # (keys a centisecond apart: kfx_core rounds segment times to 0.01 s; closer keys would fade it over the whole segment)
        g.tracks.append(kf((start - 0.01, {}), (start, dict(am=-1))))
        if g.pieces:
            for pc in g.pieces:
                pc['trs'].append(kf((start - 0.01, {}), (start, dict(am=-1))))
    for f in getattr(L, 'after_shatter', ()):                    # drawings on the glyphs end and break with them
        f()


# ---------------------------------------------------------------- the CN line

def cn_outline(text, P):
    """the CN line as polygons (local px, origin = line centre) as libass draws it \\an5 at (cx, cn_y)."""
    path = __import__('os').path.join(P['fontdir'], P['fonts']['CN'][0])
    f, cmap, gs, asc, desc, upem = _font(path)
    fs = P['cn_fs']
    s = fs / (asc - desc)
    advs = [f['hmtx'][cmap[ord(ch)]][0] * s if ord(ch) in cmap else fs * 0.5 for ch in text]
    W = sum(advs)
    x = -W / 2
    out = []
    for ch, adv in zip(text, advs):
        for c in A._outline(path, ch, round(fs, 2)):
            for p in c.polys():
                out.append([(px + x + adv / 2, py) for px, py in p])
        x += adv
    return out, W


def cn_window(L, t_in, t_out, t_end):
    """when the CN line breaks: with its JP line (the first JP shard), and gone when the next CN line comes in (t_end),
    never sooner than 0.3 s after it came in; at least 0.2 s long."""
    t0 = min(t_out, getattr(L, 'shatter_t0', t_out))
    t0 = max(t0, t_in + 0.3)
    t1 = t_end
    if t1 - t0 < 0.2:
        t0 = max(t_in + 0.3, t1 - 0.2)
        t1 = max(t1, t0 + 0.2)
    return round(t0, 2), t1


def shatter_cn(L, P, pl, t0, t1, name):
    """the CN line breaks with its JP line: fewer, wider shards that fall out of the next line's way."""
    r = random.Random(pl['seed'] + 1)
    cont, W = cn_outline(L.cn, P)
    if not cont:
        return []
    fx = []
    hb = P['cn_fs'] * 0.62
    n = max(3, min(8, int(W / 90)))
    q = dict(pl, cut=pl['cut'] if pl['cut'] in ('slash', 'columns', 'shards', 'radial') else 'columns',
             angle=90 + r.uniform(-28, 28) if pl['cut'] != 'slash' else 90 + pl['angle'] * 0.5)
    apex = ((pl['impact'] - 0.5) * W, 0)
    ps = pieces_of(cont, cells(q, r, n, (-W / 2, -hb, W / 2, hb), apex))
    acc = L.color
    dark = mix(acc, BLACK, 0.82)
    X, Y = P['cx'], L.cn_y
    xs = [X + c[0] for _, c, _ in ps] or [X]
    box = P.get('box', (0, 0, 1920, 1080))
    for polys, cen, aw in ps:
        c = (X + cen[0], Y + cen[1])
        rk = _rank(pl['order'], c[0], xs, X + apex[0], r)
        wait = rk * pl['stagger'] * (t1 - t0) * 0.5
        side = pl['side'] if pl['motion'] == 'wind' else (1 if cen[0] > apex[0] else -1)
        dx = side * r.uniform(6, 22) * (1.6 if pl['motion'] in ('wind', 'burst', 'scatter') else 0.8)
        dy = r.uniform(14, 34) if pl['motion'] != 'rise' else -r.uniform(6, 14)
        if pl['motion'] == 'dir':            # 碎·画面: the CN slabs drift the picture's way too (still out of the next line's way)
            dx = pl['dir'][0] * r.uniform(14, 34) + r.uniform(-4, 4)
            dy = pl['dir'][1] * r.uniform(8, 18) if pl['dir'][1] < -0.3 else r.uniform(10, 30) * max(0.4, pl['dir'][1])
        end = _clamp(c[0] + dx, min(c[1] + dy + pl['grav'] * 0.5, Y + 30), box, 44)
        sp_ = [[(X + x, Y + y) for x, y in p] for p in polys]
        st = random.Random(hash((L.idx, cen)) & 0xffff)
        sub = dict(pl, grav=pl['grav'] * 0.5, motion=pl['motion'], spin_cap=min(12.0, pl['spin']))   # wide slabs: little turn
        for lay, tags in ((1, f"\\bord4\\1c{bgr(dark)}\\3c{bgr(dark)}"), (3, f"\\bord1.8\\1c&HFFFFFF&\\3c{bgr(acc)}")):
            al = "\\1a&HFF&\\3a&H80&" if lay == 1 else "\\1a&H00&\\3a&H00&"
            _emit(fx, name, lay, 'FX', t0, t1, c, end, _d(sp_, *c, 1.6 if lay == 1 else 0.45), tags, al, 4.0 if lay == 1 else 0.6, sub, st, sub['grav'], wait=wait)
    return fx
