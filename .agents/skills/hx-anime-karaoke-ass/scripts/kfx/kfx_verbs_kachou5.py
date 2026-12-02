"""kfx verbs: 華鳥風月 v9-v10 (2026-11-29), one design language taken from the MV's own title logo (a bold mincho, a
painted texture, a thin ring with ink-drop curls) for every glyph of the song. Song-agnostic, default off.

    纹[·<图>][·<边色>]   on a span (put one on every span of the line): each glyph, and its ruby, is drawn by this verb
                       instead of the plain text, so nothing is ever written over a copy of itself: at the line's
                       entrance a brush writes the glyph in its stroke order (white, dark edge: readable before it is
                       sung), then its ruby the same way; when sung, the glyph fills from the left with the line's sung
                       colour, or with the painted texture <图> (art/, \\1img) on the words the design marks as key
                       words; the ruby fills with the sung colour on its own timing. No halos, nothing that keeps moving.
    字标·環·<秒>×4[·#色×4][·<图名>×4]  the four card glyphs become one lockup like the MV's title: sizes and offsets from
                       the preset, the rest of the line moves aside; a textured ring is drawn through the four beats,
                       the reading (the glyphs' ruby) is written along the top of the ring and lights up as it is sung,
                       on each beat the card's flower (art/<图名>_<w>.png) opens on the ring beside its glyph and stays,
                       swaying; ink drops curl out of the ring on the last beat; #色 = each glyph's card colour, a short
                       still glow on its beat.
    景·<名>·<秒>·<秒>·<法>[·<dx>·<dy>]  a painted motif of the scene or a character, kept long enough to be seen, never
                       over the words, inside the lyric box (kfx_check K2). Things that stand still grow and then only
                       sway; only living things travel:
                         树  a cherry tree grows up the side of the line (dx<0 left, else right): trunk and branches drawn
                             along their length, blossoms open on them, then petals drift down over the line;
                         吊  a lantern (or anything that hangs) drops on its cord from the top of the box and swings;
                         长  a stem grows up beside the line and the flower (art/<名>_<w>.png, small to large) opens at its
                             top, then sways;
                         显  revealed from the bottom up in light, then stands still (a torii, the rod);
                         升  rises slowly above the ruby (the moon); 落  a few small ones fall and rest on the glyphs;
                         立  stands beside the line; 漂  travels across above the line (birds only).
    像·<图>·<秒>·<秒>[·左]  a round portrait (art/<图>, pre-cut to a circle) beside the line: a textured ring draws round,
                       the picture opens like an iris inside it, breathes, and closes at the end. For mirroring the MV's
                       protagonist (映姫) in the state the picture shows.
"""
import math
import os
import random
from kfx_core import kf, ev, bgr, hexrgb
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_crys_kit import clip
from kfx_legible import palette
from kfx_verbs_kachou4 import _Ctx, _frames, _ease, _cut, _brush, _circle, _orient, _d, stroke_lines, _schedule, _size, _smooth, _ribbon, _petal

EDGE = (40, 20, 48)
WHITE = (246, 242, 240)
FPS = 30.0


def _box(P, ly):
    """kfx_check K2's allowed box: the lyric box + 5 %; P['y'] - 116 is its top."""
    box = P.get('box') or (0, 0, 1920, 1080)
    return box[0] + 6, P.get('y', ly) - 122, box[2] - 6, box[3] - 6


def _write_frames(L, name, X, lines, ws, we, body, r, D, tipcol):
    """the glyph (D, its own pose) revealed by a growing brush mask, one event per frame; a small white pen tip."""
    sched = _schedule(lines, ws, we, 0.01)
    fr = _frames(ws, we)
    for a, b in zip(fr, fr[1:]):
        m, tip = [], None
        for s, (s0, s1) in zip(lines, sched):
            if a >= s1:
                m += _brush(s, r)
            elif a >= s0:
                part, tip, _ = _cut(s, _ease((a - s0) / (s1 - s0) * 0.9 + 0.1))
                m += _brush(part, r)
        if not m:
            continue
        ox, oy, kx, ky = X.pose(a)
        mk = ''.join(poly_d(p) for p in X.absd(m, a))
        L.fx.append(ev(3, a, b, 'FX', name, f"\\an7\\pos({ox:.1f},{oy:.1f})\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}"
                       f"{body}\\clip({mk})\\p1", D))


class _Ruby:
    """a ruby character drawn like a glyph: its own polygons, riding its glyph's pose at its offset."""

    def __init__(self, X, r, P):
        self.X, self.r = X, r
        name = P['fonts']['RB'][0] if 'fonts' in P else 'ShipporiMinchoB1-Bold.ttf'
        path = os.path.join(P.get('fontdir', A.FONTS if hasattr(A, 'FONTS') else ''), name)
        polys = []
        for ch in r.ch:
            try:
                polys += [p for cp in A._outline(path, ch, round(P.get('rb_fs', 34), 2)) for p in cp.polys()]
            except Exception:
                pass
        self.polys = polys

    def off(self, t):
        ox, oy, kx, ky = self.X.pose(t)
        return ox + self.r.ox * kx, oy + self.r.oy * ky, kx, ky


# Agent Notes: 華鳥風月 kfx v9-v13 (一套设计语言: 纹理字 字标 景 像)
# .agents/notes/implemented/feature/2026-11-29-kfx-kachou-v9-lockup.md
# per-line styles (user 2026-11-30 21:22: entrance/exit all the same from start to end -> vary them; glyphs must not be
# fully there at once: the line is laid out as a half-tone "ghost" before it is sung, and each glyph is completed by an
# effect of its own when it is sung)
ENTER = ('brush', 'bloom', 'rise', 'drop', 'slice')
SING = ('punch', 'flip', 'stamp', 'shine', 'gather')
EXIT = ('petal', 'wind', 'dust', 'sink', 'burn', 'ink')
RB_IN = ('drop', 'pop', 'wipe')


def _styles(name):
    """the line's (enter, sing, exit, ruby-in), seeded by its index, never the same as the line before."""
    import random as _r
    k = int(''.join(ch for ch in name.split(':')[-1] if ch.isdigit()) or 0)
    out = []
    for j in (k - 1, k):
        rr = _r.Random(9100 + j * 31)
        out.append((rr.choice(ENTER), rr.choice(SING), rr.choice(EXIT), rr.choice(RB_IN)))
    prev, cur = out
    rr = _r.Random(77 + k)
    cur = tuple((rr.choice([s for s in pool if s != p]) if c == p else c) for c, p, pool in zip(cur, prev, (ENTER, SING, EXIT, RB_IN)))
    return cur


def _spark4(x, y, r):
    return _orient([(x + (r if k % 2 == 0 else r * 0.22) * math.cos(math.pi * k / 4), y + (r if k % 2 == 0 else r * 0.22) * math.sin(math.pi * k / 4)) for k in range(8)])


def V_texture(c):
    """纹[·<图>][·<边色>]: see the module doc."""
    L, P = c.line, c.P
    args = list(c.args)
    tex = next((a for a in args if a.endswith('.png')), None)
    ecol = next((a for a in args if a.startswith('#')), None)
    edge = hexrgb(ecol) if ecol else EDGE
    col = palette(getattr(L, 'color', (200, 72, 106)))['sung']
    nm, cl = c.name, clip(c)
    if tex:
        L._tex = tex
    elif not hasattr(L, '_tex'):
        L._tex = None
    span = _real(c.span)
    for g in span:
        g._drawn = True                                   # kfx_glyph skips the font glyph and its ruby
    lyn = nm.replace('fx:', 'ly:', 1)                     # the drawn glyph IS the lyric: kfx_check K2 measures ly:* events
    body = f"\\1c{bgr(WHITE)}\\bord2.2\\3c{bgr(edge)}\\shad1.6\\4c&H000000&\\4a&H88&"
    ghost = f"\\1c{bgr(WHITE)}\\1a&H78&\\bord1.6\\3c{bgr(edge)}\\shad0"
    rbody = f"\\1c{bgr(WHITE)}\\bord1.3\\3c{bgr(edge)}\\shad1\\4c&H000000&\\4a&H88&"
    allg = sorted(_real(L.glyphs), key=lambda q: q.x)
    order = {id(q): i for i, q in enumerate(allg)}
    T0 = min(q.t_in for q in allg)
    lastb = max(q.b for q in allg)
    n = max(1, len(allg))
    em = max(q.w for q in allg)
    st_in, st_sing, st_out, st_rb = _styles(nm)
    if '无瓣' in args and st_out == 'petal':          # オラシオン v4: a song with no flowers in it leaves as dust
        st_out = 'dust'
    for g in span:                                        # 逐字: each glyph lifts and swells a little as it is sung
        g.tracks.append(kf((g.a - 0.01, {}), (g.a + 0.11, dict(sx=0.09, sy=0.09, dy=-0.035 * em)),
                           (g.a + min(0.42, max(0.3, g.b - g.a)), {})))

    def at(X, t, extra, layer, a, b, name, tags, Dd):
        ox, oy, kx, ky = X.pose(t)
        L.fx.append(ev(layer, a, b, 'FX', name, f"\\an7\\pos({ox:.1f},{oy:.1f})\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}{tags}{extra}{cl}\\p1", Dd))

    def late():
        for g in span:
            X = _Ctx(L, nm, g, P, cl)
            if not X.polys:
                continue
            D = ''.join(poly_d(p) for p in X.polys) + "{\\p0}"
            i = order.get(id(g), 0)
            rnd = random.Random(int(g.a * 1000) + i)
            # ---- entrance: the ghost of the glyph, one after another, finished before it is sung
            step = max(0.0, min(0.12, (allg[0].a - T0 - 0.3) / max(1, n - 1) + 0.05))
            ws = max(g.t_in + 0.02, min(T0 + 0.02 + i * step, g.a - 1.1))
            we = min(ws + (0.95 if st_in == 'brush' else 0.6), g.a - 0.1)
            if we - ws < 0.3:
                ws = max(g.t_in + 0.02, min(ws, g.a - 0.4))
                we = max(ws + 0.2, g.a - 0.1)
            ox, oy, kx, ky = X.pose(ws)
            d = int((we - ws) * 1000)
            y0b, y1b = oy + X.by0 * ky - 4, oy + X.by1 * ky + 4
            x0b, x1b = ox + X.bx0 * kx - 4, ox + X.bx1 * kx + 4
            lines = stroke_lines(g.ch, X.polys) if st_in == 'brush' else None
            if st_in == 'brush' and lines and we - ws > 0.12:
                L.fx.append(ev(2, max(T0, ws - 0.25), we + 0.1, 'FX', nm, f"\\an7\\pos({ox:.1f},{oy:.1f})\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}"
                               f"\\bord0\\shad0\\1c{bgr(edge)}\\blur6\\alpha&HFF&\\t(0,250,\\alpha&H90&)\\t({int((we - max(T0, ws - 0.25)) * 1000)},"
                               f"{int((we + 0.1 - max(T0, ws - 0.25)) * 1000)},\\alpha&HFF&){cl}\\p1", D))
                _write_frames(L, lyn, X, lines, ws, we, ghost, 0.1 * X.S, D, col)
            elif st_in == 'bloom':                        # an ink blot that tightens into the glyph
                L.fx.append(ev(3, ws, we, 'FX', lyn, f"\\an7\\pos({ox:.1f},{oy:.1f})\\fscx{kx * 135:.1f}\\fscy{ky * 135:.1f}{ghost}\\blur9\\alpha&HFF&"
                               f"\\t(0,{d},0.6,\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}\\blur0\\alpha&H00&\\1a&H78&){cl}\\p1", D))
            elif st_in == 'rise':                         # comes up out of the line it stands on
                L.fx.append(ev(3, ws, we, 'FX', lyn, f"\\an7\\move({ox:.1f},{oy + 0.55 * em:.1f},{ox:.1f},{oy:.1f},0,{d})\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}"
                               f"{ghost}\\clip({x0b:.0f},{y0b - 0.6 * em:.0f},{x1b:.0f},{y1b:.0f})\\alpha&HFF&\\t(0,{d},0.5,\\alpha&H00&\\1a&H78&)\\p1", D))
            elif st_in == 'drop':                         # falls in from above with a small swing
                fz = rnd.choice((-1, 1)) * rnd.uniform(8, 16)
                L.fx.append(ev(3, ws, we, 'FX', lyn, f"\\an7\\move({ox:.1f},{oy - 0.7 * em:.1f},{ox:.1f},{oy:.1f},0,{d})\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}"
                               f"{ghost}\\frz{fz:.1f}\\alpha&HFF&\\t(0,{d},0.4,\\frz0\\alpha&H00&\\1a&H78&){cl}\\p1", D))
            else:                                         # slice: three strips slide in from alternate sides
                k3 = 3
                for s in range(k3):
                    ya, yb = y0b + (y1b - y0b) * s / k3, y0b + (y1b - y0b) * (s + 1) / k3
                    sd = (1 if (s + i) % 2 else -1) * 0.8 * em
                    dl = int(s * 60)
                    L.fx.append(ev(3, ws, we, 'FX', lyn, f"\\an7\\move({ox + sd:.1f},{oy:.1f},{ox:.1f},{oy:.1f},{dl},{d})\\fscx{kx * 100:.1f}\\fscy{ky * 100:.1f}"
                                   f"{ghost}\\clip({x0b - em:.0f},{ya:.0f},{x1b + em:.0f},{yb + 0.5:.0f})\\alpha&HFF&\\t({dl},{d},\\alpha&H00&\\1a&H78&)\\p1", D))
            if st_in == 'brush' and not (lines and we - ws > 0.12):
                we = ws
            # ---- the sung moment
            a0 = max(we, g.a - 0.02)
            dur = max(0.24, min(0.9, g.b - g.a))
            e1 = g.t_out + 0.3
            e0 = max(g.b + 0.05, min(e1 - 0.65, max(g.b + 0.2, e1 - 1.25 + 0.5 * i / n)))
            e0 = max(e0, a0 + 0.3)
            A.follow(L.fx, lyn, 3, g, we, a0, X.polys, ghost)
            sd = {'punch': 0.0, 'flip': 0.26, 'stamp': 0.14, 'shine': 0.0, 'gather': 0.0}[st_sing]
            po = X.pose(a0)
            cx, cy = po[0] + (X.bx0 + X.bx1) / 2 * po[2], po[1] + (X.by0 + X.by1) / 2 * po[3]
            if st_sing == 'flip':
                at(X, a0, f"\\fry90\\t(0,{int(sd * 1000)},0.6,\\fry0)", 3, a0, a0 + sd, lyn, body, D)
            elif st_sing == 'stamp':
                at(X, a0, f"\\fscx{po[2] * 160:.1f}\\fscy{po[3] * 160:.1f}\\alpha&HFF&\\t(0,{int(sd * 1000)},1.6,\\fscx{po[2] * 100:.1f}\\fscy{po[3] * 100:.1f}\\alpha&H00&)", 3, a0, a0 + sd, lyn, body, D)
                ring = [_circle(0, 0, 0.62 * em, 40)]
                inner = [list(reversed(_circle(0, 0, 0.62 * em - 2.2, 40)))]
                L.fx.append(ev(2, a0 + sd * 0.8, a0 + sd + 0.45, 'FX', nm, f"\\an7\\pos({cx:.1f},{cy:.1f})\\bord0\\shad0\\1c{bgr(col)}\\fscx60\\fscy60\\t(0,450,0.7,\\fscx135\\fscy135\\alpha&HFF&){cl}\\p1",
                               _d(ring + inner)))
                for k in range(4):
                    an = rnd.uniform(0, 2 * math.pi)
                    L.fx.append(ev(2, a0 + sd, a0 + sd + 0.4, 'FX', nm, f"\\an7\\move({cx:.1f},{cy:.1f},{cx + math.cos(an) * em * 0.75:.1f},{cy + math.sin(an) * em * 0.75:.1f})"
                                   f"\\bord0\\shad0\\1c{bgr(col)}\\fad(0,250){cl}\\p1", _d([_circle(0, 0, em * 0.05, 8)])))
            if sd:
                A.follow(L.fx, lyn, 3, g, a0 + sd, e0, X.polys, body)
            else:
                A.follow(L.fx, lyn, 3, g, a0, e0, X.polys, body)
            if st_sing == 'punch':                        # an echo of the glyph collapses onto it
                for k, (sc, ln) in enumerate(((1.55, 0.2), (1.3, 0.26))):
                    at(X, a0, f"\\fscx{po[2] * sc * 100:.1f}\\fscy{po[3] * sc * 100:.1f}\\alpha&H60&\\t(0,{int(ln * 1000)},0.7,\\fscx{po[2] * 100:.1f}\\fscy{po[3] * 100:.1f}\\alpha&HFF&)",
                       5, a0 + 0.04 * k, a0 + 0.04 * k + ln, nm, f"\\bord0\\shad0\\1c{bgr(col)}\\blur1.5", D)
            elif st_sing == 'shine':                      # a crisp band of light crosses the glyph
                fr = _frames(a0 + 0.05, a0 + 0.45)
                hw = (X.bx1 - X.bx0) / 2 * po[2] + 0.3 * em
                for fa, fb in zip(fr, fr[1:]):
                    u = (fa - a0 - 0.05) / 0.4
                    bxc = cx - hw + 2 * hw * u
                    w2 = 0.12 * em
                    sk = 0.45 * em
                    poly = f"m {bxc - w2 + sk:.0f} {cy - em:.0f} l {bxc + w2 + sk:.0f} {cy - em:.0f} l {bxc + w2 - sk:.0f} {cy + em:.0f} l {bxc - w2 - sk:.0f} {cy + em:.0f}"
                    ox2, oy2, kx2, ky2 = X.pose(fa)
                    L.fx.append(ev(5, fa, fb, 'FX', nm, f"\\an7\\pos({ox2:.1f},{oy2:.1f})\\fscx{kx2 * 100:.1f}\\fscy{ky2 * 100:.1f}\\bord0\\shad0\\1c&HFFFFFF&\\clip({poly})\\p1", D))
            elif st_sing == 'gather':                     # sparks of the line's colour gather into the glyph
                for k in range(6):
                    an = 2 * math.pi * k / 6 + rnd.uniform(-0.3, 0.3)
                    rr = em * rnd.uniform(0.75, 1.0)
                    L.fx.append(ev(5, a0 - 0.22, a0 + 0.02, 'FX', nm, f"\\an7\\move({cx + math.cos(an) * rr:.1f},{cy + math.sin(an) * rr:.1f},{cx:.1f},{cy:.1f})"
                                   f"\\bord0\\shad0\\1c{bgr(col)}\\blur0.6\\fad(60,0){cl}\\p1", _d([_spark4(0, 0, em * 0.09)])))
                at(X, a0, f"\\alpha&H40&\\t(0,300,\\alpha&HFF&\\fscx{po[2] * 118:.1f}\\fscy{po[3] * 118:.1f})", 2, a0, a0 + 0.3, nm, f"\\bord0\\shad0\\1c{bgr(col)}\\blur4", D)
            fill = f"\\1img({tex})" if tex else f"\\1c{bgr(col)}"
            wa = a0 + (sd * 0.7 if sd else 0.0)
            if wa < e0:
                hw = (X.bx1 - X.bx0) / 2 * po[2] * 1.2 + 6
                y0 = po[1] + X.by0 * po[3] - 14
                y1 = po[1] + X.by1 * po[3] + 8

                def wipe(s0, s1, a0=wa, dur=dur, cxm=cx, hw=hw, y0=y0, y1=y1):
                    fa = max(0.0, min(1.0, (s0 - a0) / dur))
                    fb = max(0.0, min(1.0, (s1 - a0) / dur))
                    xa, xb = cxm - hw + 2 * hw * fa, cxm - hw + 2 * hw * fb
                    if fa >= 1:
                        return ''
                    return (f"\\clip({cxm - hw:.0f},{y0:.0f},{xa + 1:.0f},{y1:.0f})"
                            f"\\t(0,{int(max(0.01, min(s1, a0 + dur) - s0) * 1000)},\\clip({cxm - hw:.0f},{y0:.0f},{xb + 1:.0f},{y1:.0f}))")
                A.follow(L.fx, nm, 4, g, wa, e0, X.polys, f"\\bord0{fill}", anim=wipe)
            # ---- exit
            xo, yo, kx2, ky2 = X.pose(e0)
            dd = int((e1 - e0) * 1000)
            gx, gy = xo + (X.bx0 + X.bx1) / 2 * kx2, yo + (X.by0 + X.by1) / 2 * ky2
            layers = ((3, body, lyn), (4, f"\\bord0{fill}", nm))
            pos = f"\\fscx{kx2 * 100:.1f}\\fscy{ky2 * 100:.1f}"
            if st_out == 'dust':                          # the glyph thins out and blows away as fine dust
                for lay, tg, nmx in layers:
                    L.fx.append(ev(lay, e0, e1, 'FX', nmx, f"\\an7\\move({xo:.1f},{yo:.1f},{xo + 0.1 * em:.1f},{yo - 0.05 * em:.1f})" + pos + tg +
                                   f"\\t(0,{dd},0.6,\\alpha&HFF&\\blur2.5){cl}\\p1", D))
                pts = []
                tries = 0
                while len(pts) < 16 and tries < 400:
                    tries += 1
                    qx, qy = rnd.uniform(X.bx0, X.bx1), rnd.uniform(X.by0, X.by1)
                    ins = False
                    for pp in X.polys:
                        j = len(pp) - 1
                        for k in range(len(pp)):
                            if (pp[k][1] > qy) != (pp[j][1] > qy) and qx < (pp[j][0] - pp[k][0]) * (qy - pp[k][1]) / (pp[j][1] - pp[k][1] + 1e-9) + pp[k][0]:
                                ins = not ins
                            j = k
                    if ins:
                        pts.append((xo + qx * kx2, yo + qy * ky2))
                for k, (qx, qy) in enumerate(pts):
                    t_a = e0 + (e1 - e0) * 0.5 * (qx - (xo + X.bx0 * kx2)) / max(1.0, (X.bx1 - X.bx0) * kx2)
                    dx_, dy_ = rnd.uniform(0.5, 1.2) * em, -rnd.uniform(0.2, 0.7) * em
                    L.fx.append(ev(5, t_a, t_a + 0.7, 'FX', nm, f"\\an7\\move({qx:.1f},{qy:.1f},{qx + dx_:.1f},{qy + dy_:.1f})"
                                   f"\\bord0\\shad0\\1c{bgr(col if k % 3 else WHITE)}\\blur0.5\\fad(60,450){cl}\\p1", _d([_circle(0, 0, rnd.uniform(1.2, 2.4), 6)])))
            elif st_out == 'burn':                        # burns away from the bottom, embers rise
                ya, yb = yo + X.by0 * ky2 - 4, yo + X.by1 * ky2 + 4
                xa, xb = xo + X.bx0 * kx2 - 4, xo + X.bx1 * kx2 + 4
                for lay, tg, nmx in layers:
                    L.fx.append(ev(lay, e0, e1, 'FX', nmx, f"\\an7\\pos({xo:.1f},{yo:.1f})" + pos + tg +
                                   f"\\clip({xa:.0f},{ya - 30:.0f},{xb:.0f},{yb:.0f})\\t(0,{dd},\\clip({xa:.0f},{ya - 30:.0f},{xb:.0f},{ya:.0f}))\\p1", D))
                L.fx.append(ev(5, e0, e1, 'FX', nm, f"\\an7\\pos({xo:.1f},{yo:.1f})" + pos + f"\\bord0\\shad0\\1c&H40A0FF&\\blur1.2"
                               f"\\clip({xa:.0f},{yb - 3:.0f},{xb:.0f},{yb:.0f})\\t(0,{dd},\\clip({xa:.0f},{ya - 3:.0f},{xb:.0f},{ya:.0f}))\\p1", D))
                for k in range(5):
                    ex = rnd.uniform(xa, xb)
                    t_a = e0 + (e1 - e0) * k / 5
                    eyy = yb - (yb - ya) * k / 5
                    L.fx.append(ev(5, t_a, t_a + 0.6, 'FX', nm, f"\\an7\\move({ex:.1f},{eyy:.1f},{ex + rnd.uniform(-8, 8):.1f},{eyy - 0.7 * em:.1f})"
                                   f"\\bord0\\shad0\\1c&H40B0FF&\\blur0.8\\fad(0,400){cl}\\p1", _d([_circle(0, 0, 2.2, 6)])))
            else:
                mv = {'petal': (0.06, -0.22), 'wind': (0.85, -0.05), 'sink': (0.0, 0.3), 'ink': (0.0, 0.08)}[st_out]
                tt = {'petal': f"\\blur5\\alpha&HFF&\\fscx{kx2 * 106:.1f}\\fscy{ky2 * 106:.1f}",
                      'wind': f"\\fax-0.35\\blur3\\alpha&HFF&\\fscx{kx2 * 112:.1f}",
                      'sink': f"\\fscy{ky2 * 55:.1f}\\fscx{kx2 * 92:.1f}\\blur2\\alpha&HFF&",
                      'ink': f"\\1c{bgr(edge)}\\3c{bgr(edge)}\\blur12\\alpha&HFF&\\fscx{kx2 * 118:.1f}\\fscy{ky2 * 118:.1f}"}[st_out]
                for lay, tg, nmx in layers:
                    L.fx.append(ev(lay, e0, e1, 'FX', nmx, f"\\an7\\move({xo:.1f},{yo:.1f},{xo + mv[0] * em:.1f},{yo + mv[1] * em:.1f})"
                                   + pos + tg + f"\\t(0,{dd},0.7,{tt}){cl}\\p1", D))
                if st_out == 'petal':
                    for k in range(4):
                        ang = -math.pi / 2 + (k - 1.5) * 0.5 + 0.2 * math.sin(i * 7 + k)
                        sx0, sy0 = gx + (k - 1.5) * em * 0.16, gy - em * 0.3
                        dist = em * (0.9 + 0.15 * ((k * 5 + i) % 4))
                        Dp = poly_d(_petal(0, 0, k + i, 1.0, em * 0.15)) + "{\\p0}"
                        t_a = e0 + 0.04 * k
                        L.fx.append(ev(24, t_a, t_a + 0.75, 'FX', nm, f"\\an7\\move({sx0:.1f},{sy0:.1f},{sx0 + math.cos(ang) * dist:.1f},{sy0 + math.sin(ang) * dist:.1f})"
                                       f"\\bord0.6\\3c{bgr(edge)}\\1c{bgr(col if k % 2 else WHITE)}\\frz{k * 50 + i * 20}\\t(\\frz{k * 50 + i * 20 + 80})\\fad(100,380)\\p1", Dp))
                elif st_out == 'wind':
                    for k in range(3):
                        yy = gy + (k - 1) * 0.25 * em
                        L.fx.append(ev(5, e0 + 0.05 * k, e0 + 0.05 * k + 0.45, 'FX', nm, f"\\an7\\move({gx - 0.3 * em:.1f},{yy:.1f},{gx + 1.1 * em:.1f},{yy:.1f})"
                                       f"\\bord0\\shad0\\1c{bgr(WHITE)}\\blur1\\alpha&H70&\\fad(80,200){cl}\\p1",
                                       _d([_orient([(0, -1), (0.6 * em, -0.4), (0.6 * em, 0.4), (0, 1)])])))
            # ---- the ruby: in with the line's own entrance, a hop and a glint when sung, out with its glyph
            rt = we
            for r in list(getattr(g, '_rb', g.rubies)):
                R = _Ruby(X, r, P)
                if not R.polys:
                    continue
                Dr = ''.join(poly_d(p) for p in R.polys) + "{\\p0}"
                rw0 = rt
                rw1 = min(rt + 0.35, max(rt + 0.18, g.a - 0.03))
                rt = rw0 + 0.07
                cx0, cy0, kx0, ky0 = R.off(rw0)
                dr = int((rw1 - rw0) * 1000)
                sc = f"\\fscx{kx0 * 100:.1f}\\fscy{ky0 * 100:.1f}"
                if st_rb == 'drop':
                    tg = f"\\an7\\move({cx0:.1f},{cy0 - 16:.1f},{cx0:.1f},{cy0:.1f},0,{dr}){sc}{rbody}\\alpha&HFF&\\t(0,{dr},0.5,\\alpha&H00&)"
                elif st_rb == 'pop':
                    tg = f"\\an7\\pos({cx0:.1f},{cy0:.1f})\\fscx0\\fscy0{rbody}\\t(0,{dr},0.5,{sc})"
                else:
                    tg = f"\\an7\\move({cx0 - 10:.1f},{cy0:.1f},{cx0:.1f},{cy0:.1f},0,{dr}){sc}{rbody}\\alpha&HFF&\\blur3\\t(0,{dr},\\alpha&H00&\\blur0)"
                L.fx.append(ev(23, rw0, rw1, 'FX', lyn, tg + "\\p1", Dr))
                ra = max(rw1, r.a)
                cx1, cy1, kx1, ky1 = R.off(rw1)
                if ra - rw1 > 0.01:
                    L.fx.append(ev(23, rw1, ra, 'FX', lyn, f"\\an7\\pos({cx1:.1f},{cy1:.1f})\\fscx{kx1 * 100:.1f}\\fscy{ky1 * 100:.1f}{rbody}\\p1", Dr))
                re0 = max(ra + 0.36, e0)
                cxa, cya, kxa, kya = R.off(ra)
                h1 = 0.14
                L.fx.append(ev(23, ra, ra + h1, 'FX', lyn, f"\\an7\\move({cxa:.1f},{cya:.1f},{cxa:.1f},{cya - 8:.1f}){rbody}\\fscx{kxa * 100:.1f}\\fscy{kya * 100:.1f}"
                               f"\\t(0,{int(h1 * 1000)},\\1c{bgr(col)}\\fscx{kxa * 128:.1f}\\fscy{kya * 128:.1f})\\p1", Dr))
                L.fx.append(ev(23, ra + h1, ra + 0.36, 'FX', lyn, f"\\an7\\move({cxa:.1f},{cya - 8:.1f},{cxa:.1f},{cya:.1f}){rbody}\\1c{bgr(col)}\\fscx{kxa * 128:.1f}\\fscy{kya * 128:.1f}"
                               f"\\t(0,220,0.6,\\fscx{kxa * 100:.1f}\\fscy{kya * 100:.1f})\\p1", Dr))
                L.fx.append(ev(25, ra + 0.02, ra + 0.4, 'FX', nm, f"\\an7\\pos({cxa + 9:.1f},{cya - 9:.1f})\\bord0\\shad0\\1c&HFFFFFF&\\3c{bgr(col)}\\fscx40\\fscy40"
                               f"\\t(0,150,\\fscx100\\fscy100)\\t(150,380,\\fscx30\\fscy30\\alpha&HFF&)\\frz0\\t(\\frz60){cl}\\p1", _d([_spark4(0, 0, 6)])))
                if re0 < e1:
                    cxb, cyb, kxb, kyb = R.off(re0)
                    L.fx.append(ev(23, ra + 0.36, re0, 'FX', lyn, f"\\an7\\pos({cxb:.1f},{cyb:.1f})\\fscx{kxb * 100:.1f}\\fscy{kyb * 100:.1f}{rbody}\\1c{bgr(col)}\\p1", Dr)) if re0 - ra - 0.36 > 0.01 else None
                    L.fx.append(ev(23, re0, e1, 'FX', lyn, f"\\an7\\move({cxb:.1f},{cyb:.1f},{cxb:.1f},{cyb - 10:.1f})\\fscx{kxb * 100:.1f}\\fscy{kyb * 100:.1f}{rbody}\\1c{bgr(col)}"
                                   f"\\t(0,{int((e1 - re0) * 1000)},\\alpha&HFF&\\blur3)\\p1", Dr))
    _late(L, late)


# ---------------------------------------------------------------- 字标: the card lockup (MV title)

LOCK = {'環': [(1.28, 0.0, -0.16), (1.06, 0.0, 0.12), (1.06, 0.0, -0.04), (0.98, 0.0, 0.14)]}   # (scale, dx em, dy em)


def _ring(cx, cy, R, w, a0, a1, n=96):
    o, i = [], []
    for k in range(n + 1):
        t = k / n
        a = a0 + (a1 - a0) * t
        ww = w * min(1, t * 6, (1 - t) * 6) + 0.6
        o.append((cx + (R + ww / 2) * math.cos(a), cy + (R + ww / 2) * math.sin(a)))
        i.append((cx + (R - ww / 2) * math.cos(a), cy + (R - ww / 2) * math.sin(a)))
    return _orient(o + i[::-1])


def _drop(x, y, ang, s, curl=1):
    hr = s * 0.42
    head = [(x + hr * math.cos(2 * math.pi * k / 16), y + hr * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    Lp, Rp = [], []
    for k in range(19):
        t = k / 18
        a = ang + curl * 2.4 * t ** 1.5
        dist = s * 1.9 * t
        px = x + math.cos(ang) * dist * (1 - .3 * t) + math.cos(a) * dist * .3
        py = y + math.sin(ang) * dist * (1 - .3 * t) + math.sin(a) * dist * .3
        w = hr * (1 - t) ** 1.2 + 0.5
        nx, ny = -math.sin(a), math.cos(a)
        Lp.append((px + nx * w, py + ny * w))
        Rp.append((px - nx * w, py - ny * w))
    return [_orient(head), _orient(Lp + Rp[::-1])]


def _rot(polys, cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return [[(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in p] for p in polys]


def _sizes(P, name):
    d = os.path.join(P.get('proj', ''), 'art')
    return sorted(int(f[len(name) + 1:-4]) for f in os.listdir(d) if f.startswith(name + '_') and f[len(name) + 1:-4].isdigit())


def V_lockup(c):
    """字标·環·<秒>×4[·#色×4][·<图名>×4]: see the module doc."""
    L, P = c.line, c.P
    preset = c.arg(0)
    rest = list(c.args[1:])
    times = [float(a) for a in rest if a[:1].isdigit()]
    cols = [hexrgb(a) for a in rest if a.startswith('#')]
    icons = [a for a in rest if not a[:1].isdigit() and not a.startswith('#')]
    gl = _real(c.span)
    spec = LOCK.get(preset)
    if not spec or len(gl) != len(spec):
        raise ValueError(f'字标·{preset}: needs {len(spec or [])} glyphs')
    nm = c.name
    reading = []
    for g in gl:
        reading += [(r, g) for r in g.rubies]
        g._rb = []                                        # the reading goes on the ring instead
    em = gl[0].w if gl[0].w else 60
    grow = [(s - 1) * em for s, _, _ in spec]
    total = sum(grow)
    allg = _real(L.glyphs)
    i0 = allg.index(gl[0])
    acc = 0.0
    shift = {}
    for k, g in enumerate(allg):
        if i0 <= k < i0 + len(gl):
            j = k - i0
            shift[id(g)] = acc + grow[j] / 2 - total / 2
            acc += grow[j]
        else:
            shift[id(g)] = (acc if k >= i0 + len(gl) else 0.0) - total / 2
    for k, g in enumerate(allg):
        dx = shift[id(g)]
        sc, ddx, ddy = (spec[k - i0] if i0 <= k < i0 + len(gl) else (1.0, 0.0, 0.0))
        g.tracks.append(kf((g.t_in - 0.05, dict(dx=dx + ddx * em, dy=ddy * em, sx=sc - 1, sy=sc - 1)),
                           (g.t_end + 1.0, dict(dx=dx + ddx * em, dy=ddy * em, sx=sc - 1, sy=sc - 1))))

    def late():
        ly = sum(g.y for g in allg) / len(allg)
        bx0, by0, bx1, by1 = _box(P, ly)
        cl = '\\clip(%d,%d,%d,%d)' % (bx0, by0, bx1, by1)
        Tb = times or [g.a for g in gl]
        Tl = min(g.t_out for g in gl)
        xs = [(A.total(g.tracks, Tb[-1])['dx'] + g.x) for g in gl]
        ys = [(A.total(g.tracks, Tb[-1])['dy'] + g.y) for g in gl]
        RC = ((xs[1] + xs[2]) / 2, (ys[1] + ys[2]) / 2 + 4)
        R = min(0.9 * em * 1.5, RC[1] - by0 - 26)
        texp = getattr(L, '_tex', None) or 'art/tx_marble.png'
        A0, A1 = math.radians(125), math.radians(455)
        t0, t3 = min(g.t_in for g in gl) + 0.15, Tb[-1] + 0.05
        fr = _frames(t0, t3)
        for a, b in zip(fr, fr[1:]):
            f = _ease((a - t0) / (t3 - t0))
            rp = _ring(RC[0], RC[1], R, 6.5, A0, A0 + (A1 - A0) * max(.02, f))
            L.fx.append(ev(1, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\bord1.2\\3c{bgr(EDGE)}\\shad0\\1img({texp}){cl}\\p1", _d([rp])))
        rp = _ring(RC[0], RC[1], R, 6.5, A0, A1)
        L.fx.append(ev(1, t3, Tl, 'FX', nm, f"\\an7\\pos(0,0)\\bord1.2\\3c{bgr(EDGE)}\\shad2\\4a&H90&\\1img({texp})\\fad(0,400){cl}\\p1", _d([rp])))
        for k, (ang, s, cu) in enumerate([(95, 22, 1), (150, 17, -1), (322, 20, -1), (20, 16, 1), (60, 13, -1)]):
            an = math.radians(ang)
            x, y = RC[0] + R * math.cos(an), RC[1] + R * math.sin(an)
            ta = t3 + 0.04 * k
            for fa, fb in zip(_frames(ta, ta + 0.3), _frames(ta, ta + 0.3)[1:]):
                gsc = _ease((fa - ta) / 0.24) * 1.12 if fa - ta < 0.24 else 1.0
                L.fx.append(ev(1, fa, fb, 'FX', nm, f"\\an7\\pos(0,0)\\bord1\\3c{bgr(EDGE)}\\shad0\\1img({texp}){cl}\\p1",
                               _d(_drop(x, y, an + cu * 0.4, s * gsc, cu))))
            L.fx.append(ev(1, ta + 0.3, Tl, 'FX', nm, f"\\an7\\pos(0,0)\\bord1\\3c{bgr(EDGE)}\\shad2\\4a&H90&\\1img({texp})\\fad(0,400){cl}\\p1",
                           _d(_drop(x, y, an + cu * 0.4, s, cu))))
        # the reading along the top of the ring, written in with the ring, lit as it is sung
        col = palette(getattr(L, 'color', (200, 72, 106)))['sung']
        chars = [(ch, r) for r, g in reading for ch in r.ch]
        n = len(chars)
        if n:
            X0 = _Ctx(L, nm, gl[0], P, cl)
            name = P['fonts']['RB'][0] if 'fonts' in P else 'ShipporiMinchoB1-Bold.ttf'
            path = os.path.join(P.get('fontdir', A.FONTS), name)
            Rr = R + 19
            gx_of = {id(g): A.total(g.tracks, Tb[-1])['dx'] + g.x for g in gl}
            gy_of = {id(g): A.total(g.tracks, Tb[-1])['dy'] + g.y for g in gl}
            gs_of = {id(g): 1 + A.total(g.tracks, Tb[-1])['sy'] for g in gl}
            per = {}
            for ch, r in chars:
                per.setdefault(id(next(g for rr, g in reading if rr is r)), []).append((ch, r))
            place = []
            for g in gl:
                cs = per.get(id(g), [])
                m = len(cs)
                for j, (ch, r) in enumerate(cs):
                    x = gx_of[id(g)] + (j - (m - 1) / 2) * 23
                    dxr = (x - RC[0]) / Rr
                    if abs(dxr) < 0.93:                   # on the ring, right above its glyph
                        th = -math.pi / 2 + math.asin(dxr)
                        px, py = RC[0] + Rr * math.cos(th), RC[1] + Rr * math.sin(th)
                        top = gy_of[id(g)] - 0.62 * em * gs_of[id(g)] - 14
                        if py > top:
                            py, th = top, -math.pi / 2
                    else:
                        th = -math.pi / 2
                        px, py = x, gy_of[id(g)] - 0.62 * em * gs_of[id(g)] - 14
                    place.append((ch, r, th, px, py))
            for k, (ch, r, th, px, py) in enumerate(place):
                try:
                    pol = [p for cp in A._outline(path, ch, 26.0) for p in cp.polys()]
                except Exception:
                    pol = []
                if not pol:
                    continue
                Dk = _d(_rot(pol, px, py, th + math.pi / 2))
                tw = t0 + (t3 - t0) * (k + 1) / (n + 1)
                ra = r.a + (r.b - r.a) * (r.ch.index(ch) / max(1, len(r.ch)))
                rb = r.a + (r.b - r.a) * ((r.ch.index(ch) + 1) / max(1, len(r.ch)))
                base = f"\\an7\\pos(0,0)\\1c{bgr(WHITE)}\\bord1.3\\3c{bgr(EDGE)}\\shad1\\4a&H88&{cl}"
                L.fx.append(ev(23, tw, max(tw + 0.05, ra), 'FX', nm, base + "\\fad(160,0)\\p1", Dk))
                L.fx.append(ev(23, max(tw + 0.05, ra), Tl, 'FX', nm, base + f"\\t(0,{int(max(0.1, rb - ra) * 1000)},\\1c{bgr(col)})\\fad(0,400)\\p1", Dk))
                L.fx.append(ev(25, ra + 0.02, ra + 0.4, 'FX', nm, f"\\an7\\pos({px + 9:.1f},{py - 9:.1f})\\bord0\\shad0\\1c&HFFFFFF&\\fscx40\\fscy40"
                               f"\\t(0,150,\\fscx100\\fscy100)\\t(150,380,\\fscx30\\fscy30\\alpha&HFF&){cl}\\p1", _d([_spark4(0, 0, 6)])))
        # the card's flower opens on the ring beside each glyph on its beat, then sways
        for k, (g, t) in enumerate(zip(gl, Tb)):
            if k < len(cols):
                X = _Ctx(L, nm, g, P, cl)
                if X.polys:
                    A.follow(L.fx, nm, 1, g, t - 0.05, min(Tl, t + 0.7), X.polys, f"\\1c{bgr(cols[k])}\\3c{bgr(cols[k])}\\bord6\\blur7\\fad(80,500){cl}")
            if k < len(icons):
                ws = _sizes(P, icons[k])
                if not ws:
                    continue
                an = math.radians([150, 118, 62, 30][k])
                ix, iy = RC[0] + (R + 10) * math.cos(an), RC[1] + (R + 10) * math.sin(an)
                fr = _frames(t, Tl)
                for a, b in zip(fr, fr[1:]):
                    u = (a - t) / 0.25
                    w = ws[min(len(ws) - 1, int(max(0, u) * (len(ws) - 1) + 0.5))]
                    png = f'art/{icons[k]}_{w}.png'
                    iw, ih = _size(P, png)
                    sway = 2.0 * math.sin((a - t) * 2.4 + k)
                    out = min(1.0, (Tl - a) / 0.4)
                    L.fx.append(ev(2, a, b, 'FX', nm, f"\\an7\\pos({ix - iw / 2 + sway:.1f},{iy - ih / 2:.1f})\\bord0\\shad0\\1img({png})"
                                   f"\\alpha&H{int(255 * (1 - out)):02X}&{cl}\\p1", f"m 0 0 l {iw} 0 l {iw} {ih} l 0 {ih}"))
    _late(L, late)


# ---------------------------------------------------------------- 景: a painted motif held long enough to be seen

BARK, BARK_EDGE = (92, 62, 54), (40, 24, 22)
BLOSSOM, BLOSSOM_EDGE, BLOSSOM_CORE = (252, 214, 226), (196, 110, 140), (240, 150, 170)


def _tree(root, up, h, side, rnd):
    """a cherry tree as polylines in glyph-free space: trunk from root going up, branches leaning inward over the line."""
    trunk = [(root[0] + side * 6 * math.sin(t * 2.2), root[1] - h * t) for t in [i / 12 for i in range(13)]]
    br = []
    for k, (u, ln, ang) in enumerate([(0.45, 0.9, 0.55), (0.62, 1.1, 0.35), (0.78, 1.0, 0.7), (0.9, 0.7, 0.25), (0.55, 0.5, -0.5)]):
        p0 = trunk[int(u * 12)]
        a = -math.pi / 2 - side * (math.pi / 2 - ang) if ang > 0 else -math.pi / 2 + side * 0.6
        pts = [p0]
        L = ln * h * 0.6
        for i in range(1, 9):
            t = i / 8
            aa = a + side * 0.25 * math.sin(t * 2 + k)
            pts.append((p0[0] + math.cos(aa) * L * t, p0[1] + math.sin(aa) * L * t + 6 * t * t))
        br.append((u, pts))
    return trunk, br


def _blossom(x, y, s, k):
    pet = []
    for j in range(5):
        a = 2 * math.pi * j / 5 + k
        pet.append(_petal(x + math.cos(a) * s * 0.45, y + math.sin(a) * s * 0.45, a + math.pi / 2, 1.0, s * 0.55))
    return pet


def V_scene(c):
    """景·<名>·<秒>·<秒>·<法>[·<dx>·<dy>]: see the module doc."""
    L, P = c.line, c.P
    name, t0, t1, mode = c.arg(0), float(c.arg(1)), float(c.arg(2)), c.arg(3)
    dx = float(c.arg(4)) if len(c.args) > 4 else 0.0
    dy = float(c.arg(5)) if len(c.args) > 5 else 0.0
    gl = _real(c.span)
    nm = c.name
    ws = _sizes(P, name) if mode != '树' else [1]
    if not ws:
        raise ValueError(f'景: art/{name}_<w>.png not found')

    def late():
        allg = _real(L.glyphs)
        em = max(g.w for g in allg) if allg else 60
        lx0 = min(g.x for g in allg) - em * 0.6
        lx1 = max(g.x for g in allg) + em * 0.6
        ly = sum(g.y for g in allg) / len(allg)
        top = ly - em * 1.05
        bx0, by0, bx1, by1 = _box(P, ly)
        cl = '\\clip(%d,%d,%d,%d)' % (bx0, by0, bx1, by1)
        room = top - by0
        cx = sum(g.x + A.total(g.tracks, t0)['dx'] for g in gl) / len(gl) + dx
        fr = _frames(t0, t1)

        def img(layer, a, b, png, x, y, al):
            iw, ih = _size(P, png)
            L.fx.append(ev(layer, a, b, 'FX', nm, f"\\an7\\pos({x - iw / 2:.1f},{y - ih / 2:.1f})\\bord0\\shad0"
                           f"\\1img({png})\\alpha&H{int(max(0, min(255, al))):02X}&{cl}\\p1", f"m 0 0 l {iw} 0 l {iw} {ih} l 0 {ih}"))

        def fit_side(maxh):
            roomx = (lx0 - bx0 - 10) if dx < 0 else (bx1 - lx1 - 10)
            ok = [w for w in ws if _size(P, f'art/{name}_{w}.png')[0] <= roomx and _size(P, f'art/{name}_{w}.png')[1] <= maxh]
            return ok or ws[:1]

        sidex = (lambda iw: lx0 - iw / 2 - 10) if dx < 0 else (lambda iw: lx1 + iw / 2 + 10)
        if mode == '树':
            side = -1 if dx < 0 else 1
            root = ((lx0 - 40) if side < 0 else (lx1 + 40), by1 - 8)
            root = (min(max(root[0], bx0 + 30), bx1 - 30), root[1])
            h = by1 - by0 - 30
            trunk, br = _tree(root, -1, h, -side, 0)
            grow = min(1.6, (t1 - t0) * 0.35)
            blooms = []
            for k, (u, pts) in enumerate(br):
                for j in range(2, 9, 1):
                    blooms.append((k, j, pts[j], t0 + grow * (0.55 + 0.1 * k) + 0.06 * j))
            petals = []
            for k in range(9):
                bx, byy = blooms[k * 2 % len(blooms)][2]
                petals.append(dict(s=(bx, byy), t0=t0 + grow + 0.35 * k, ph=k * 1.3))
            for a, b in zip(fr, fr[1:]):
                out = min(1.0, (t1 - a) / 0.6)
                alf = f"\\alpha&H{int(255 * (1 - out)):02X}&"
                sw = 0.012 * math.sin(a * 1.6)                             # the whole crown sways a little
                f = _ease((a - t0) / grow)
                tk = _cut(trunk, f)[0]
                shapes = _ribbon(tk, 13, 5) if len(tk) >= 2 else []
                for k, (u, pts) in enumerate(br):
                    fb = _ease((a - t0 - grow * u * 0.8) / (grow * 0.6))
                    if fb <= 0:
                        continue
                    pp = [(p[0] + (p[1] - root[1]) * sw, p[1]) for p in pts]
                    seg = _cut(pp, fb)[0]
                    if len(seg) >= 2:
                        shapes += _ribbon(seg, 6, 1.8)
                L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c{bgr(BARK)}\\3c{bgr(BARK_EDGE)}\\bord0.8\\blur0.5{alf}{cl}\\p1", _d(shapes)))
                fl, core = [], []
                for k, j, p, tb in blooms:
                    if a < tb:
                        continue
                    s = 13 * min(1.0, _ease((a - tb) / 0.25) * 1.1)
                    x = p[0] + (p[1] - root[1]) * sw
                    fl += _blossom(x, p[1], s, k + j)
                    core.append(_circle(x, p[1], s * 0.22, 8))
                if fl:
                    L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c{bgr(BLOSSOM)}\\3c{bgr(BLOSSOM_EDGE)}\\bord0.6\\blur0.4{alf}{cl}\\p1", _d(fl)))
                    L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c{bgr(BLOSSOM_CORE)}\\bord0\\blur0.6{alf}{cl}\\p1", _d(core)))
                pf = []
                for q in petals:                                           # petals drift down across the line
                    if a < q['t0']:
                        continue
                    v = (a - q['t0']) / 3.2
                    if v > 1:
                        continue
                    x = q['s'][0] - side * 420 * v + 18 * math.sin(q['ph'] + v * 9)
                    y = q['s'][1] + (by1 - 20 - q['s'][1]) * v
                    pf.append(_petal(x, y, q['ph'] + v * 3, math.cos(q['ph'] + v * 11) or 0.2, 8))
                if pf:
                    L.fx.append(ev(27, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c{bgr(BLOSSOM)}\\3c{bgr(BLOSSOM_EDGE)}\\bord0.5\\blur0.4{alf}{cl}\\p1", _d(pf)))
            return
        for a, b in zip(fr, fr[1:]):
            u = (a - t0) / max(0.01, t1 - t0)
            fin = _ease((a - t0) / 0.5)
            fout = min(1.0, (t1 - a) / 0.6)
            al = 255 * (1 - fout) if mode in ('吊', '长', '显') else 255 * (1 - fin * fout)
            if mode == '吊':                                               # drops on its cord and swings
                w = fit_side(by1 - by0 - 60)[-1]
                png = f'art/{name}_{w}.png'
                iw, ih = _size(P, png)
                ax = sidex(iw) + dy * 0
                drop = (ih * 0.6 + 50) * min(1.0, _ease((a - t0) / 0.7) * 1.06)
                ang = 0.10 * math.sin((a - t0) * 2.1) * math.exp(-(a - t0) * 0.15) + 0.03 * math.sin(a * 1.3)
                hx, hy = ax + math.sin(ang) * drop, by0 + 4 + math.cos(ang) * drop
                cord = _ribbon([(ax, by0 + 2), (hx, hy - ih / 2 + 4)], 1.2, 1.2)
                L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c&H202020&\\bord0\\alpha&H{int(al):02X}&{cl}\\p1", _d(cord)))
                img(0, a, b, png, hx, hy, al)
            elif mode == '长':                                             # a stem grows beside the line, the flower opens
                ok = fit_side(by1 - by0 - 50)
                f = _ease((a - t0) / 0.8)
                k = ok[min(len(ok) - 1, int(max(0, (a - t0 - 0.6) / 0.5) * (len(ok) - 1) + 0.5))]
                png = f'art/{name}_{k}.png'
                iw, ih = _size(P, png)
                base = (sidex(_size(P, f'art/{name}_{ok[-1]}.png')[0]), by1 - 6)
                hgt = (by1 - by0 - ih - 20) * f
                sway = 4 * math.sin(a * 1.7)
                stem = [(base[0] + sway * t * t, base[1] - hgt * t) for t in [i / 10 for i in range(11)]]
                L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c&H3A7A3C&\\3c&H143014&\\bord0.6\\alpha&H{int(al):02X}&{cl}\\p1",
                               _d(_ribbon(stem, 4, 2.4))))
                if a > t0 + 0.6:
                    img(0, a, b, png, stem[-1][0], stem[-1][1] - ih * 0.35, al)
            elif mode == '显':                                             # revealed bottom-up in light, then still
                w = fit_side(by1 - by0 - 20)[-1] if (dx != 0) else ([v for v in ws if _size(P, f'art/{name}_{v}.png')[1] <= room] or ws[:1])[-1]
                png = f'art/{name}_{w}.png'
                iw, ih = _size(P, png)
                x = sidex(iw) if dx != 0 else cx
                y = (ly - 10) if dx != 0 else top - ih / 2
                f = _ease((a - t0) / 0.7)
                ytop = y + ih / 2 - ih * f
                iwc = f"\\an7\\pos({x - iw / 2:.1f},{y - ih / 2:.1f})\\bord0\\shad0\\1img({png})\\alpha&H{int(al):02X}&\\clip({x - iw / 2 - 2:.0f},{max(by0, ytop):.0f},{x + iw / 2 + 2:.0f},{min(by1, y + ih / 2 + 2):.0f})\\p1"
                L.fx.append(ev(0, a, b, 'FX', nm, iwc, f"m 0 0 l {iw} 0 l {iw} {ih} l 0 {ih}"))
                if f < 1:
                    L.fx.append(ev(1, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\1c&HE8F8FF&\\bord0\\blur6\\alpha&H40&{cl}\\p1",
                                   _d([_orient([(x - iw / 2, ytop - 3), (x + iw / 2, ytop - 3), (x + iw / 2, ytop + 5), (x - iw / 2, ytop + 5)])])))
            elif mode in ('升', '漂', '立'):
                fit = [w for w in ws if _size(P, f'art/{name}_{w}.png')[1] <= room] or ws[:1]
                if mode == '立':
                    w = fit_side(by1 - by0 - 20)[-1]
                    iw, ih = _size(P, f'art/{name}_{w}.png')
                    x, y = sidex(iw), ly - 10 + 2 * math.sin(a * 1.5)
                elif mode == '升':
                    w = fit[min(len(fit) - 1, int(fin * (len(fit) - 1) + 0.5))]
                    iw, ih = _size(P, f'art/{name}_{w}.png')
                    x, y = cx, top - ih / 2 + (1 - fin) * 24 + 2 * math.sin(a * 2.2)
                else:
                    w = fit[-1]
                    iw, ih = _size(P, f'art/{name}_{w}.png')
                    x, y = lx0 + (lx1 - lx0) * u, top - ih / 2 + 6 * math.sin(a * 1.7)
                img(0, a, b, f'art/{name}_{w}.png', x, y, al)
            else:                                                          # 落
                small = ws[: max(1, len(ws) // 2)]
                for j in range(5):
                    tj = t0 + 0.22 * j
                    if a < tj:
                        continue
                    v = min(1.0, (a - tj) / 1.6)
                    e = v * v * (3 - 2 * v)
                    g = gl[j % len(gl)]
                    gx = g.x + A.total(g.tracks, a)['dx'] + (j - 2) * 9
                    gy = g.y + A.total(g.tracks, a)['dy'] - g.w * 0.45
                    sx_ = gx + math.sin(j * 2.1 + v * 6) * 22 * (1 - v)
                    sy_ = max(by0 + 20, gy - 120 * (1 - e)) if v < 1 else gy
                    img(27, a, b, f'art/{name}_{small[j % len(small)]}.png', sx_, sy_, al)
    _late(L, late)


# ---------------------------------------------------------------- 像: the protagonist's portrait beside the line

def V_portrait(c):
    """像·<图>·<秒>·<秒>[·左]: see the module doc."""
    L, P = c.line, c.P
    png0, t0, t1 = c.arg(0), float(c.arg(1)), float(c.arg(2))
    left = '左' in c.args
    nm = c.name

    def late():
        allg = _real(L.glyphs)
        em = max(g.w for g in allg) if allg else 60
        lx0 = min(g.x + A.total(g.tracks, t0)['dx'] for g in allg) - em * 0.6
        lx1 = max(g.x + A.total(g.tracks, t0)['dx'] for g in allg) + em * 0.6
        ly = sum(g.y for g in allg) / len(allg)
        bx0, by0, bx1, by1 = _box(P, ly)
        cl = '\\clip(%d,%d,%d,%d)' % (bx0, by0, bx1, by1)
        base = png0.rsplit('_', 1)[0]
        cands = sorted(int(f.rsplit('_', 1)[1][:-4]) for f in os.listdir(os.path.join(P.get('proj', ''), 'art'))
                       if f.startswith(os.path.basename(base) + '_') and f.rsplit('_', 1)[1][:-4].isdigit())
        best = None
        for sz in sorted(cands, reverse=True):
            Rm = min(sz / 2 - 3, (by1 - by0) / 2 - 12)
            for sd in ((True, False) if left else (False, True)):
                room = (lx0 - bx0) if sd else (bx1 - lx1)
                if room >= 2 * Rm + 40:
                    best = (sz, Rm, sd)
                    break
            if best:
                break
        if not best:
            return
        sz, Rm, sd = best
        png = f'{base}_{sz}.png'
        iw, ih = _size(P, png)
        cx = (lx0 - Rm - 26) if sd else (lx1 + Rm + 26)
        cy = (by0 + by1) / 2 - 8
        texp = getattr(L, '_tex', None) or 'art/tx_marble.png'
        fr = _frames(t0, t1)
        for a, b in zip(fr, fr[1:]):
            fo = _ease((a - t0) / 0.5)                                    # the ring draws round
            fi = _ease((a - t0 - 0.3) / 0.45)                              # then the picture opens like an iris
            fc = min(1.0, (t1 - a) / 0.45)
            bob = 1.5 * math.sin((a - t0) * 1.8)
            if fo > 0:
                rp = _ring(cx, cy + bob, Rm + 5, 5.5, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fo * fc)
                L.fx.append(ev(1, a, b, 'FX', nm, f"\\an7\\pos(0,0)\\bord1.1\\3c{bgr(EDGE)}\\shad2\\4a&H90&\\1img({texp}){cl}\\p1", _d([rp])))
            rr = (Rm + 2) * fi * fc
            if rr > 2:
                circ = ' '.join(('m ' if k == 0 else ('l ' if k == 1 else '')) + f"{cx + rr * math.cos(2 * math.pi * k / 40):.1f} {cy + bob + rr * math.sin(2 * math.pi * k / 40):.1f}" for k in range(40))
                L.fx.append(ev(0, a, b, 'FX', nm, f"\\an7\\pos({cx - iw / 2:.1f},{cy + bob - ih / 2:.1f})\\bord0\\shad0\\1img({png})\\clip({circ})\\p1",
                               f"m 0 0 l {iw} 0 l {iw} {ih} l 0 {ih}"))
    _late(L, late)


KACHOU5_VERBS = {'纹': V_texture, '字标': V_lockup, '景': V_scene, '像': V_portrait}
