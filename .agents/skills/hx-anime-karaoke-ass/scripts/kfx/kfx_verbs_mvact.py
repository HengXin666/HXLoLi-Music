"""kfx verbs: the words act out what the picture is doing (mvact). Song-agnostic; every time comes from the design.

Why (用户 2026-11-26, 罪恶王冠 v6 -> v7): "你别总盯着这些东西了" - the v6 links (shard direction, a hue lean, a 4 px knock)
only tinted the words after the picture. What the user wants is the subtitle *performing the same action the shot
performs*, the subtitle's own way: the title logo is drawn in -> the line is drawn in the same way; the characters
change outfits on every flash -> the line changes its outfit on every flash; a neon afterimage -> the words leave one.
Crystal actions (grow / cover / vanish / burst) are in kfx_verbs_mvcrys.

    登场[·<秒>]       the line comes in like a title logo (0:31 of the OP: strokes drawn in as stretched teal light that
                      snaps into shape, left to right, with light dashes running ahead). Always *before* the singing:
                      the whole line is complete <秒> (default 0.7) before its first note; the line's t_in moves earlier
                      (never into the previous line). Refuses (ValueError) when there is no room.
    重描·<秒>          the same light runs through a line already on screen at <秒> (the logo appearing mid-line).
    变装·<秒>:<装>...  hard outfit change of the whole line on each picture flash: fill / edge / glow / rim / face / slant
                      switch at once, with a white flash that settles in 0.2 s and a small pop (LOOKS = the outfits).
    残影·<t0>·<t1>     neon afterimage: a red and a cyan copy of each glyph slide out to the sides on each beat and back.
    熄·<t0>·<t1>       the picture fades to black: the line loses its light with it.
"""
import math, random
from kfx_core import kf, ev, bgr, mix, WHITE, BLACK
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp

TEAL, CORE = (92, 232, 200), (232, 255, 248)
DELA, POP = 'Dela Gothic One', 'Mochiy Pop One'

# outfits: fill = sung fill, edge = its outline, glow = sung halo, rim = the soft outer rim (all layers); fn = another face,
# sx = its width correction (Dela Gothic / Mochiy are wider than the Mincho the line was set in: no glyph may touch the next)
LOOKS = {
    '校服红': dict(fill=(252, 240, 242), edge=(158, 27, 50), glow=(206, 40, 72), rim=(40, 6, 14)),
    '黑红': dict(fill=(22, 18, 24), edge=(236, 78, 102), glow=(224, 71, 94), rim=(255, 244, 246), fn=DELA, sx=-0.24),
    '白裙': dict(fill=(255, 255, 255), edge=(110, 160, 226), glow=(168, 214, 255), rim=(10, 22, 60), fax=-0.2),
    '酒红针织': dict(fill=(184, 40, 66), edge=(255, 226, 232), glow=(255, 140, 164), rim=(44, 4, 14), fn=POP, sx=-0.1),
    '灰毛衣': dict(fill=(168, 168, 178), edge=(36, 36, 44), glow=(255, 150, 80), rim=(16, 16, 20)),
    '黑校服': dict(fill=(255, 255, 255), edge=(14, 14, 18), glow=(226, 52, 64), rim=(0, 0, 0), bs=1.35),
    '暗红夹克': dict(fill=(132, 30, 44), edge=(255, 184, 120), glow=(255, 118, 52), rim=(30, 6, 8), fn=DELA, sx=-0.24),
    '白衬衫': dict(fill=(255, 255, 255), edge=(246, 120, 160), glow=(255, 186, 208), rim=(70, 10, 34), fax=-0.2),
    '黑大衣': dict(fill=(14, 14, 18), edge=(236, 78, 102), glow=(224, 71, 94), rim=(255, 244, 246), fn=DELA, sx=-0.24),
    '火': dict(fill=(255, 218, 146), edge=(214, 58, 22), glow=(255, 122, 40), rim=(52, 12, 0)),
    '舞台红': dict(fill=(255, 236, 240), edge=(176, 18, 46), glow=(255, 58, 92), rim=(40, 0, 8)),
    # v8: on the 4:48 yellow the v7 gold (pale fill, yellow glow) melted into the picture; a dark amber glow and a deep
    # brown rim, a little thicker, carry it (用户 v7 遗留: L47 金色在黄底对比弱)
    '金': dict(fill=(255, 246, 214), edge=(122, 70, 0), glow=(150, 88, 8), rim=(36, 18, 0), bs=1.3),
}


def _clip(c, m=12):
    """the lyric box + 5 % (P['box']) less a margin: kfx_check K2 measures its own box a few px tighter."""
    b = c.P.get('box')
    return '' if not b else '\\clip(%d,%d,%d,%d)' % (round(b[0] + m), round(b[1] + m), round(b[2] - m), round(b[3] - m))


def _lines(c):
    return c.P.get('_lines') or []


def _drop_entrance(g):
    """remove the default entrance (kfx_song.entrance: the first track, keyed at t_in)."""
    for i, tr in enumerate(g.tracks):
        ks = tr.keys
        if len(ks) == 2 and abs(ks[0][0] - g.t_in) < 1e-6 and ks[0][1].get('am') == -1 and ks[0][1].get('sy') == 0.12:
            del g.tracks[i]
            return


def _ink(g, P, tol=0.7):
    """the glyph's ink polygons, simplified (a glow / afterimage is blurred: 0.7 px is invisible, the file is 4x smaller)."""
    from kfx_shatter import simplify
    return [[(round(x * 2) / 2, round(y * 2) / 2) for x, y in simplify(p, tol)] for cp in A.comps(g, P) for p in cp.polys()]


def _light(c, g, t, life=0.85, strong=1.0, sparks=True):
    """the logo's light on one glyph from t: a teal glow on the ink that fades out, and a few motes flung ahead (right)
    into the space the next glyphs have not reached yet (no lines: a dash beside standing text reads as an underline)."""
    L, fx, nm, cl = c.line, c.line.fx, c.name, _clip(c)
    polys = _ink(g, c.P)
    if polys:
        a0 = int(0x18 + 0x40 * (1 - strong))
        A.follow(fx, nm, 9, g, t, t + life, polys, f"\\bord8\\1c{bgr(TEAL)}\\3c{bgr(TEAL)}\\1a&HFF&\\blur9{cl}",
                 lambda s0, s1: ramp([(t, a0 + 0x30), (t + 0.2, a0 + 0x50), (t + life, 255)], s0, s1, '3a'))
        A.follow(fx, nm, 10, g, t, t + life * 0.8, polys, f"\\bord1.5\\1c{bgr(CORE)}\\3c{bgr(TEAL)}\\blur1.2{cl}",
                 lambda s0, s1: ramp([(t, a0), (t + 0.18, a0 + 0x30), (t + life * 0.8, 255)], s0, s1, '1a')
                 + ramp([(t, a0), (t + life * 0.8, 255)], s0, s1, '3a'))
    if not sparks:
        return
    rnd = random.Random(int(t * 100) + int(g.x))
    for j in range(3):                              # motes of the logo's light flung ahead (right) of the stroke
        x0 = g.x + g.w * 0.3
        y = g.y + rnd.uniform(-0.55, 0.5) * g.size
        dx, dy = rnd.uniform(70, 150), rnd.uniform(-14, 14)
        ln = rnd.uniform(7, 13)
        bar = [(0, -1.1), (ln, 0), (0, 1.1), (-2, 0)]
        fx.append(ev(10, t + 0.02 + 0.03 * j, t + 0.36, 'FX', nm, f"\\an7\\move({x0:.1f},{y:.1f},{x0 + dx:.1f},{y + dy:.1f})\\shad0\\bord1"
                     f"\\1c{bgr(CORE)}\\3c{bgr(TEAL)}\\3a&H50&\\blur1\\t(90,330,\\1a&HFF&\\3a&HFF&){cl}\\p1", poly_d(bar) + "{\\p0}"))


# Agent Notes: 字幕演画面的动作 (登场 变装 ...; 结晶动作在 kfx_verbs_mvcrys), 进场比开唱早, 默认关
# .agents/notes/implemented/feature/2026-11-26-kfx-mv-act.md
def V_title(c):
    """登场: the line comes in like the OP's title logo (底片 0:31): left to right each glyph is drawn in as a stretched,
    blurred teal stroke flung in from the left that snaps into its shape (overshoot and settle), its ink glowing teal and
    cooling to the line's skin, light dashes running ahead of it. The whole line is complete ·<秒> (default 0.7 s) before
    its first note: an entrance is read *before* it is sung, never while (用户 2026-11-26)."""
    L = c.line
    if getattr(L, 'titled', False):
        return
    L.titled = True
    gl = _real(L.glyphs)
    n = len(gl)
    lead = float(c.arg(0, 0.7))
    d = min(0.06, 0.6 / max(1, n))
    dur = 0.42
    s0 = min(g.a for g in gl)
    T0 = round(s0 - lead - (n - 1) * d - dur, 2)
    prev = [x for x in _lines(c) if x.idx == L.idx - 1]
    lo = (prev[0].t_end + 0.02) if prev else 0.0
    if T0 < lo:
        raise ValueError(f'L{L.idx:02d} 登场: 没有地方提前 {lead} s 进场 (上一句 {lo:.2f} 才走, 需要 {T0:.2f})')
    for k, g in enumerate(gl):
        _drop_entrance(g)
        g.t_in = round(T0 + k * d, 2)
    L.t_in = T0

    def late():
        for g in gl:
            t = g.t_in
            g.tracks.append(kf((t, dict(am=-1, sx=1.9, sy=-0.5, dx=-84, bl=6)), (t + 0.04, dict(am=-0.15, sx=1.5, sy=-0.42, dx=-62, bl=4)),
                               (t + 0.14, dict(sx=0.32, sy=-0.1, dx=-12, bl=1)), (t + 0.26, dict(sx=-0.05, sy=0.03, dx=2)), (t + dur, {})))
            _light(c, g, t)
    _late(L, late)


def V_reink(c):
    """重描·<秒>: the logo's light runs once through a line already standing (the title being drawn over the shot at
    that second): each glyph in turn is pulled a little wide and snaps back while the teal light passes over its ink."""
    L = c.line
    T = float(c.arg(0))
    gl = _real(L.glyphs)
    d = min(0.06, 0.7 / max(1, len(gl)))

    def late():
        for k, g in enumerate(gl):
            t = round(T + k * d, 2)
            if g.pieces or not (g.t_in + 0.3 <= t <= g.t_out - 0.4):
                continue
            g.tracks.append(kf((t, {}), (t + 0.03, dict(sx=0.22, sy=-0.08, dx=-5, bl=1.2)), (t + 0.16, dict(sx=0.03, dx=-1)), (t + 0.3, {})))
            _light(c, g, t, life=0.8, sparks=False)
    _late(L, late)


# 变装 换字体按墨迹重排 (坑 46): 每套装各自定字号/字距, 不重叠, 行宽接近原句, 居中. 只在 变装 里用
FACE_FILE = {DELA: 'DelaGothicOne-Regular.ttf', POP: 'MochiyPopOne-Regular.ttf'}


def _face_ink(ch, fs, cx, cy, path, fax=0.0):
    """libass ink box of one character drawn \\an5 at (cx, cy), size fs, optional \\fax (libass shears about the top of
    the line box, \\fax<0 leans right: x -= fax * (y - ascent) in font units; checked against libass renders, < 1 px)."""
    import kfx_ink as KI
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.transformPen import TransformPen
    f, cmap, gs, asc, desc, upem = KI._font(path)
    gid = cmap.get(ord(ch))
    if gid is None:
        return None
    s = fs / (asc - desc)
    bp = BoundsPen(gs)
    gs[gid].draw(TransformPen(bp, (1, 0, -fax, 1, fax * asc, 0)) if fax else bp)
    if not bp.bounds:
        return None
    x0, y0, x1, y1 = bp.bounds
    adv = f['hmtx'][gid][0]
    left, top = cx - adv * s / 2, cy - (asc - desc) * s / 2
    return left + x0 * s, top + (asc - y1) * s, left + x1 * s, top + (asc - y0) * s


def face_fit(line, lk, P, bump=None):
    """{glyph: dict(sx, sy, dx, dy)} for an outfit that changes the face (fn) or slants it (fax), so the line in that
    face reads like a set line, not glyphs piled on each other (用户 2026-11-26 v8c: "换装后的字体太大或字宽不同, 部分字重叠
    不好看"). Measured from the font files, per face: the ink height matches the line's own face (median over the
    glyphs: one size for the whole line), the glyphs are re-spaced ink to ink with an even gap (the line's own mean gap,
    never under two edges + 2 px, plus the room the other verbs take at the worst moment of the outfit: swell, push, tip),
    the line keeps its own ink width (+-3 %) and centre; a face too wide for that is
    condensed first (to 0.86 of its height scale), then made smaller. Outfits that keep the face return {}."""
    import os
    fn, fax = lk.get('fn'), lk.get('fax', 0.0)
    if not fn and not fax:
        return {}
    fdir = P.get('fontdir') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts')
    own = os.path.join(fdir, P['fonts']['JP'][0]) if P.get('fonts', {}).get('JP') else os.path.join(fdir, 'ShipporiMinchoB1-Bold.ttf')
    new = os.path.join(fdir, FACE_FILE[fn]) if fn else own
    gl = [g for g in _real(line.glyphs) if g.style == 'JP']
    fs = P['jp_fs']        # the glyph events carry no \\fs: libass draws the style size (g.fs is the squeezed layout size)
    b0 = [_face_ink(g.ch, fs, g.x, g.y, own) for g in gl]
    b1 = [_face_ink(g.ch, fs, g.x, g.y, new, fax) for g in gl]
    gl, b0, b1 = zip(*[(g, p, q) for g, p, q in zip(gl, b0, b1) if p and q])
    hr = sorted((p[3] - p[1]) / max(1.0, q[3] - q[1]) for p, q in zip(b0, b1))
    sy = hr[len(hr) // 2]
    X0, X1 = min(p[0] for p in b0), max(p[2] for p in b0)
    gaps0 = [b0[i + 1][0] - b0[i][2] for i in range(len(b0) - 1)]
    edge = 2.6 * lk.get('bs', 1.0)
    halo = 10 * lk.get('bs', 1.0) * lk.get('halo', 1.0)     # the sung glow's border at full glow (look_tags layer 3)
    G = max(sum(gaps0) / len(gaps0) if gaps0 else 0, 2 * edge + 2, halo + 6)
    w1 = [q[2] - q[0] for q in b1]
    n = len(gl)
    W0 = X1 - X0
    # what other verbs do to the glyphs while this outfit is on (bump = {id(g): [(dx, sx, rz) per sample]}: a sung glyph
    # swells, the wind verbs push it sideways or tip it) needs that much more room between the pair, at the worst moment
    import math
    ext = []
    for i in range(n - 1):
        a, b = (bump or {}).get(id(gl[i])), (bump or {}).get(id(gl[i + 1]))
        h0, h1 = b1[i][3] - b1[i][1], b1[i + 1][3] - b1[i + 1][1]
        e = 0.0
        for (da, sa, ra), (db, sb, rb) in zip(a or [], b or []):
            e = max(e, (da - db) + (w1[i] * sa + w1[i + 1] * sb) / 2
                    + (h0 * abs(math.sin(math.radians(ra))) + h1 * abs(math.sin(math.radians(rb)))) / 2)
        ext.append(e)
    if os.environ.get('KFX_FITDBG'):
        print('face_fit', lk.get('name'), [round(e, 1) for e in ext])
    sx = sy
    # one even gap for the whole line (an uneven gap reads as a word break): half the worst swell; a glyph swelling
    # for its 0.1-0.3 s may brush its neighbour's edge, never sit on it
    G += 0.5 * max(ext + [0.0])
    tot = lambda s: s * sum(w1) + (n - 1) * G
    if tot(sx) > W0 * 1.03:
        sx = max(0.86 * sy, (W0 * 1.03 - (n - 1) * G) / sum(w1))
        if tot(sx) > W0 * 1.03:
            k = (W0 * 1.03 - (n - 1) * G) / sum(w1) / sx
            sx, sy = sx * k, sy * k
    spare = (W0 - tot(sx)) / (n - 1) if n > 1 else 0
    gap = min(max(G, G + spare), G * 1.6)
    gaps = [gap] * (n - 1) + [0]
    if os.environ.get('KFX_FITDBG'):
        print('face_fit', lk.get('name'), 'fs', fs, 'sx %.3f sy %.3f G %.1f gap %.1f W0 %.0f sum_w1 %.0f' % (sx, sy, G, gap, W0, sum(w1)))
    W = sx * sum(w1) + sum(gaps)
    x = (X0 + X1) / 2 - W / 2
    cy0 = sorted((p[1] + p[3]) / 2 for p in b0)[n // 2]
    cy1 = sorted(g.y + ((q[1] + q[3]) / 2 - g.y) * sy for g, q in zip(gl, b1))[n // 2]
    out = {}
    for g, q, w, gp in zip(gl, b1, w1, gaps):
        want = x + sx * w / 2
        have = g.x + ((q[0] + q[2]) / 2 - g.x) * sx
        out[id(g)] = dict(sx=round(sx - 1, 4), sy=round(sy - 1, 4), dx=round(want - have, 2), dy=round(cy0 - cy1, 2))
        x += sx * w + gp
    return out


def V_dress(c):
    """变装·<秒>:<装>...: the whole line changes outfit on each flash cut of the picture (底片 1:24: いのり then 集 change
    clothes on every half beat, each change a white flash). On <秒> every glyph switches at once to the outfit <装> (LOOKS:
    fill, edge, glow, rim, and for some the face or a slant), flashes white and settles in 0.2 s, with a small pop. The
    karaoke reading stays: unsung glyphs are a pale version of the outfit, sung ones get its glow. The last outfit of a
    line should keep the line's own face (its shards are cut from that face)."""
    L = c.line
    looks = []
    for a in c.args:
        t, nm = a.split(':')
        if nm not in LOOKS:
            raise ValueError(f'变装: 没有这套装 {nm} (有: {" ".join(LOOKS)})')
        looks.append((round(float(t), 2), dict(LOOKS[nm], name=nm)))
        if c.P.get('dress_fit') and LOOKS[nm].get('fn'):
            looks[-1][1]['halo'] = 0.55       # heavy face: thinner rim / glow (坑 46)
    L.looks = sorted(getattr(L, 'looks', []) + looks, key=lambda x: x[0])
    if c.P.get('dress_fit'):
        # a segment ends 0.01 s before each switch: otherwise the segment before it reads the new outfit's size at its
        # end and \\t grows / shrinks the old outfit into it for its whole length (v8: 0.5-1 s of drifting size, 坑 46)
        L.looks_pre = sorted(set(getattr(L, 'looks_pre', [])) | {round(t - 0.01, 2) for t, _ in looks})
    gl = _real(L.glyphs)

    def late():
        fit = [{} for _ in looks]
        if c.P.get('dress_fit'):
            from kfx_core import total
            for k, (t, lk) in enumerate(looks):
                t1 = looks[k + 1][0] if k + 1 < len(looks) else max(g.t_out for g in gl)
                ts_ = [t + 0.05 * i for i in range(int((t1 - t) / 0.05) + 1)]
                bump = {id(g): [(v['dx'], v['sx'], v['rz']) for v in (total(g.tracks, x) for x in ts_)] for g in gl}
                fit[k] = face_fit(L, lk, c.P, bump)
        for g in gl:
            keys, prev = [], {}
            for (t, lk), ft in zip(looks, fit):
                v = dict(ft[id(g)]) if id(g) in ft else (dict(sx=lk['sx']) if lk.get('sx') else {})
                keys += [(t - 0.001, prev), (t, v)]
                prev = v
                if g.t_in - 0.01 <= t <= g.t_out:
                    # v9 (坑 46): a track holds its first key before it starts, so every later flash's pop (+16 %) was
                    # already on from the line's entrance: 4 pending pops = the glyphs 1.5x too big, piled on each
                    # other (用户 2026-11-26 "换装后的字体太大"). With 变装排字 on, each pop starts from rest.
                    rest = ((t - 0.001, {}),) if c.P.get('dress_fit') else ()
                    g.tracks.append(kf(*rest, (t, dict(sx=0.16, sy=0.16, dy=-3)), (t + 0.09, dict(sx=0.05, sy=0.05)), (t + 0.2, {})))
            if any(k[1] for k in keys):
                g.tracks.append(kf(*keys))
    _late(L, late)


def look_at(line, t):
    lk, ts = None, None
    for t_, l_ in getattr(line, 'looks', ()):
        if t_ <= t + 1e-6:
            lk, ts = l_, t_
    return lk, ts


def look_tags(layer, lk, k, glow, static=True):
    b = lk.get('bs', 1.0)
    hb = b * lk.get('halo', 1.0)      # 变装排字: a heavy face keeps its rim / glow thin, or the sung glyphs melt together
    rim, fill, edge, gc = lk['rim'], lk['fill'], lk['edge'], lk['glow']
    pale = mix(fill, (128, 128, 138), 0.5)
    st = ''
    if static:
        st = (f"\\fn{lk['fn']}" if lk.get('fn') else '') + (f"\\fax{lk['fax']:.2f}" if lk.get('fax') else '') + "\\shad0"
    if layer == 1:
        return f"\\bord{6 * k * hb:.1f}{st}\\1c{bgr(rim)}\\3c{bgr(rim)}"
    if layer == 2:
        return f"\\bord{3.0 * k * b:.1f}{st}\\1c{bgr(pale)}\\3c{bgr(mix(rim, BLACK, .3))}"
    if layer == 3:
        return f"\\bord{(6 + 4 * glow) * k * hb:.1f}{st}\\1c{bgr(gc)}\\3c{bgr(gc)}"
    return f"\\bord{2.6 * k * b:.1f}{st}\\1c{bgr(fill)}\\3c{bgr(edge)}"


def _flash(layer, lk, k):
    if layer == 1:
        return ''
    if layer == 3:
        return f"\\1c{bgr(WHITE)}\\3c{bgr(mix(lk['glow'], WHITE, .6))}\\bord{9 * k:.1f}"
    return f"\\1c{bgr(WHITE)}\\3c{bgr(WHITE)}"


def dress(Lfn, g, line):
    """wrap a skin's layers (kfx_song.Skin): inside an outfit the layer tags are the outfit's; the segment that starts on
    a switch opens white and settles into it."""
    src = g if getattr(g, 'looks', None) else line          # 快切 dresses one glyph at a time (kfx_verbs_mvscene)

    def wrap(is_rb):
        k = 0.6 if is_rb else 1.0
        out = []
        for layer, f, kind in Lfn(is_rb):
            def f2(t, c, f=f, layer=layer):
                lk, ts = look_at(src, t)
                if lk is None:
                    return f(t, c)
                s = look_tags(layer, lk, k, g.glow)
                if ts is not None and abs(t - ts) < 0.006 and not lk.get('soft'):
                    fl = _flash(layer, lk, k)
                    if fl:
                        s += fl + f"\\t(0,200,{look_tags(layer, lk, k, g.glow, static=False)})"
                return s
            out.append((layer, f2, kind))
        return out
    return wrap


def V_ghost(c):
    """残影·<t0>·<t1>: the neon afterimage of the shot (底片 4:34-4:36, いのり in RGB-split trails): from t0 a red and a cyan
    copy of each glyph's ink (over it, translucent) jump out to either side on each beat (11 px, then back to 5 px), and are gone by t1. Glyphs a
    verb is drawing on (cut into pieces) are left alone."""
    L = c.line
    t0, t1 = float(c.arg(0)), float(c.arg(1))
    beats = [b for b in (c.P.get('beats') or []) if t0 <= b < t1] or [t0]

    def late():
        for g in _real(L.glyphs):
            if g.pieces or not (g.t_in < t1 and g.t_out > t0):
                continue
            a, b = max(t0, g.t_in + 0.2), min(t1, g.t_out)
            polys = _ink(g, c.P)
            if not polys or b - a < 0.2:
                continue
            for bt in beats:
                if a <= bt <= b - 0.2:
                    g.tracks.append(kf((bt, {}), (bt + 0.04, dict(dx=2.5, sx=0.04)), (bt + 0.12, dict(dx=-1)), (bt + 0.2, {})))
            wins = []                              # (from, to, px): out to 11 px on each beat, back to 5 px
            for j, bt in enumerate(beats):
                nb = beats[j + 1] if j + 1 < len(beats) else t1
                wins += [(bt, min(nb, bt + 0.22), 11.0), (min(nb, bt + 0.22), nb, 5.0)]
            if beats[0] > t0:
                wins.insert(0, (t0, beats[0], 5.0))
            for col, sgn in (((255, 52, 96), -1), ((60, 220, 255), 1)):
                for w0, w1, px in wins:
                    w0, w1 = max(a, w0), min(b, w1)
                    if w1 - w0 < 0.03:
                        continue
                    ps = [[(x + sgn * px, y) for x, y in p] for p in polys]
                    A.follow(L.fx, c.name, 5, g, w0, w1, ps, f"\\bord0\\1c{bgr(col)}\\blur1.2{_clip(c)}",
                             lambda s0, s1: ramp([(a, 255), (a + 0.15, 0x70), (b - 0.2, 0x70), (b, 255)], s0, s1, '1a'))
    _late(L, late)


def V_dim(c):
    """熄·<t0>·<t1>: the shot fades to black (底片 4:20-4:23 the tower crumbles into the dark): the line loses its light
    with it, step by step, still readable (half its strength at t1)."""
    L = c.line
    t0, t1 = float(c.arg(0)), float(c.arg(1))

    def late():
        for g in _real(L.glyphs):
            a, b = max(t0, g.t_in + 0.3), min(t1, g.t_out)
            if b > a:
                g.tracks.append(kf((a, {}), (b, dict(am=-0.45, bl=0.8)), (g.t_end + 0.01, dict(am=-0.45, bl=0.8))))
            g.glow = 0.0
    _late(L, late)


MVACT_VERBS = {'登场': V_title, '重描': V_reink, '变装': V_dress, '残影': V_ghost, '熄': V_dim}
