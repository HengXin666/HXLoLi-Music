"""kfx memory verbs V (朝焼けのスターマイン v3.1, 2026-11-28; generic, no song text inside).

用户 03:00: "你这个万花筒做得很粗糙" / "融化 ... 那句特效的融化并不明显" / "一开始说的关于 君, 迷茫 等内容, 你说有个迷雾的效果,
但只看见 君 这一个字, 而且这里也没有做成那种效果". These replace 万花筒 and add 迷雾 and 融化.

    迷雾[·<字>]  fog over the line: from the line's entrance five long soft wisps of mist (white, blur 22, 70-85 %
                see-through) drift slowly across the words in front of them and every glyph is out of focus;
                on <字>'s note (default the span's first) the mist in front of it thins and the glyph comes clear
                for 0.8 s, then the fog closes again.
    万花筒[·裂]  a kaleidoscope: on the span's first note a rosette opens behind the line - the span's last glyph, as
                thin lines of light, set on a ring and repeated twelve times (six turns, each with its mirror)
                like the mirrors of a kaleidoscope; it turns slowly (40 degrees) in three colours, each layer a
                little behind the other, until the line leaves. ·裂 = half-way a crack runs through it and the two
                halves part 4 px and dim.
    融化         melting: 0.15 s after each note the glyph melts - its ink is cut into seven upright strips and
                each runs down from the glyph's top line by its own amount (to 110-128 %) over 1.1 s, soft at
                the ends, and stays melted until the line leaves; the glyph's top half stays readable.
"""
import math, random
from kfx_core import bgr, mix, WHITE, ev, total
from kfx_hit import add
from kfx_verbs_pop import _real, _late
from kfx_verbs_mvact import _ink
from kfx_verbs_gensokyo import _clip
import kfx_glyphart as A
from kfx_verbs_memory3 import draw, _box


def _ell(cx, cy, rx, ry, n=20):
    pts = [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return 'm ' + ' '.join((f"{x:.1f} {y:.1f}" if k != 1 else f"l {x:.1f} {y:.1f}") for k, (x, y) in enumerate(pts))


# Agent Notes: 朝焼けのスターマイン kfx v3.1 (迷雾 万花筒 融化 返工, 替身带暗边)
# .agents/notes/implemented/feature/2026-11-28-kfx-starmine-v31.md
def V_fog(c):
    L, cl = c.line, _clip(c)
    al = _real(L.glyphs)
    if not al:
        return
    tgt = c.arg(0)
    sp = _real(c.span)
    focus = next((g for g in al if tgt and g.ch == tgt), sp[0] if sp else al[0])
    T0, T1 = al[0].t_in, min(g.t_out for g in al)
    for g in al:
        add(g, (g.t_in, dict(bl=6)), (g.t_out, dict(bl=6)))
    tf = focus.a
    add(focus, (tf - 0.3, {}), (tf, dict(bl=-6)), (tf + 0.8, dict(bl=-6)), (tf + 1.2, {}))
    rnd = random.Random(len(L.text) * 7 + 1)
    xL, xR = al[0].x - 120, al[-1].x + 120
    y = al[0].y

    def late():
        dur = int((T1 - T0) * 1000)
        for k in range(5):
            cx = rnd.uniform(xL, xR)
            cy = y + rnd.uniform(-26, 26)
            rx, ry = rnd.uniform(170, 280), rnd.uniform(26, 44)
            dx = rnd.choice((-1, 1)) * rnd.uniform(50, 110)
            a = rnd.randrange(0xB0, 0xD8)
            near = abs(cx - focus.x) < rx * 0.8
            fade = ''
            if near:
                s0, s1 = int((tf - 0.35 - T0) * 1000), int((tf - T0) * 1000)
                s2, s3 = int((tf + 0.8 - T0) * 1000), int((tf + 1.3 - T0) * 1000)
                fade = f"\\t({s0},{s1},\\alpha&HF4&)\\t({s2},{s3},\\alpha&H{a:02X}&)"
            L.fx.append(ev(7, T0, T1, 'FX', c.name, f"\\an7\\move(0,0,{dx:.1f},0)\\bord0\\shad0\\1c&HF4F0EC&\\blur22\\alpha&HFF&"
                           f"\\t(0,500,\\alpha&H{a:02X}&){fade}\\t({max(0, dur - 500)},{dur},\\alpha&HFF&){cl}\\p1", _ell(cx, cy, rx, ry) + "{\\p0}"))
    _late(L, late)


def V_kaleido2(c):
    L, cl = c.line, _clip(c, top=44)
    crack = c.arg(0) == '裂'
    sp = [g for g in _real(c.span)]
    al = _real(L.glyphs)
    if not sp:
        return
    t0, t1 = sp[0].a, min(g.t_out for g in al)
    cx, cy = (al[0].x + al[-1].x) / 2, sp[0].y - 6
    R = 74.0

    def late():
        if t1 - t0 < 0.6:
            return
        parts = []
        for k, g in enumerate(sp[-1:]):                           # one glyph (the span's last) in the mirrors
            polys = _ink(g, c.P)
            if not polys:
                continue
            base = [[(x * 0.8, y * 0.8 + R) for x, y in p] for p in polys]
            for j in range(6):
                for mir in (1, -1):
                    a = math.radians(60 * j + (15 if mir < 0 else 0))
                    ca, sa = math.cos(a), math.sin(a)
                    parts.append(A.d_of([[(cx + (mir * x) * ca - y * sa, cy + (mir * x) * sa + y * ca) for x, y in p] for p in base]))
        d = ' '.join(parts)
        dur = int((t1 - t0) * 1000)
        cols = [(255, 196, 236), (184, 226, 255), (255, 236, 190)]
        for i, col in enumerate(cols):
            lag = 120 * i
            body = f"\\an7\\org({cx:.1f},{cy:.1f})\\bord1.4\\shad0\\1c{bgr(col)}\\1a&HD8&\\3c{bgr(col)}\\blur0.8\\frz{-8 * i}"
            if not crack:
                L.fx.append(ev(0, t0 + lag / 1000, t1, 'FX', c.name, body + f"\\pos(0,0)\\alpha&HFF&\\t(0,450,\\3a&H40&\\1a&HD8&)\\t(0,{dur},\\frz{-8 * i - 40})"
                               f"\\t({max(450, dur - 450)},{dur},\\3a&HFF&){cl}\\p1", d + "{\\p0}"))
            else:
                half = dur // 2
                L.fx.append(ev(0, t0 + lag / 1000, t0 + half / 1000, 'FX', c.name, body + f"\\pos(0,0)\\alpha&HFF&\\t(0,450,\\3a&H40&\\1a&HD8&)\\t(0,{half},\\frz{-8 * i - 20}){cl}\\p1", d + "{\\p0}"))
                b = c.P.get('box') or (0, 0, 1920, 1080)
                for side in (-1, 1):
                    rc = "\\clip(%d,%d,%d,%d)" % ((round(b[0] + 24), round(b[1] + 44), round(cx), round(b[3] - 24)) if side < 0 else (round(cx), round(b[1] + 44), round(b[2] - 24), round(b[3] - 24)))
                    L.fx.append(ev(0, t0 + half / 1000, t1, 'FX', c.name, body.replace(f"\\frz{-8 * i}", f"\\frz{-8 * i - 20}") +
                                   f"\\pos({4 * side},{2 * side})\\3a&H40&\\t(0,300,\\3a&H90&)\\t({max(300, dur - half - 400)},{dur - half},\\3a&HFF&){rc}\\p1", d + "{\\p0}"))
    _late(L, late)


def V_melt2(c):
    L = c.line
    gl = [g for g in _real(c.span) if g.a + 0.15 < g.t_out - 0.4]
    rnd = random.Random(len(L.text) * 3 + 11)
    for g in gl:
        t = g.a + 0.15
        add(g, (t - 0.01, {}), (t, dict(am=-1)), (g.t_end + 0.3, dict(am=-1)))

    def late():
        for g in gl:
            polys = _ink(g, c.P)
            if not polys:
                continue
            x0, y0, x1, y1 = _box(polys)
            t = g.a + 0.15
            n = 7
            amt = [rnd.uniform(0.1, 0.28) for _ in range(n)]   # 03:43 用户: 有点太融化了
            col = mix(L.color, WHITE, 0.6)
            v = total(g.tracks, t)
            ox, oy = g.x + v['dx'], g.y + v['dy']
            steps = 10
            for k in range(steps + 1):
                u = min(1.0, k / steps)
                a0 = t + 0.11 * k
                a1 = a0 + 0.11 if k < steps else g.t_out
                if a0 >= g.t_out:
                    break
                for i in range(n):
                    cx0 = x0 + (x1 - x0) * i / n
                    cx1 = x0 + (x1 - x0) * (i + 1) / n
                    s = 1 + amt[i] * (u ** 1.3)
                    ps = [[(x, y0 + (y - y0) * s) for x, y in p] for p in polys]
                    clp = "\\clip(%.1f,%.1f,%.1f,%.1f)" % (ox + cx0, oy + y0 - 4, ox + cx1 + 0.6, oy + y0 + (y1 - y0) * s + 6)
                    draw(L, c.name, 4, g, a0, min(a1, g.t_out), ps, f"\\1c{bgr(col)}\\blur{0.5 + 1.8 * u:.1f}{clp}", edge=True)
    _late(L, late)


MEMORY5_VERBS = {'迷雾': V_fog, '万花筒': V_kaleido2, '融化': V_melt2}
