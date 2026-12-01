"""kfx verbs: 物象字 of living things - a word that grows, a word that looks. (2026-11-25, first used on 罪恶王冠 OP2 v5)

Why (用户 2026-11-25 "我还是觉得缺少了很多物象"): the song names concrete things line after line and only 雨 手 罪 涙 had
become their thing. These follow the 物象字 rule (README 坑 28): the word's own part becomes the thing, chosen by shape.

    字芽   生 芽 草 ...  a sprout comes up out of the word: from the top of one of its own strokes, where there is open
           air inside the glyph's box (kfx_formkit.up_tips: the roomiest pocket, e.g. above the first bar of 生), a stem
           rises on the note, the first leaf unfolds on the next beat, the second on the one after; fresh green with a
           lighter midrib and the line's glow. It stays until the word breaks, then falls with the shards.

    字瞳   目 眼 見 ...  the window nearest the middle of an eye-shaped glyph opens as an eye on the note: the white
           shows, a red iris (いのり's red) with a pupil and two catch lights opens like a lid lifting (the window's own
           bars are the lids), looks to one side and the other on the next beats (互いを認める: they look at each
           other) and back; it breaks with the word.

字芽 is for a line about going on living (生きていく): the last 物象 of the song is a living one after a song of crystal and
storm. It is drawn inside the glyph's own box, under the ruby; the word must not be moved by another verb (the sprout
stands where the word was at the note)."""
import random
from kfx_core import bgr, mix, WHITE, BLACK
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
from kfx_verbs_form import _beat, _beats, INORI
import kfx_glyphart as A
import kfx_formkit as K

LEAF = (126, 222, 132)
LEAF_DARK = (40, 120, 70)


def sprout(H):
    """(stem, leaves): the stem from the root (0, 0) up to (≈1, -H); two leaves [(attach point, polygon, midrib, angle)]
    with polygons local to their attach point (so they can unfold from it)."""
    path = K.bez((0, 0), (0.5, -H * 0.35), (-1.5, -H * 0.7), (1.0, -H))
    stem = K.ribbon(path, 3.0, 1.5)
    top = path[-1]
    leaves = []
    for ang, ln, wd, at in ((-150, H * 0.62, H * 0.34, path[-4]), (-34, H * 0.8, H * 0.4, top)):
        poly = K.rot(K.leaf(ln, wd), ang)
        rib = K.rot(K.ribbon([(ln * u / 6, 0) for u in range(1, 6)], 0.8, 0.2), ang)
        leaves.append((at, poly, rib))
    return stem, leaves


def V_glyph_sprout(c):
    """字芽: a sprout grows out of the word: stem on the note, a leaf on each of the next two beats."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    tips = K.up_tips(cs, need=13)
    if not tips:
        return
    (rx, ry), room = tips[0]
    H = min(room - 1.0, 24.0)
    L = c.line
    bt = _beat(c)
    a = g.a

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        at = A.pos(g, a)
        root = (at[0] + rx, at[1] + ry + 1.0)
        stem, leaves = sprout(H)
        green = mix(LEAF, c.col, 0.15)
        bs = _beats(c, a + 0.3, g.t_out - 0.5)
        t_leaf = [(bs[k] if len(bs) > k else a + 0.35 + 0.3 * k) - 0.1 for k in range(2)]
        evs = []
        t_end = g.t_end
        for lay_, tags in ((0, K.glow(mix(green, c.col, .4), 2.5, 3, 0x98, 0xB0)), (5, K.body(green, LEAF_DARK, 0.6, 0.4))):
            evs.append(K.put(fx, nm, lay_, a, t_end, root, [stem], tags + f"\\fscx70\\fscy0\\t(0,{ms(min(0.32, bt * 0.5))},0.55,\\fscx100\\fscy100){cl}"))
        for (ap, poly, rib), tl in zip(leaves, t_leaf):
            p = (root[0] + ap[0], root[1] + ap[1])
            unfold = f"\\fscx0\\fscy0\\t(0,280,0.5,\\fscx106\\fscy106)\\t(280,420,1.4,\\fscx100\\fscy100)"
            for lay_, tags, pp in ((0, K.glow(mix(green, c.col, .4), 2.5, 3, 0x98, 0xB0), poly),
                                   (5, K.body(green, LEAF_DARK, 0.6, 0.4), poly),
                                   (6, K.flat(mix(green, WHITE, .55), 0x30, 0.4), rib)):
                evs.append(K.put(fx, nm, lay_, tl, t_end, p, [pp], tags + unfold + cl))
        rnd = random.Random(L.idx * 71 + 3)

        def pieces(t):
            out = [K.move(stem, *root)]
            for (ap, poly, rib), tl in zip(leaves, t_leaf):
                if tl < t:
                    out.append(K.move(poly, root[0] + ap[0], root[1] + ap[1]))
            return out
        K.with_break(L, g, evs, pieces, (5, K.body(green, LEAF_DARK, 0.6, 0.4)), cl, rnd, drop=(10, 20))
    _late(L, late)


def V_glyph_eye(c):
    """字瞳: the window nearest the middle of the glyph opens as an eye on the note: the white of the eye shows, a red
    iris with a dark pupil and two catch lights opens like a lid lifting (the window's own bars are the lids). On the
    next beats it looks to one side, to the other, and back to the middle; it stays open until the word breaks. The
    glyph is not swapped (the eye is drawn inside its window), but the eye is clipped to the window where the word
    stands at the note, so the word must not be moved by another verb."""
    g = _real(c.span)[0]
    cs = A.comps(g, c.P)
    hs = K.holes(cs)
    if not hs:
        return
    bx = A.ink_box(cs)
    cy = (bx[1] + bx[3]) / 2
    win = min(hs[:4], key=lambda h: abs(K.center(h)[1] - cy))
    wb = K.box(win)
    L = c.line
    a = g.a

    def late():
        fx, nm = L.fx, c.name
        at = A.pos(g, a)
        wx, wy = at[0] + (wb[0] + wb[2]) / 2, at[1] + (wb[1] + wb[3]) / 2
        hw, hh = (wb[2] - wb[0]) / 2, (wb[3] - wb[1]) / 2
        r = min(hh * 1.45, hw * 0.6)
        vclip = "\\clip(" + " ".join(("m" if k == 0 else ("l" if k == 1 else "")) + f" {at[0] + x:.1f} {at[1] + y:.1f}"
                                     for k, (x, y) in enumerate(win)).strip() + ")"
        evs = []
        t_end = g.t_end
        # the white of the eye: the window itself, faintly lit
        evs.append(K.put(fx, nm, 5, a, t_end, (at[0], at[1]), [win],
                         f"\\bord0\\1c{bgr(mix(WHITE, c.col, .15))}\\blur0.8\\alpha&HFF&\\t(0,160,\\alpha&H48&)"))
        iris = [(0, K.glow(INORI, 2.5, 3, 0x70, 0x90), K.circle(r * 1.05)),
                (5, K.body(INORI, mix(INORI, BLACK, .55), 0.7, 0.35), K.circle(r)),
                (6, K.flat(mix(INORI, (255, 150, 120), .45), 0x40, 0.8), K.circle(r * 0.66, 0, r * 0.12)),
                (6, K.flat((58, 6, 18), 0x00, 0.4), K.circle(r * 0.38)),
                (7, K.flat(WHITE, 0x00, 0.3), K.circle(r * 0.2, -r * 0.36, -r * 0.36, 12)),
                (7, K.flat(WHITE, 0x70, 0.3), K.circle(r * 0.11, r * 0.34, r * 0.3, 10))]
        # where it looks: middle -> one side -> the other -> middle, a beat each (互いを認める)
        reach = max(0.0, hw - r * 0.95)
        bs = _beats(c, a + 0.35, g.t_out - 0.5)[:3]
        stops = [(a, 0.0)] + list(zip(bs, (-reach, reach, 0.0)))
        segs = []
        for (t0, x0), (t1, x1) in zip(stops, stops[1:] + [(t_end, stops[-1][1])]):
            segs.append((t0, t1, x0, x1))
        for k, (t0, t1, x0, x1) in enumerate(segs):
            if t1 - t0 < 0.02:
                continue
            m1 = min(ms(t1 - t0), 260)
            opn = "\\fscy0\\t(0,170,0.6,\\fscy100)" if k == 0 else ''
            for lay_, tags, poly in iris:
                evs.append(K.put_mv(fx, nm, lay_, t0, t1, (wx + x0, wy), (wx + x1, wy), [poly], tags + opn + vclip, 0, m1))
        rnd = random.Random(L.idx * 37 + 5)
        K.with_break(L, g, evs, lambda t: [K.move(K.circle(r, n=12), wx, wy)],
                     (5, K.body(INORI, mix(INORI, BLACK, .55), 0.6, 0.4)), _clip(c), rnd, drop=(8, 16))
    _late(L, late)


LIFE_VERBS = {'字芽': V_glyph_sprout, '字瞳': V_glyph_eye}
