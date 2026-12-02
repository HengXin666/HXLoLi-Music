"""kfx_verbs_ngnl kit: geometry for the オラシオン verbs (glyph ink points, the lyric block's stadium frame, a
polyline ribbon, the chess King). Split out to keep each file <= 300 lines (hard rule 4d)."""
import math
import random
from kfx_verbs_pop import _real
from kfx_verbs_mvact import _ink

def _inside(polys, x, y):
    """even-odd point in polygon over all contours (the glyph's holes stay empty)."""
    c = False
    for p in polys:
        n = len(p)
        for i in range(n):
            (x0, y0), (x1, y1) = p[i], p[(i + 1) % n]
            if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
                c = not c
    return c

def _points(g, P, n, rnd):
    polys = _ink(g, P)
    if not polys:
        return [(rnd.uniform(-0.3, 0.3) * g.w, rnd.uniform(-0.35, 0.35) * g.size) for _ in range(n)]
    xs = [x for p in polys for x, _ in p]
    ys = [y for p in polys for _, y in p]
    out, tries = [], 0
    while len(out) < n and tries < n * 60:
        tries += 1
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if _inside(polys, x, y):
            out.append((x, y))
    return out

def _ellipse_pts(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def _band(pts_out, pts_in):
    p = pts_out + pts_in[::-1]
    return "m " + " l ".join(f"{x:.1f} {y:.1f}" for x, y in p[:1]) + " l " + " ".join(f"{x:.1f} {y:.1f}" for x, y in p[1:]) + " "

def _block(L, P):
    """the lyric block of the line (ruby top .. Chinese line bottom, first .. last glyph) - the frame goes round it, so
    nothing it draws crosses a glyph (rule 10, rejected: lines through words)."""
    gl = _real(L.glyphs)
    x0 = min(g.x - g.w / 2 for g in gl)
    x1 = max(g.x + g.w / 2 for g in gl)
    y = sum(g.y for g in gl) / len(gl)
    sz = max(g.size for g in gl)
    top = y - sz * 0.95
    bot = (L.cn_y or y + sz) + P.get('cn_fs', 50) * 0.62
    return x0 - 18, top - 8, x1 + 18, bot + 6

def _stadium(x0, y0, x1, y1, n=120):
    """points round a stadium (straight top and bottom, half-round ends), starting at the left end's middle, clockwise."""
    r = (y1 - y0) / 2
    cy = (y0 + y1) / 2
    la, ra = x0 + r, x1 - r
    seg = [math.pi * r, ra - la, math.pi * r, ra - la]
    per = sum(seg)
    out = []
    for i in range(n + 1):
        d = per * i / n
        if d <= seg[0] / 2:                                      # left end, middle -> top
            a = math.pi + d / r
            out.append((la + r * math.cos(a), cy + r * math.sin(a)))
        elif d <= seg[0] / 2 + seg[1]:
            out.append((la + d - seg[0] / 2, y0))
        elif d <= seg[0] / 2 + seg[1] + seg[2]:
            a = -math.pi / 2 + (d - seg[0] / 2 - seg[1]) / r
            out.append((ra + r * math.cos(a), cy + r * math.sin(a)))
        elif d <= seg[0] / 2 + 2 * seg[1] + seg[2]:
            out.append((ra - (d - seg[0] / 2 - seg[1] - seg[2]), y1))
        else:
            a = math.pi / 2 + (d - seg[0] / 2 - 2 * seg[1] - seg[2]) / r
            out.append((la + r * math.cos(a), cy + r * math.sin(a)))
    return out

def _stroke(pts, w):
    """a polyline as a closed ribbon of width w."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        xa, ya = pts[max(i - 1, 0)]
        xb, yb = pts[min(i + 1, len(pts) - 1)]
        dx, dy = xb - xa, yb - ya
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * w / 2, dx / n * w / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    p = left + right[::-1]
    return "m " + f"{p[0][0]:.1f} {p[0][1]:.1f} l " + " ".join(f"{x:.1f} {y:.1f}" for x, y in p[1:]) + " "

def _king(cx, by, h):
    """a chess King silhouette, base centre (cx, by), height h, as one path (base, stem, collar, crown, cross)."""
    u = h / 100.0
    P = [(-30, 0), (30, 0), (30, -8), (20, -13), (16, -20), (24, -26), (14, -30), (10, -58), (22, -62), (22, -68), (8, -72),
         (8, -80), (16, -80), (16, -87), (4, -87), (4, -100), (-4, -100), (-4, -87), (-16, -87), (-16, -80), (-8, -80),
         (-8, -72), (-22, -68), (-22, -62), (-10, -58), (-14, -30), (-24, -26), (-16, -20), (-20, -13), (-30, -8)]
    return "m " + " l ".join(f"{cx + x * u:.1f} {by + y * u:.1f}" for x, y in P[:1]) + " l " + " ".join(f"{cx + x * u:.1f} {by + y * u:.1f}" for x, y in P[1:]) + " "
