"""kfx kaleidoscope view (朝焼けのスターマイン v3.3, 2026-11-28; generic, no song text inside).

用户 03:15: "从 '万花镜' 这几个词开始生成一个万花筒视角, 然后往外扩散"; 03:19: "有一个透视的那种 3D, 效果会不会更好一点?
不用铺满整个画面, 在门禁位置范围内就可以了. 但是你要扩散到右边的那些歌词里面去啊, 这才有意思."

    万花镜视    (03:29 用户: 不对称, 从望远镜一端看向另一端) an eyepiece at the span's left edge, a cone of mirror
               facets whose size grows with the distance (perspective, as if looking down the tube), each
               facet coloured from eight vivid colours of the MV frame, mirrored about the axis, and every 0.2 s
               each facet takes its neighbour's colour so the pattern turns and changes like a kaleidoscope
               being rotated (03:43 用户: 要有万花筒旋转变换的效果). The whole tube opens from the eyepiece outward in
               0.5 s, faint (04:00: it could not be seen before the singing reached it); a facet comes up bright
               when the lyric above it is sung, so the light runs into the rest of the line. The whole view slowly zooms (100 -> 116 %) as if
               the tube turns toward you, stays inside the lyric band (kfx_check K2), and fades before the
               line leaves; clearest at the centre, more see-through toward the rim.
"""
import colorsys, math, os, subprocess
from kfx_core import bgr, mix, ev, WHITE
from kfx_verbs_pop import _real, _late
from kfx_verbs_gensokyo import _clip

W, H = 384, 216


def _frame(proj, t):
    try:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', os.path.join(proj, 'base.mp4'), '-frames:v', '1',
                              '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return raw if len(raw) == W * H * 3 else None


def _px(raw, x, y):
    x = min(W - 1, max(0, int(x * W / 1920)))
    y = min(H - 1, max(0, int(y * H / 1080)))
    i = (y * W + x) * 3
    return raw[i], raw[i + 1], raw[i + 2]


def _vivid(col, th):
    hh, ss, vv = colorsys.rgb_to_hsv(*(v / 255 for v in col))
    hh = (hh + 0.08 * math.sin(th * 12)) % 1.0
    return tuple(int(v * 255) for v in colorsys.hsv_to_rgb(hh, min(1, ss * 1.9 + 0.15), max(0.78, vv)))


# Agent Notes: 朝焼けのスターマイン kfx v3.2 (万花镜视: MV 画面的万花筒视角从词里展开)
# .agents/notes/implemented/feature/2026-11-28-kfx-starmine-v32.md
def V_kaleiview(c):
    L, cl = c.line, _clip(c)
    sp = _real(c.span)
    al = _real(L.glyphs)
    if not sp or not c.P.get('proj'):
        return
    t0, t1 = sp[0].a, min(g.t_out for g in al) - 0.1
    cx, cy = (sp[0].x + sp[-1].x) / 2, sp[0].y
    raw = _frame(c.P['proj'], t0)
    if raw is None or t1 - t0 < 0.8:
        return
    b = c.P.get('box') or (0, 700, 1920, 1080)
    xr = max(g.x for g in al) + 140
    rmax = max(xr - cx, cx - b[0] - 24)
    later = sorted([g for g in al if g.x > cx], key=lambda g: g.x)

    def lit(x):                                  # when a facet at x lights: at once left of centre, with the singing right of it
        if x <= cx + 30:
            return t0 + 0.6 * max(0.0, (cx - x)) / max(1.0, cx - b[0])
        g = next((g for g in later if g.x + g.size * 0.5 >= x), None)
        return (g.a if g else (later[-1].a + 0.2 if later else t0 + 0.6))

    facets = {}
    ax = sp[0].x - sp[0].size * 0.6              # the entrance: the eyepiece at the span's left edge
    half = max(60.0, min(cy - b[1] - 34, b[3] - 14 - cy))
    reach = max(200.0, xr - ax)
    phi = math.atan2(half, reach)
    nseg = 10
    pal = []                                     # eight colours of the picture, made vivid
    for k in range(8):
        pal.append(tuple(v // 16 * 16 + 8 for v in _vivid(_px(raw, ax + 60 + 90 * k, cy - 150 + 40 * (k % 3)), k * 0.4)))
    step = 0.2                                   # the mirrors turn: every 0.2 s each facet takes its neighbour's colour
    nst = max(1, int((t1 - t0) / step))
    d, ring = 14.0, 0
    while d < reach * 1.05:
        d2 = d * 1.13 + 5
        for i in range(nseg):
            a0 = -phi + 2 * phi * i / nseg
            a1 = -phi + 2 * phi * (i + 1) / nseg
            mx = ax + (d + d2) / 2 * math.cos((a0 + a1) / 2)
            f = min(i, nseg - 1 - i)             # mirrored about the axis
            g0 = 0.05 * (d2 - d)
            pts = [(d + g0, a0 + 0.003), (d2 - g0, a0 + 0.003), (d2 - g0, a1 - 0.003), (d + g0, a1 - 0.003)]
            poly = [(rr * math.cos(aa), rr * math.sin(aa)) for rr, aa in pts]
            tl = lit(mx)
            depth = int(min(1.0, d / reach) * 3)
            ta0 = t0 + 0.5 * d / reach            # 04:00: the whole tube opens from the eyepiece outward at once (faint) ...
            for st in range(nst):
                ts = t0 + st * step
                if ts + step <= ta0:
                    continue
                q = pal[(f + ring - st) % len(pal)]
                bright = 1 if ts >= tl - 0.01 else 0   # ... and each facet comes up bright when the lyric over it is sung
                first = ts < ta0
                facets.setdefault((round(max(ts, ta0), 2), round(ts + step, 2), q, depth, bright, first), []).append(poly)
        d, ring = d2, ring + 1

    def late():
        for (ta, tb, q, depth, bright, first), polys in facets.items():
            if ta >= t1 - 0.05:
                continue
            tb = min(tb, t1)
            al_ = (0x70 + 0x14 * depth) if bright else 0xC4
            z = 1.0 + 0.10 * (ta - t0) / max(0.1, t1 - t0)
            d = ' '.join('m ' + ' '.join((f"{x:.1f} {y:.1f}" if j != 1 else f"l {x:.1f} {y:.1f}") for j, (x, y) in enumerate(p)) for p in polys)
            fade = "\\alpha&HFF&\\t(0,150,\\alpha&H%02X&)" % al_ if first else "\\alpha&H%02X&" % al_
            if tb >= t1 - 0.01:
                fade += "\\t(%d,%d,\\alpha&HFF&)" % (max(0, int((tb - ta) * 1000) - 300), int((tb - ta) * 1000))
            L.fx.append(ev(0, ta, tb, 'FX', c.name, f"\\an7\\pos({ax:.1f},{cy:.1f})\\fscx{z * 100:.1f}\\fscy{z * 100:.1f}\\bord0\\shad0\\1c{bgr(q)}\\blur0.5{fade}{cl}\\p1", d + "{\\p0}"))
    _late(L, late)


KALEI_VERBS = {'万花镜视': V_kaleiview}
