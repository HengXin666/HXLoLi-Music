"""kfx verbs: ノーゲーム・ノーライフ ED オラシオン v2 (2026-12-02), song-agnostic, default off.

用户 2026-12-02: "颜色太丑了 ... 做艺术字, 并且是符合这个番剧字形的设计 ... 学一下融入一些 MV 的战斗元素 ... 魔法经文之类的,
做一些背景的物象特效". The look comes from the show's own title logo (blocky white letters inside a hot pink rim, every
block a little tilted) and from the ED MV's battle cuts (the chess war under a red sky with giant obsidian pieces; the
elves' magic circles written in Disboard script).

    方块[·<度>]   logo lettering: each glyph of the span keeps a small tilt of its own (+-<度>, default 3) for the whole line,
                  and at the line's entrance it is built from three horizontal slabs that slide in from alternating sides
                  and snap together, like the blocks of the logo; one pink rim flash on the snap. Done before the glyph
                  is sung (rule 48.1: the glyph is never late).
    術式[·双][·经]  magic circle: a ring of Disboard-like script opens beside the lyric block on the span's first note
                  (the side alternates by line; ·双 = both ends), the rune ring turns one way and the inner star the other,
                  and the ring flares on each beat of the span; ·经 = a row of scripture under the Chinese line, written
                  left to right while the span is sung. Behind the words, inside the lyric box (kfx_check K2).
    棋·<名>[·左]   battle piece: a giant chess piece (art/ngnl_<名>_170.png, generated in the MV's chess-war style) drops
                  beside the block on the span's first note, lands with a flat shock ring of runes and nudges the line,
                  stands while the line is sung, and sinks away when the line leaves. Positions only move (\\move), the
                  picture is never scaled (known-gaps 10).
"""
import math
import random
from kfx_core import ev, bgr, mix, WHITE
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_ngnl_kit import _block, _stroke

PINK = (255, 76, 129)              # the title logo's rim (measured from the logo file)
NAVY = (28, 22, 56)

# Disboard-like script: each rune is a few strokes in a unit box (x, y in -1..1), angular like the elves' circles
RUNES = (
    [[(-0.6, -1), (-0.6, 1)], [(-0.6, -0.2), (0.7, -0.9)], [(-0.6, 0.3), (0.7, 1)]],
    [[(-0.8, -0.8), (0.8, -0.8), (0, 1), (-0.8, -0.8)], [(0, -0.2), (0, 0.4)]],
    [[(0, -1), (0, 1)], [(-0.8, -0.4), (0.8, -0.4)], [(-0.5, 0.5), (0.5, 0.5)]],
    [[(-0.8, 1), (-0.8, -1), (0.8, -1), (0.8, 0)], [(-0.8, 0), (0.3, 0)]],
    [[(-0.9, 0), (0, -1), (0.9, 0), (0, 1), (-0.9, 0)], [(0, -0.35), (0, 0.35)]],
    [[(-0.7, -1), (0.7, 1)], [(0.7, -1), (-0.7, 1)], [(-0.9, 0), (-0.4, 0)]],
    [[(-0.8, -1), (-0.8, 1), (0.8, 1)], [(0.2, -1), (0.2, 0.3)]],
    [[(0, -1), (0.9, 0.6), (-0.9, 0.6), (0, -1)], [(0, 0.6), (0, 1)]],
    [[(-0.8, -0.6), (0, -1), (0.8, -0.6)], [(0, -1), (0, 1)], [(-0.6, 1), (0.6, 1)]],
    [[(-0.9, -0.9), (0.9, -0.9)], [(-0.3, -0.9), (-0.3, 1)], [(0.5, -0.9), (0.5, 0.2), (-0.3, 0.2)]],
    [[(-0.8, 0.8), (-0.8, -0.8), (0.8, 0.8), (0.8, -0.8)]],
    [[(-1, 0), (1, 0)], [(-0.4, -1), (-0.4, 1)], [(0.4, -1), (0.4, 1)]],
)


def _num(s):
    try:
        float(s)
        return True
    except (TypeError, ValueError):
        return False


def _shift(path, dx, dy):
    """move a drawing (m / l commands with x y pairs) by dx, dy: drawings are placed with \\an7\\pos(0,0) in screen
    coordinates, so a rotation turns round \\org and nothing depends on how a renderer aligns a drawing's box."""
    out, k = [], 0
    for tok in path.split():
        if tok[0].isalpha():
            out.append(tok)
            k = 0
            continue
        v = float(tok) + (dx if k % 2 == 0 else dy)
        out.append(f"{v:.1f}")
        k += 1
    return " ".join(out) + " "


def _circle(r, n=96):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def _rune(k, cx, cy, s, ang):
    """rune k as stroke ribbons, centred at (cx, cy), size s, its up turned to angle ang (radians)."""
    ca, sa = math.cos(ang), math.sin(ang)
    out = ""
    for pl in RUNES[k % len(RUNES)]:
        pts = [(cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s) for x, y in pl]
        out += _stroke(pts, max(1.6, s * 0.22))
    return out


def _ring_paths(R, seed):
    """outer group (two rings, ticks, runes) and inner group (ring and a six-point star), both centred on 0, 0."""
    rnd = random.Random(seed)
    outer = _stroke(_circle(R), 2.6) + _stroke(_circle(R * 0.9), 1.4)
    for i in range(36):
        a = 2 * math.pi * i / 36
        r0, r1 = R * 0.9, R * (0.96 if i % 3 else 1.0)
        outer += _stroke([(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))], 1.4)
    n = 12
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        outer += _rune(rnd.randrange(len(RUNES)), R * 0.77 * math.cos(a), R * 0.77 * math.sin(a), R * 0.085, a + math.pi / 2)
    inner = _stroke(_circle(R * 0.6), 2.0)
    for rot in (0, math.pi):
        tri = [(R * 0.58 * math.cos(rot + 2 * math.pi * j / 3 - math.pi / 2), R * 0.58 * math.sin(rot + 2 * math.pi * j / 3 - math.pi / 2)) for j in range(4)]
        inner += _stroke(tri, 1.6)
    inner += _stroke(_circle(R * 0.16), 1.6)
    return outer, inner


# ---------------------------------------------------------------- 方块

def _slab_events(L, nm, cl, g, t0, t1, k, edge, tilt):
    x0, x1 = g.x - g.w / 2 - 14, g.x + g.w / 2 + 14
    ya, yb = g.y - g.size * 0.66, g.y + g.size * 0.66
    cuts = [ya, ya + (yb - ya) / 3, ya + 2 * (yb - ya) / 3, yb]
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    rot = f"\\org({g.x:.1f},{g.y:.1f})\\frz{-tilt:.2f}" if abs(tilt) > 0.01 else ''
    for i in range(3):
        dx, dy = dirs[(k + i) % 4]
        off = (dx * 90, dy * 46)
        s = t0 + 0.045 * i
        tm = s + (t1 - s) * 0.62
        for (a, b, fa, fb, fad) in ((s, tm, 1.0, 0.12, "\\fad(70,0)"), (tm, t1, 0.12, 0.0, "")):
            d = ms(b - a)
            pa = (g.x + off[0] * fa, g.y + off[1] * fa)
            pb = (g.x + off[0] * fb, g.y + off[1] * fb)
            ca = (round(x0 + off[0] * fa), round(cuts[i] + off[1] * fa), round(x1 + off[0] * fa), round(cuts[i + 1] + off[1] * fa) + 1)
            cb = (round(x0 + off[0] * fb), round(cuts[i] + off[1] * fb), round(x1 + off[0] * fb), round(cuts[i + 1] + off[1] * fb) + 1)
            clip = "\\clip(%d,%d,%d,%d)" % ca + (f"\\t(0,{d},\\clip(%d,%d,%d,%d))" % cb)
            base = f"\\an5\\move({pa[0]:.1f},{pa[1]:.1f},{pb[0]:.1f},{pb[1]:.1f},0,{d})\\fs{g.size:.0f}{rot}\\shad0{fad}"
            L.fx.append(ev(1, a, b, g.style, nm, base + f"\\bord7\\blur0.8\\1c{bgr(NAVY)}\\3c{bgr(NAVY)}\\1a&H18&\\3a&H18&" + clip, g.ch))
            L.fx.append(ev(2, a, b, g.style, nm, base + f"\\bord3\\blur0.5\\1c&HFFFFFF&\\3c{bgr(edge)}" + clip, g.ch))
    L.fx.append(ev(3, t1, t1 + 0.32, g.style, nm, f"\\an5\\pos({g.x:.1f},{g.y:.1f})\\fs{g.size:.0f}{rot}\\shad0\\bord9\\blur6"
                   f"\\1a&HFF&\\3c{bgr(edge)}\\3a&H30&\\t(0,320,\\3a&HFF&){cl}", g.ch))


def V_blocks(c):
    """方块[·<度>]: see the module doc."""
    L, nm, cl = c.line, c.name, _clip(c)
    deg = float(c.arg(0)) if _num(c.arg(0)) else 3.0
    rnd = random.Random(int(L.s * 100) + 11)
    edge = mix(c.col, PINK, 0.5) if c.col != PINK else PINK
    for k, g in enumerate(_real(c.span)):
        tilt = rnd.uniform(-deg, deg)
        add(g, (g.t_in - 0.01, dict(rz=tilt)), (g.t_end + 1.0, dict(rz=tilt)))
        t0 = g.t_in
        t1 = t0 + 0.34
        if g.a - t1 < 0.06:                  # no room before it is sung: the glyph just stands (never late)
            continue
        add(g, (t0, dict(am=-1)), (t1 - 0.01, dict(am=-1)), (t1, {}))
        _slab_events(L, nm, cl, g, t0, t1, k, edge, tilt)


# ---------------------------------------------------------------- 術式

def _circle_events(L, nm, cl, cx, cy, R, t0, t1, col, beats, seed, turn):
    outer, inner = _ring_paths(R, seed)
    light = mix(col, WHITE, 0.55)
    d = ms(t1 - t0)
    at = f"\\an7\\pos(0,0)\\org({cx:.1f},{cy:.1f})"
    for path, rz in ((outer, 36 * turn), (inner, -54 * turn)):
        path = _shift(path, cx, cy)
        spin = f"\\frz0\\t(0,{d},0.7,\\frz{rz:.1f})"     # turns slowly, easing out (kfx_check K1: < 90 deg)
        L.fx.append(ev(0, t0, t1, 'FX', nm, f"{at}{spin}\\fad(260,380)\\shad0\\bord5\\blur7"
                       f"\\1a&HFF&\\3c{bgr(col)}\\3a&H68&{cl}\\p1", path + "{\\p0}"))
        L.fx.append(ev(0, t0, t1, 'FX', nm, f"{at}{spin}\\fad(260,380)\\shad0\\bord0\\blur0.7"
                       f"\\1c{bgr(light)}\\1a&H38&{cl}\\p1", path + "{\\p0}"))
    for b in beats:
        if t0 + 0.4 < b < t1 - 0.3:
            for k in range(4):                       # the ring flares outward on the beat (4 frames, no scaling)
                ring = _shift(_stroke(_circle(R * (1.0 + 0.05 * k)), 3.0), cx, cy)
                a = 0x20 + 0x38 * k
                L.fx.append(ev(0, b + k * 0.06, b + (k + 1) * 0.06, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord3\\blur4\\1c&HFFFFFF&"
                               f"\\3c{bgr(col)}\\alpha&H{a:02X}&{cl}\\p1", ring + "{\\p0}"))


def V_circle(c):
    """術式[·双][·经]: see the module doc."""
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    span = _real(c.span)
    if not span:
        return
    T, Te = span[0].a, span[-1].b

    def late():
        x0, y0, x1, y1 = _block(L, P)
        box = P.get('box') or (0, 0, 1920, 1080)
        cy = (y0 + y1) / 2 + 6
        R = min(96, (y1 - y0) * 0.55, cy - box[1] - 46, box[3] - 30 - cy)   # whole ring inside _clip (no flat top)
        sides = (-1, 1) if '双' in c.args else ((1,) if L.idx % 2 else (-1,))
        t0, t1 = max(L.t_in, T - 0.3), L.t_out + 0.35
        beats = [t for _, t in beats_in(P, t0, t1)]
        for s in sides:
            cx = x1 + R * 0.55 if s > 0 else x0 - R * 0.55
            cx = max(box[0] + R + 30, min(box[2] - R - 30, cx))
            _circle_events(L, nm, cl, cx, cy, R, t0, t1, c.col, beats, int(L.s * 10) + s, s)
        if '经' in c.args and L.cn:
            fs = P.get('cn_fs', 50)
            w = len(L.cn) * fs * 0.8 + 60
            y = L.cn_y + fs * 0.72
            xa = P['cx'] - w / 2
            rnd = random.Random(int(L.s * 10) + 5)
            row = "".join(_rune(rnd.randrange(len(RUNES)), xa + 13 + 24 * i, y, 8, 0) for i in range(int(w // 24)))
            d = ms(Te - T)
            clip = f"\\clip({xa - 4:.0f},{y - 14:.0f},{xa - 3:.0f},{y + 14:.0f})\\t(0,{d},\\clip({xa - 4:.0f},{y - 14:.0f},{xa + w + 4:.0f},{y + 14:.0f}))"
            tags = f"\\an7\\pos(0,0)\\shad0\\fad(0,350){clip}\\p1"
            L.fx.append(ev(0, T, t1, 'FX', nm, f"\\bord3\\blur4\\1a&HFF&\\3c{bgr(c.col)}\\3a&H70&" + tags, row + "{\\p0}"))
            L.fx.append(ev(0, T, t1, 'FX', nm, f"\\bord0\\blur0.6\\1c{bgr(mix(c.col, WHITE, 0.6))}\\1a&H30&" + tags, row + "{\\p0}"))
    _late(L, late)


# ---------------------------------------------------------------- 棋

def V_piece(c):
    """棋·<名>[·左]: see the module doc."""
    L, nm, cl, P = c.line, c.name, _clip(c), c.P
    span = _real(c.span)
    name = next((a for a in c.args if a not in ('左',)), 'knight')
    if not span:
        return
    T = span[0].a
    for g in _real(L.glyphs):                 # the landing shakes the line
        add(g, (T - 0.01, {}), (T + 0.05, dict(dy=5)), (T + 0.22, {}))

    def late():
        import os
        from PIL import Image
        png = f"art/ngnl_{name}_170.png"
        w, h = Image.open(os.path.join(P.get('proj', ''), png)).size
        x0, y0, x1, y1 = _block(L, P)
        box = P.get('box') or (0, 0, 1920, 1080)
        left = '左' in c.args
        cx = x0 - 40 - w / 2 if left else x1 + 40 + w / 2
        cx = max(box[0] + w / 2 + 28, min(box[2] - w / 2 - 28, cx))
        by = min(y1 + 6, box[3] - 30)
        px, py = cx - w / 2, by - h
        t_out = L.t_out - 0.02
        rect = f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"
        img = f"\\bord0\\shad0\\1img({png})"
        L.fx.append(ev(4, T - 0.2, T, 'FX', nm, f"\\an7\\move({px:.1f},{py - 150:.1f},{px:.1f},{py:.1f},0,200){img}\\fad(90,0){cl}\\p1", rect))
        t_sink = max(T + 0.4, t_out - 0.32)          # sinks before the line leaves, so the line exit adds nothing to it
        L.fx.append(ev(4, T, t_sink, 'FX', nm, f"\\an7\\pos({px:.1f},{py:.1f}){img}{cl}\\p1", rect))
        L.fx.append(ev(4, t_sink, t_out, 'FX', nm, f"\\an7\\move({px:.1f},{py:.1f},{px:.1f},{py + 40:.1f}){img}\\fad(0,{ms(t_out - t_sink)}){cl}\\p1", rect))
        R = w * 0.9
        rnd = random.Random(int(L.s * 10) + 9)
        ring = _stroke(_circle(R), 3.0)
        for i in range(10):
            a = 2 * math.pi * i / 10
            ring += _rune(rnd.randrange(len(RUNES)), R * 0.8 * math.cos(a), R * 0.8 * math.sin(a), 9, a + math.pi / 2)
        n = 10                                        # the shock ring flattened on the ground, growing frame by frame
        for k in range(n):
            u = (k + 1) / n
            sx, sy = 0.4 + 1.1 * u, 0.14 + 0.26 * u
            pts = ring.split()
            out, j = [], 0
            for tok in pts:
                if tok[0].isalpha():
                    out.append(tok)
                    j = 0
                    continue
                out.append(f"{float(tok) * (sx if j % 2 == 0 else sy):.1f}")
                j += 1
            d = _shift(" ".join(out), cx, by)
            a = int(0x30 + 0xCF * u ** 1.3)
            for tags in (f"\\bord5\\blur6\\1a&HFF&\\3c{bgr(c.col)}\\3a&H{max(a, 0x40):02X}&", f"\\bord0\\blur0.6\\1c{bgr(mix(c.col, WHITE, 0.6))}\\1a&H{a:02X}&"):
                L.fx.append(ev(3, T + k * 0.055, T + (k + 1) * 0.055, 'FX', nm, f"\\an7\\pos(0,0)\\shad0{tags}{cl}\\p1", d + "{\\p0}"))
    _late(L, late)


NGNL2_VERBS = {'方块': V_blocks, '術式': V_circle, '棋': V_piece}
