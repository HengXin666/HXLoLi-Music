"""kfx MV-sync verbs (adrenaline!!! v3, 2026-11-29; generic, no song text inside).

用户 2026-11-29 00:10: "还是没有跟这个 MV 的画面形成配合, 起到辅助作用 ... 即便离开这个 MV 的画面, 大家还是能认为这个特效有用,
有意思, 并且对这首歌, 这个番剧的情感有增值." Each verb here takes the moment from the picture (·<秒> = the frame where the
MV does the thing) and does the same thing to the words, so it lands with the shot and still reads on its own.

    台词框[·?|·!|·♪|·♥][·<秒>]  the ED's manga speech balloon (the "Yeah!" / "?" / "♪" balloons that pop up beside
                 紗霧): a rounded balloon with a tail pointing at the span pops in right of it (biggest on the first frame,
                 settles in 3 frames, tilted 8 deg) at the line's right end, the sign inside; it nods on every beat and leaves with the line.
                 Default time: the span's first note.
    够           reaching for it (紗霧 jumping for the manuscript 正宗 holds up): on every beat from the span's first
                 note the glyphs hop one after another (left to right, 0.04 s apart) and stretch up; the glyph just sung
                 jumps highest.
    踏点         stepping stones (the Twister mat, 自分の歩幅で): a flat dot in the line's family lies under each glyph;
                 on its note the glyph steps down onto it (4 px), the dot fills and squashes flat for one frame.
    碰拳·<秒>    a fist bump (エルフ and 紗霧 bump fists): the two halves of the line lean in and meet at <秒>
                 (ease in), short impact lines fly out of the gap for 4 frames, both halves bounce back.
    白卡·<秒>[·<秒>]  the white title card ("山田エルフ先生"): from <秒> for the card's length (default 0.35 s) the
                 line's fill and edge go white with the edge in the line's deep tone, then come back.
"""
import math
from kfx_core import bgr, mix, WHITE, BLACK, ev
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip
from kfx_motif import beats_in
from kfx_verbs_fizz import Frames, fam, circ, quad, FPS

K = 0.5523


def _t(c, k, default):
    for a in c.args[k:]:
        try:
            return float(a)
        except (TypeError, ValueError):
            continue
    return default


def balloon(w, h, cx, cy, tail):
    """a rounded balloon (four bezier arcs) with a tail to the point `tail` from its lower left."""
    kx, ky = K * w, K * h
    tx, ty = tail
    bx = cx - w * 0.55
    return (f"m {cx + w:.1f} {cy:.1f} b {cx + w:.1f} {cy + ky:.1f} {cx + kx:.1f} {cy + h:.1f} {cx:.1f} {cy + h:.1f} "
            f"l {bx + w * 0.22:.1f} {cy + h * 0.93:.1f} {tx:.1f} {ty:.1f} {bx:.1f} {cy + h * 0.62:.1f} "
            f"b {cx - w:.1f} {cy + ky * 0.6:.1f} {cx - w:.1f} {cy:.1f} {cx - w:.1f} {cy:.1f} "
            f"b {cx - w:.1f} {cy - ky:.1f} {cx - kx:.1f} {cy - h:.1f} {cx:.1f} {cy - h:.1f} "
            f"b {cx + kx:.1f} {cy - h:.1f} {cx + w:.1f} {cy - ky:.1f} {cx + w:.1f} {cy:.1f} ")


def V_balloon(c):
    """台词框[·?|·!|·♪|·♥][·<秒>]: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span)]
    if not gl:
        return
    sign = next((a for a in c.args if a in ('?', '!', '♪', '♥')), '!')
    t0 = _t(c, 0, gl[0].a)
    t1 = max(g.t_out for g in gl)
    if t1 - t0 < 0.2:
        return

    def late():
        last = max(_real(L.glyphs), key=lambda g: g.x)     # at the line's end: never over a glyph
        sz = last.size
        w, h = sz * 0.55, sz * 0.46
        cx = last.x + last.w / 2 + w + 16
        cy = last.y - sz * 0.3
        tail = (last.x + last.w / 2 + 4, last.y + sz * 0.05)
        d = balloon(w, h, 0.0, 0.0, (tail[0] - cx, tail[1] - cy))   # local to the centre: \\fscx scales about \\pos
        ink, fill = mix(L.color, BLACK, 0.72), mix(L.color, WHITE, 0.88)
        dur = int((t1 - t0) * 1000)
        nod = ''
        for _, b in beats_in(c.P, t0 + 0.2, t1 - 0.2):
            m = int((b - t0) * 1000)
            nod += f"\\t({m},{m + 60},\\fscx106\\fscy106)\\t({m + 60},{m + 200},\\fscx100\\fscy100)"
        pop = f"\\fscx125\\fscy125\\t(0,33,\\fscx112\\fscy112)\\t(33,100,\\fscx100\\fscy100)"
        out = f"\\t({max(0, dur - 150)},{dur},\\alpha&HFF&)"
        base = f"\\an7\\pos({cx:.1f},{cy:.1f})\\org({cx:.1f},{cy:.1f})\\frz8\\shad0"
        L.fx.append(ev(0, t0, t1, 'FX', c.name, f"{base}\\bord4\\blur0.5\\1c{bgr(fill)}\\3c{bgr(ink)}{pop}{nod}{out}{cl}\\p1", d + "{\\p0}"))
        tc = L.color if sign != '♥' else fam(L.color, -10, 0.1)
        L.fx.append(ev(1, t0, t1, 'JP', c.name, f"\\an5\\pos({cx:.1f},{cy:.1f})\\org({cx:.1f},{cy:.1f})\\frz8\\fs{int(sz * 0.7)}"
                       f"\\bord2\\shad0\\1c{bgr(tc)}\\3c{bgr(ink)}\\blur0.4{pop}{nod}{out}{cl}", sign))
    _late(L, late)


def V_reach(c):
    """够: see the module doc."""
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.25]
    if not gl:
        return
    t1 = max(g.t_out for g in gl) - 0.25
    for _, b in beats_in(c.P, gl[0].a - 0.02, t1):
        cur = max([g for g in gl if g.a <= b + 0.05] or gl[:1], key=lambda g: g.a)
        for k, g in enumerate(gl):
            d = b + 0.04 * k
            hi = 1.0 if g is cur else 0.45
            add(g, (d, {}), (d + 0.1, dict(dy=-16 * hi, sy=0.1 * hi, sx=-0.05 * hi)), (d + 0.2, dict(dy=2 * hi, sy=-0.06 * hi)), (d + 0.3, {}))


def V_dots(c):
    """踏点: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.2]
    if not gl:
        return
    for g in gl:
        add(g, (g.a - 0.01, {}), (g.a + 0.05, dict(dy=5, sy=-0.07, sx=0.05)), (g.a + 0.2, dict(dy=2)), (g.t_out, dict(dy=2)))

    def late():
        hues = (-22, 8, 22, -8)
        y = max(g.y for g in gl) + gl[0].size * 0.56
        for k, g in enumerate(gl):
            col = fam(L.color, hues[k % 4], 0.25)
            rx, ry = g.w * 0.5, 9.0
            t0, t1 = max(g.t_in, g.a - 0.6), g.t_out
            ell = (f"m {rx:.1f} 0 b {rx:.1f} {K * ry:.1f} {K * rx:.1f} {ry:.1f} 0 {ry:.1f} "
                   f"b {-K * rx:.1f} {ry:.1f} {-rx:.1f} {K * ry:.1f} {-rx:.1f} 0 "
                   f"b {-rx:.1f} {-K * ry:.1f} {-K * rx:.1f} {-ry:.1f} 0 {-ry:.1f} "
                   f"b {K * rx:.1f} {-ry:.1f} {rx:.1f} {-K * ry:.1f} {rx:.1f} 0 ")
            org = f"\\org({g.x:.1f},{y:.1f})"
            m = int((g.a - t0) * 1000)
            dur = int((t1 - t0) * 1000)
            L.fx.append(ev(0, t0, t1, 'FX', c.name, f"\\an7\\pos({g.x:.1f},{y:.1f}){org}\\shad0\\bord1.6\\blur0.4\\1c{bgr(col)}\\3c{bgr(mix(L.color, BLACK, .6))}"
                           f"\\1a&H60&\\t({m},{m + 1},\\1a&H00&\\fscx118\\fscy60)\\t({m + 33},{m + 130},\\fscx100\\fscy100)"
                           f"\\t({max(0, dur - 150)},{dur},\\alpha&HFF&){cl}\\p1", ell + "{\\p0}"))
    _late(L, late)


def V_bump(c):
    """碰拳·<秒>: see the module doc. Acts on the whole line (its two halves), whatever span it is written on."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(L.glyphs)]
    if len(gl) < 2:
        return
    T = _t(c, 0, gl[len(gl) // 2].a)
    mid = len(gl) // 2
    gx = (gl[mid - 1].x + gl[mid - 1].w / 2 + gl[mid].x - gl[mid].w / 2) / 2
    for k, g in enumerate(gl):
        if not (g.t_in + 0.3 < T < g.t_out - 0.4):
            continue
        s = 1 if k < mid else -1
        d = 10 * (1 - abs(g.x - gx) / max(1.0, abs(gl[0].x - gx) + 1) * 0.5)
        add(g, (T - 0.35, {}), (T, dict(dx=s * d, rz=s * 4)), (T + 0.06, dict(dx=-s * 4, rz=-s * 2)), (T + 0.3, {}))

    def late():
        y = sum(g.y for g in gl) / len(gl)
        sz = gl[0].size
        ink = mix(L.color, BLACK, 0.65)
        for f in range(4):
            d = ''
            for j in range(8):
                a = 2 * math.pi * j / 8 + 0.4
                r0, r1 = sz * (0.32 + 0.12 * f), sz * (0.55 + 0.16 * f)
                p0 = (gx + r0 * math.cos(a), y + r0 * 0.7 * math.sin(a))
                p1 = (gx + r1 * math.cos(a), y + r1 * 0.7 * math.sin(a))
                nx, ny = -math.sin(a) * 2.2, math.cos(a) * 2.2
                d += quad([(p0[0] + nx, p0[1] + ny), (p1[0], p1[1]), (p0[0] - nx, p0[1] - ny)])
            L.fx.append(ev(2, T + f / 30, T + (f + 1) / 30, 'FX', c.name, f"\\an7\\pos(0,0)\\shad0\\bord1\\blur0.4\\1c{bgr(mix(L.color, WHITE, .7))}"
                           f"\\3c{bgr(ink)}\\alpha&H{0x00 + 0x38 * f:02X}&{cl}\\p1", d + "{\\p0}"))
    _late(L, late)


def V_card(c):
    """白卡·<秒>[·<秒>]: see the module doc."""
    from kfx_verbs_mvact import _ink
    import kfx_glyphart as A
    L, cl = c.line, _clip(c)
    T = _t(c, 0, None)
    if T is None:
        return
    dur = float(c.args[1]) if len(c.args) > 1 else 0.35
    gl = [g for g in _real(c.span) if g.t_in < T < g.t_out - 0.1]
    for g in gl:
        add(g, (T - 0.001, {}), (T + 0.03, dict(sx=0.06, sy=0.06)), (T + dur, dict(sx=0.03, sy=0.03)), (T + dur + 0.12, {}))

    def late():
        deep = mix(L.color, BLACK, 0.55)
        for g in gl:
            polys = _ink(g, c.P)
            if polys:
                A.follow(L.fx, c.name, 6, g, T, min(T + dur, g.t_out), polys, f"\\bord3\\blur0.4\\1c&HFFFFFF&\\3c{bgr(deep)}{cl}")
    _late(L, late)


MVSYNC_VERBS = {'台词框': V_balloon, '够': V_reach, '踏点': V_dots, '碰拳': V_bump, '白卡': V_card}
