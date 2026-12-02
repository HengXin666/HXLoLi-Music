"""kfx 出场 括 and 交叠 整行: the show's 『　』 opens and closes each line, as on the 十の盟約 card."""
from kfx_core import kf, ev, bgr

MAG = (232, 21, 125)
PALE = (255, 232, 246)
OPEN = 0.12                   # the shortest opening / closing sweep across a line


def _real(L):
    return sorted((g for g in L.glyphs if g.kind != 'space'), key=lambda g: g.x)


def _hit(g, h):
    return abs(h.x - g.x) < (h.w + g.w) / 2 + 12


# Agent Notes: 交叠 整行 = 新句整行提前进场, 只等撞位且没唱完的旧字; 出场 括 = 『』开合. 默认关
# .agents/notes/implemented/feature/2026-12-02-kfx-bracket-handover.md
def handover(lines, P, m=0.1, ex=0.1):
    """交叠 <s> 整行: the new line comes in whole `overlap` s before its first note; only a glyph standing on an old
    glyph still being sung waits for it to go (sung + m s). Old glyphs leave left to right, new ones come in left to
    right, so the old line is pushed out by the new one rather than the new one building up glyph by glyph."""
    lead = P['overlap']
    for A, B in zip(lines, lines[1:]):
        ga, gb = _real(A), _real(B)
        if not ga or not gb:
            continue
        fa = min(h.a for h in gb)
        tin = fa - lead
        last = 0.0
        for g in ga:                                  # the old line yields as one, a glyph never before it is sung
            d = g.t_end - g.t_out
            g.t_out = max(min(g.t_out, tin - ex), g.b + m, last)
            last = g.t_out
            g.t_end = g.t_out + (d if g.t_out + d <= tin else ex)
        last, x0, x1 = 0.0, gb[0].x, max(gb[-1].x, gb[0].x + 1)
        for h in gb:
            old = [g.t_end for g in ga if _hit(g, h)]
            t = max([tin + OPEN * (h.x - x0) / (x1 - x0), last] + old)
            h.t_in = min(t, h.a - 0.1) if not old else t
            last = h.t_in
        A.t_out = min(g.t_out for g in ga)
        A.t_end = max(g.t_end for g in ga)
        B.t_in = min(h.t_in for h in gb)
        sw = max(B.t_in, A.cn_t[0] + 0.3 if hasattr(A, 'cn_t') else A.t_in + 0.4)
        se = min(sw, A.t_end)                         # across a gap the CN line goes with its own line
        A.cn_t = (getattr(A, 'cn_t', (A.t_in + 0.12,))[0], se - 0.15, se)
        B.cn_t = (sw, B.t_out, B.t_end)


def _rows(h, w=6):
    """『 in pixel cells, h rows tall: an outer and an inner corner stroke."""
    rows = []
    for j in range(h):
        r = ['#'] * w if j == 0 else ['#'] + ['.'] * (w - 1)
        if j == 2:
            r[2:] = ['#'] * (w - 2)
        elif j > 2:
            r[2] = '#'
        rows.append(''.join(r))
    return rows


def _path(rows, s, flip=False):
    """the bracket's cells as one drawing, its origin at the bracket's centre."""
    if flip:
        rows = [r[::-1] for r in rows[::-1]]
    h, w = len(rows), len(rows[0])
    d, q = '', s * 0.92
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '#':
                x = (i - (w - 1) / 2) * s - q / 2
                y = (j - (h - 1) / 2) * s - q / 2
                d += f"m {x:.1f} {y:.1f} l {x + q:.1f} {y:.1f} {x + q:.1f} {y + q:.1f} {x:.1f} {y + q:.1f} "
    return d


def _ev(L, t0, t1, xa, xb, y, d, a, glow, mv=0.05):
    if t1 - t0 < 0.005:
        return
    m = int(round(min(mv, t1 - t0) * 1000))
    tags = (f"\\an7\\move({xa:.1f},{y:.1f},{xb:.1f},{y:.1f},0,{m})\\shad0\\bord{glow}\\blur{glow}"
            f"\\1c{bgr(PALE)}\\3c{bgr(MAG)}\\1a&H{a:02X}&\\3a&H{max(a, 0x30):02X}&\\p1")
    L.fx.append(ev(9, t0, t1, 'FX', f'fx:L{L.idx:02d}', tags, d + '{\\p0}'))


def _walk(L, steps, y, d, a, glow):
    """one bracket that steps along (t, x) stops, a short slide at each."""
    for (t0, xa), (t1, xb) in zip(steps, steps[1:]):
        _ev(L, t0, t1, xa, xb, y, d, a, glow)


def entrance(L, P):
    """each glyph comes on in two pixel steps at the time the hand-over gave it."""
    for g in _real(L):
        t = g.t_in
        g.tracks.append(kf((t, dict(am=-1)), (t + 0.039, dict(am=-1)), (t + 0.04, dict(am=-0.5)),
                           (t + 0.079, dict(am=-0.5)), (t + 0.08, {})))


def exit_line(L, P):
    """『 lands on the line's left end and 』 runs right just behind the glyphs coming on, so the line opens like a
    card; as the line is sung and goes, 『 walks after the glyphs going off and meets 』 at the end with one flash.
    Pushed out by the next line, the old 『 stands right against the new 』: 』『."""
    gl = _real(L)
    for g in gl:
        t0 = g.t_out
        g.tracks.append(kf((t0 - 0.001, {}), (t0, dict(am=-0.5, sx=-0.2)), (t0 + 0.039, dict(am=-0.5, sx=-0.2)),
                           (t0 + 0.04, dict(am=-1, sx=-0.4))))
        g.t_end = min(g.t_end, t0 + 0.06)
    cy0 = sum(g.y for g in gl) / len(gl)
    rub = any(g.rubies for g in gl)
    top = cy0 + P['rb_dy'] - P['rb_fs'] / 2 if rub else cy0 - P['jp_fs'] / 2
    bot = cy0 + P['jp_fs'] / 2
    s = P['jp_fs'] / 16
    h = max(8, round((bot - top) / s) + 2)
    cy = (top + bot) / 2
    dl, dr = _path(_rows(h), s), _path(_rows(h), s, flip=True)
    gap = 4 * s
    left = [g.x - g.w / 2 - gap for g in gl]
    right = [g.x + g.w / 2 + gap for g in gl]
    t_on, t_off = gl[0].t_in, gl[-1].t_out + 0.04
    hold = max(t_on + 0.1, gl[0].t_out)
    _ev(L, t_on, hold, left[0], left[0], cy, dl, 0, 5)
    st = [(t_on, left[0] + 2 * gap)] + [(g.t_in, right[k]) for k, g in enumerate(gl)] + [(t_off, right[-1])]
    _walk(L, sorted(st), cy, dr, 0, 5)
    st = [(hold, left[0])] + [(g.t_out + 0.04, left[k + 1]) for k, g in enumerate(gl[:-1])] + [(t_off, right[-1] - 2 * gap)]
    _walk(L, st, cy, dl, 0x20, 5)
    _ev(L, t_off, t_off + 0.08, right[-1] - 2 * gap, right[-1] - 2 * gap, cy, dl, 0, 10)
    _ev(L, t_off, t_off + 0.08, right[-1], right[-1], cy, dr, 0, 10)
    c0, c1, c2 = getattr(L, 'cn_t', (L.t_in + 0.12, L.t_out, L.t_end))
    if c2 > t_off + 0.08:                                   # the CN line goes with the brackets' flash
        L.cn_t = (c0, max(c0 + 0.1, min(c1, t_off - 0.15)), t_off + 0.08)
