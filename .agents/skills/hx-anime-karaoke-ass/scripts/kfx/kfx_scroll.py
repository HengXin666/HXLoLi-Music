"""kfx scroll: 离场时机 换句滚动 (坑 47). REJECTED by the user 2026-11-26 ("换句滚动 is bad": two rows at each hand-over,
the old line stepping up and shrinking looks bad); kept off by default, do not write it in a design or offer it again. Seamless hand-overs only (kfx_song.tail_scroll marks them with L.scroll).

The old line is never cut short and the new line is never late: at the hand-over the old line (its glyphs, rubies,
everything its verbs drew) steps up out of the way, a little smaller and paler, and keeps being sung there; when its
last glyph is sung + 余量 it leaves the way the line always leaves (碎 / 光收 ...), up there. The new line comes in on
its own place 0.42-0.52 s before its first note. Two rows only for that moment, never a standing second row.

How far up is measured, not guessed: the old line's ink (glyph + ruby, as posed by its verbs at the hand-over, font
outlines) after the step must clear the new line's ink (its rubies, else its glyph tops) by 2 x MARGIN wherever the
two overlap horizontally (plan). Glyphs follow through a track (kfx_glyph renders it like any verb: rubies, pieces,
wipes); everything in L.fx is moved event by event (fx): rigid per event, time-sliced only through the 0.2 s step.
Things the old line drew below its own glyph feet (the seam: 晶棱, crystal roots) would land in the new line, so they
fade out during the step instead of climbing with it. The old CN line is not moved: it breaks / fades where it is as
the new line comes in (kfx_song cn_t), the new CN line takes its place.
"""
import re
from kfx_core import kf

DUR = 0.2          # the step up
SCALE = 0.8        # the old line a little smaller up there ...
SCALE_MIN = 0.7    # ... down to this when its ink top would otherwise climb above TOP_MIN
TOP_MIN = 738      # px: ink top of the stepped-up line (the lyric area grows upward by about this much, no more)
DIM = 0.5          # ... and paler (opacity x (1 - DIM))
MARGIN = 6         # px of air each side between old ink (+ its edge) and new ink
EDGE = 8           # the glyph's dark outer edge / sung glow beyond the ink (lit above luma 24)
D_MIN = 48         # at least about half a row even when nothing below is in the way
AREA = 700         # a rect clip wider than this is the lyric-area clip, not a wipe / shape clip
SLICES = (0.07, 0.14, 0.2)    # piece boundaries (s after the start) for fx events that cannot glide (see _glide)


def _ease(f):
    """ease-out progress 0..1 (as keys: 0 -> 0.6 at 35 % -> 1)"""
    f = max(0.0, min(1.0, f))
    return f / 0.35 * 0.6 if f < 0.35 else 0.6 + (f - 0.35) / 0.65 * 0.4


def _boxes(L, P, t=None):
    """ink boxes of a line's glyphs and rubies (font outlines), at their pose at t (None = rest)."""
    import kfx_glyphart as A
    from kfx_core import total
    out = []
    for g in L.glyphs:
        if g.kind == 'space' or not g.ch.strip():
            continue
        v = total(g.tracks, t) if (t is not None and g.tracks) else dict(dx=0, dy=0, sx=0, sy=0)
        sx, sy = 1 + v.get('sx', 0), 1 + v.get('sy', 0)
        cx, cy = g.x + v.get('dx', 0), g.y + v.get('dy', 0)
        cs = A.comps(g, P)
        if cs:
            b = A.ink_box(cs)
            out.append((cx + b[0] * sx, cy + b[1] * sy, cx + b[2] * sx, cy + b[3] * sy))
        for r in g.rubies:
            class _R:
                pass
            rr = _R()
            rr.ch, rr.fs = r.ch, P['rb_fs'] * getattr(g, 'fs', P['jp_fs']) / P['jp_fs']
            cr = A.comps(rr, P)
            if cr:
                b = A.ink_box(cr)
                ox, oy = r.ox * sx, r.oy * sy
                out.append((cx + ox + b[0] * sx, cy + oy + b[1] * sy, cx + ox + b[2] * sx, cy + oy + b[3] * sy))
    return out


def plan(L, N, P, final=True):
    """the step for old line L handing over to N: how far up (D), about which point it shrinks, what counts as below.
    Both lines are measured as posed by their verbs (kfx_build calls this once N's verbs have run: a verb may lift the
    new line's rubies or swell its glyphs), at every 0.05 s from the end of the step until the old line starts to leave;
    D is the largest any of those moments needs. final=False (before N is posed, for the shard box) measures N at rest."""
    sc = L.scroll
    t = sc['t']
    ay = max(b[3] for b in _boxes(L, P, t))           # shrink about the old line's foot, on the screen centre
    ax = P['cx']
    t_out = min(g.t_out for g in L.glyphs if g.kind != 'space')
    taus = [t + DUR + 0.05 * k for k in range(int(max(0.0, t_out - t - DUR) / 0.05) + 1)] if final else [t + DUR]
    poses = [(_boxes(L, P, tau), _boxes(N, P, tau if final else None)) for tau in taus]
    top = min(b[1] for old, _ in poses for b in old)

    def need(k):
        D = D_MIN
        for old, new in poses:
            for o in old:
                x0, x1 = ax + k * (o[0] - ax) - EDGE, ax + k * (o[2] - ax) + EDGE
                yb = ay + k * (o[3] - ay)
                for n in new:
                    if n[2] + EDGE < x0 or n[0] - EDGE > x1:
                        continue
                    D = max(D, yb + EDGE + MARGIN - (n[1] - EDGE - MARGIN))
        return D
    k = SCALE
    D = need(k)
    if ay + k * (top - ay) - D < TOP_MIN:            # keep the stepped-up line low: a little smaller rather than higher
        k = max(SCALE_MIN, (ay - D - TOP_MIN) / max(1.0, ay - top))
        D = need(k)
    sc.update(D=round(D, 1), s=round(k, 3), ax=ax, ay=round(ay, 1), dim=DIM, dur=DUR,
              top=round(ay + k * (top - ay) - D, 1), below=round(ay + 4, 1))
    if not final:
        # 碎 / 光收 shards land no lower than the old foot (pre-step coordinates): after the step they stay out of the
        # new line; no higher than the lyric area will hold once stepped up
        box = P.get('box', (0, 0, 1920, 1080))
        L.shard_box = (box[0], box[1] + D, box[2], min(box[3], ay - 6))
    return sc


def disp(sc, x, y, f=1.0):
    """offset of a point of the old line at step progress f (0..1)."""
    s = 1 + (sc['s'] - 1) * f
    return ((s - 1) * (x - sc['ax']), (s - 1) * (y - sc['ay']) - sc['D'] * f)


def track(g, sc):
    """the step as a contribution on glyph g (kfx_glyph renders it, rubies and pieces included)."""
    t, d = sc['t'], sc['dur']
    dx, dy = disp(sc, g.x, g.y)
    full = dict(dx=dx, dy=dy, sx=sc['s'] - 1, sy=sc['s'] - 1, am=-sc['dim'])
    tr = kf((t, {}), (t + d, full))                       # two keys: one more segment per glyph, not two
    tr.kind = 'scroll'                                    # probes (kfx_tailprobe) tell the step from a verb's fade
    g.tracks.append(tr)


# ---------------------------------------------------------------- fx events, rigidly moved

def _args(s, i):
    """s[i] == '(' -> (content, index after the matching ')')"""
    depth, j = 0, i
    while j < len(s):
        if s[j] == '(':
            depth += 1
        elif s[j] == ')':
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def _f(x):
    return f"{x:.1f}".rstrip('0').rstrip('.') if abs(x - round(x)) > 1e-6 else str(int(round(x)))


def _shift_draw(d, dx, dy):
    nums = re.findall(r'-?[0-9.]+|[a-z]', d)
    out, k = [], 0
    for tok in nums:
        if tok.isalpha():
            out.append(tok)
            k = 0
        else:
            out.append(_f(float(tok) + (dx if k % 2 == 0 else dy)))
            k += 1
    return ' '.join(out)


def _tags(blk, ofs, dur, dx, dy, ln):
    """rewrite one override block for a piece starting ofs ms into an event of dur ms, moved by (dx, dy)."""
    out, i = [], 0
    while i < len(blk):
        if blk[i] != '\\':
            out.append(blk[i]); i += 1
            continue
        m = re.match(r'\\(pos|org|move|clip|iclip|t|fad|fade)\(', blk[i:])
        if not m:
            out.append(blk[i]); i += 1
            continue
        name = m.group(1)
        a, j = _args(blk, i + len(m.group(0)) - 1)
        i = j
        if name in ('pos', 'org'):
            x, y = (float(v) for v in a.split(','))
            out.append(f"\\{name}({_f(x + dx)},{_f(y + dy)})")
        elif name == 'move':
            v = [float(x) for x in a.split(',')]
            t1, t2 = (v[4], v[5]) if len(v) >= 6 else (0.0, dur)
            if t1 == 0 and t2 == 0:
                t1, t2 = 0.0, dur
            x1, y1, x2, y2 = v[:4]
            t1, t2 = t1 - ofs, t2 - ofs
            if t2 <= 0 or t2 <= t1:
                out.append(f"\\pos({_f(x2 + dx)},{_f(y2 + dy)})")
            else:
                if t1 < 0:
                    k = -t1 / (t2 - t1)
                    x1, y1, t1 = x1 + (x2 - x1) * k, y1 + (y2 - y1) * k, 0
                if abs(x1 - x2) < 0.05 and abs(y1 - y2) < 0.05:     # standing still: a \\pos is shorter
                    out.append(f"\\pos({_f(x2 + dx)},{_f(y2 + dy)})")
                else:
                    out.append(f"\\move({_f(x1 + dx)},{_f(y1 + dy)},{_f(x2 + dx)},{_f(y2 + dy)},{int(round(t1))},{int(round(t2))})")
        elif name in ('clip', 'iclip'):
            if re.fullmatch(r'\s*-?[0-9.]+\s*,\s*-?[0-9.]+\s*,\s*-?[0-9.]+\s*,\s*-?[0-9.]+\s*', a):
                x0, y0, x1, y1 = (float(v) for v in a.split(','))
                if x1 - x0 > AREA:                   # a clip to the lyric area (P['box']), not to the thing: stays
                    out.append(f"\\{name}({a})")
                else:
                    out.append(f"\\{name}({_f(x0 + dx)},{_f(y0 + dy)},{_f(x1 + dx)},{_f(y1 + dy)})")
            else:
                out.append(f"\\{name}({_shift_draw(a, dx, dy)})")
        elif name == 't':
            mt = re.match(r'\s*(-?[0-9.]+)\s*,\s*(-?[0-9.]+)\s*,(?:\s*([0-9.]+)\s*,)?', a)
            if mt and '\\' not in mt.group(0):
                t1, t2 = float(mt.group(1)), float(mt.group(2))
                acc = mt.group(3)
                inner = a[mt.end():]
            else:
                t1, t2, acc, inner = 0.0, dur, None, a
            if t1 == 0 and t2 == 0:
                t2 = dur
            t1, t2 = t1 - ofs, t2 - ofs
            if t2 <= 0:
                t1, t2 = -2, -1                       # already done: k = 1 from the first frame
            inner = _tags(inner, ofs, dur, dx, dy, ln)
            out.append(f"\\t({int(round(t1))},{int(round(t2))}," + (f"{acc}," if acc else '') + inner + ")")
        else:                                        # fad / fade: folded into the piece's own fade (see piece)
            ln['fade'] = (name, [float(x) for x in a.split(',')])
    return ''.join(out)


def _alpha_at(fd, t):
    a1, a2, a3, t1, t2, t3, t4 = fd
    if t < t1:
        return a1
    if t < t2:
        return a1 + (a2 - a1) * (t - t1) / max(1e-6, t2 - t1)
    if t < t3:
        return a2
    if t < t4:
        return a2 + (a3 - a2) * (t - t3) / max(1e-6, t4 - t3)
    return a3


def _fade(fd, ofs, op):
    """the event's own fade (as \\fade 7) for a piece starting ofs ms in, with every opacity times op."""
    if fd is None:
        fd = (0, 0, 0, 0, 0, 0, 0)
    a1, a2, a3, t1, t2, t3, t4 = fd
    if t2 - ofs <= 0:
        a1 = a2 = _alpha_at(fd, ofs) if t3 - ofs <= 0 else a2
        t1 = t2 = ofs
    elif t1 - ofs < 0:
        a1, t1 = _alpha_at(fd, ofs), ofs
    if t4 - ofs <= 0:
        a1 = a2 = a3
        t1 = t2 = t3 = t4 = ofs
    elif t3 - ofs < 0:
        a1 = a2 = _alpha_at(fd, ofs)
        t1 = t2 = t3 = ofs
    m = lambda a: int(round(255 - (255 - a) * op))
    ts = [int(round(max(0, x - ofs))) for x in (t1, t2, t3, t4)]
    if op >= 0.999 and fd == (0, 0, 0, 0, 0, 0, 0):
        return ''
    return f"\\fade({m(a1)},{m(a2)},{m(a3)},{ts[0]},{ts[1]},{ts[2]},{ts[3]})"


def _anchor(tx, at=None, dur=1.0):
    """where the event is drawn at `at` ms into it (its \\pos, or where its \\move has got to), plus the middle of its
    drawing for a top-left (an7) drawing. (The sword of 虚空 rises 135 px: measured at its start it is 'below'.)"""
    m = re.search(r'\\pos\(([-0-9.]+),([-0-9.]+)\)', tx)
    if m:
        x, y = float(m.group(1)), float(m.group(2))
    else:
        m = re.search(r'\\move\(([^)]*)\)', tx)
        if not m:
            return None
        v = [float(n) for n in m.group(1).split(',')]
        x, y = v[0], v[1]
        if at is not None:
            t1, t2 = (v[4], v[5]) if len(v) >= 6 and (v[4] or v[5]) else (0.0, dur)
            k = max(0.0, min(1.0, (at - t1) / max(1e-6, t2 - t1)))
            x, y = v[0] + (v[2] - v[0]) * k, v[1] + (v[3] - v[1]) * k
    d = re.search(r'\\p1[^}]*\}([^{]*)', tx)
    if d and '\\an7' in tx:
        v = [float(n) for n in re.findall(r'-?[0-9.]+', d.group(1))]
        if len(v) >= 2:
            xs, ys = v[0::2], v[1::2]
            x, y = x + (min(xs) + max(xs)) / 2, y + (min(ys) + max(ys)) / 2
    return x, y


def _piece(e, s0, s1, dx, dy, op):
    ofs = (s0 - e['s']) * 1000
    dur = (e['e'] - e['s']) * 1000
    ln = {}
    tx = e['tx']
    parts = re.split(r'(\{[^}]*\})', tx)
    first = True
    for k, p in enumerate(parts):
        if p.startswith('{') and p.endswith('}'):
            body = _tags(p[1:-1], ofs, dur, dx, dy, ln)
            if first:
                fd = None
                if 'fade' in ln:
                    nm, v = ln['fade']
                    fd = (255, 0, 255, 0, v[0], dur - v[1], dur) if nm == 'fad' else tuple(v)
                body = _fade(fd, ofs, op) + body
                first = False
            parts[k] = '{' + body + '}'
    return dict(e, s=round(s0, 3), e=round(s1, 3), tx=''.join(parts))


def _glide(e, sc, p, below):
    """an event standing still through the step (\\pos, no own \\move, clip only to the lyric area, \\org on itself) is
    not sliced: from the step on it is one piece that \\move-s up with it and fades to its paler self (\\fade); None when
    it cannot (then fx slices it)."""
    t, d = sc['t'], sc['dur']
    tx = e['tx']
    head = tx[1:tx.index('}')] if tx.startswith('{') else ''
    if '\\move(' in tx or e['s'] > t - 0.005 or not re.search(r'\\pos\(', head):
        return None
    for m in re.finditer(r'\\i?clip\(([^)]*)\)', tx):
        v = m.group(1).split(',')
        if len(v) != 4 or float(v[2]) - float(v[0]) <= AREA:
            return None
    mp = re.search(r'\\pos\(([-0-9.]+),([-0-9.]+)\)', head)
    mo = re.search(r'\\org\(([-0-9.]+),([-0-9.]+)\)', head)
    if mo and mo.groups() != mp.groups():
        return None
    ofs, dur = (t - e['s']) * 1000, (e['e'] - e['s']) * 1000
    fa = re.search(r'\\fad\(([0-9.]+),([0-9.]+)\)', head)
    fi, fo = (float(fa.group(1)), float(fa.group(2))) if fa else (0.0, 0.0)
    if fi > ofs or (fo and dur - fo < ofs + d * 1000):
        return None                                   # still fading in / already fading out: slice it
    q = _piece(e, t, e['e'], 0, 0, 1.0)
    body = q['tx'][1:q['tx'].index('}')]
    body = re.sub(r'\\fade\([^)]*\)', '', body)
    body = re.sub(r'\\org\([^)]*\)', '', body)          # the default origin is the moving position
    x, y = float(mp.group(1)), float(mp.group(2))
    dx, dy = disp(sc, p[0], p[1], 1.0)
    ms = int(round(d * 1000))
    if below:                                         # the seam: out within the first 0.12 s of the step
        dx, dy = disp(sc, p[0], p[1], 0.6)
        end = t + 0.12
        mv = f"\\move({_f(x)},{_f(y)},{_f(x + dx)},{_f(y + dy)},0,120)"
        body = re.sub(r'\\pos\([^)]*\)', lambda _: mv, body)
        return dict(q, e=round(end, 3), tx='{' + "\\fade(0,255,255,0,120,120,120)" + body + q['tx'][q['tx'].index('}'):])
    a2 = int(round(255 * sc['dim']))
    rest = int(round((e['e'] - t) * 1000))
    fd = f"\\fade(0,{a2},255,0,{ms},{rest - int(fo)},{rest})"
    mv = f"\\move({_f(x)},{_f(y)},{_f(x + dx)},{_f(y + dy)},0,{ms})"
    body = re.sub(r'\\pos\([^)]*\)', lambda _: mv, body)
    return dict(q, tx='{' + fd + body + q['tx'][q['tx'].index('}'):])


def _sink(e, sc, out_s=0.1):
    """a seam thing (below the old foot) alive into the step: unmoved, faded out over the first out_s s of the step and
    cut there - one piece, whatever it is (its own \\move / clips stay as they are)."""
    t = sc['t']
    tx = e['tx']
    head = tx[1:tx.index('}')] if tx.startswith('{') else ''
    ofs = (t - e['s']) * 1000
    dur = (e['e'] - e['s']) * 1000
    fa = re.search(r'\\fad\(([0-9.]+),([0-9.]+)\)', head)
    if re.search(r'\\fade\(', head):
        return None
    fi, fo = (float(fa.group(1)), float(fa.group(2))) if fa else (0.0, 0.0)
    if fi > ofs or (fo and dur - fo < ofs + out_s * 1000):
        return None
    end = min(e['e'], t + out_s)
    head2 = re.sub(r'\\fad\([^)]*\)', '', head)
    fd = f"\\fade(255,0,255,0,{int(fi)},{int(round(ofs))},{int(round((end - e['s']) * 1000))})"
    return dict(e, e=round(end, 3), tx='{' + fd + head2 + tx[tx.index('}'):])


def fx(events, sc):
    """every event of the old line alive after the step starts: rigidly moved with the step, paler; below the foot
    (seam) fades out during the step instead. Returns the new list."""
    t, d = sc['t'], sc['dur']
    out, miss = [], 0
    for e in events:
        if e['e'] <= t + 0.005:
            out.append(e)
            continue
        p = _anchor(e['tx'], max(0.0, (t - e['s']) * 1000), (e['e'] - e['s']) * 1000)
        if p is None:
            miss += 1
            out.append(e)
            continue
        below = p[1] > sc['below']
        if below and e['s'] < t - 0.005:              # the seam: fades out where it is in the first 0.1 s of the step
            q = _sink(e, sc)
            if q is not None:
                out.append(q)
                continue
        g = _glide(e, sc, p, below)
        if g is not None:
            out.append(_piece(e, e['s'], t, 0, 0, 1.0))
            out.append(g)
            continue
        cuts = [e['s']] + [t + c for c in (0,) + SLICES if e['s'] < t + c < e['e']] + [e['e']]
        cuts = sorted(set(round(c, 3) for c in cuts))
        for s0, s1 in zip(cuts, cuts[1:]):
            if s1 - s0 < 0.005:
                continue
            if s1 <= t + 1e-6:                       # before the step: as it was
                out.append(e if (s0, s1) == (e['s'], e['e']) else _piece(e, s0, s1, 0, 0, 1.0))
                continue
            f = _ease(((s0 + min(s1, t + d)) / 2 - t) / d) if s0 < t + d else 1.0
            if below:
                op = max(0.0, 1 - ((s0 + s1) / 2 - t) / (d * 0.6))
                if op <= 0.02:
                    break
            else:
                op = 1 - sc['dim'] * f
            dx, dy = disp(sc, p[0], p[1], f)
            out.append(_piece(e, s0, s1, dx, dy, op))
    sc['fx_unmoved'] = miss
    return out
