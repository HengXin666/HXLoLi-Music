"""kfx halo fix: published assfx songs keep the unsung shadow dark until the glyph is sung (issue #17, K11).

  python3 kfx_halo_fix.py <ass>...     rewrite in place, prints how many shadow events were darkened / split

assfx (text/anim.Karaoke) draws each glyph's shadow (layer 1, fill hidden, outline in the theme's dark colour) for the
whole life of the glyph. On a black player that outline reads as the glyph's glow before it is sung. For a glyph sung
while its shadow holds still (Karaoke.shadow_life's case), the shadow before the sung time takes UNSUNG of the way to
black, the holding shadow is cut at the sung time and from there fades back to its own colour in RAMP_MS. A glyph sung
during its entrance keeps its shadow, as Karaoke.render writes it. A second run finds nothing to cut and changes nothing.
"""
import re, sys

UNSUNG = 0.8
RAMP_MS = 200
POS = re.compile(r'\\(?:move|pos)\((-?[\d.]+),(-?[\d.]+)')
C3 = re.compile(r'\\3c&H([0-9A-Fa-f]{6})&')


def ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def stamp(t):
    cs = int(round(t * 100))
    return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def layer(f):
    return int(f[0].split(':')[1])


def unsung(bgr_hex):
    v = [round(int(bgr_hex[i:i + 2], 16) * (1 - UNSUNG)) for i in (0, 2, 4)]
    return '%02X%02X%02X' % tuple(v)


def key(f):
    tx = f[9]
    m = POS.search(tx)
    return (f[4], f[3], tx[tx.rfind('}') + 1:], round(float(m.group(1)))) if m and '}' in tx else None


def is_shadow(f):
    head = f[9][:f[9].rfind('}') + 1]
    return '\\1a&HFF&' in head and C3.search(head) and '\\clip' not in head and '\\p1' not in head


def fix(path):
    data = open(path, 'rb').read()
    bom = data.startswith(b'\xef\xbb\xbf')
    lines = data.decode('utf-8-sig').split('\n')
    groups = {}
    for i, l in enumerate(lines):
        if l.startswith('Dialogue:'):
            f = l.split(',', 9)
            if f[4].startswith('ly:') and f[3] in ('JP', 'RB') and len(f[9][f[9].rfind('}') + 1:].strip()) == 1:
                k = key(f)
                if k:
                    groups.setdefault(k, []).append(i)
    darkened = split = 0
    extra = {}
    for idx in groups.values():
        rows = [(i, lines[i].split(',', 9)) for i in idx]
        shadow = [(i, f) for i, f in rows if is_shadow(f)]
        if not shadow:
            continue
        on = min(ts(f[1]) for _, f in rows)
        first = [layer(f) for _, f in shadow if ts(f[1]) < on + 0.005]
        if not first:
            continue
        low = min(first)
        lit = [ts(f[1]) for _, f in rows if layer(f) > low + 1 and ts(f[1]) > on + 0.05 and not is_shadow(f)]
        if not lit:
            continue
        hs = round(min(lit), 2)
        mine = [(i, f) for i, f in shadow if layer(f) == low]
        span = [(i, f) for i, f in mine if ts(f[1]) < hs - 0.005 and ts(f[2]) > hs + 0.005]
        if len(span) != 1 or '\\t(' in span[0][1][9] or '\\move(' in span[0][1][9]:
            continue
        for i, f in mine:
            if ts(f[2]) <= hs + 0.005:
                lines[i] = ','.join(f[:9] + [C3.sub(lambda m: '\\3c&H%s&' % unsung(m.group(1)), f[9], count=1)])
                darkened += 1
        i, f = span[0]
        own = C3.search(f[9]).group(1)
        head_end = f[9].rfind('}')
        lines[i] = ','.join([f[0], f[1], stamp(hs)] + f[3:9] + [C3.sub(lambda m: '\\3c&H%s&' % unsung(own), f[9], count=1)])
        ramp = '\\3c&H%s&\\t(0,%d,\\3c&H%s&)' % (unsung(own), RAMP_MS, own)
        extra[i] = ','.join([f[0], stamp(hs), f[2]] + f[3:9] + [f[9][:head_end] + ramp + f[9][head_end:]])
        split += 1
    out = []
    for i, l in enumerate(lines):
        out.append(l)
        if i in extra:
            out.append(extra[i])
    if darkened or split:
        open(path, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='').write('\n'.join(out))
    return darkened, split


if __name__ == '__main__':
    for p in sys.argv[1:]:
        d, s = fix(p)
        print(f'{p}: {d} shadow events darkened, {s} cut at the sung time')
