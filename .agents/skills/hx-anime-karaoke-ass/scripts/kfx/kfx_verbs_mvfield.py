"""kfx MV particle field (东方《果てなき風の軌跡さえ》 v6, 2026-11-27; generic, reads <工程>/mv_particles.json).

用户 2026-11-27 21:57: "弹幕在那里, 你为什么不直接去复用它的弹幕特效呢? 直接围绕这一整句去做一个背景, 并且每一帧都可以让它
呈现不同的样子, 去关联背后的效果 ... 我要做的是那种粒子特效, 你不要一直围绕着文字去做."

    粒子场[·弱]   behind the whole line, for as long as it is on screen, the MV's own particles of that very moment (its
                  bullets and lasers in the battle, its fireflies, golden bokeh and sparkles later; found frame by frame
                  by kfx_mvparticles.py) are laid over the lyric band, one picture per video frame (24 a second), in the
                  colours the MV gave them: a bright core and a soft halo each; its lasers, lightning
                  and slashes (beams) as clean tapered beams, a soft glow in their colour and a white-hot core
                  (their own shape and width from the MV, lightning keeps its zigzag); under ·战 a short afterglow. The field fades in with the line and out
                  as it leaves; on each note it flares (halo and core brighter for 0.2 s) and the particles near the
                  glyph being sung are pushed away from it (up to 26 px within 140 px), so the field answers the singing.
                  Inside the band it fades towards the edges (an ellipse) and is dimmer on the row the lyrics stand on.
                  ·弱 = everything at about half strength.
    粒子场·战      the same, as one unbroken battle (v6.1, 用户 22:27 "特效有点混乱 ... 希望它是连贯的, 即便单独播放, 也能让
                  人知道这里发生了一场大战"): lines marked ·战 hand the field on to each other with no fade between them,
                  and the words are under fire: when the MV frame flashes (its brightness jumps by 0.08 within 2 frames:
                  a blow, a blast, lightning) the whole line is jolted away from where the light came from and its
                  field flares; when a beam (a laser, lightning) runs through a glyph, that glyph is knocked
                  along the laser and springs back (at most once per 0.35 s a glyph).
"""
import json, math, os
from kfx_core import ev, bgr, mix, WHITE
from kfx_verbs_pop import _real

_CACHE = {}
from kfx_hit import add, shake_line
K = 0.5523


def _load(proj):
    if proj not in _CACHE:
        p = os.path.join(proj, 'mv_particles.json')
        if not os.path.exists(p):
            raise FileNotFoundError(f'{p} 不存在 (先跑 kfx_mvparticles.py scan <工程> <t0-t1>)')
        import kfx_mvparticles
        _CACHE[proj] = kfx_mvparticles.load(proj)
    return _CACHE[proj]


def circ(x, y, r):
    """a circle to a tenth of a pixel (用户 22:56: no whole-pixel snapping on a 1080p canvas)."""
    k = r * K
    q = lambda v: f"{v:.1f}"
    return (f"m {q(x + r)} {q(y)} b {q(x + r)} {q(y + k)} {q(x + k)} {q(y + r)} {q(x)} {q(y + r)} "
            f"b {q(x - k)} {q(y + r)} {q(x - r)} {q(y + k)} {q(x - r)} {q(y)} "
            f"b {q(x - r)} {q(y - k)} {q(x - k)} {q(y - r)} {q(x)} {q(y - r)} "
            f"b {q(x + k)} {q(y - r)} {q(x + r)} {q(y - k)} {q(x + r)} {q(y)} ")


def _bin(R, G, B):
    mx, mn = max(R, G, B), min(R, G, B)
    if mx - mn < 40:
        return 6
    if mx == R:
        h = ((G - B) / (mx - mn)) % 6
    elif mx == G:
        h = (B - R) / (mx - mn) + 2
    else:
        h = (R - G) / (mx - mn) + 4
    return int(h) % 6


# Agent Notes: 东方 果てなき風の軌跡さえ kfx v6 (MV 粒子场)
# .agents/notes/implemented/feature/2026-11-27-kfx-hatenaki-mvfield.md
def V_mvfield(c):
    """粒子场[·弱]: see the module doc."""
    weak, war = c.arg(0) == '弱', c.arg(0) == '战'
    L, P = c.line, c.P
    fps, frames, lum, beams = _load(P['proj'])
    b = P['box']
    x0, y0, x1, y1 = b[0] + 30, b[1] + 42, b[2] - 30, b[3] - 30
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sc = w / 384.0
    cl = '\\clip(%d,%d,%d,%d)' % (round(b[0] + 24), round(b[1] + 40), round(b[2] - 24), round(b[3] - 24))   # kfx_check K2 (36 -> 40, 2026-11-28)
    gl = _real(L.glyphs)
    t_a, t_b = L.t_in, min(min(g.t_out for g in gl) + 0.4, min(g.t_end for g in gl) - 0.02)
    notes = sorted(g.a for g in gl)
    dt = 1.0 / fps
    if war:                                           # one battle across the lines: no fade where one hands on to the next
        t_b = min(g.t_end for g in gl) - 0.02
    last_hit, last_blow, blow_until = {}, -9.0, -9.0
    for t, pts in frames:
        if not (t_a <= t < t_b) or not (pts or round(t, 3) in beams):
            continue
        fade = 1.0 if war else min(1.0, (t - t_a) / 0.3, max(0.0, (t_b - t) / 0.4))
        if war:
            l0, l2 = lum.get(round(t - 2 * dt, 3)), lum.get(round(t, 3))
            if l0 is not None and l2 is not None and l2 - l0 > 0.08 and t - last_blow > 0.45 and t + 0.3 < t_b:
                bx = x0 + w * (sum(p[0] for p in pts) / len(pts)) if pts else cx           # the light comes from where the particles are
                shake_line(L, t, bx, (1.0 if bx < cx else -1.0, -0.35), amp=9.0, fall=520.0)
                last_blow, blow_until = t, t + 0.25
        flare = max([max(0.0, 1 - (t - a) / 0.2) for a in notes if 0 <= t - a < 0.2] or [0.0])
        if war and t < blow_until:
            fade = 1.25
        cur = [g for g in gl if g.a <= t < g.b]
        bm = [[(x0 + ln[i] * w, y0 + ln[i + 1] * h, min(7.0, ln[i + 2] * w / 1280.0 * 0.5)) for i in range(0, len(ln), 3)] + [(R, G, B)]
              for R, G, B, ln in beams.get(round(t, 3), [])]
        if bm:                                        # under ·战 a beam leaves a short afterglow (3 frames), running on
            for k in range(4 if war else 1):
                if t + k * dt >= t_b:
                    break
                mv = [[(X + (b_[-2][0] - b_[0][0]) * 0.05 * k, Y + (b_[-2][1] - b_[0][1]) * 0.05 * k, wd) for X, Y, wd in b_[:-1]] + [b_[-1]]
                      for b_ in bm]
                _beams(L.fx, c.name, t + k * dt, dt, mv, (cx, cy, w, h),
                       fade * (0.55 if weak else 1.0) * (1 + 0.35 * flare) * (1 - k / 4), cl)
        if war and t + 0.4 < t_b:                     # a laser through a glyph knocks it along the laser
            for g in gl:
                if t - last_hit.get(id(g), -9) < 0.35 or not (g.t_in + 0.1 < t < g.t_out - 0.4):
                    continue
                hx = [X for b_ in bm for X, Y, _ in b_[:-1] if abs(X - g.x) < g.w / 2 + 6 and abs(Y - g.y) < g.size / 2 + 6]
                if len(hx) >= 2:
                    s = 1.0 if sum(hx) / len(hx) < g.x else -1.0
                    add(g, (t, {}), (t + 0.04, dict(dx=7 * s, rz=4 * s, sx=-0.06)), (t + 0.14, dict(dx=-2 * s)), (t + 0.3, {}))
                    last_hit[id(g)] = t
        bins = {}
        for x, y, r, R, G, B, s in pts:
            X, Y = x0 + x * w, y0 + y * h
            for g in cur:                             # the note pushes the field away from the glyph being sung
                d = math.hypot(X - g.x, Y - g.y)
                if 1 < d < 140:
                    push = 26 * (1 - d / 140)
                    X += (X - g.x) / d * push
                    Y += (Y - g.y) / d * push
            e = ((X - cx) / (w / 2)) ** 2 + ((Y - cy) / (h / 2)) ** 2
            if e > 0.92:
                continue
            tier = 2 if abs(Y - P['y']) < 46 else (0 if e < 0.45 else 1)
            key = (_bin(R, G, B), tier, False)
            rr = max(1.4, r * sc * 0.55)
            bins.setdefault(key, []).append((X, Y, rr, (R, G, B)))
        for (hb, tier, stroke), ps in bins.items():
            col = tuple(sum(p[3][i] for p in ps) // len(ps) for i in range(3))
            base = (0x30, 0x60, 0x98)[tier]
            a = 255 - (255 - base) * fade * (0.55 if weak else 1.0) * (1 + 0.35 * flare)
            a = int(max(0, min(255, a)))
            if a >= 0xF4:
                continue
            # light, not discs: a wide soft bloom in the MV's colour, the body, and a small white-hot centre
            for k_, bl, cc, aa in ((2.6, 7, col, 0x68), (1.0, 1.2, mix(col, WHITE, .35), 0), (0.38, 0.6, mix(col, WHITE, .85), 0)):
                al = int(min(255, a + aa))
                if al >= 0xF6:
                    continue
                L.fx.append(ev(0, t, t + dt, 'FX', c.name, f"\\an7\\pos(0,0)\\bord0\\shad0\\1c{bgr(cc)}\\blur{bl}\\alpha&H{al:02X}&{cl}\\p1",
                               ''.join(circ(X, Y, max(0.8, rr * k_)) for X, Y, rr, _ in ps) + "{\\p0}"))


def _ribbon(pts, k, extra=0.0):
    """a beam as one polygon, to a tenth of a pixel: the centre line offset to both sides by its own half width there
    (times k, plus extra), drawn to a point over the last 12 % at both ends."""
    n = len(pts)
    L_, R_ = [], []
    for i, (x, y, wd) in enumerate(pts):
        xa, ya, _ = pts[max(0, i - 1)]
        xb, yb, _ = pts[min(n - 1, i + 1)]
        dx, dy = xb - xa, yb - ya
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        u = min(i, n - 1 - i) / max(1.0, 0.12 * n)
        hw = (wd / 2 * k + extra) * min(1.0, u) ** 0.6
        L_.append((x + nx * hw, y + ny * hw))
        R_.append((x - nx * hw, y - ny * hw))
    ring = L_ + R_[::-1]
    return "m %.1f %.1f l " % ring[0] + " ".join("%.1f %.1f" % p for p in ring[1:]) + " "


def _beams(fx, nm, t, dt, bm, ell, gain, cl):
    """the MV's lasers / lightning of this frame with their own shape and width, as light: a wide bloom in their
    colour, a glow, and a white-hot core."""
    cx, cy, w, h = ell
    for b in bm:
        col = b[-1]
        runs, cur = [], []
        for X, Y, wd in b[:-1]:                       # cut where the beam leaves the band's ellipse
            if ((X - cx) / (w / 2)) ** 2 + ((Y - cy) / (h / 2)) ** 2 <= 0.92:
                cur.append((X, Y, max(1.6, wd)))
            elif cur:
                runs.append(cur)
                cur = []
        runs.append(cur)
        for run in runs:
            if len(run) < 3:
                continue
            for k, extra, bl, cc, a0 in ((1.8, 7, 9, col, 0xA0), (1.25, 1.5, 2.6, col, 0x40), (0.5, 0.5, 0.6, mix(col, WHITE, .85), 0x08)):
                al = int(max(0, min(255, 255 - (255 - a0) * gain)))
                if al >= 0xF6:
                    continue
                fx.append(ev(0, t, t + dt, 'FX', nm, f"\\an7\\pos(0,0)\\bord0\\shad0\\1c{bgr(cc)}\\blur{bl}\\alpha&H{al:02X}&{cl}\\p1",
                             _ribbon(run, k, extra) + "{\\p0}"))


MVFIELD_VERBS = {'粒子场': V_mvfield}
