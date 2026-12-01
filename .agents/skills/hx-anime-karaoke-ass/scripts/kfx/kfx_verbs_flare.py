"""kfx verbs: a light crystal born under the words that runs ahead of the singing and rises out beside them
(v9c, 2026-11-26, 罪恶王冠 1:15). Song-agnostic; times come from the design; default off (only a design that names it uses it).

    光晶·<t0>·<t2>·<t3>   (on the span it is born under)
        the shot (罪恶王冠 1:14.1-1:16.1, camera rising through the crystal city): out of the snow a light spike shoots up
        (75.45) and a glowing crystal star rises past the lyrics, growing, and melts into light at the cut (76.1).
        Done by the words, ahead of the picture and of the singing:
          t0        a point of light opens in the seam (between the JP and CN rows) under the span (歌 = the song);
          t0-t2     lying flat in the seam (no ray reaches up into the glyph feet) it runs right, reaching each later
                    glyph 0.08 s before its note: that glyph is lit from below (a pale copy of its ink 2.5 px under
                    the fill) and lifted 6 px, and stays so - the light carries the song along under the words;
          t2        past the line's right end it shoots up thin (the light spike, fscy 150) and opens;
          t2-t3     it rises beside the line to the height of its upper half, growing to full (R 52 px: a hexagonal
                    core, eight rays, the vertical longest, a soft glow);
          t3+       it opens a little and melts into a few motes rising, gone by the line's own end (kfx_residue: 0).
        Never over a glyph (seam, then outside the line end; check the next line's ink too), never past the lyric
        box (clip), no twinkle, no turning. One shape for the whole song: no other verb draws this star.
"""
import math, random
from kfx_core import ev, bgr, mix, kf, WHITE
from kfx_draw import ms
from kfx_hit import poly_d
from kfx_verbs_pop import _late, _real
import kfx_glyphart as A
from kfx_ice_base import ramp
from kfx_crys_kit import clip, seam, seam_box, foot

R = 52.0                                          # full radius of the longest ray, px at 1080p
CORE, RAY, BLOOM = (255, 255, 255), (250, 250, 255), (140, 206, 255)
RIM, DEEP = (118, 96, 206), (70, 46, 138)          # a violet rim: the star reads on the white snow too
LEAD, BORN = 0.08, 0.25                            # under a glyph this long before its note; a point of light opening


def _ray(ang, ln, w):
    a = math.radians(ang)
    d, n = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
    return [(n[0] * w, n[1] * w), (d[0] * ln, d[1] * ln), (-n[0] * w, -n[1] * w), (-d[0] * w, -d[1] * w)]


def star():
    """(bloom, rays, core) polygons about the origin, full size."""
    rays = [_ray(90, R, R * 0.1), _ray(270, R * 0.6, R * 0.09), _ray(0, R * 0.55, R * 0.085), _ray(180, R * 0.55, R * 0.085)]
    rays += [_ray(a, R * 0.34, R * 0.06) for a in (45, 135, 225, 315)]
    k = 0.27 * R
    core = [[(0, -k * 1.25), (k * 0.82, -k * 0.6), (k * 0.82, k * 0.6), (0, k * 1.25), (-k * 0.82, k * 0.6), (-k * 0.82, -k * 0.6)]]
    bloom = [[(0.62 * R * math.cos(math.radians(a)), 0.62 * R * math.sin(math.radians(a))) for a in range(0, 360, 24)]]
    inner = [[(0.3 * R * math.cos(math.radians(a)), 0.3 * R * math.sin(math.radians(a))) for a in range(0, 360, 30)]]
    return bloom, inner, rays, core


def _d(polys):
    return ' '.join(poly_d(p) for p in polys)


# Agent Notes: 光晶 (罪恶王冠 1:15): 缝里跑在唱前面托起经过的字, 出行尾刺出光再升起化光, 本句结束前走完; 默认关
# .agents/notes/implemented/feature/2026-11-26-kfx-flare-v9c.md
def V_flare(c):
    """光晶·<t0>·<t2>·<t3>: see the module doc."""
    L, P = c.line, c.P
    t0, t2, t3 = (float(c.arg(k)) for k in range(3))
    gl = _real(L.glyphs)
    span = _real(c.span)
    seam(L, P, 12)

    def late():
        fx, nm, cl = L.fx, c.name, clip(c)
        rnd = random.Random(L.idx * 131 + 7)      # its own: the shared rnd would move every later line's draw
        top, bot, _, _ = seam_box(L, P, gl)
        ys = (top + bot) / 2
        xs = sum(g.x for g in span) / len(span)
        boxes = {id(g): A.ink_box(A.comps(g, P)) for g in gl if A.comps(g, P)}
        right = max(g.x + boxes[id(g)][2] for g in gl if id(g) in boxes)
        uptop = min(g.y + boxes[id(g)][1] for g in gl if id(g) in boxes)
        after = [g for g in gl if g.x > xs + 1]
        # the run: under each glyph after the span a little before its note (the light is there first), then past the end
        way = [(t0, xs)] + [(round(g.a - LEAD, 2), g.x) for g in after if t0 + 0.1 < g.a - LEAD < t2 - 0.05]
        xe = right + R * 1.2
        way.append((t2, xe))
        T = (xe - 2, uptop + R * 0.9)
        bloom, inner, rays, core = star()
        parts = [(4, bloom, f"\\bord0\\1c{bgr(mix(BLOOM, WHITE, .3))}\\blur16", 0x48),
                 (5, inner, f"\\bord0\\1c{bgr(mix(BLOOM, WHITE, .5))}\\blur7", 0x30),
                 (6, rays, f"\\bord2.2\\1c{bgr(RAY)}\\3c{bgr(mix(BLOOM, RIM, .4))}\\3a&H58&\\blur2.2", 0x00),
                 (7, core, f"\\bord1.2\\1c{bgr(CORE)}\\3c{bgr(DEEP)}\\3a&H18&\\blur0.5", 0x00)]
        t4 = min(t3 + 0.34, L.t_end - 0.03)          # gone with its line: nothing of it stands beside the next one
        SX, SY = 44, 22                           # in the seam it lies flat: no ray reaches up into the glyph feet
        legs = [(t0, t0 + BORN, (xs, ys), (xs, ys), (6, 6), (SX, SY), 255, None)]
        w2 = [(max(t, t0 + BORN), x) for t, x in way]
        for (ta, xa), (tb, xb) in zip(w2, w2[1:]):
            legs.append((ta, tb, (xa, ys), (xb, ys), (SX, SY), (SX, SY), None, None))
        legs += [(t2, t3, (xe, ys), T, (SX, SY), (100, 100), None, None),
                 (t3, t4, T, (T[0] + 2, T[1] - 8), (100, 100), (124, 124), None, 255)]
        for lay, polys, tags, al in parts:
            d = _d(polys)
            for a, b, p, q, s0, s1, f0, f1 in legs:
                if b - a < 0.01:
                    continue
                acc = 1.8 if a == t2 else 1.0     # rises easing out
                if f0 is not None:                # born: a point of light opens
                    fade = f"\\alpha&HFF&\\t(0,{ms(b - a)},0.6,\\alpha&H{al:02X}&)"
                elif f1 is not None:
                    fade = f"\\alpha&H{al:02X}&\\t({ms((b - a) * 0.2)},{ms(b - a)},\\alpha&HFF&)"
                else:
                    fade = f"\\alpha&H{al:02X}&"
                grow = f"\\t(0,{ms(b - a)},{acc},\\fscx{s1[0]}\\fscy{s1[1]})" if s1 != s0 else ''
                if a == t2:                       # out of the seam it first shoots up thin (the light spike), then opens
                    m = ms((b - a) * 0.3)
                    grow = f"\\t(0,{m},0.7,\\fscx{s0[0] + 6}\\fscy150)\\t({m},{ms(b - a)},1.4,\\fscx{s1[0]}\\fscy{s1[1]})"

                fx.append(dict(ev(lay + 20, round(a, 2), round(b, 2), 'FX', nm,
                                  f"\\an7\\move({p[0]:.1f},{p[1]:.1f},{q[0]:.1f},{q[1]:.1f})\\shad0{tags}"
                                  f"\\fscx{s0[0]}\\fscy{s0[1]}{grow}{fade}{cl}\\p1", d + "{\\p0}"), _free=True))
        for k in range(5):                        # motes left behind as it rises, then the star melting into them
            u = (k + 0.5) / 5
            at = (xe + (T[0] - xe) * u + rnd.uniform(-3, 3), ys + (T[1] - ys) * u ** 0.7 + R * 0.45)
            _mote(fx, nm, at, t2 + (t3 - t2) * u, rnd, cl, life=min(0.5, L.t_end - 0.03 - t2 - (t3 - t2) * u))
        for k in range(6):
            a = math.radians(rnd.uniform(200, 340))
            _mote(fx, nm, (T[0] + math.cos(a) * R * 0.5, T[1] + math.sin(a) * R * 0.4), t3 + 0.02 * k, rnd, cl, rise=(14, 26),
                  life=max(0.12, L.t_end - 0.03 - t3 - 0.02 * k))
        # the words it runs under are lit from below and held up a little, each before its note
        from kfx_verbs_mvact import _ink
        for t, x in way[1:-1]:
            g = next(g for g in after if abs(g.x - x) < 0.01)
            if t < g.t_in + 0.1 or t > g.t_out - 0.15:
                continue
            g.tracks.append(kf((t - 0.04, {}), (t + 0.16, dict(dy=-6.0))))
            polys = [[(px, py + 2.5) for px, py in p] for p in _ink(g, P)]
            A.follow(fx, nm, 3, g, t - 0.06, g.t_out, polys, f"\\bord2.4\\1c{bgr(mix(BLOOM, WHITE, .6))}\\3c{bgr(BLOOM)}\\blur2.6{cl}",
                     lambda s0, s1, t=t: ramp([(t - 0.06, 255), (t + 0.08, 0x00), (t + 0.6, 0x50)], s0, s1, '1a')
                     + ramp([(t - 0.06, 255), (t + 0.08, 0x10), (t + 0.6, 0x70)], s0, s1, '3a'))
    _late(L, late)


def _mote(fx, nm, at, t, rnd, cl, rise=(10, 20), life=0.5):
    r = rnd.uniform(1.4, 2.4)
    d = [(0, -r * 1.6), (r, 0), (0, r * 1.6), (-r, 0)]
    x, y = at
    dx, dy = rnd.uniform(-4, 6), -rnd.uniform(*rise)
    fx.append(dict(ev(26, round(t, 2), round(t + life, 2), 'FX', '', f"\\an7\\move({x:.1f},{y:.1f},{x + dx:.1f},{y + dy:.1f})\\shad0\\bord0.8"
                      f"\\1c{bgr(WHITE)}\\3c{bgr(BLOOM)}\\3a&H60&\\blur0.7\\t({ms(life * 0.35)},{ms(life)},\\1a&HFF&\\3a&HFF&){cl}\\p1",
                      poly_d(d) + "{\\p0}"), n=nm, _free=True))


FLARE_VERBS = {'光晶': V_flare}
