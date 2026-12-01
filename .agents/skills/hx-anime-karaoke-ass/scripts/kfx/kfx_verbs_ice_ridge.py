"""kfx verbs: 晶棱 (the second of the 冰晶 strengths; see kfx_verbs_ice for why and the order). Split out 2026-11-25."""
import math, random
from kfx_core import ev, bgr, mix, WHITE
from kfx_hit import poly_d
from kfx_draw import ms
from kfx_verbs_pop import _late, _clip, _real
import kfx_glyphart as A
from kfx_verbs_form import VIOLET
from kfx_ice_base import CYAN, DEEP, ramp, _ink, _bands, _end_at_shatter, _fall
import kfx_crys_kit as CK



def _pitches(c, gl):
    """the sung pitch of each glyph (median of the moras under its note), octave slips folded to the line's median;
    None where nothing was voiced (filled from the neighbours)."""
    P = c.P.get('pitch') or []
    raw = []
    for g in gl:
        v = sorted(p for s, e, p in P if p is not None and s is not None and g.a - 0.02 <= (s + e) / 2 <= max(g.b, g.a + 0.1) + 0.02)
        raw.append(v[len(v) // 2] if v else None)
    have = [p for p in raw if p is not None]
    if not have:
        return [None] * len(gl)
    med = sorted(have)[len(have) // 2]
    fold = [None if p is None else p - 12 * round((p - med) / 12) for p in raw]
    for k, p in enumerate(fold):
        if p is None:
            near = [q for q in fold[max(0, k - 1):k + 2] if q is not None]
            fold[k] = sum(near) / len(near) if near else med
    return fold


def _prism(w, h, tilt):
    """one slender crystal point standing on its foot (local px, origin = the foot's centre; scaling y about it grows
    the crystal up): a hexagonal prism seen from the side with a low pyramid tip. Returns (lit face, shaded face, light
    sliver along the lit edge, whole silhouette), tilted by `tilt` degrees about the foot."""
    tip = min(h * 0.38, w * 2.1)
    m = w * 0.12                                            # the front edge, a little right of centre
    lit = [(-w, 0), (-w, -h + tip), (0, -h), (m, -h + tip * 0.4), (m, 0)]
    sh = [(m, 0), (m, -h + tip * 0.4), (0, -h), (w, -h + tip), (w, 0)]
    sl = [(-w * 0.78, -1.5), (-w * 0.78, -h + tip * 1.08), (-w * 0.2, -h + tip * 0.3), (-w * 0.45, -h + tip * 1.1), (-w * 0.45, -1.5)]
    sil = [(-w, 0), (-w, -h + tip), (0, -h), (w, -h + tip), (w, 0)]
    r = math.radians(tilt)
    rot = lambda ps: [(x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)) for x, y in ps]
    return rot(lit), rot(sh), rot(sl), rot(sil)


def V_crystal_ridge(c):
    """晶棱: put on the line's first patch; it acts on the whole line. In the seam under the words (between the JP row and
    the CN row, whose CN row moves down a few px to make room - kfx_crys_kit.seam), on each glyph's note a small cluster
    of crystal points sprouts up toward that glyph's foot (a main point and two smaller leaning ones, 0.06 s apart): the
    main point is as tall as the pitch sung on that glyph (pitch.json; the line's lowest note about half the seam, the
    highest touches the foot of the glyph), so the row of tips is the melody, right under the syllables that sing it.
    The crystals are slender hexagonal prisms: a lit face, a shaded face with a touch of the show's violet, a sliver of
    light, a fine bright edge and a soft cold glow. The sung glyphs go cold (white at the top to cyan at the foot). On the
    last note a glint runs once along the tips, left to right. At the exit every point drops a little, turns a little
    and fades with the line's shards.
    v8 (用户 2026-11-26): it used to stand over the ruby - "冰晶...在文本的上方, 太突兀了, 也不贴着文字. 我希望在...日语文本和中文
    文本中间那一块地方长出来". No frost hairline any more (a line beside standing text reads as an underline, 坑 39d)."""
    L = c.line
    if getattr(L, 'ice_ridge', False):
        return
    L.ice_ridge = True
    gl = _real(L.glyphs)
    pit = _pitches(c, gl)
    have = [p for p in pit if p is not None]
    lo = min(have) if have else 0
    span = max(7.0, (max(have) - lo) if have else 7.0)
    P = c.P
    CK.seam(L, P, 16)
    sy, sb, _, _ = CK.seam_box(L, P, gl)
    yb = sb                                                     # the points stand on the CN row's head room
    # each point reaches up toward its own glyph's foot: lowest note half the room, highest note 2 px short of the foot
    room = [max(10.0, yb - CK.foot(g, P) - 2) for g in gl]
    hs = [r * (0.72 if p is None else 0.45 + 0.55 * min(1.0, (p - lo) / span)) for r, p in zip(room, pit)]
    for g in gl:
        g.shard_skin = [(5, f"\\bord0.8\\1c{bgr(mix(CYAN, WHITE, .45))}\\3c{bgr(WHITE)}\\blur0.4", "\\1a&H70&\\3a&H60&", 0.4)]

    def late():
        fx, nm = L.fx, c.name
        cl = _clip(c)
        rnd = random.Random(L.idx * 31 + 7)
        lit = mix(CYAN, WHITE, 0.72)
        shade = mix(mix(DEEP, VIOLET, 0.25), CYAN, 0.4)
        edge = mix(CYAN, WHITE, 0.85)
        t_gl = max(gl[0].a + 0.5, min(gl[-1].a, min(g.t_out for g in gl) - 0.8))   # done before the line breaks
        x0, x1 = gl[0].x, gl[-1].x
        pts = []
        for g, H in zip(gl, hs):
            dur = max(0.12, min(0.32, g.b - g.a + 0.06))
            # a glyph sung right before the line breaks (る of L25: sung 186.90, broken 186.95) grows its cluster ahead of
            # its note, so it is whole for a moment before it falls (v4 left it a stub)
            early = max(0.0, min(0.3, g.a + 0.12 + dur + 0.1 - g.t_out))
            for k, (dx, w, hk, tl, dt) in enumerate(((0, 8.0, 1.0, rnd.uniform(-4, 4), 0.0),
                                                     (-12.5, 5.6, 0.62, -rnd.uniform(11, 18), 0.06),
                                                     (11.5, 5.0, 0.5, rnd.uniform(12, 20), 0.12))):
                x = g.x + dx + rnd.uniform(-1.5, 1.5)
                ta = g.a + dt - early
                pts.append((g, x, _prism(w, H * hk, tl), ta, dur))
        for g, x, (lf, sf, sl, sil), ta, dur in pts:
            t_e = g.t_out
            tg = t_gl + 0.55 * (x - x0) / max(1, x1 - x0)
            grow = f"\\fscy0\\t(0,{ms(dur)},0.5,\\fscy100)"
            glint = ''
            if tg > ta + dur and tg < t_e - 0.15:
                glint = (f"\\t({ms(tg - ta)},{ms(tg - ta + 0.1)},\\3a&H00&\\3c{bgr(WHITE)})"
                         f"\\t({ms(tg - ta + 0.1)},{ms(tg - ta + 0.45)},\\3a&H50&\\3c{bgr(edge)})")
            for lay, poly, tags in ((5, sil, f"\\bord3\\1c{bgr(CYAN)}\\3c{bgr(CYAN)}\\1a&H80&\\3a&HA8&\\blur3.5"),
                                    (6, lf, f"\\bord0\\1c{bgr(lit)}\\1a&H28&\\blur0.35"),
                                    (6, sf, f"\\bord0\\1c{bgr(shade)}\\1a&H30&\\blur0.35"),
                                    (7, sl, f"\\bord0\\1c{bgr(WHITE)}\\1a&H68&\\blur0.5"),
                                    (7, sil, f"\\bord0.6\\1c{bgr(lit)}\\3c{bgr(edge)}\\1a&HFF&\\3a&H50&\\blur0.3" + glint)):
                e = ev(lay, ta, t_e, 'FX', nm, f"\\an7\\pos({x:.1f},{yb:.1f})\\shad0{tags}{grow}{cl}\\p1", poly_d(poly) + "{\\p0}")
                e['_col'] = (g, x)
                fx.append(e)
        # the cold fill of the sung glyphs
        for g in gl:
            cs = A.comps(g, c.P)
            if not cs:
                continue
            bx = A.ink_box(cs)
            bands = _bands(_ink(cs), bx[1], bx[3], 5)
            evs = []
            for k, ps in enumerate(bands):
                if not ps:
                    continue
                col = mix(WHITE, mix(CYAN, DEEP, 0.15), (k / 4) ** 1.2)
                evs += A.follow(fx, nm, 5, g, g.a, g.t_end, ps, f"\\bord0\\1c{bgr(col)}\\blur0.5{cl}",
                                lambda s0, s1, g=g: ramp([(g.a, 255), (max(g.b, g.a + 0.12), 0x18)], s0, s1, '1a'))
            _end_at_shatter(L, g, evs)

        def breakup():
            for g, x, (lf, sf, sl, sil), ta, dur in pts:
                t = round(getattr(g, 'shatter_at', None) or g.t_out, 2)
                for e in L.fx:
                    if e.get('_col') and e['_col'][0] is g and e['_col'][1] == x:
                        e['e'] = max(e['s'], t)
                if t <= ta + 0.02:
                    continue
                life = max(0.2, min(0.38, g.t_end - t + 0.04))
                _fall(L.fx, nm, t, life, [[(x + px, yb + py) for px, py in sil]],
                      (6, f"\\bord0.6\\1c{bgr(mix(lit, shade, .4))}\\3c{bgr(edge)}\\1a&H38&\\3a&H50&\\blur0.4"), rnd, cl, drop=(4, 11), side=rnd.choice((-1, 1)))
            L.fx[:] = [e for e in L.fx if e['e'] - e['s'] > 0.005]
        L.after_shatter = getattr(L, 'after_shatter', []) + [breakup]
    _late(L, late)


# ---------------------------------------------------------------- 晶化


RIDGE_VERBS = {'晶棱': V_crystal_ridge}
