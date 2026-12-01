"""kfx memory verbs II (朝焼けのスターマイン v2, 2026-11-28; generic, no song text inside).

用户 2026-11-28 02:07: "还是特效太少了, 物象和意象都缺 ... 这整首歌是偏向于比较 '刀' 的 ... 别人看完整个字幕, 甚至连你的高潮
是用什么展示的, 都没有印象." The story under the song: a Giftia lives 81,920 hours, then her memories are wiped; the last
night is a festival of fireworks; her last words are a wish to meet again. These verbs act that out on the words.

    烟花[·大]   fireworks made of the words: 0.3 s before each note a shell climbs from below the line to the glyph
               (a hot streak), on the note the glyph flashes and bursts - sparks are thrown from points of its own
               outline, fly out, slow, fall under gravity and fade (1.1 s, 48 sparks; ·大: 90 sparks, faster, 1.6 s, and the
               whole line flashes on the last one). Sparks are short streaks along their flight, a soft glow and a
               white core, drawn 30 times a second. The glyph stays where it is and readable.
    消忆        memory wipe: from each glyph's note + 0.4 s (or the line's last 0.9 s, whichever is later), right to
               left, the glyph is torn into 9 horizontal strips that slip sideways (at most 16 px), turn cold
               cyan-white, and go out one by one in steps (12 a second) - the glyph itself, not a copy of it.
    秒针        a clock's second hand: on every beat from the span's first note to the line's end, every glyph of
               the span ticks (turns 7 degrees in 0.03 s and springs back), and the glyph being sung ticks harder.
    溶滴        light melting: 0.15 s after each note the glyph's ink runs down from its top - a copy pinned at the
               glyph's top line stretches to 150 % downward, blurs and fades in 0.8 s, so the glyph seems to melt.
    褪          the colour drains: 0.3 s after each glyph is sung its fill goes to ash grey and it sinks 3 px.
"""
import math, random
from kfx_core import bgr, mix, WHITE, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
import kfx_glyphart as A

FIRE = [(255, 200, 110), (255, 140, 190), (140, 220, 255), (200, 255, 140), (210, 170, 255), (255, 240, 200)]
FPS = 30.0
GRAV = 330.0


def _streak(x, y, vx, vy, ln, w):
    d = math.hypot(vx, vy) or 1.0
    ux, uy = vx / d, vy / d
    nx, ny = -uy * w / 2, ux * w / 2
    hx, hy = x - ux * ln, y - uy * ln
    return f"m {x + nx:.1f} {y + ny:.1f} l {x - nx:.1f} {y - ny:.1f} {hx:.1f} {hy:.1f} "


def _points(g, P, n, rnd):
    pts = [(x, y) for p in _ink(g, P) for x, y in p]
    if not pts:
        return []
    rnd.shuffle(pts)
    return [(g.x + x, g.y + y) for x, y in pts[:n]]


def _burst(fx, nm, t, sparks, life, cl, layer=4):
    """sparks: [(x, y, vx, vy, col)] -> one event per colour per frame: glow + core streaks."""
    n = int(life * FPS)
    for k in range(n):
        tt = k / FPS
        fade = 1.0 - tt / life
        bycol = {}
        for x, y, vx, vy, col in sparks:
            dr = math.exp(-1.8 * tt)
            px = x + vx * (1 - dr) / 1.8
            py = y + vy * (1 - dr) / 1.8 + 0.5 * GRAV * tt * tt
            cvx, cvy = vx * dr, vy * dr + GRAV * tt
            bycol.setdefault(col, []).append(_streak(px, py, cvx, cvy, max(5.0, 0.07 * math.hypot(cvx, cvy)), 3.4))
        a_core = int(255 - 255 * fade ** 0.8)
        a_glow = int(255 - 200 * fade ** 0.8)
        for col, ds in bycol.items():
            d = ''.join(ds)
            fx.append(ev(layer, t + tt, t + tt + 1 / FPS, 'FX', nm, f"\\an7\\pos(0,0)\\bord3\\shad0\\1c{bgr(col)}\\3c{bgr(col)}\\blur4\\alpha&H{a_glow:02X}&{cl}\\p1", d + "{\\p0}"))
            fx.append(ev(layer + 1, t + tt, t + tt + 1 / FPS, 'FX', nm, f"\\an7\\pos(0,0)\\bord0\\shad0\\1c{bgr(mix(col, WHITE, .7))}\\blur0.6\\alpha&H{a_core:02X}&{cl}\\p1", d + "{\\p0}"))


def _shell(fx, nm, t0, t1, x, y0, y1, cl):
    n = max(2, int((t1 - t0) * FPS))
    for k in range(n):
        u = k / n
        y = y0 + (y1 - y0) * (1 - (1 - u) ** 2)
        vy = -(y0 - y1) * 2 * (1 - u) / (t1 - t0)
        d = _streak(x, y, 0.0, vy, 40, 4.5)
        fx.append(ev(4, t0 + k / FPS, t0 + (k + 1) / FPS, 'FX', nm, f"\\an7\\pos(0,0)\\bord2\\shad0\\1c&HE0F4FF&\\3c&H60B0FF&\\blur2.5\\alpha&H00&{cl}\\p1", d + "{\\p0}"))


# Agent Notes: 朝焼けのスターマイン kfx v2 (烟花 消忆 秒针 溶滴 褪: 刀的高潮)
# .agents/notes/implemented/feature/2026-11-28-kfx-starmine-v2.md
def V_fireworks(c):
    """烟花[·大]: see the module doc."""
    big = c.arg(0) == '大'
    L, cl = c.line, _clip(c)
    b = c.P['box']
    floor = b[3] - 20
    gl = [g for g in _real(c.span) if g.a < g.t_out - 0.35]
    rnd = random.Random(hash(L.text) & 0xffff)
    for k, g in enumerate(gl):
        add(g, (g.a - 0.02, {}), (g.a + 0.04, dict(sx=0.22, sy=0.22, dy=-8)), (g.a + 0.3, dict(sx=0.04, sy=0.04)), (g.a + 0.6, {}))
        g.glow = max(g.glow, 0.7)
    if big and gl:
        T = gl[-1].a
        for g in _real(L.glyphs):
            if g.t_in < T < g.t_out - 0.3:
                add(g, (T, {}), (T + 0.05, dict(sx=0.12, sy=0.12)), (T + 0.4, {}))

    def late():
        for k, g in enumerate(gl):
            col = FIRE[(k + rnd.randrange(6)) % len(FIRE)]
            t0 = max(g.t_in, g.a - 0.3)
            _shell(L.fx, c.name, t0, g.a, g.x + rnd.uniform(-6, 6), floor, g.y, cl)
            n = 90 if big else 48
            sp = []
            for x, y in _points(g, c.P, n, rnd):
                ang = math.atan2(y - g.y, x - g.x) + rnd.uniform(-0.4, 0.4)
                v = rnd.uniform(240, 460) * (1.35 if big else 1.0)
                sp.append((x, y, math.cos(ang) * v, math.sin(ang) * v - 60, col if rnd.random() < 0.75 else FIRE[5]))
            _burst(L.fx, c.name, g.a, sp, (1.6 if big else 1.1), cl)
            polys = _ink(g, c.P)
            if polys:
                A.follow(L.fx, c.name, 3, g, g.a, min(g.a + 0.45, g.t_out), polys, f"\\1a&HFF&\\bord6\\3c{bgr(col)}\\blur8{cl}",
                         lambda s0, s1: "\\3a&H10&\\t(0,450,\\3a&HFF&)")
    _late(L, late)


def V_wipe(c):
    """消忆: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span)]
    if not gl:
        return
    rnd = random.Random((hash(L.text) >> 3) & 0xffff)
    last = min(g.t_out for g in _real(L.glyphs))
    rank = {id(g): k for k, g in enumerate(sorted(_real(L.glyphs), key=lambda g: -g.x))}   # right to left over the whole line
    plan = []
    for g in gl:
        k = rank[id(g)]
        te = max(g.b + 0.25, last - 0.9 + 0.08 * k)
        te = min(te, g.t_out - 0.15)
        if te <= g.a + 0.1:
            continue
        add(g, (te - 0.01, {}), (te, dict(am=-1)), (g.t_end + 0.5, dict(am=-1)))
        plan.append((g, te))

    def late():
        for g, te in plan:
            polys = _ink(g, c.P)
            if not polys:
                continue
            top, h = g.y - g.size * 0.62, g.size * 1.24
            n = 9
            dur = 0.75
            for s in range(n):
                y0, y1 = top + h * s / n, top + h * (s + 1) / n
                die = te + rnd.uniform(0.25, dur)
                off = 0.0
                steps = int((die - te) * 12)
                for k in range(steps + 1):
                    t0 = te + k / 12
                    t1 = min(die, t0 + 1 / 12)
                    if t1 <= t0:
                        continue
                    off = max(-16, min(16, off + rnd.uniform(-6, 6)))
                    u = (t0 - te) / dur
                    col = mix((255, 255, 255), (150, 235, 255), min(1, u * 1.5))
                    a = int(min(255, 0x10 + 0xC0 * u))
                    clip = "\\clip(%d,%.1f,%d,%.1f)" % (round(g.x - g.size * 1.2), y0, round(g.x + g.size * 1.2), y1)
                    v = total(g.tracks, t0)           # the glyph itself is hidden now (am = -1): place the strips by hand
                    L.fx.append(ev(5, t0, t1, 'FX', c.name, f"\\an7\\pos({g.x + v['dx'] + off:.1f},{g.y + v['dy']:.1f})\\shad0\\1c&H201818&\\3c&H201818&\\bord4\\blur2"
                                   f"\\alpha&H{max(a, 0x70):02X}&{clip}\\p1", A.d_of(polys) + "{\\p0}"))   # dark under-edge (reads on a bright shot)
                    L.fx.append(ev(6, t0, t1, 'FX', c.name, f"\\an7\\pos({g.x + v['dx'] + off:.1f},{g.y + v['dy']:.1f})\\bord0\\shad0"
                                   f"\\1c{bgr(col)}\\blur0.4\\alpha&H{a:02X}&{clip}\\p1", A.d_of(polys) + "{\\p0}"))
    _late(L, late)


def V_tick(c):
    """秒针: see the module doc."""
    L = c.line
    sp = [g for g in _real(c.span)]
    if not sp:
        return
    t_end = min(g.t_out for g in _real(L.glyphs)) - 0.15
    beats = [t for t in (c.P.get('beats') or []) if sp[0].a - 0.05 <= t < t_end]
    for t in beats:
        for g in sp:
            k = 1.8 if g.a <= t < g.b else 1.0
            add(g, (t, {}), (t + 0.03, dict(rz=7 * k, dx=1.5 * k)), (t + 0.15, dict(rz=-1.5 * k)), (t + 0.24, {}))


def V_meltdrip(c):
    """溶滴: see the module doc."""
    L, cl = c.line, _clip(c)
    gl = [g for g in _real(c.span) if g.a + 0.15 < g.t_out - 0.5]
    for g in gl:
        t = g.a + 0.15
        add(g, (t, {}), (t + 0.3, dict(sy=0.06, dy=3, bl=0.5)), (t + 0.9, {}))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            t = g.a + 0.15
            top = -g.size * 0.55
            for k in range(8):
                u = (k + 1) / 8
                s = 1 + 0.5 * u
                ps = [[(x, top + (y - top) * s) for x, y in p] for p in polys]
                a = int(0x30 + 0xC0 * u)
                A.follow(L.fx, c.name, 2, g, t + 0.1 * k, min(t + 0.1 * (k + 1), g.t_out), ps,
                         f"\\bord0\\1c{bgr(mix(L.color, WHITE, .5))}\\blur{1 + 4 * u:.1f}\\alpha&H{a:02X}&{cl}")
    _late(L, late)


def V_drain(c):
    """褪: see the module doc."""
    for g in _real(c.span):
        t = g.b + 0.3
        if t < g.t_out - 0.2:
            g.dim.append((t, (196, 198, 210)))   # 150 -> 196 (03:00: grey on a bright shot was unreadable)
            add(g, (t, {}), (t + 0.4, dict(dy=3)), (g.t_out, dict(dy=3)))


MEMORY2_VERBS = {'烟花': V_fireworks, '消忆': V_wipe, '秒针': V_tick, '溶滴': V_meltdrip, '褪': V_drain}
