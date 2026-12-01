"""kfx verbs: 華鳥風月 v5 (2026-11-29), the 映姫 entrance at 0:52-1:01 read frame by frame at 12 fps
(dev/东方/華鳥風月/review/f55, plan.v5.md). Song-agnostic, default off; every time comes from the design.
(棒身, not 悔悟棒: that name is kfx_verbs_eiki's v3 swing.)

    雷劈·<秒>            the blue-white lightning (0:51.92-0:52.08): the line is not on screen before <秒>; on it one jagged
                       bolt cuts down through the lyric box (one flash, K6) and the glyphs appear out of the cut, outward
                       from it in 0.2 s, in a cold lightning outfit.
    金镜·<t0>·<t1>        浄玻璃の鏡 (0:52.42-0:53.08, gold plates sliding on black): from t0 the glyphs are dressed as gold
                       mirror and two light plates slide across their ink (clipped to the strokes), lower left to upper
                       right, as the MV's plates do, frame by frame until t1.
    花爆·<秒>            the gold petals bursting out of the white (0:53.33): petals leave the outline of each glyph of the
                       span, outward and falling, gone in 1.4 s (no copies of the glyph; petals only).
    棒身·<秒>[·冷·<秒>]    the rod shown (0:53.5): at <秒> (the white flash) the line turns to warm gold; each glyph, when it
                       is sung, turns into the rod itself (white-hot core, a deep vermilion edge, a vermilion heat ring);
                       the heat swells from inside on every beat; from 冷 the line cools to deep gold.
    菊轮                 the white chrysanthemum behind 映姫 (0:53.5-0:59.9): fine rays inside the span's strokes, from the
                       glyph centre outward, brightening from the centre on every beat while the note is held.
    艺字[·金][·大][·<秒>...] the MV's card lettering (calligraphy): the span is drawn in a brush face (default
                       YujiBoku-Regular.ttf), ·大 a size up; it is not there before it is written: at its time (the k-th
                       <秒> for the k-th glyph, else when it enters) a brush writes it left to right in 0.38 s with a gold
                       light at the tip and a few drops flung off the end. ·金 = once sung, its lower half glows gold.
    花图·<png>·<t0>[·<t1>]·<dx>·<dy>[·暗]  a painted picture (\\1img, the project's art/; only the HXLoLi libass draws it,
                       check it with render_octopus) centred on the span (+dx, dy), rising in from t0, gone at t1
                       (default: the line leaves); ·暗 = it steps back to 45 % after 1.2 s so the words lead.
    演·<花|鸟|风|月>·<秒>  each card glyph acts out its own meaning in its beat, then leaves (shared/art-lettering.md):
                       花 a peony bud opens into the full flower above the glyph and drops petals on it; 鸟 a bird flaps
                       across the line from right to left, the glyph hops as it brushes past; 风 a gust sweeps left to
                       right through the glyph and tilts it; 月 the full moon rises behind it, its halo breathing on the
                       beats. Pictures from the project's art/ (b_*.png); \\1img, check with render_octopus.
    字距·<px>             shift the span by px for its whole life (room for a card word that acts).
"""
import math
from kfx_core import kf, ev, bgr, mix, hexrgb, WHITE
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip
from kfx_verbs_mvact import _ink
from kfx_verbs_kachou2 import _add_look, _pop, blend

# layers: the glyphs draw on 1-4 and 21-24, so light that sits on the ink goes on 25-28
# outfits: light fill inside a dark edge (shared/text-legibility.md); colours measured on the MV frames (review/f55)
BOLT = dict(fill=(242, 247, 255), edge=(16, 28, 64), glow=(16, 28, 64), rim=(8, 12, 30), soft=True, name='雷', bs=0.55, halo=0.7)
MIRROR_GOLD = dict(fill=(206, 170, 92), edge=(40, 28, 6), glow=(40, 28, 6), rim=(14, 10, 2), soft=True, name='金镜', bs=0.55, halo=0.7)
WARM_GOLD = dict(fill=(255, 238, 176), edge=(74, 48, 8), glow=(74, 48, 8), rim=(24, 16, 4), soft=True, name='金', bs=0.55, halo=0.7)
ROD = dict(fill=(255, 232, 180), edge=(110, 26, 8), glow=(200, 62, 26), rim=(42, 8, 4), soft=True, name='悔悟棒', bs=0.55, halo=0.8)
DEEP_GOLD = dict(fill=(240, 206, 128), edge=(56, 34, 6), glow=(56, 34, 6), rim=(20, 12, 2), soft=True, name='深金', bs=0.55, halo=0.7)
BOLT_CORE, BOLT_GLOW = (236, 246, 255), (126, 184, 255)
PLATE = (255, 252, 238)
PETAL, PETAL_EDGE = (241, 205, 72), (120, 86, 14)
HEAT, CORE = (240, 85, 45), (255, 248, 232)
RAY = (214, 72, 30)              # the chrysanthemum's rays as vermilion lines in the white-hot stroke


def _beats(c, t0, t1):
    return [b for b in (c.P.get('beats') or []) if t0 <= b < t1]


def _hash(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h


# Agent Notes: 華鳥風月 kfx v5 (映姫 登场 雷 镜 花 悔悟棒 菊)
# .agents/notes/implemented/feature/2026-11-29-kfx-kachou-v5.md
def V_bolt(c):
    """雷劈·<秒>: see the module doc."""
    L = c.line
    T = float(c.arg(0))
    gl = _real(L.glyphs)
    if not gl or T >= L.s:
        return
    xs = [g.x for g in gl]
    bx = min(xs) + 0.62 * (max(xs) - min(xs))           # the MV's second strike, right of centre
    span = max(1.0, max(abs(x - bx) for x in xs))
    L.t_in = min(L.t_in, T)
    for g in L.glyphs:
        t = T + 0.2 * abs(g.x - bx) / span
        old = g.t_in
        g.t_in = t
        g.tracks[:] = [tr for k, tr in enumerate(g.tracks) if not (k == 0 and tr.times() and abs(tr.times()[0] - old) < 1e-3)]
        g.tracks.insert(0, kf((t - 0.001, dict(am=-1)), (t, dict(sy=0.1, dy=-4)), (t + 0.16, {})))
        _add_look(g, t, BOLT)
    nm, cl = c.name, clip(c)

    def late():
        y0 = min(g.y - g.size * 0.75 for g in gl) - 30
        y1 = max(g.y + g.size * 0.6 for g in gl) + 30
        rnd = _hash(f'bolt{L.idx}')
        pts, y, x = [], y0, bx
        while y < y1:
            pts.append((x, y))
            rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
            y += 14 + rnd % 12
            x = bx + ((rnd >> 8) % 37 - 18)
        pts.append((x, y1))
        w = 2.6
        poly = [(px - w * (1 - i / len(pts)) - 0.6, py) for i, (px, py) in enumerate(pts)] + \
               [(px + w * (1 - i / len(pts)) + 0.6, py) for i, (px, py) in reversed(list(enumerate(pts)))]
        d = poly_d(poly) + "{\\p0}"
        L.fx.append(ev(27, T - 0.04, T + 0.2, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord6\\1c{bgr(BOLT_CORE)}\\3c{bgr(BOLT_GLOW)}"
                       f"\\3a&H50&\\blur5\\t(80,240,\\1a&HFF&\\3a&HFF&){cl}\\p1", d))
        L.fx.append(ev(28, T - 0.04, T + 0.16, 'FX', nm, f"\\an7\\pos(0,0)\\shad0\\bord0\\1c{bgr(WHITE)}\\blur0.6"
                       f"\\t(60,200,\\1a&HFF&){cl}\\p1", d))
    _late(L, late)


def V_mirrorgold(c):
    """金镜·<t0>·<t1>: see the module doc."""
    L = c.line
    t0, t1 = float(c.arg(0)), float(c.arg(1))
    gl = [g for g in _real(L.glyphs) if g.t_in < t1]
    for g in gl:
        _add_look(g, max(t0, g.t_in + 0.01), MIRROR_GOLD)
    nm = c.name

    def late():
        if not gl:
            return
        xa = min(g.x - g.w for g in gl)
        xb = max(g.x + g.w for g in gl)
        ya = min(g.y - g.size for g in gl)
        yb = max(g.y + g.size for g in gl)
        H = yb - ya
        sl = 0.75                                         # plates lean: lower left to upper right
        n = max(1, int(round((t1 - t0) * 24)))
        for g in gl:
            polys = _ink(g, c.P, tol=0.4)
            if not polys:
                continue
            for f in range(n):
                s0 = t0 + f / 24
                s1 = s0 + 1 / 24
                if s0 < g.t_in:
                    continue
                u = f / max(1, n - 1)
                v = A.total(g.tracks, s0)
                ox, oy = g.x + v['dx'], g.y + v['dy']
                bands = []
                for k, (wd, lag) in enumerate(((46, 0.0), (22, 0.35))):
                    cx = xa - 120 + (xb - xa + 240) * ((u - lag) % 1.0)
                    q = [(cx - wd / 2 + sl * H / 2, ya), (cx + wd / 2 + sl * H / 2, ya), (cx + wd / 2 - sl * H / 2, yb), (cx - wd / 2 - sl * H / 2, yb)]
                    bands.append([(x - ox, y - oy) for x, y in q])
                # the plate's light is the ink inside the band: draw the ink, clip to the band (screen space)
                for b in bands:
                    vc = 'm ' + ' l '.join(f"{x + ox:.1f} {y + oy:.1f}" for x, y in b)
                    A.follow(L.fx, nm, 25, g, s0, s1, polys, f"\\bord0\\1c{bgr(PLATE)}\\1a&H08&\\blur0.6\\clip({vc})")
    _late(L, late)


def V_petals(c):
    """花爆·<秒>: see the module doc."""
    L = c.line
    T = float(c.arg(0))
    gl = [g for g in _real(c.span) if g.t_in <= T]
    nm, cl = c.name, clip(c)

    def late():
        for gi, g in enumerate(gl):
            polys = _ink(g, c.P, tol=1.0)
            if not polys:
                continue
            ring = max(polys, key=len)
            v = A.total(g.tracks, T)
            ox, oy = g.x + v['dx'], g.y + v['dy']
            rnd = _hash(f"{L.idx}:{gi}:{g.ch}")
            for k in range(7):
                rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
                px, py = ring[(rnd >> 4) % len(ring)]
                ang = math.atan2(py, px if abs(px) > 0.1 else 0.1)
                dist = 34 + (rnd >> 12) % 30
                ex, ey = ox + px + math.cos(ang) * dist, oy + py + math.sin(ang) * dist * 0.6 + 34
                life = 1.1 + ((rnd >> 18) % 5) * 0.08
                rot = (rnd >> 20) % 180
                a, b = 7.5, 2.6
                pet = [(a * math.cos(t * math.pi / 6), b * math.sin(t * math.pi / 6)) for t in range(12)]
                d = poly_d(pet) + "{\\p0}"
                L.fx.append(ev(7, T, T + life, 'FX', nm, f"\\an7\\move({ox + px:.1f},{oy + py:.1f},{ex:.1f},{ey:.1f},0,{int(life * 1000)})"
                               f"\\frz{rot}\\shad0\\bord0.6\\1c{bgr(PETAL)}\\3c{bgr(PETAL_EDGE)}\\blur0.4"
                               f"\\fad(40,{int(life * 600)}){cl}\\p1", d))
    _late(L, late)


def V_rod(c):
    """棒身·<秒>[·冷·<秒>]: see the module doc."""
    L = c.line
    T = float(c.arg(0))
    cool = None
    if len(c.args) >= 3 and c.args[1] == '冷':
        cool = float(c.args[2])
    gl = _real(L.glyphs)
    for g in gl:
        if g.t_in < T < g.t_out:
            _add_look(g, T, WARM_GOLD)
        ta = max(g.a, T + 0.01)
        if ta < g.t_out - 0.1:
            _add_look(g, ta, ROD)
            _pop(g, ta, 0.06)
        if cool and cool < g.t_out:
            for k in range(6):
                tk = max(ta + 0.05, cool) + 0.2 * k
                if tk < g.t_out:
                    _add_look(g, tk, blend(ROD, DEEP_GOLD, (k + 1) / 6))
    nm, cl = c.name, clip(c)
    t_show = min(g.a for g in gl) if gl else T       # the rod comes out on the first sung note (0:53.5)
    x0, x1 = (min(g.x for g in gl), max(g.x for g in gl)) if gl else (0, 1)

    def late():
        for g in gl:                                  # the rod's heat runs along the whole line once, left to right
            ts = t_show + 0.3 * (g.x - x0) / max(1.0, x1 - x0)
            polys = _ink(g, c.P)
            if polys and g.t_in < ts < g.t_out - 0.5:
                A.follow(L.fx, nm, 2, g, ts, ts + 0.5, polys, f"\\bord11\\1c{bgr(HEAT)}\\3c{bgr(HEAT)}\\1a&HFF&\\blur12{cl}",
                         lambda s0, s1, ts=ts: ramp([(ts, 0x18), (ts + 0.5, 0xFF)], s0, s1, '3a'))
        for g in gl:
            ta = max(g.a, T + 0.01)
            t1 = min(g.t_out, cool + 1.2) if cool else g.t_out
            if t1 - ta < 0.2:
                continue
            polys = _ink(g, c.P)
            if not polys:
                continue
            bts = _beats(c, ta + 0.15, t1 - 0.1)
            keys = [(ta, 0x30), (ta + 0.4, 0x78)]
            for b in bts:
                keys += [(b, 0x78), (b + 0.06, 0x30), (b + 0.4, 0x78)]
            keys.append((t1, 0xC0 if cool else 0x78))
            keys = sorted(keys)
            A.follow(L.fx, nm, 2, g, ta, t1, polys, f"\\bord8\\1c{bgr(HEAT)}\\3c{bgr(HEAT)}\\1a&HFF&\\blur9{cl}",
                     lambda s0, s1, keys=keys: ramp(keys, s0, s1, '3a'))
            ck = [(ta, 0x40), (ta + 0.35, 0xA8)]
            for b in bts:
                ck += [(b, 0xA8), (b + 0.05, 0x50), (b + 0.35, 0xA8)]
            ck.append((t1, 0xFF if cool else 0xA8))
            ck = sorted(ck)
            A.follow(L.fx, nm, 25, g, ta, t1, polys, f"\\bord0\\1c{bgr(CORE)}\\blur2.2{cl}",
                     lambda s0, s1, ck=ck: ramp(ck, s0, s1, '1a'))
            for b in bts:
                g.tracks.append(kf((b - 0.001, {}), (b + 0.05, dict(sx=0.035, sy=0.035)), (b + 0.3, {})))
    _late(L, late)


def V_chrys(c):
    """菊轮: see the module doc."""
    L = c.line
    gl = _real(c.span)
    nm = c.name

    def late():
        for g in gl:
            t0, t1 = g.a + 0.1, min(g.t_out, max(g.a + 0.6, g.b))
            if t1 - t0 < 0.4:
                continue
            polys = _ink(g, c.P, tol=0.5)
            if not polys:
                continue
            R = g.size * 0.75
            rays = []
            for k in range(12):
                a = 2 * math.pi * k / 12 + math.pi / 32
                da = math.pi / 34
                rays.append([(math.cos(a - da) * 4, math.sin(a - da) * 4), (math.cos(a) * R, math.sin(a) * R),
                             (math.cos(a + da) * 4, math.sin(a + da) * 4)])
            v = A.total(g.tracks, t0)
            ox, oy = g.x + v['dx'], g.y + v['dy']
            vc = ''.join('m ' + ' l '.join(f"{x + ox:.1f} {y + oy:.1f}" for x, y in p) + ' ' for p in polys)
            bts = _beats(c, t0, t1 - 0.1) or [t0]
            keys = [(t0, 0xFF), (t0 + 0.25, 0x70)]
            for b in bts:
                keys += [(b, 0x70), (b + 0.06, 0x00), (b + 0.45, 0x70)]
            keys += [(t1, 0xFF)]
            keys = sorted(keys)
            L.fx.append(ev(26, t0, t1, 'FX', nm, f"\\an7\\pos({ox:.1f},{oy:.1f})\\shad0\\bord0\\1c{bgr(RAY)}\\blur0.5"
                           f"{ramp(keys, t0, t1, '1a')}\\clip({vc.strip()})\\p1", ''.join(poly_d(r) for r in rays) + "{\\p0}"))
    _late(L, late)


ART_FONT, ART_FAM = 'YujiBoku-Regular.ttf', 'Yuji Boku'
ART = dict(fill=(246, 240, 226), edge=(26, 16, 10), glow=(26, 16, 10), rim=(10, 6, 4), soft=True, name='艺字', bs=0.55, halo=0.7)
INK, IVORY, GOLD_TIP = (26, 16, 10), (246, 240, 226), (255, 214, 120)


def V_artword(c):
    """艺字[·金][·<秒>...]: see the module doc."""
    L, P = c.line, c.P
    gold = '金' in c.args
    big = '大' in c.args
    times = [float(a) for a in c.args if a not in ('金', '大')]
    gl = _real(c.span)
    fn = P.get('art_font', ART_FONT)
    fam = P.get('art_fam', ART_FAM)
    sc = 0.12 if big else 0.0                          # 大: the climax word stands a size up
    plan = []
    for k, g in enumerate(gl):
        g.font = fn
        tw = max(g.t_in, times[k] if k < len(times) else g.t_in)
        tw = min(tw, max(g.t_in, g.a - 0.45))             # written before it is sung
        plan.append((g, tw))
        g.tracks.append(kf((g.t_in - 0.01, dict(sx=sc, sy=sc)), (g.t_end + 1.0, dict(sx=sc, sy=sc))))
        # 用户 19:11 "字不要后出现 ... 别人是要看着字幕去唱歌的": the glyph is there from its entrance; the writing is light over it
        _add_look(g, round(g.t_in - 0.02, 2), ART)
    nm, cl = c.name, clip(c)

    def late():
        for g, tw in plan:
            g.looks = [(t, dict(lk, fn=fam)) for t, lk in g.looks]
            polys = _ink(g, P)
            if not polys:
                continue
            v = A.total(g.tracks, tw)
            ox, oy = g.x + v['dx'], g.y + v['dy']
            k = 1 + sc
            xs = [x * k for p in polys for x, _ in p]
            ys = [y * k for p in polys for _, y in p]
            x0, x1, y0, y1 = ox + min(xs) - 4, ox + max(xs) + 4, oy + min(ys) - 6, oy + max(ys) + 6
            d = ''.join(poly_d(p) for p in polys) + "{\\p0}"
            fs = f"\\fscx{k * 100:.1f}\\fscy{k * 100:.1f}"
            wipe = f"\\clip({x0:.0f},{y0:.0f},{x0 + 1:.0f},{y1:.0f})\\t(0,380,\\clip({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f}))"
            L.fx.append(ev(25, tw, tw + 0.42, 'FX', nm, f"\\an7\\pos({ox:.1f},{oy:.1f}){fs}\\shad0\\bord1.5\\1c{bgr(GOLD_TIP)}\\3c{bgr(GOLD_TIP)}\\1a&H40&\\3a&H90&"
                           f"\\blur1.2{wipe}\\t(380,420,\\1a&HFF&\\3a&HFF&)\\p1", d))
            ym = (y0 + y1) / 2
            tip = poly_d([(9 * math.cos(t * math.pi / 8), 5 * math.sin(t * math.pi / 8)) for t in range(16)]) + "{\\p0}"
            L.fx.append(ev(27, tw, tw + 0.5, 'FX', nm, f"\\an5\\move({x0:.1f},{ym:.1f},{x1:.1f},{ym:.1f},0,380)\\shad0\\bord0"
                           f"\\1c{bgr(GOLD_TIP)}\\blur5\\fad(40,160){cl}\\p1", tip))
            rnd = _hash(f'art{L.idx}{g.ch}{tw}')
            for j in range(6):
                rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
                r = 1.6 + (rnd >> 6) % 3
                ang = -0.9 + ((rnd >> 10) % 100) / 100 * 1.8
                dist = 16 + (rnd >> 16) % 22
                sy_ = y0 + (y1 - y0) * (((rnd >> 20) % 100) / 100)
                drop = poly_d([(r * math.cos(t * math.pi / 5), r * math.sin(t * math.pi / 5)) for t in range(10)]) + "{\\p0}"
                col = INK if j % 2 else GOLD_TIP
                L.fx.append(ev(26, tw + 0.36, tw + 0.8, 'FX', nm, f"\\an5\\move({x1:.1f},{sy_:.1f},{x1 + math.cos(ang) * dist:.1f},"
                               f"{sy_ + math.sin(ang) * dist:.1f},0,440)\\shad0\\bord0\\1c{bgr(col)}\\blur0.4\\fad(0,240){cl}\\p1", drop))
            if gold and g.t_out - g.a > 0.3:
                va = A.total(g.tracks, g.a)
                gx, gy = g.x + va['dx'], g.y + va['dy']
                ymid = gy + (min(ys) + max(ys)) / 2
                A.follow(L.fx, nm, 25, g, g.a, g.t_out, polys, f"\\bord0\\1c{bgr((255, 180, 70))}\\1a&H48&\\blur2.5"
                         f"\\clip({gx - 200:.0f},{ymid:.0f},{gx + 200:.0f},{gy + max(ys) + 20:.0f})")
    _late(L, late)


def V_image(c):
    """花图·<png>·<t0>[·<t1>]·<dx>·<dy>[·暗]: see the module doc."""
    import os
    from PIL import Image
    L, P = c.line, c.P
    args = list(c.args)
    dim = '暗' in args
    args = [a for a in args if a != '暗']
    png = args[0]
    nums = [float(a) for a in args[1:]]
    if len(nums) == 3:
        t0, dx, dy = nums
        t1 = None
    else:
        t0, t1, dx, dy = nums[:4]
    path = os.path.join(P.get('proj', ''), png)
    w, h = Image.open(path).size
    gl = _real(c.span)
    nm = c.name

    def late():
        T1 = t1 if t1 is not None else L.t_out + 0.2
        cx = sum(g.x for g in gl) / len(gl) + dx
        cy = sum(g.y for g in gl) / len(gl) + dy
        x, y = cx - w / 2, cy - h / 2
        rect = f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"
        dm = f"\\t(1200,1700,\\1a&H8C&)" if dim else ''
        e = ev(0, t0, T1, 'FX', nm, f"\\an7\\move({x:.1f},{y + 12:.1f},{x:.1f},{y:.1f},0,300)\\bord0\\shad0\\1img({png})"
               f"\\fad(220,400){dm}\\p1", rect)
        L.fx.append(e)
    _late(L, late)


def _imgsize(P, png):
    import os
    from PIL import Image
    return Image.open(os.path.join(P.get('proj', ''), png)).size


def _img(L, nm, layer, t0, t1, png, w, h, x0, y0, x1=None, y1=None, tags='', cl=''):
    mv = f"\\move({x0 - w / 2:.1f},{y0 - h / 2:.1f},{x1 - w / 2:.1f},{y1 - h / 2:.1f})" if x1 is not None else f"\\pos({x0 - w / 2:.1f},{y0 - h / 2:.1f})"
    L.fx.append(ev(layer, t0, t1, 'FX', nm, f"\\an7{mv}\\bord0\\shad0\\1img({png}){tags}{cl}\\p1", f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"))


def V_kern(c):
    """字距·<px>: see the module doc."""
    dx = float(c.arg(0))
    for g in _real(c.span):
        g.tracks.append(kf((g.t_in - 0.02, dict(dx=dx)), (g.t_end + 1.0, dict(dx=dx))))


PINK, PINK_EDGE = (246, 150, 176), (150, 40, 70)


def V_perform(c):
    """演·<花|鸟|风|月>·<秒>: see the module doc."""
    L, P = c.line, c.P
    kind, T = c.arg(0), float(c.arg(1))
    g = _real(c.span)[0]
    nm, cl = c.name, clip(c)
    if kind == '鸟':
        g.tracks.append(kf((T + 0.33, {}), (T + 0.39, dict(dy=-9, sy=0.06)), (T + 0.6, {})))
    elif kind == '风':
        for h in _real(L.glyphs):
            d = abs(h.x - g.x)
            if d < 260 and h.t_in < T + 0.3 < h.t_out:
                k = 1 - d / 260
                h.tracks.append(kf((T + 0.25, {}), (T + 0.4, dict(rz=-7 * k, dx=5 * k)), (T + 0.85, {})))
    elif kind in ('花', '月'):
        _pop(g, T + (0.25 if kind == '花' else 0.45), 0.08)

    def late():
        v = A.total(g.tracks, T)
        gx, gy = g.x + v['dx'], g.y + v['dy']
        if kind == '花':
            bw, bh = _imgsize(P, 'art/b_bud.png')
            fw, fh = _imgsize(P, 'art/b_peony.png')
            cy = gy - 64
            _img(L, nm, 0, T, T + 0.34, 'art/b_bud.png', bw, bh, gx, cy + 10, gx, cy, "\\fad(80,90)", cl)
            _img(L, nm, 0, T + 0.24, T + 1.15, 'art/b_peony.png', fw, fh, gx, cy, tags="\\fad(110,320)", cl=cl)
            rnd = _hash(f'hua{L.idx}{T}')
            for k in range(8):
                rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
                sx = gx + ((rnd >> 4) % 120 - 60)
                sy = cy + ((rnd >> 12) % 50 - 25)
                ex = gx + ((rnd >> 18) % 70 - 35)
                ey = gy + 10 + (rnd >> 8) % 30
                t0 = T + 0.35 + k * 0.05
                life = 0.7
                a = (rnd >> 20) % 180
                pet = [(6.5 * math.cos(t * math.pi / 6), 3 * math.sin(t * math.pi / 6)) for t in range(12)]
                L.fx.append(ev(26, t0, t0 + life, 'FX', nm, f"\\an5\\move({sx:.1f},{sy:.1f},{ex:.1f},{ey:.1f})\\frz{a}\\shad0\\bord0.6"
                               f"\\1c{bgr(PINK)}\\3c{bgr(PINK_EDGE)}\\blur0.4\\fad(60,260){cl}\\p1", poly_d(pet) + "{\\p0}"))
        elif kind == '鸟':
            f1, f2 = 'art/b_bird1.png', 'art/b_bird2.png'
            s1, s2 = _imgsize(P, f1), _imgsize(P, f2)
            p0, p1, p2 = (gx + 270, gy - 72), (gx, gy - 40), (gx - 290, gy - 98)

            def at(u):
                return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                        (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            D, n = 0.8, 10
            for k in range(n):
                a0, a1 = at(k / n), at((k + 1) / n)
                fn, (w, h) = (f1, s1) if k % 2 == 0 else (f2, s2)
                fad = "\\fad(60,0)" if k == 0 else ("\\fad(0,70)" if k == n - 1 else '')
                _img(L, nm, 27, T + D * k / n, T + D * (k + 1) / n, fn, w, h, a0[0], a0[1], a1[0], a1[1], fad, cl)
            px, py = at(0.5)
            for k in range(2):
                fe = [(7 * math.cos(t * math.pi / 6), 2.2 * math.sin(t * math.pi / 6)) for t in range(12)]
                L.fx.append(ev(26, T + 0.42 + 0.08 * k, T + 1.3, 'FX', nm, f"\\an5\\move({px + 10 * k:.1f},{py + 18:.1f},{px - 14 + 22 * k:.1f},{gy + 26:.1f})"
                               f"\\frz{30 + 70 * k}\\shad0\\bord0.5\\1c&HFFF8F2&\\3c{bgr((90, 110, 150))}\\blur0.5\\fad(80,300){cl}\\p1",
                               poly_d(fe) + "{\\p0}"))
        elif kind == '风':
            w, h = _imgsize(P, 'art/b_wind.png')
            _img(L, nm, 0, T, T + 0.85, 'art/b_wind.png', w, h, gx - 360, gy + 4, gx + 240, gy + 4, "\\1a&H68&\\fad(150,220)", cl)
        elif kind == '月':
            w, h = _imgsize(P, 'art/b_moon.png')
            t1 = min(L.t_out, T + 2.2)
            cy = gy - 30
            halo = poly_d([(84 * math.cos(t * math.pi / 16), 84 * math.sin(t * math.pi / 16)) for t in range(32)]) + "{\\p0}"
            bts = _beats(c, T + 0.45, t1 - 0.3)
            keys = [(T, 0xFF), (T + 0.45, 0x70)]
            for b in bts:
                keys += [(b, 0x88), (b + 0.08, 0x40), (b + 0.45, 0x88)]
            keys = sorted(keys + [(t1, 0xFF)])
            L.fx.append(ev(0, T, t1, 'FX', nm, f"\\an7\\move({gx:.1f},{cy + 50:.1f},{gx:.1f},{cy:.1f},0,450)\\shad0\\bord0\\1c{bgr((48, 80, 170))}"
                           f"\\blur22{ramp(keys, T, t1, '1a')}{cl}\\p1", halo))
            L.fx.append(ev(0, T, t1, 'FX', nm, f"\\an7\\move({gx - w / 2:.1f},{cy + 50 - h / 2:.1f},{gx - w / 2:.1f},{cy - h / 2:.1f},0,450)"
                           f"\\bord0\\shad0\\1img(art/b_moon.png)\\fad(160,400){cl}\\p1", f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"))
    _late(L, late)


KACHOU3_VERBS = {'演': V_perform, '字距': V_kern, '艺字': V_artword, '花图': V_image, '雷劈': V_bolt, '金镜': V_mirrorgold, '花爆': V_petals, '棒身': V_rod, '菊轮': V_chrys}
