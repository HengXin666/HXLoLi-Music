"""kfx Gensokyo verbs II (东方《果てなき風の軌跡さえ》 v4, 2026-11-27; generic, no song text inside).

Scene changes and what the words mean, done on the words (用户 2026-11-27 21:17: "这首歌的 MV 反而是弱势的, 这整首歌的
内涵会更有意象一点"; "你还不如用一个文字特效去强调 '开创' 这个动作"):

    换景·白      the line comes in the way the MV cuts through white (1:02, 1:09): every glyph starts over-exposed
                 (white, large, blurred) and develops into itself; the default entrance is replaced.
    换景·环      the line comes in through a gate (MV 0:48, the green-white ring opening in her hands): each glyph comes
                 out of a mint glow of itself, from the line's centre outward.
    开创[·<字>]  the path is made: the span's glyphs lie flat (squashed onto the ground) until each is sung and stands up;
                 on <字> (the founding word) that glyph is struck in from twice its size, three gold copies of its ink
                 burst outward from it, and the standing glyphs are pushed one after another by the blow.
    失温         warmth leaving (温もりに別れを告げて): each glyph of the span is sung in a warm colour, then cools to a
                 clean ice white, gives a small shiver, and a warm copy of it rises out of it and fades.
    凝视         nothing but what must be done (成すべきことだけを見つめて): from the span's first note the rest of the
                 line goes soft and pale (a glyph still to be sung clears just before its note), the span stands larger and sharp.
"""
from kfx_core import kf, ev, bgr, mix, WHITE
from kfx_draw import ms
from kfx_hit import add
from kfx_verbs_pop import _late, _real
from kfx_verbs_mvact import _ink, _drop_entrance
from kfx_verbs_gensokyo import _clip
import kfx_glyphart as A

MINT, GOLD = (150, 255, 210), (255, 214, 110)
WARM, COLD = (255, 196, 150), (236, 244, 255)   # COLD was (168, 186, 214) until 22:27: blacklisted (kfx_check K5)


def V_scene(c):
    """换景·白 | 换景·环: the line's entrance (the whole line, whatever word carries it). 白: from t_in each glyph is white
    over-exposed (+30 % size, blur 7, a white ink bloom over it) and develops into itself in 0.4 s, left to right 0.03 s
    apart. 环: from the line's centre outward in 0.4 s, each glyph pops in (from 60 %, blurred, a small overshoot) out of a mint
    glow outline of itself that swells and fades (no ring is drawn)."""
    L = c.line
    gl = _real(L.glyphs)
    mode = c.arg(0, '白')
    cl = _clip(c)
    if getattr(L, '_scene', None):
        return
    L._scene = mode
    cx = (gl[0].x + gl[-1].x) / 2
    half = max(1.0, (gl[-1].x - gl[0].x) / 2 + gl[0].w / 2)
    t0 = L.t_in
    for k, g in enumerate(gl):
        _drop_entrance(g)
        if mode == '环':
            te = t0 + 0.06 + 0.36 * abs(g.x - cx) / half
            g.tracks.append(kf((g.t_in, dict(am=-1)), (te, dict(am=-1, sx=-0.4, sy=-0.4, bl=3)), (te + 0.14, dict(sx=0.06, sy=0.06)), (te + 0.24, {})))
        else:
            te = t0 + 0.03 * k
            g.tracks.append(kf((g.t_in, dict(am=-1, sx=0.3, sy=0.3, bl=7)), (te + 0.05, dict(sx=0.3, sy=0.3, bl=7)), (te + 0.42, {})))
    if mode == '环':                              # no ring drawn (用户 21:36): each glyph comes out of a mint glow of itself
        for g in gl:
            te = t0 + 0.06 + 0.36 * abs(g.x - cx) / half
            L.fx.append(ev(0, te, te + 0.4, g.style, c.name, f"\\an5\\pos({g.x:.1f},{g.y:.1f})\\shad0\\1a&HFF&\\3c{bgr(MINT)}\\bord6\\blur7"
                           f"\\3a&H30&\\fscx60\\fscy60\\t(0,240,0.6,\\fscx118\\fscy118)\\t(120,400,\\3a&HFF&){cl}", g.ch))
        return

    def late():
        for k, g in enumerate(gl):
            polys = _ink(g, c.P)
            te = t0 + 0.03 * k
            if polys:
                A.follow(L.fx, c.name, 5, g, te, te + 0.45, polys, f"\\bord3\\1c&HFFFFFF&\\3c&HFFFFFF&\\blur5{cl}",
                         lambda s0, s1, te=te: f"\\alpha&H{int(0x20 + 0xDF * min(1, (s0 - te) / 0.45)):02X}&"
                                               f"\\t(0,{ms(s1 - s0)},\\alpha&H{int(0x20 + 0xDF * min(1, (s1 - te) / 0.45)):02X}&)")
    _late(L, late)


def V_found(c):
    """开创[·<字>]: the span's glyphs lie flat (60 % squashed, 14 px down) from their entrance until each is sung,
    then stand up with a small overshoot (the path laid word by word); on <字> (default the glyph right after the span)
    that glyph is struck in: 0.3 s before its note a bright gold double of it swells to 190 % (the glyph itself hidden),
    holds, and slams down onto it on its note; the glyph settles 10 % larger than the rest, sung gold; three gold copies of its ink burst out from it (120 %, 155 %, 195 %) and fade; the glyphs before it are pushed
    left by the blow one after another (8 px, nearest first)."""
    L = c.line
    sp = _real(c.span)
    gl = _real(L.glyphs)
    after = [g for g in gl if g.x > sp[-1].x]
    G = sp[-1]
    w = c.arg(0)
    if w:
        k = c.glyph_by_text(w, last=False)
        if k is not None:
            G = L.glyphs[k]
    elif after:
        G = after[0]
    for g in sp:
        if g is G:
            continue
        up = min(g.a - 0.04, g.t_out - 0.3)
        g.tracks.append(kf((g.t_in, dict(sy=-0.6, dy=14)), (up, dict(sy=-0.6, dy=14)), (up + 0.12, dict(sy=0.08, dy=-4)), (up + 0.26, {})))
    T = G.a
    add(G, (T - 0.3, {}), (T - 0.27, dict(am=-1)), (T - 0.01, dict(am=-1)), (T, dict(sx=-0.08, sy=-0.08)),
        (T + 0.12, dict(sx=0.16, sy=0.16)), (T + 0.26, dict(sx=0.1, sy=0.1)))   # hidden while its gold double swells; stays a size up
    L.fx.append(ev(5, T - 0.3, T + 0.01, G.style, c.name, f"\\an5\\pos({G.x:.1f},{G.y:.1f})\\shad0\\1c{bgr(mix(GOLD, WHITE, .55))}\\3c{bgr(GOLD)}"
                   f"\\bord3\\blur2\\t(0,80,0.5,\\fscx150\\fscy150)\\t(220,300,2,\\fscx92\\fscy92){_clip(c)}", G.ch))
    G.tint = mix(GOLD, WHITE, 0.4)
    before = sorted([g for g in gl if g.x < G.x], key=lambda g: -g.x)
    for n, g in enumerate(before):
        d = T + 0.03 + 0.035 * n
        amp = 8 * (0.85 ** n)
        add(g, (d, {}), (d + 0.05, dict(dx=-amp, rz=-1.5)), (d + 0.24, {}))
    cl = _clip(c)

    def late():
        polys = _ink(G, c.P)
        if not polys:
            return
        xs = [x for p in polys for x, _ in p]
        ys = [y for p in polys for _, y in p]
        ox, oy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2      # grow about the ink's own centre
        for j, k in enumerate((1.2, 1.55, 1.95)):
            s0 = T + 0.02 + 0.05 * j
            ps = [[(ox + (x - ox) * k, oy + (y - oy) * k) for x, y in p] for p in polys]
            L.fx.append(ev(5, s0, s0 + 0.34, 'FX', c.name, f"\\an7\\pos({G.x:.1f},{G.y:.1f})\\bord0\\shad0\\1c{bgr(GOLD)}\\blur{1.5 + j:.1f}"
                           f"\\alpha&H40&\\t(0,340,1.4,\\alpha&HFF&){cl}\\p1", A.d_of(ps) + "{\\p0}"))
    _late(L, late)


def V_cool(c):
    """失温: each glyph of the span is sung warm (its fill), 0.35 s after its note it cools to ice white, gives a
    shiver (two 1.5 px jitters), and a warm copy of it (its warmth) rises 34 px out of it and fades."""
    L = c.line
    cl = _clip(c)
    for g in _real(c.span):
        g.tint = WARM
        tc = g.b + 0.35
        if tc > g.t_out - 0.15:
            tc = max(g.b, g.t_out - 0.3)
        g.dim.append((tc, COLD))
        add(g, (tc, {}), (tc + 0.04, dict(dx=1.5)), (tc + 0.08, dict(dx=-1.5)), (tc + 0.12, dict(dx=1)), (tc + 0.16, {}))
        # (the warm copy rising out of it read as a doubled glyph: removed 23:46; the warmth leaves as its colour)


def V_gaze(c):
    """凝视: from the span's first note every other glyph of the line goes soft (blur +3.5) and pale (alpha x0.38) -
    the ones still to be sung until 0.2 s before their note, then clear again (the karaoke stays readable) - and the
    span's glyphs stand 10 % larger, sharp (held into the exit)."""
    L, sp = c.line, _real(c.span)
    t0 = sp[0].a - 0.1
    ids = {id(g) for g in sp}
    for g in _real(L.glyphs):
        if g.t_out - t0 < 0.3:
            continue
        if id(g) in ids:
            g.tracks.append(kf((t0, {}), (t0 + 0.25, dict(sx=0.1, sy=0.1))))
        else:
            if g.a < t0:                          # already sung: soft until the line leaves
                g.tracks.append(kf((t0, {}), (t0 + 0.3, dict(bl=3.5, am=-0.62))))
            elif g.a - 0.2 > t0 + 0.3:            # still to come: soft until the singing reaches it, then clear again
                g.tracks.append(kf((t0, {}), (t0 + 0.3, dict(bl=3.5, am=-0.62)), (g.a - 0.2, dict(bl=3.5, am=-0.62)), (g.a, {})))


GENSOKYO2_VERBS = {'换景': V_scene, '开创': V_found, '失温': V_cool, '凝视': V_gaze}
