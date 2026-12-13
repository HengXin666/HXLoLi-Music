"""kfx reenter fix: a published lyric glyph stays on screen through its sung action (issue #15, K10).

  python3 kfx_reenter_fix.py hold <ass> <K10 line>...   each glyph a K10 line names keeps its alpha through its hide
  python3 kfx_reenter_fix.py floor <ass>               lyric scales stacked under FLOOR are held there, clips upright

hold: per layer of the glyph around the hit, the run of events fading out keeps the alpha it starts from, the run fading
back in keeps the alpha it ends on, and one event bridges the gap: it moves from where the glyph left to where it comes
back, scale and clip go the same way, alpha from the held to the returned. A layer that does not come back (its unsung
part, wiped while hidden) is bridged to the time the others return, its clip closing at the glyph's right edge.
floor: two squashes stacked drive fscy under zero: the glyph flips and its wipe clip turns inside out, so nothing of it
is drawn. A scale under FLOOR becomes FLOOR, an inverted clip gets its edges in order.
A second run finds nothing to change.
"""
import re, sys
from kfx_reenter import MOVE, _places, _ts

FLOOR = 0.03     # smallest glyph scale, the deepest squash a single sung action asks for
GAP = 0.015      # s between two events of one layer that counts as the glyph being away
NEAR = 0.006     # s between two events of one layer that counts as one run
HIT = re.compile(r'K10 (ly:\S+) (\S) @(\d+): on screen, gone at ([\d.]+)s, back at ([\d.]+)s')
MV = re.compile(r'\\(move|pos)\(([^)]*)\)')
ALPHA = re.compile(r'\\([13])a&H([0-9A-Fa-f]{2})&')
SCALE = re.compile(r'\\fsc([xy])(-?[\d.]+)')
CLIP = re.compile(r'\\(i?clip)\((-?\d+),(-?\d+),(-?\d+),(-?\d+)\)')


def stamp(t):
    cs = int(round(t * 100))
    return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def split(tx):
    """head tags, [transform bodies], glyph text."""
    close = tx.rfind('}')
    tags, ts, i = tx[1:close], [], 0
    head = ''
    while i < len(tags):
        if tags.startswith('\\t(', i):
            d, j = 0, i + 2
            while True:
                d += {'(': 1, ')': -1}.get(tags[j], 0)
                if d == 0:
                    break
                j += 1
            ts.append(tags[i + 3:j])
            i = j + 1
        else:
            head += tags[i]
            i += 1
    return head, ts, tx[close + 1:]


def state(tx, end):
    """position, scale, alpha, clip of an event at its start or its end."""
    head, ts, _ = split(tx)
    m = MV.search(head)
    v = [float(x) for x in m.group(2).split(',')]
    pos = (v[2], v[3]) if end and m.group(1) == 'move' else (v[0], v[1])
    sc, al, cl = dict(SCALE.findall(head)), dict(ALPHA.findall(head)), CLIP.search(head)
    cl = cl and tuple(int(x) for x in cl.groups()[1:])
    for t in ts if end else []:
        sc.update(SCALE.findall(t))
        al.update(ALPHA.findall(t))
        c = CLIP.search(t)
        cl = tuple(int(x) for x in c.groups()[1:]) if c else cl
    return pos, sc, al, cl


def set_alpha(tx, al):
    return ALPHA.sub(lambda m: '\\%sa&H%s&' % (m.group(1), al.get(m.group(1), m.group(2))), tx)


def bridge(tpl, t0, t1, a, b):
    """one event of tpl's layer from state a (at t0) to state b (at t1)."""
    head, _, ch = split(tpl)
    (x0, y0), sc0, al0, cl0 = a
    (x1, y1), sc1, al1, cl1 = b
    dur = int(round((t1 - t0) * 1000))
    head = MV.sub(lambda m: f'\\move({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f},0,{dur})', head, count=1)
    head = SCALE.sub(lambda m: f'\\fsc{m.group(1)}{float(sc0.get(m.group(1), 100)):.1f}', head)
    head = set_alpha(CLIP.sub('', head), al0)
    tr = ''.join(f'\\fsc{k}{float(sc1[k]):.1f}' for k in 'xy' if k in sc1) + ''.join(f'\\{k}a&H{al1[k]}&' for k in '13' if k in al1)
    if cl0:
        head += '\\clip(%d,%d,%d,%d)' % cl0
        if cl1 and cl1 != cl0:
            head += '\\t(0,%d,\\clip(%d,%d,%d,%d))' % ((dur,) + cl1)
    return '{' + head + f'\\t(0,{dur},{tr})' + '}' + ch


def hold(path, hits):
    lines = open(path, encoding='utf-8-sig').read().split('\n')
    txt = '\n'.join(lines)
    fs = float(re.search(r'^Style: JP,[^,]*,([\d.]+)', txt, re.M).group(1))
    extra, fixed = {}, 0
    for name, ch, x, a, b in sorted(set(hits)):
        rows = []
        for i, l in enumerate(lines):
            if l.startswith('Dialogue:'):
                f = l.split(',', 9)
                m = MOVE.search(f[9])
                if f[4] == name and f[3] in ('JP', 'LAT') and m and '\\p1' not in f[9] and f[9].endswith('}' + ch):
                    rows.append(dict(i=i, f=f, s=_ts(f[1]), e=_ts(f[2]), x=float(m.group(1)), L=int(f[0].split(':')[1])))
        if not rows:
            continue
        places = _places(rows, fs)
        here = min(places, key=lambda p: abs(p - x))
        rows = [r for r in rows if min(places, key=lambda p: abs(p - r['x'])) == here]
        gaps = {}
        for L in sorted({r['L'] for r in rows}):
            ev = sorted((r for r in rows if r['L'] == L), key=lambda r: r['s'])
            for k, p in enumerate(ev):
                if a - 0.4 <= p['e'] <= b + 0.05:
                    n = ev[k + 1] if k + 1 < len(ev) else None
                    if n is None or n['s'] - p['e'] > GAP:
                        gaps[L] = (ev, k, n if n and n['s'] <= b + 0.3 else None)
                        break
        back = [g[2]['s'] for g in gaps.values() if g[2]]
        if not back:
            continue
        t_back, ref = min(back), next(g[2] for g in gaps.values() if g[2])
        right = max((state(g[0][g[1]]['f'][9], True)[3] or (0, 0, 0, 0))[2] for g in gaps.values())
        for L, (ev, k, n) in gaps.items():
            st = lambda r, end: state(r['f'][9], end)[2]
            op = lambda al: sum(int(v, 16) for v in al.values())
            fading = lambda r: st(r, False) != st(r, True)
            near = lambda u, v: v['s'] - u['e'] < NEAR
            j0 = k
            while j0 > 0 and fading(ev[j0 - 1]) and near(ev[j0 - 1], ev[j0]) and ev[j0 - 1]['s'] > a - 0.6:
                j0 -= 1
            pre = min((st(r, False) for r in ev[j0:k + 1]), key=op)
            for r in ev[j0:k + 1]:
                if op(st(r, True)) > op(pre) or op(st(r, False)) > op(pre):
                    lines[r['i']] = ','.join(r['f'][:9] + [set_alpha(r['f'][9], pre)])
            p = ev[k]
            sa = state(p['f'][9], True)
            sa = (sa[0], sa[1], pre, sa[3])
            if n:
                j1 = ev.index(n)
                while j1 + 1 < len(ev) and near(ev[j1], ev[j1 + 1]) and ev[j1 + 1]['s'] < b + 0.5:
                    j1 += 1
                run = ev[ev.index(n):j1 + 1]
                post = min((st(r, True) for r in run), key=op)
                for r in run:
                    if op(st(r, False)) > op(post) or op(st(r, True)) > op(post):
                        lines[r['i']] = ','.join(r['f'][:9] + [set_alpha(r['f'][9], post)])
                sb, t1, tpl = state(n['f'][9], False), n['s'], n['f'][9]
                sb = (sb[0], sb[1], post, sb[3] or (sa[3] and (sa[3][0], sa[3][1], right, sa[3][3])))
            else:
                rb = state(ref['f'][9], False)
                sb, t1, tpl = (rb[0], rb[1], pre, sa[3] and (right, sa[3][1], right, sa[3][3])), t_back, p['f'][9]
            if t1 - p['e'] > 0.005:
                f = p['f']
                extra.setdefault(p['i'], []).append(','.join([f[0], stamp(p['e']), stamp(t1)] + f[3:9] + [bridge(tpl, p['e'], t1, sa, sb)]))
        fixed += 1
    out = []
    for i, l in enumerate(lines):
        out.append(l)
        out += extra.get(i, [])
    open(path, 'w', encoding='utf-8-sig', newline='').write('\n'.join(out))
    return fixed


def _upright(m):
    x1, y1, x2, y2 = (int(v) for v in m.groups()[1:])
    return '\\%s(%d,%d,%d,%d)' % (m.group(1), min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))


def floor(path):
    lines = open(path, encoding='utf-8-sig').read().split('\n')
    n = 0
    for i, l in enumerate(lines):
        if l.startswith('Dialogue:') and ',ly:' in l:
            f = l.split(',', 9)
            tx = SCALE.sub(lambda m: m.group(0) if float(m.group(2)) >= FLOOR * 100 else f'\\fsc{m.group(1)}{FLOOR * 100:.1f}', f[9])
            tx = CLIP.sub(_upright, tx)
            if tx != f[9]:
                lines[i] = ','.join(f[:9] + [tx])
                n += 1
    open(path, 'w', encoding='utf-8-sig', newline='').write('\n'.join(lines))
    return n


if __name__ == '__main__':
    if sys.argv[1] == 'hold':
        hits = [(m.group(1), m.group(2), float(m.group(3)), float(m.group(4)), float(m.group(5)))
                for m in map(HIT.search, sys.argv[3:]) if m]
        print(f'{sys.argv[2]}: {hold(sys.argv[2], hits)} glyphs held on screen')
    else:
        print(f'{sys.argv[2]}: {floor(sys.argv[2])} lyric events floored')
