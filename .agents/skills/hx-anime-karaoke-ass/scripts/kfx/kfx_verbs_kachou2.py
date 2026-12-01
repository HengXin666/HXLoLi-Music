"""kfx verbs: 華鳥風月 v4 (2026-11-29). Song-agnostic, default off; times come from the design (the MV's own frames,
read in dev/东方/華鳥風月/mv_analysis.md). Everything is done by the glyphs themselves (an outfit, light on the ink,
a frame that is the shot's own device) except 金棒, the song's one closing object.

    卡·<秒>:<色>[:芯]...  the MV's 華鳥風月 cards (1:15.5 2:49 4:07.5 5:19.5): each card is one character with one flower;
                       the k-th argument dresses the k-th glyph of the span at that frame, in one frame (no flash, a small
                       pop). <色> is #RRGGBB or 黑金 (是/非 shoulder plate: black ground, gold edge). :芯 = the flower's
                       colour also lights up inside the strokes (a blurred copy of the ink on the fill, 0.4 s).
    刻纹[·<#色>]          the 悔悟の棒 shown with its diamond lattice (1:00-1:08): on the note a fine diamond lattice is cut
                       into the ink (every 6 px), lit left to right across the span like reading a ruler.
    灯晕·<秒>[·<#色>]      the lantern of the 八ツ目鰻 stall (3:31.5 小町 holds 映姫): from <秒> the lantern red spreads from
                       the span's last glyph to the whole line, one glyph every 0.07 s, and never washes out again.
    取景·<t0>·<t1>[·<秒>...] 文's viewfinder (3:50): four white corner marks around the line's JP ink, still while it is
                       sung; on each <秒> (a shutter, the MV's white flash) the inside flashes once (<= 3 a second).
    天色·<秒>:<#色>...     the long take from night to dawn (4:09-4:15): the line carries no beat at all; its outfit follows the
                       sky's colour through the keys, a step every 0.25 s.
    镜面·<秒>             浄玻璃の鏡 bursts white (5:05.5): in that frame every glyph on screen turns into the mirror (white-hot
                       core, the flame-red frame as its edge, a red halo) and settles back to the line's own look in 1.2 s.
    石面                  the row of 地蔵 (1:56; 映姫 was one): on its note each glyph turns to weathered stone, in one frame.
    金棒·<秒>             the closing picture (5:37): 悔悟の棒, gold, written all over with small black characters. At <秒> a
                       standing gold rod rises at the end of the line (pointed top, three light layers) and is written from
                       the top down with the whole song's lyrics, column by column; it stays with the picture (past the line).
"""
import math
from kfx_core import kf, ev, bgr, mix, hexrgb, WHITE, BLACK
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip
from kfx_verbs_mvact import _ink
from kfx_verbs_glyphfx import _inside

BLACKGOLD = dict(fill=(24, 20, 26), edge=(214, 170, 72), glow=(236, 190, 96), rim=(255, 238, 196), soft=True, name='黑金', bs=0.55, halo=0.7)
STONE = dict(fill=(196, 194, 184), edge=(40, 42, 36), glow=(132, 150, 110), rim=(30, 32, 28), soft=True, name='石面', bs=0.55, halo=0.7)
MIRROR = dict(fill=(255, 255, 255), edge=(200, 46, 34), glow=(255, 108, 84), rim=(64, 8, 10), name='镜面', bs=0.6, halo=0.8)
LANTERN = (226, 64, 52)
GOLD = dict(deep=(150, 104, 30), mid=(214, 168, 70), lite=(252, 226, 150), ink=(36, 22, 8))


def look(col, name='卡'):
    # v4.1 thin halo; v4.3 字体配色模板 (shared/text-legibility.md, 用户 16:51 "有些字根本就看不清楚"): the fill is the
    # line hue lifted to >= 5:1 on a dark edge of the same hue; the glow ring is that dark edge too (a same-hue glow blurs the
    # letter edge instead of sharpening it)
    import kfx_legible
    p = kfx_legible.palette(col)
    return dict(fill=p['sung'], edge=p['edge'], glow=p['edge'], rim=p['ink'], soft=True, name=name, bs=0.55, halo=0.7)


def blend(a, b, u):
    """an outfit between two (colours only), for steps that settle or follow the sky."""
    return dict(a, **{k: mix(a[k], b[k], u) for k in ('fill', 'edge', 'glow', 'rim')}, soft=True)


def _add_look(g, t, lk):
    g.looks = sorted(list(getattr(g, 'looks', None) or []) + [(round(t, 2), lk)], key=lambda x: x[0])


def _pop(g, t, k=0.12):
    g.tracks.append(kf((t, dict(sx=k, sy=k, dy=-3)), (t + 0.08, dict(sx=0.04, sy=0.04)), (t + 0.2, {})))


# Agent Notes: 華鳥風月 kfx v4 (MV 的卡片 灯笼 取景框 天色 镜 金棒)
# .agents/notes/implemented/feature/2026-11-29-kfx-kachou-v4.md
def V_card(c):
    """卡·<秒>:<色>[:芯]...: see the module doc."""
    gl = _real(c.span)
    for g, a in zip(gl, c.args):
        part = a.split(':')
        t = float(part[0])
        lk = BLACKGOLD if part[1] == '黑金' else look(hexrgb(part[1]))
        _add_look(g, t, lk)
        _pop(g, t)
        if len(part) > 2 and part[2] == '芯':
            col = lk['glow']

            def late(g=g, t=t, col=col):
                polys = _ink(g, c.P)
                t1 = g.t_out
                if polys and t1 - t > 0.3:
                    A.follow(c.line.fx, c.name, 6, g, t, t1, polys, f"\\bord0\\1c{bgr(mix(col, WHITE, .15))}\\blur2.6{clip(c)}",
                             lambda s0, s1: ramp([(t, 255), (t + 0.12, 0x30), (t + 0.5, 0x78)], s0, s1, '1a'))
            _late(c.line, late)


def V_lattice(c):
    """刻纹[·<#色>]: see the module doc."""
    a = c.arg(0)
    col = hexrgb(a) if a and a.startswith('#') else (120, 84, 22)
    gl = _real(c.span)
    if not gl:
        return
    x0, x1 = min(g.x for g in gl), max(g.x for g in gl)

    def late():
        for g in gl:
            polys = _ink(g, c.P, tol=0.4)
            if not polys:
                continue
            xs = [x for p in polys for x, _ in p]
            ys = [y for p in polys for _, y in p]
            r, s, dm = 2.3, 8.0, []                     # v4.1: 1.5/6 read as specks at 1:1
            R = max(max(xs) - min(xs), max(ys) - min(ys))
            for i in range(-int(R / s) - 2, int(R / s) + 3):
                for j in range(-int(R / s) - 2, int(R / s) + 3):
                    x, y = (i - j) * s * 0.7071, (i + j) * s * 0.7071       # the lattice turned 45 degrees: diamonds
                    if min(xs) < x < max(xs) and min(ys) < y < max(ys) and _inside(x, y, polys):
                        dm.append([(x, y - r), (x + r, y), (x, y + r), (x - r, y)])
            t0 = max(g.a, g.t_in + 0.1) + 0.25 * (g.x - x0) / max(1.0, x1 - x0)
            if not dm or g.t_out - t0 < 0.2:
                continue
            A.follow(c.line.fx, c.name, 6, g, t0, g.t_out, dm, f"\\bord0\\1c{bgr(col)}\\blur0.35{clip(c)}",
                     lambda s0, s1, t0=t0: ramp([(t0, 255), (t0 + 0.1, 0x10), (t0 + 0.6, 0x38)], s0, s1, '1a'))
    _late(c.line, late)


def V_lantern(c):
    """灯晕·<秒>[·<#色>]: see the module doc."""
    L = c.line
    T = float(c.arg(0))
    a = c.arg(1)
    col = hexrgb(a) if a and a.startswith('#') else LANTERN
    gl = _real(L.glyphs)
    src = _real(c.span)[-1]
    i0 = gl.index(src)
    for i, g in enumerate(gl):
        t = T + 0.07 * abs(i - i0)
        if g.t_in < t < g.t_out - 0.1:
            _add_look(g, t, look(col, '灯晕'))

    def late():
        for i, g in enumerate(gl):
            t = T + 0.07 * abs(i - i0)
            polys = _ink(g, c.P)
            if polys and g.t_in < t < g.t_out - 0.3:
                A.follow(L.fx, c.name, 2, g, t, g.t_out, polys, f"\\bord7\\1c{bgr(col)}\\3c{bgr(col)}\\1a&HFF&\\blur8{clip(c)}",
                         lambda s0, s1, t=t: ramp([(t, 255), (t + 0.5, 0x88)], s0, s1, '3a'))
    _late(L, late)


def _jp_box(L, pad=18):
    gl = [g for g in _real(L.glyphs) if g.style == 'JP'] or _real(L.glyphs)
    return (min(g.x - g.w / 2 for g in gl) - pad, min(g.y - g.size * 0.62 for g in gl) - pad,
            max(g.x + g.w / 2 for g in gl) + pad, max(g.y + g.size * 0.5 for g in gl) + pad)


def V_finder(c):
    """取景·<t0>·<t1>[·<秒>...]: see the module doc."""
    L = c.line
    nums = [float(a) for a in c.args]
    t0, t1, shots = nums[0], nums[1], nums[2:]
    t0, t1 = max(t0, L.t_in), min(t1, L.t_out)
    if t1 - t0 < 0.3:
        return
    nm = c.name

    def late():
        x0, y0, x1, y1 = _jp_box(L)
        arm, th = 34, 3.0
        cs = []
        for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            cs.append([(x, y), (x + sx * arm, y), (x + sx * arm, y + sy * th), (x + sx * th, y + sy * th),
                       (x + sx * th, y + sy * arm), (x, y + sy * arm)])
        d = ''.join(poly_d(p) for p in cs)
        fade = f"\\fad(120,160)"
        L.fx.append(ev(7, t0, t1, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord1.2\\1c{bgr(WHITE)}\\3c{bgr((20, 20, 24))}\\3a&H60&\\blur0.4{fade}{clip(c)}\\p1",
                       d + "{\\p0}"))
        last = -9.0
        for s in sorted(shots):
            if not (t0 + 0.1 < s < t1 - 0.15) or s - last < 0.34:          # K6: at most three flashes in any second
                continue
            last = s
            rect = poly_d([(x0 + th, y0 + th), (x1 - th, y0 + th), (x1 - th, y1 - th), (x0 + th, y1 - th)])
            L.fx.append(ev(1, s, s + 0.22, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\1c{bgr(WHITE)}\\1a&H70&"
                           f"\\t(30,220,\\1a&HFF&){clip(c)}\\p1", rect + "{\\p0}"))
            L.fx.append(ev(8, s, s + 0.3, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord3\\1c{bgr(WHITE)}\\3c{bgr(WHITE)}\\blur3\\3a&H40&"
                           f"\\t(0,300,\\3a&HFF&\\1a&HFF&){clip(c)}\\p1", d + "{\\p0}"))
    _late(L, late)


def V_sky(c):
    """天色·<秒>:<#色>...: see the module doc."""
    keys = sorted((float(a.split(':')[0]), look(hexrgb(a.split(':')[1]), '天色')) for a in c.args)
    L = c.line
    t = keys[0][0]
    steps = []
    while t <= keys[-1][0] + 1e-6:
        for (ta, la), (tb, lb) in zip(keys, keys[1:]):
            if ta - 1e-6 <= t <= tb + 1e-6:
                steps.append((t, blend(la, lb, (t - ta) / max(1e-6, tb - ta))))
                break
        t = round(t + 0.25, 2)
    for g in _real(L.glyphs):
        for t, lk in steps:
            if g.t_in < t < g.t_out - 0.05:
                _add_look(g, t, lk)


def V_mirror(c):
    """镜面·<秒>: see the module doc."""
    L = c.line
    T = float(c.arg(0))
    base = look(L.color, '行')
    for g in _real(L.glyphs):
        if not (g.t_in < T < g.t_out - 0.3):
            continue
        _add_look(g, T, MIRROR)
        for k in range(1, 7):
            _add_look(g, T + 0.2 * k, blend(dict(MIRROR, soft=True), base, k / 6))
        _pop(g, T, 0.08)

    def late():
        for g in _real(L.glyphs):
            polys = _ink(g, c.P)
            if not polys or not (g.t_in < T < g.t_out - 0.3):
                continue
            A.follow(L.fx, c.name, 2, g, T, min(g.t_out, T + 1.2), polys,
                     f"\\bord10\\1c{bgr(MIRROR['glow'])}\\3c{bgr(MIRROR['glow'])}\\1a&HFF&\\blur10{clip(c)}",
                     lambda s0, s1: ramp([(T, 0x30), (T + 1.2, 255)], s0, s1, '3a'))
            A.follow(L.fx, c.name, 9, g, T, min(g.t_out, T + 0.6), polys,
                     f"\\bord2\\1c{bgr(WHITE)}\\3c{bgr(WHITE)}\\blur1.5{clip(c)}",
                     lambda s0, s1: ramp([(T, 0x10), (T + 0.6, 255)], s0, s1, '1a') + ramp([(T, 0x20), (T + 0.6, 255)], s0, s1, '3a'))
    _late(L, late)


def V_stone(c):
    """石面: see the module doc."""
    for g in _real(c.span):
        t = max(g.a, g.t_in + 0.05)
        _add_look(g, t, STONE)
        g.tracks.append(kf((t, {}), (t + 0.04, dict(dy=2)), (t + 0.16, {})))


def _lyrics(P):
    import os
    p = os.path.join(P.get('proj', ''), 'lyrics.txt')
    out = []
    if os.path.exists(p):
        import re
        for ln in open(p, encoding='utf-8'):
            if ln.startswith('#') or '|' not in ln:
                continue
            jp = ln.split(' | ')[1]                         # ' | ' parts; a bare '|' is inside a ruby [漢|かな]
            out.append(re.sub(r'\[([^|\]]+)\|[^\]]*\]', r'\1', jp).replace(' ', ''))
    return ''.join(out)


def V_rod(c):
    """金棒·<秒>: see the module doc."""
    L, P = c.line, c.P
    T = float(c.arg(0))
    nm = c.name

    def late():
        b = P.get('box')
        x0, y0, x1, y1 = _jp_box(L, 0)
        cx = min(x1 + 70, b[2] - 60) if b else x1 + 70
        top, bot = y0 - 28, L.cn_y + 34                # inside the lyric box kfx_check K2 measures (JP ink top to CN row)
        wd = 64
        tip = top + 40
        body = [(cx, top), (cx + wd / 2, tip), (cx + wd / 2, bot), (cx - wd / 2, bot), (cx - wd / 2, tip)]
        t1 = T + 7.0
        mk = lambda lay, tags, pts: ev(lay, T, t1, 'FX', nm, f"\\an7\\pos(0,0)\\shad0{tags}\\fad(350,600){clip(c)}\\p1", poly_d(pts) + "{\\p0}")
        out = [mk(1, f"\\bord6\\1c{bgr(GOLD['mid'])}\\3c{bgr(GOLD['mid'])}\\3a&HB0&\\blur7\\1a&HFF&", body),
               mk(2, f"\\bord1.5\\1c{bgr(GOLD['mid'])}\\3c{bgr(GOLD['deep'])}\\blur0.4", body),
               mk(3, f"\\bord0\\1c{bgr(GOLD['lite'])}\\1a&H50&\\blur1.2",
                  [(cx - wd / 2 + 4, tip + 4), (cx - wd / 2 + 11, tip + 4), (cx - wd / 2 + 11, bot - 6), (cx - wd / 2 + 4, bot - 6)])]
        # the writing: the whole song, top down, column by column from the right (as it is read)
        text = _lyrics(P)
        fs, gap = 13.0, 13.8
        cols = [cx + 19, cx + 4, cx - 11]
        name = P['fonts']['JP'][0] if 'fonts' in P else 'ShipporiMinchoB1-Bold.ttf'
        import os
        path = os.path.join(P.get('fontdir', A.FONTS), name)
        k, n_rows = 0, int((bot - tip - 16) / gap)
        tw = T + 0.5
        for ci, x in enumerate(cols):
            for r in range(n_rows):
                if k >= len(text):
                    break
                ch = text[k]
                k += 1
                cs = A._outline(path, ch, fs)
                if not cs:
                    continue
                y = tip + 12 + r * gap
                polys = [[(px + x, py + y) for px, py in p] for cp in cs for p in cp.polys()]
                ton = tw + 0.012 * (ci * n_rows + r)
                out.append(ev(4, ton, t1, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\1c{bgr(GOLD['ink'])}\\blur0.25"
                              f"\\fad(60,600){clip(c)}\\p1", ''.join(poly_d(p) for p in polys) + "{\\p0}"))
        for e in out:
            e['_free'] = True
            L.fx.append(e)
    _late(L, late)


KACHOU2_VERBS = {'卡': V_card, '刻纹': V_lattice, '灯晕': V_lantern, '取景': V_finder, '天色': V_sky, '镜面': V_mirror,
                 '石面': V_stone, '金棒': V_rod}
