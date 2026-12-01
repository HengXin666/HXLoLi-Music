"""kfx verbs: 物象字 and 结晶 (2026-11-24, first used on 罪恶王冠 OP2). Song-agnostic; the choice of word is the design's.

物象字 = the word turns into its thing with its own strokes, not with a picture beside it (用户 2026-11-24: 字本身带物象,
字形/笔画化为该物, 不是在旁边贴装饰). The glyph is read from the font as components (kfx_glyphart), the real glyph is
swapped for the drawn one for a window, and only the components that ARE the thing move:

    字雨   雨 雪 霧 ...  the small dots inside fall as raindrops on the beat and grow back (the word rains)
    字泪   涙 泣 ...     the left dots (氵) gather into one tear that runs down the radical and drips off
    字冠   罪 置 罰 ...  the top component (罒) rises, grows three points and a jewel in each window: a crown made of the
                         word's own head, then sits back down on the word on the sung beat and stays until the line leaves
    字染   手 紅 ...     the word is dyed from the top down and its strokes drip

结晶 (a show whose world crystallises: 罪恶王冠's Apocalypse Virus; any ice / frost / tear-turned-crystal line):

    晶径   path: the line is not there yet; each glyph crystallises out of a glyph-shaped crystal at its own note, left
           to right, and leaves a small crystal in the gap behind it, so the sung part of the line is a trail of crystal
    晶破   climax: the line arrives sealed in a slab of crystal facets that grows during the bars before it; on the beat
           nearest the screen's cut the slab bursts outward in shards, the words jump free, crystal dust falls after

Every drawing is clipped to the box the user keeps (lyric box + 5 %, kfx_check K2) and to the roof above the ruby.
No flashing, no spinning ring, nothing laid across another glyph: the moving parts are the glyph's own strokes."""
import math
from kfx_core import ev, bgr, mix, WHITE, BLACK, kf, total, clip_poly
from kfx_hit import add, poly_d, shake_line
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
import kfx_glyphart as A

ICE = (196, 232, 255)
VIOLET = (150, 96, 255)
GOLD = (236, 196, 106)
INORI = (232, 50, 74)


def _beat(c):
    return c.P.get('beat', 0) or 0.69


def _beats(c, t0, t1):
    return [t for t in (c.P.get('beats') or []) if t0 <= t < t1]


def _near_beat(c, t, lo=-0.25, hi=0.45):
    bs = [b for b in (c.P.get('beats') or []) if t + lo <= b <= t + hi]
    return min(bs, key=lambda b: abs(b - t)) if bs else t


def _roof(c, g):
    rb = min((r.oy for r in g.rubies), default=-g.size * 0.5 - 30)
    return g.y + rb - 22 - 40


def teardrop(w, L, n=18):
    """pointed top at (0, 0), round bottom at (0, L), widest w near 0.7 L."""
    return [(w * math.sin(t) * math.sin(t / 2), L * (1 - math.cos(t)) / 2) for t in [2 * math.pi * k / n for k in range(n)]]


def _layers(c, g, fill=None, glow=None):
    return A.skin_layers(c.line, fill or (g.tint or WHITE), g.glow if glow is None else glow)


def _draw(fx, name, lay, t0, t1, at, polys, tags, extra=''):
    fx.append(ev(lay, t0, t1, 'FX', name, f"\\an7\\pos({at[0]:.1f},{at[1]:.1f})\\shad0{tags}{extra}\\p1",
                 A.d_of(polys) + "{\\p0}"))


def _exit_move(g, t0, t1, skip):
    """where the real glyph goes during its exit (dx, dy, alpha), without the swap track: a drawn glyph follows it."""
    trs = [tr for tr in g.tracks if tr is not skip]
    a, b = total(trs, t0), total(trs, t1)
    return (a['dx'], a['dy']), (b['dx'], b['dy']), max(0.0, 1 + b['am'])


# ---------------------------------------------------------------- 物象字


# Agent Notes: 物象字 = 字自己的部件变成那个东西 (按形状选部件, swap 换下真字); 晶径 路径式, 晶破 高潮卡画面切点
# .agents/notes/implemented/feature/2026-11-24-kfx-glyph-forms-crystal-path.md
def V_glyph_rain(c):
    """字雨: 雨 rains. The small dots inside the glyph (the four of 雨) fall one after another on the half beats, each
    stretched into a raindrop that drops a few pixels and is gone; a new dot grows back in its place. Lasts while the
    word is held (at least 1.2 s), then the real glyph comes back."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    ds = sorted(A.dots(cs), key=lambda d: (round(d.c[1] / 8), d.c[0]))
    if not ds:
        return
    rest = [x for x in cs if x not in ds]
    a = g.a
    t1 = min(max(g.b, a + 1.2), g.t_out - 0.05)
    A.swap(g, a, t1)
    hb = _beat(c) / 2
    drops = []
    t = a + 0.02
    k = 0
    while t < t1 - 0.45:                               # two dots a half beat, alternating pairs: it reads as rain
        drops.append((t, ds[(2 * k) % len(ds)]))
        if len(ds) > 1:
            drops.append((t + 0.06, ds[(2 * k + 1) % len(ds)]))
        t += hb
        k += 1

    def late():
        fx, nm = c.line.fx, c.name
        at = A.pos(g, a - 0.07)
        cl = _clip(c)
        lay = _layers(c, g)
        for L_, tags in lay:
            _draw(fx, nm, L_, a - 0.06, t1 + 0.06, at, [p for x in rest for p in x.polys()], tags, f"\\fad(60,60){cl}")
        A.draw_ruby(fx, g, c.line, a - 0.06, t1 + 0.06, nm.replace('fx:', 'ly:'), c.P, at)
        for d in ds:
            mine = sorted(t for t, x in drops if x is d)
            spans, s = [], a - 0.06
            for td in mine:
                spans.append((s, td, s > a))          # (from, to, grows back first)
                s = td + 0.16
            spans.append((s, t1 + 0.06, s > a))
            for s0, s1, grow in spans:
                if s1 - s0 < 0.04:
                    continue
                gr = "\\fscx0\\fscy0\\t(0,200,0.6,\\fscx100\\fscy100)" if grow else "\\fad(60,0)" if s0 < a else ''
                out = "\\fad(0,60)" if s1 > t1 else ''
                loc = [[(x - d.c[0], y - d.c[1]) for x, y in p] for p in d.polys()]
                for L_, tags in lay:
                    _draw(fx, nm, L_, s0, s1, (at[0] + d.c[0], at[1] + d.c[1]), loc, tags, gr + out + cl)
            for td in mine:                            # the raindrop: thin, pointed on top, falls and is gone
                w, h = (d.box[2] - d.box[0]) * 0.7, (d.box[3] - d.box[1]) * 3.0
                dp = [(x, y - h * 0.45) for x, y in teardrop(w, h)]
                x0, y0 = at[0] + d.c[0], at[1] + d.c[1]
                for L_, tags in _layers(c, g, mix(g.tint or WHITE, ICE, .6)):
                    fx.append(ev(L_ + 1, td, td + 0.4, 'FX', nm, f"\\an7\\move({x0:.1f},{y0:.1f},{x0:.1f},{y0 + 40:.1f})\\shad0{tags}"
                                 f"\\fscy70\\t(0,120,\\fscy100)\\t(200,400,\\alpha&HFF&){cl}\\p1", poly_d(dp) + "{\\p0}"))
    _late(c.line, late)


def V_glyph_tear(c):
    """字泪: 涙 weeps. The dots of its water radical (氵, the left dots) are the tear: the top dot swells into a teardrop,
    runs down the radical taking the other dots into itself (each one shrinks away as the drop passes it, and the drop
    grows), hangs at the bottom of the glyph, and drips off. Then the dots come back one by one, top first."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    ds = sorted(A.left(A.dots(cs), 0.45), key=lambda d: d.c[1])
    if not ds:
        return
    rest = [x for x in cs if x not in ds]
    a = g.a
    bt = _beat(c)
    t1 = min(a + 3.2 * bt, g.t_out - 0.05)
    A.swap(g, a, t1)
    box = A.ink_box(cs)
    # the drop's path: top dot -> each dot -> below the bottom dot
    stops = [d.c for d in ds] + [(ds[-1].c[0] - 1, box[3] - 2)]
    t_sw = a + 0.45 * bt                               # swollen
    leg = (t1 - 0.9 * bt - t_sw) / len(ds)
    times = [t_sw + leg * k for k in range(len(stops))]   # arrival at each stop
    w0 = max(ds[0].box[2] - ds[0].box[0], ds[0].box[3] - ds[0].box[1]) * 0.95

    def late():
        fx, nm = c.line.fx, c.name
        at = A.pos(g, a - 0.07)
        cl = _clip(c)
        lay = _layers(c, g)
        for L_, tags in lay:
            _draw(fx, nm, L_, a - 0.06, t1 + 0.06, at, [p for x in rest for p in x.polys()], tags, f"\\fad(60,60){cl}")
        A.draw_ruby(fx, g, c.line, a - 0.06, t1 + 0.06, nm.replace('fx:', 'ly:'), c.P, at)
        t_back = times[-1] + 0.2
        for k, d in enumerate(ds):
            loc = [[(x - d.c[0], y - d.c[1]) for x, y in p] for p in d.polys()]
            gone = times[k] - 0.02 if k else a + 0.05
            for L_, tags in lay:                       # dot until the drop takes it ...
                _draw(fx, nm, L_, a - 0.06, gone + 0.12, (at[0] + d.c[0], at[1] + d.c[1]), loc, tags,
                      f"\\fad(60,0)\\t({ms(gone - a + 0.06)},{ms(gone - a + 0.18)},\\fscx0\\fscy0){cl}")
                tb = t_back + 0.22 * k                 # ... and grows back, top first
                _draw(fx, nm, L_, tb, t1 + 0.06, (at[0] + d.c[0], at[1] + d.c[1]), loc, tags,
                      f"\\fscx0\\fscy0\\t(0,220,0.6,\\fscx100\\fscy100)\\fad(0,60){cl}")
        # the drop: swells at the top dot, then runs from stop to stop (it grows at each dot it takes in)
        water = mix(ICE, (120, 186, 255), 0.45)
        sz = [0.75 + 0.3 * k for k in range(len(stops))]     # starts dot-sized so the next dot still shows, grows as it takes them
        segs = [(a + 0.05, t_sw, stops[0], stops[0], 0.45, sz[0])]
        for k in range(1, len(stops)):
            segs.append((times[k - 1], times[k], stops[k - 1], stops[k], sz[k - 1], sz[k]))
        t_drip = times[-1]
        for s0, s1, p0, p1, k0, k1 in segs:
            if s1 - s0 < 0.02:
                continue
            dur = ms(s1 - s0)
            for L_, tags in _layers(c, g, water):
                dp = [(x, y - w0 * 1.5) for x, y in teardrop(w0, w0 * 2.1)]   # centred near its round belly
                fx.append(ev(L_ + 1, s0, s1, 'FX', nm, f"\\an7\\move({at[0]+p0[0]:.1f},{at[1]+p0[1]:.1f},{at[0]+p1[0]:.1f},{at[1]+p1[1]:.1f},0,{dur})"
                             f"\\fscx{k0*100:.0f}\\fscy{k0*100:.0f}\\t(0,{dur},0.8,\\fscx{k1*100:.0f}\\fscy{k1*100:.0f})\\shad0{tags}{cl}\\p1",
                             poly_d(dp) + "{\\p0}"))
            hi = [(x * 0.28 - w0 * 0.25, y * 0.28 - w0 * 0.2) for x, y in teardrop(w0, w0 * 2.1)]
            fx.append(ev(6, s0, s1, 'FX', nm, f"\\an7\\move({at[0]+p0[0]:.1f},{at[1]+p0[1]:.1f},{at[0]+p1[0]:.1f},{at[1]+p1[1]:.1f},0,{dur})"
                         f"\\fscx{k0*100:.0f}\\fscy{k0*100:.0f}\\t(0,{dur},\\fscx{k1*100:.0f}\\fscy{k1*100:.0f})\\bord0\\shad0\\1c&HFFFFFF&\\alpha&H30&\\blur0.6{cl}\\p1",
                         poly_d(hi) + "{\\p0}"))
        # it hangs, stretches, and drips off
        p = stops[-1]
        kf_ = sz[-1]
        x0, y0 = at[0] + p[0], at[1] + p[1]
        for L_, tags in _layers(c, g, water):
            dp = [(x, y - w0 * 1.5) for x, y in teardrop(w0, w0 * 2.1)]
            fx.append(ev(L_ + 1, t_drip, t_drip + 0.75, 'FX', nm, f"\\an7\\move({x0:.1f},{y0:.1f},{x0:.1f},{y0 + 26:.1f},250,750)"
                         f"\\fscx{kf_*100:.0f}\\fscy{kf_*100:.0f}\\t(0,250,\\fscx{kf_*82:.0f}\\fscy{kf_*135:.0f})"
                         f"\\t(400,750,\\alpha&HFF&)\\shad0{tags}{cl}\\p1", poly_d(dp) + "{\\p0}"))
    _late(c.line, late)


def V_glyph_crown(c):
    """字冠: the word's own head is the crown. The top component (罒 of 罪) lifts off the word in the beats before it is
    sung, grows three points along its top edge and a red jewel in each of its windows, turns gold; on the sung note
    it is put back down on the word, which gives under its weight, and it stays a crowned word until the line leaves.
    Its ruby steps up to make room. (Replaces the drawn crown above the ruby: 用户 2026-11-24 "太粗糙, 要么做精要么删")."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    tp = A.top(cs, 0.42)
    if not tp or len(tp) == len(cs):
        return
    rest = [x for x in cs if x not in tp]
    L = c.line
    a = g.a
    bt = _beat(c)
    tb = max(L.t_in + 0.15, a - max(0.42, 0.6 * bt))   # building starts
    sw = A.swap(g, tb, g.t_end + 1)

    def late():
        fx, nm = L.fx, c.name
        at = A.pos(g, tb - 0.07)
        cl = _clip(c)
        K = 1.3                                        # the crown reads as a crown a size up
        bx0, bx1 = min(x.box[0] for x in tp), max(x.box[2] for x in tp)
        by1 = max(x.box[3] for x in tp)
        bcx = (bx0 + bx1) / 2
        S = lambda p: [(bcx + (x - bcx) * K, by1 + (y - by1) * K) for x, y in p]
        tpS = [A.Comp(S(x.outer), [S(h) for h in x.holes]) for x in tp]
        x0 = min(x.box[0] for x in tpS)
        x1 = max(x.box[2] for x in tpS)
        y0 = min(x.box[1] for x in tpS)
        y1 = max(x.box[3] for x in tpS)
        W, H = x1 - x0, y1 - y0
        cx = (x0 + x1) / 2
        sp = [[(x0, y0 + 1.5), (x0 + .36 * W, y0 + 1.5), (x0 + .05 * W, y0 - .95 * H)],
              [(x0 + .30 * W, y0 + 1.5), (x1 - .30 * W, y0 + 1.5), (cx, y0 - 1.3 * H)],
              [(x1 - .36 * W, y0 + 1.5), (x1, y0 + 1.5), (x1 - .05 * W, y0 - .95 * H)]]
        balls = [p[2] for p in sp]
        lift = -H * 0.9
        t_up = tb + 0.18
        o_out = g.t_out
        p0, p1, am_end = _exit_move(g, g.t_out, g.t_end, sw)
        fill = g.tint or WHITE
        # the word without its head: gives under the crown on the sung note
        org = (cx, max(x.box[3] for x in rest))
        def body(t0, t1, tags, extra):
            loc = [[(x - org[0], y - org[1]) for x, y in p] for x in rest for p in x.polys()]
            _draw(fx, nm, lay_, t0, t1, (at[0] + org[0], at[1] + org[1]), loc, tags, extra)
        for lay_, tags in _layers(c, g):
            body(tb - 0.06, o_out, tags, f"\\fad(60,0)\\t({ms(a-tb+.06)},{ms(a-tb+.12)},\\fscx104\\fscy90)\\t({ms(a-tb+.12)},{ms(a-tb+.36)},\\fscx100\\fscy100){cl}")
            loc = [[(x - org[0], y - org[1]) for x, y in p] for x in rest for p in x.polys()]
            fx.append(ev(lay_, o_out, g.t_end, 'FX', nm, f"\\an7\\move({at[0]+org[0]+p0[0]:.1f},{at[1]+org[1]+p0[1]:.1f},{at[0]+org[0]+p1[0]:.1f},{at[1]+org[1]+p1[1]:.1f})"
                         f"\\shad0{tags}\\t(0,{ms(g.t_end-o_out)},\\alpha&HFF&){cl}\\p1", A.d_of(loc) + "{\\p0}"))
        # the crown: the head + three points (+ balls on the tips) + jewels in its windows
        head = [p for x in tpS for p in x.polys()]
        corg = (cx, y1)
        def rel(ps):
            return [[(x - corg[0], y - corg[1]) for x, y in p] for p in ps]
        circ = lambda q, r: [(q[0] + r * math.cos(k * math.pi / 6), q[1] + r * math.sin(k * math.pi / 6)) for k in range(12)]
        pts = rel(sp)
        bl = rel([circ(b, H * 0.16) for b in balls])
        gold = mix(GOLD, fill, 0.15)
        moves = [(tb - 0.06, t_up, (0, 0), (0, lift), 'grow'),
                 (t_up, a - 0.02, (0, lift), (0, lift), 'hold'),
                 (a - 0.02, a + 0.08, (0, lift), (0, 2.5), 'drop'),
                 (a + 0.08, a + 0.26, (0, 2.5), (0, 0), 'settle'),
                 (a + 0.26, o_out, (0, 0), (0, 0), 'rest'),
                 (o_out, g.t_end, p0, p1, 'exit')]
        for s0, s1, m0, m1, ph in moves:
            if s1 - s0 < 0.02:
                continue
            dur = ms(s1 - s0)
            mv = f"\\an7\\move({at[0]+corg[0]+m0[0]:.1f},{at[1]+corg[1]+m0[1]:.1f},{at[0]+corg[0]+m1[0]:.1f},{at[1]+corg[1]+m1[1]:.1f},0,{dur})"
            fade = f"\\t(0,{dur},\\alpha&HFF&)" if ph == 'exit' else ("\\fad(60,0)" if ph == 'grow' else '')
            for lay_, tags in _layers(c, g, gold if ph != 'grow' else fill):
                col = f"\\t(0,{dur},\\1c{bgr(gold)})" if ph == 'grow' and lay_ == 4 else ''
                fx.append(ev(lay_, s0, s1, 'FX', nm, mv + f"\\shad0{tags}{col}{fade}{cl}\\p1", A.d_of(rel(head)) + "{\\p0}"))
                # the points grow out of the top edge (scaled from the band's top line)
                grow = f"\\fscy0\\t(0,{dur},0.6,\\fscy100)" if ph == 'grow' else ''
                po = (at[0] + corg[0] + m0[0], at[1] + y0 + m0[1])
                p1_ = (at[0] + corg[0] + m1[0], at[1] + y0 + m1[1])
                tip = [[(x - cx, y - y0) for x, y in p] for p in sp] + [[(x - cx, y - y0) for x, y in circ(b, H * 0.16)] for b in balls]
                fx.append(ev(lay_, s0, s1, 'FX', nm, f"\\an7\\move({po[0]:.1f},{po[1]:.1f},{p1_[0]:.1f},{p1_[1]:.1f},0,{dur})"
                             f"\\shad0{tags}{grow}{col}{fade}{cl}\\p1", A.d_of(tip) + "{\\p0}"))
            if ph in ('grow',):
                continue
            for x in tpS:                               # a red jewel in each window of the head
                for h in x.holes:
                    hx = sum(p[0] for p in h) / len(h)
                    hy = sum(p[1] for p in h) / len(h)
                    hw = (max(p[0] for p in h) - min(p[0] for p in h)) * 0.5
                    hh = (max(p[1] for p in h) - min(p[1] for p in h)) * 0.5
                    gem = [(0, -hh), (hw, 0), (0, hh), (-hw, 0)]
                    po = (at[0] + hx + m0[0], at[1] + hy + m0[1])
                    p1_ = (at[0] + hx + m1[0], at[1] + hy + m1[1])
                    pop = "\\fscx0\\fscy0\\t(0,160,\\fscx100\\fscy100)" if ph == 'hold' else ''
                    fx.append(ev(5, s0, s1, 'FX', nm, f"\\an7\\move({po[0]:.1f},{po[1]:.1f},{p1_[0]:.1f},{p1_[1]:.1f},0,{dur})"
                                 f"\\bord0.8\\shad0\\1c{bgr(INORI)}\\3c{bgr(mix(INORI, BLACK, .45))}\\blur0.3{pop}{fade}{cl}\\p1", poly_d(gem) + "{\\p0}"))
        # the ruby steps up out of the crown's way and follows the word out
        rb_up = -H * 1.45
        for r in g.rubies:
            for lay_, tags in A.skin_layers(L, fill, g.glow):
                k = tags.replace('\\bord6.0', '\\bord6').replace('\\bord6', '\\bord3.6').replace('\\bord2.6', '\\bord1.6').replace('\\bord10.0', '\\bord6')
                rx, ry = at[0] + r.ox, at[1] + r.oy
                fx.append(ev(lay_ + 20, tb - 0.06, o_out, 'RB', nm.replace('fx:', 'ly:'),
                             f"\\an5\\move({rx:.1f},{ry:.1f},{rx:.1f},{ry + rb_up:.1f},0,180)\\shad0{k}\\fad(60,0)", r.ch))
                fx.append(ev(lay_ + 20, o_out, g.t_end, 'RB', nm.replace('fx:', 'ly:'),
                             f"\\an5\\move({rx+p0[0]:.1f},{ry+rb_up+p0[1]:.1f},{rx+p1[0]:.1f},{ry+rb_up+p1[1]:.1f})\\shad0{k}\\t(0,{ms(g.t_end-o_out)},\\alpha&HFF&)", r.ch))
    _late(L, late)


def V_glyph_dye(c):
    """字染: the word is soaked through. On its note a dark red runs down the glyph from the top (the fill changes colour
    behind a falling edge, the shape does not move), and drops gather under its lowest stroke ends, lengthen and hang;
    the longest lets go before the line leaves. For 紅く染まったその手: the hand is the stained thing."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    L = c.line
    a = g.a
    bt = _beat(c)
    sw = A.swap(g, a, g.t_end + 1)
    box = A.ink_box(cs)
    # stroke ends that point down: local lowest points of the outlines, spread out
    cand = []
    for x in cs:
        p = x.outer
        n = len(p)
        for k in range(n):
            if p[k][1] >= p[k - 1][1] and p[k][1] >= p[(k + 1) % n][1] and p[k][1] > box[1] + (box[3] - box[1]) * 0.3:
                cand.append(p[k])
    cand.sort(key=lambda q: -q[1])
    tips = []
    for q in cand:
        if all(abs(q[0] - t[0]) > 13 for t in tips):
            tips.append(q)
        if len(tips) == 3:
            break

    def late():
        fx, nm = L.fx, c.name
        at = A.pos(g, a - 0.07)
        cl = _clip(c)
        p0, p1, _ = _exit_move(g, g.t_out, g.t_end, sw)
        polys = [p for x in cs for p in x.polys()]
        blood = mix(INORI, BLACK, 0.3)
        X0, Y0, X1, Y1 = at[0] + box[0] - 8, at[1] + box[1] - 6, at[0] + box[2] + 8, at[1] + box[3] + 6
        t_soak = a + 0.9 * bt
        for lay_, tags in _layers(c, g):
            _draw(fx, nm, lay_, a - 0.06, g.t_out, at, polys, tags, f"\\fad(60,0){cl}")
        for lay_, tags in _layers(c, g, blood):           # the red, behind a falling edge
            if lay_ != 4:
                continue
            _draw(fx, nm, lay_ + 1, a, g.t_out, at, polys, tags,
                  f"\\clip({X0:.0f},{Y0:.0f},{X1:.0f},{Y0:.0f})\\t(0,{ms(t_soak-a)},0.7,\\clip({X0:.0f},{Y0:.0f},{X1:.0f},{Y1:.0f}))")
        for lay_, tags in _layers(c, g, blood):           # exit: the dyed word follows the line out
            fx.append(ev(lay_, g.t_out, g.t_end, 'FX', nm, f"\\an7\\move({at[0]+p0[0]:.1f},{at[1]+p0[1]:.1f},{at[0]+p1[0]:.1f},{at[1]+p1[1]:.1f})"
                         f"\\shad0{tags}\\t(0,{ms(g.t_end-g.t_out)},\\alpha&HFF&){cl}\\p1", A.d_of(polys) + "{\\p0}"))
        for k, q in enumerate(tips):
            t0 = t_soak - 0.1 + 0.22 * k
            Lmax = 15 - 4 * k
            w = 4.2 - 0.6 * k
            dp = teardrop(w, Lmax)
            x, y = at[0] + q[0], at[1] + q[1] - 2
            last = g.t_out if k else min(g.t_out, t0 + 2.2 * bt)
            for lay_, tags in _layers(c, g, blood, 0.0):
                fx.append(ev(lay_ + 1, t0, last, 'FX', nm, f"\\an7\\pos({x:.1f},{y:.1f})\\fscx60\\fscy0\\t(0,{ms(1.1*bt)},0.5,\\fscx100\\fscy100)"
                             f"\\shad0{tags}{cl}\\p1", poly_d(dp) + "{\\p0}"))
            if k == 0 and last < g.t_out:                 # the first one lets go
                for lay_, tags in _layers(c, g, blood, 0.0):
                    fx.append(ev(lay_ + 1, last, last + 0.5, 'FX', nm, f"\\an7\\move({x:.1f},{y:.1f},{x:.1f},{y+22:.1f})"
                                 f"\\shad0{tags}\\t(150,500,\\alpha&HFF&){cl}\\p1", poly_d(dp) + "{\\p0}"))
    _late(L, late)


# ---------------------------------------------------------------- 结晶

def _prism(w, h):
    return [(w / 2, 0), (w, h * 0.2), (w, h), (0, h), (0, h * 0.2)]


def V_crystal_path(c):
    """晶径 (REJECTED by the user 2026-11-25: "太垃圾、干扰视野、太粗糙" - crystals left between the words sit on the reading
    path and the polygons look rough; kept for reference, do not use without showing the user first; README 坑 33).
    晶径: the sentence crystallises along its path. Put it on the line's first patch; it acts on the whole line.
    Before its note each glyph is only a faint frost. 0.2 s before the note a crystal in the glyph's own shape grows
    up from the baseline (violet-ice, bright edges), on the note the real glyph forms out of it (a small swell and a
    blur settling) while the crystal thins away, and two small prisms stay in the gap behind the glyph. So what has
    been sung is a trail of crystal; at the line's exit the trail breaks and falls. Only for lines about cold / ice /
    tears turning to crystal, not every line (用户 2026-11-24: 冰晶反复使用、单调)."""
    L = c.line
    if getattr(L, 'crystal_path', False):
        return
    L.crystal_path = True
    gl = _real(L.glyphs)
    for g in gl:
        g.tint = mix(g.tint or WHITE, ICE, 0.35)
        add(g, (g.t_in, dict(am=-0.68)), (g.a - 0.06, dict(am=-0.68)), (g.a + 0.05, {}))
        add(g, (g.a - 0.01, {}), (g.a + 0.06, dict(sx=0.1, sy=0.1, bl=2.0)), (g.a + 0.3, {}))

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        crys = mix(mix(c.col, VIOLET, 0.45), WHITE, 0.25)
        for k, g in enumerate(gl):
            cs = A.comps(g, c.P)
            if not cs:
                continue
            at = A.pos(g, g.a - 0.25)
            box = A.ink_box(cs)
            X0, X1 = at[0] + box[0] - 6, at[0] + box[2] + 6
            Yb, Yt = at[1] + box[3] + 2, at[1] + box[1] - 6
            t0, t1 = g.a - 0.3, g.a + 0.38
            polys = [p for x in cs for p in x.polys()]
            grow = f"\\clip({X0:.0f},{Yb:.0f},{X1:.0f},{Yb:.0f})\\t(0,{ms(g.a - t0)},0.6,\\clip({X0:.0f},{Yt:.0f},{X1:.0f},{Yb:.0f}))"
            for lay_, tags in ((0, f"\\bord6\\1c{bgr(crys)}\\3c{bgr(crys)}\\1a&H70&\\3a&H90&\\blur6"),
                               (5, f"\\bord1.6\\1c{bgr(crys)}\\3c{bgr(mix(crys, WHITE, .75))}\\1a&H38&\\3a&H10&\\blur0.6")):
                _draw(fx, nm, lay_, t0, t1, at, polys, tags, grow + f"\\t({ms(g.a - t0)},{ms(t1 - t0)},\\alpha&HFF&)")
            # the trail: two small prisms in the gap after the glyph
            if True:
                gx = g.x + g.w / 2
                base = g.y + g.size * 0.47
                for j, (hh, dx) in enumerate(((17, -3.0), (11, 3.5))):
                    pr = _prism(6.5, hh)
                    tg = g.a + 0.05 + 0.06 * j
                    to = L.t_out
                    if to - tg < 0.1:
                        continue
                    for lay_, tags in ((5, f"\\bord1\\1c{bgr(crys)}\\3c{bgr(mix(crys, WHITE, .7))}\\1a&H38&\\3a&H30&\\blur0.4"),):
                        fx.append(ev(lay_, tg, to, 'FX', nm, f"\\an7\\pos({gx + dx - 2.7:.1f},{base - hh:.1f})\\org({gx:.1f},{base:.1f})"
                                     f"\\frz{(-12 if j else 9)}\\fscy0\\t(0,220,0.6,\\fscy100)\\shad0{tags}{cl}\\p1", poly_d(pr) + "{\\p0}"))
                        dur = max(0.2, L.t_end - to)
                        fx.append(ev(lay_, to, to + dur, 'FX', nm, f"\\an7\\move({gx + dx - 2.7:.1f},{base - hh:.1f},{gx + dx * 3:.1f},{base - hh + 16:.1f})"
                                     f"\\shad0{tags}\\t(0,{ms(dur)},\\alpha&HFF&){cl}\\p1", poly_d(pr) + "{\\p0}"))
    _late(L, late)


def _voronoi(poly, seeds):
    cells = []
    for i, s in enumerate(seeds):
        cell = poly
        for j, o in enumerate(seeds):
            if i == j:
                continue
            nx, ny = o[0] - s[0], o[1] - s[1]
            mx, my = (o[0] + s[0]) / 2, (o[1] + s[1]) / 2
            cell = clip_poly(cell, nx, ny, nx * mx + ny * my)
            if len(cell) < 3:
                break
        if len(cell) >= 3:
            cells.append(cell)
    return cells


def V_crystal_burst(c):
    """晶破 (climax): put on the first patch of the chorus line that is the song's peak. The line arrives sealed in a
    slab of crystal: during the two beats before the hit, crystal facets assemble behind the words from the middle out
    (each facet scales up into place, edges catching light); the beat before, every edge brightens. On the hit (the
    beat nearest the first note, or ·<秒> to name it, e.g. the cut in the picture) the slab bursts: every facet becomes a
    shard flying away from the middle and falling, the words jump free (a swell and a jolt), a soft flash behind them,
    and for the rest of the line crystal dust drifts down, two flakes a beat. The slab stays behind the words (layer
    under the glyphs) and inside the user's box; nothing spins in place, nothing crosses a word while it is read."""
    L = c.line
    gl = _real(L.glyphs)
    bt = _beat(c)
    a = min(g.a for g in gl)
    t_hit = float(c.args[0]) if c.args and c.args[0].replace('.', '', 1).isdigit() else _near_beat(c, a + 0.3)
    t0 = t_hit - 2 * bt
    for g in gl:
        g.glow = max(g.glow, 0.8)
        add(g, (t_hit - 0.01, {}), (t_hit + 0.06, dict(sx=0.22, sy=0.22, bl=2.5)), (t_hit + 0.34, {}))
    mid = (gl[0].x + gl[-1].x) / 2
    shake_line(L, t_hit + 0.02, mid, (0, 1), amp=7, fall=600)

    def late():
        fx, nm = L.fx, c.name
        rnd = c.rnd
        box = c.P.get('box', (0, 0, 1920, 1080))
        roof = min(_roof(c, g) for g in gl)
        cap = f"\\clip({box[0]:.0f},{roof:.0f},{box[2]:.0f},{box[3]:.0f})"
        x0 = min(g.x - g.w / 2 for g in gl) - 34
        x1 = max(g.x + g.w / 2 for g in gl) + 34
        y = gl[0].y
        yt, yb = roof + 18, y + gl[0].size * 0.62
        cx, cy = (x0 + x1) / 2, (yt + yb) / 2
        slab = [(x0, cy), (x0 + 30, yt), (x1 - 30, yt), (x1, cy), (x1 - 30, yb), (x0 + 30, yb)]
        n = max(8, int((x1 - x0) / 70))
        seeds = []
        for k in range(n):
            for row in (0, 1):
                seeds.append((x0 + (x1 - x0) * (k + 0.5 + rnd.uniform(-.3, .3)) / n,
                              yt + (yb - yt) * (0.28 + 0.44 * row + rnd.uniform(-.12, .12))))
        cells = _voronoi(slab, seeds)
        fill = mix(mix(VIOLET, c.col, 0.25), BLACK, 0.45)
        sheen = mix(mix(VIOLET, WHITE, 0.6), c.col, 0.3)
        edge = mix(mix(c.col, VIOLET, 0.3), WHITE, 0.6)
        span = (x1 - x0) / 2
        for cell in cells:
            mx = sum(p[0] for p in cell) / len(cell)
            my = sum(p[1] for p in cell) / len(cell)
            loc = [(p[0] - mx, p[1] - my) for p in cell]
            d = abs(mx - cx) / span
            tg = t0 + 0.12 + d * (1.2 * bt)
            k_e = max(range(len(loc)), key=lambda q: -(loc[q][1] + loc[(q + 1) % len(loc)][1]))   # the upper edge catches light
            facet = [(0, 0), loc[k_e], loc[(k_e + 1) % len(loc)]]
            # assemble (each facet scales up into place, from the middle out), charge on the last beat
            for lay_, tags, shape, a1, a3 in ((0, f"\\bord0\\1c{bgr(fill)}\\blur0.8", loc, 0x70, 0xFF),
                                               (0, f"\\bord0\\1c{bgr(sheen)}\\blur1.5", facet, 0xB0, 0xFF),
                                               (0, f"\\bord1.2\\1c{bgr(fill)}\\3c{bgr(edge)}\\blur0.6", loc, 0xFF, 0x48)):
                fx.append(ev(lay_, tg, t_hit, 'FX', nm, f"\\an7\\pos({mx:.1f},{my:.1f})\\shad0{tags}\\1a&HFF&\\3a&HFF&"
                             f"\\fscx30\\fscy30\\t(0,320,0.6,\\fscx100\\fscy100\\1a&H{a1:02X}&\\3a&H{a3:02X}&)"
                             f"\\t({ms(t_hit - 0.22 - tg)},{ms(t_hit - tg)},\\1a&H{max(0, a1 - 0x28):02X}&\\3a&H{0 if a3 < 0xFF else 0xFF:02X}&){cap}\\p1",
                             poly_d(shape) + "{\\p0}"))
            # burst: the facet breaks along its fan into shards that fly away from the middle and fall
            n_ = len(loc)
            parts = [[(0, 0)] + [loc[(q + r) % n_] for r in range(3)] for q in range(0, n_, 2)]
            for sh in parts:
                sx_ = sum(p[0] for p in sh) / len(sh)
                sy_ = sum(p[1] for p in sh) / len(sh)
                sl = [(p[0] - sx_, p[1] - sy_) for p in sh]
                ox, oy = mx + sx_, my + sy_
                vx, vy = ox - cx, (oy - cy) * 2.4
                nv = math.hypot(vx, vy) or 1
                dist = 60 + 110 * min(1, nv / span) + rnd.uniform(0, 50)
                ex, ey = ox + vx / nv * dist, oy + vy / nv * dist * 0.55
                life = rnd.uniform(0.65, 1.0)
                rz = rnd.choice((-1, 1)) * rnd.uniform(30, 90)
                st = f"\\bord1\\shad0\\1c{bgr(mix(fill, sheen, .45))}\\3c{bgr(edge)}\\blur0.5"
                fx.append(ev(0, t_hit, t_hit + 0.22, 'FX', nm, f"\\an7\\move({ox:.1f},{oy:.1f},{ex:.1f},{ey:.1f})\\org({ox:.1f},{oy:.1f})"
                             f"{st}\\1a&H48&\\3a&H10&\\t(0,220,\\frz{rz * 0.35:.0f}){cap}\\p1", poly_d(sl) + "{\\p0}"))
                fx.append(ev(0, t_hit + 0.22, t_hit + life, 'FX', nm, f"\\an7\\move({ex:.1f},{ey:.1f},{ex + vx / nv * 16:.1f},{ey + 50:.1f})\\org({ex:.1f},{ey:.1f})"
                             f"\\frz{rz * 0.35:.0f}{st}\\1a&H48&\\3a&H10&"
                             f"\\t(0,{ms(life - 0.22)},0.8,\\frz{rz:.0f}\\fscx70\\fscy70\\1a&HFF&\\3a&HFF&){cap}\\p1", poly_d(sl) + "{\\p0}"))
        # flash behind the words
        fx.append(ev(0, t_hit, t_hit + 0.4, 'FX', nm, f"\\an7\\pos(0,0)\\bord0\\shad0\\1c{bgr(mix(c.col, WHITE, .7))}\\blur22\\alpha&H60&"
                     f"\\t(0,60,\\alpha&H30&)\\t(60,400,\\alpha&HFF&){cap}\\p1", poly_d(slab) + "{\\p0}"))
        # crystal dust for the rest of the line
        for b in _beats(c, t_hit + 0.3, L.t_out - 0.3):
            for j in range(2):
                fx_ = rnd.uniform(x0 + 20, x1 - 20)
                fy = rnd.uniform(roof + 4, yt + 20)
                s = rnd.uniform(5, 9)
                fl = [(0, -s), (s * .45, 0), (0, s * .8), (-s * .45, 0)]
                tt = b + j * bt / 2
                fx.append(ev(0, tt, tt + 1.3, 'FX', nm, f"\\an7\\move({fx_:.1f},{fy:.1f},{fx_ + rnd.uniform(-14, 14):.1f},{fy + 70:.1f})"
                             f"\\bord0.8\\shad0\\1c{bgr(sheen)}\\3c{bgr(edge)}\\alpha&HFF&\\blur0.5"
                             f"\\t(0,200,\\alpha&H40&)\\t(800,1300,\\alpha&HFF&){cap}\\p1", poly_d(fl) + "{\\p0}"))
    _late(L, late)


FORM_VERBS = {'字雨': V_glyph_rain, '字泪': V_glyph_tear, '字冠': V_glyph_crown, '字染': V_glyph_dye,
              '晶径': V_crystal_path, '晶破': V_crystal_burst}
