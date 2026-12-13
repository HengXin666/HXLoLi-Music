"""kfx halo (K11): an unsung lyric glyph must not already wear its sung glow (issue #17).

  python3 kfx_halo.py <ass or dir>... [--fonts DIR] [--json OUT]    K11 on every lyric ASS, exit 1 on any failing line

Each glyph (a ly:* single-character text event cluster: same line, same text, same resting place) is rendered alone with
its own events through libass on black. Its sung window comes from the karaoke wipe clips (kfx_glyph._wrect geometry,
read back as in kfx_prelit) or, without a wipe, from the first layer that starts after the glyph is on screen. The halo
is the mean colour of a ring around the glyph ink (RING_IN..RING_OUT px off the fill). Pre-lit: before the glyph is
sung its halo is already within CLOSE (relative RGB distance) of the halo it has once sung, and visible (grey >= SEEN).
A line fails when at least half of its measured glyphs (and two or more) are pre-lit, unless ALLOW names it.
"""
import argparse, ctypes as C, json, os, re, sys
import numpy as np

W, H = 1920, 1080
CLOSE = 0.5        # pre halo within 50 % (relative RGB distance) of the sung halo: the same glow, at least half as strong
SEEN = 3.0         # mean ring grey under which a halo does not read on black
GLOW = 3.0         # sung halo under this grey: the glyph has no glow to compare
RING_IN, RING_OUT = 4, 20
BOX = 72
LEAD = 0.2         # a glyph sung within 0.2 s of coming on has no unsung look to judge
ALLOW = {}         # (file name, line name): reason the line is designed to glow before it is sung
CLIP = re.compile(r'\\clip\((-?\d+),(-?\d+),(-?\d+),(-?\d+)\)')
POS = re.compile(r'\\(?:move|pos)\((-?[\d.]+),(-?[\d.]+)(?:,(-?[\d.]+),(-?[\d.]+))?')
FSC = re.compile(r'\\fscx([\d.]+)')


class _Img(C.Structure):
    pass


_Img._fields_ = [('w', C.c_int), ('h', C.c_int), ('stride', C.c_int), ('bitmap', C.POINTER(C.c_ubyte)),
                 ('color', C.c_uint32), ('dst_x', C.c_int), ('dst_y', C.c_int), ('next', C.POINTER(_Img)), ('type', C.c_int)]


class Libass:
    """the system libass through ctypes: one track, frames composited over black as float RGB."""

    def __init__(self, fonts=None):
        L = self.L = C.CDLL('libass.so.9')
        L.ass_library_init.restype = C.c_void_p
        L.ass_set_fonts_dir.argtypes = [C.c_void_p, C.c_char_p]
        L.ass_renderer_init.restype = C.c_void_p
        L.ass_renderer_init.argtypes = [C.c_void_p]
        L.ass_set_frame_size.argtypes = [C.c_void_p, C.c_int, C.c_int]
        L.ass_set_fonts.argtypes = [C.c_void_p, C.c_char_p, C.c_char_p, C.c_int, C.c_char_p, C.c_int]
        L.ass_read_memory.restype = C.c_void_p
        L.ass_read_memory.argtypes = [C.c_void_p, C.c_char_p, C.c_size_t, C.c_char_p]
        L.ass_render_frame.restype = C.POINTER(_Img)
        L.ass_render_frame.argtypes = [C.c_void_p, C.c_void_p, C.c_longlong, C.POINTER(C.c_int)]
        L.ass_free_track.argtypes = [C.c_void_p]
        self.lib = L.ass_library_init()
        if fonts and os.path.isdir(fonts):
            L.ass_set_fonts_dir(self.lib, fonts.encode())
        self.r = L.ass_renderer_init(self.lib)
        L.ass_set_frame_size(self.r, W, H)
        L.ass_set_fonts(self.r, None, b'sans-serif', 1, None, 1)

    def load(self, text):
        b = text.encode('utf-8')
        return self.L.ass_read_memory(self.lib, b, len(b), None)

    def free(self, track):
        self.L.ass_free_track(track)

    def frame(self, track, t, box):
        x0, y0, x1, y1 = box
        out = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
        p = self.L.ass_render_frame(self.r, track, int(round(t * 1000)), C.byref(C.c_int(0)))
        while p:
            im = p.contents
            ix0, iy0 = max(im.dst_x, x0), max(im.dst_y, y0)
            ix1, iy1 = min(im.dst_x + im.w, x1), min(im.dst_y + im.h, y1)
            if im.w > 0 and im.h > 0 and ix1 > ix0 and iy1 > iy0:
                a = (255 - (im.color & 0xFF)) / 65025.0
                rgb = np.array([(im.color >> 24) & 255, (im.color >> 16) & 255, (im.color >> 8) & 255], np.float32)
                bm = np.ctypeslib.as_array(im.bitmap, shape=(im.h, im.stride))
                s = bm[iy0 - im.dst_y:iy1 - im.dst_y, ix0 - im.dst_x:ix1 - im.dst_x, None].astype(np.float32) * a
                d = out[iy0 - y0:iy1 - y0, ix0 - x0:ix1 - x0]
                d *= 1 - s
                d += s * rgb
            p = im.next
        return out


def ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def stamp(t):
    cs = int(round(t * 100))
    return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def read(path):
    """(header lines a track needs, Dialogue lines)."""
    hdr, evs, sec = [], [], None
    for l in open(path, encoding='utf-8-sig', errors='replace'):
        l = l.rstrip('\r\n')
        if l.startswith('['):
            sec = l
        if l.startswith('Dialogue:'):
            evs.append(l)
        elif sec in ('[Script Info]', '[V4+ Styles]', '[Events]') and not l.startswith('Comment:'):
            hdr.append(l)
    return hdr, evs


def glyphs(evs):
    """{(line, char, x): {'x', 'y', 'ev'}}: single-character ly:* text events (not CN), clustered by resting x."""
    raw = {}
    for l in evs:
        f = l.split(',', 9)
        tx = f[9]
        if not f[4].startswith('ly:') or f[3] == 'CN' or '}' not in tx or re.search(r'\\p[1-9]', tx):
            continue
        ch = tx[tx.rfind('}') + 1:].strip()
        m = POS.search(tx[:tx.rfind('}') + 1])
        if len(ch) == 1 and m:
            raw.setdefault((f[4], f[3], ch), []).append((float(m.group(1)), float(m.group(2)), l))
    out = {}
    for (ln, st, ch), items in raw.items():
        items.sort(key=lambda r: r[0])
        groups = []
        for it in items:
            if groups and it[0] - groups[-1][-1][0] <= 8:
                groups[-1].append(it)
            else:
                groups.append([it])
        for gr in groups:
            xs, ys = sorted(i[0] for i in gr), sorted(i[1] for i in gr)
            out[(ln, ch, round(xs[len(xs) // 2]), st)] = {'x': xs[len(xs) // 2], 'y': ys[len(ys) // 2], 'ev': [i[2] for i in gr]}
    return out


def wipe_fill(rect, cx, sx):
    """fill fraction a karaoke wipe clip stands at, else None: a sung clip spans cx-(hw+60)*sx .. edge, a pale clip
    edge .. cx+(hw+60)*sx, with edge = cx-(hw+3)*sx + (2*hw+6)*sx*fill."""
    x0, y0, x1, y1 = rect
    if y1 - y0 < 300 * min(1.0, sx):
        return None
    for hw, edge in (((cx - x0) / sx - 60, x1), ((x1 - cx) / sx - 60, x0)):
        lo, span = cx - (hw + 3) * sx, (2 * hw + 6) * sx
        if 4 < hw < 140 and lo - 2 <= edge <= lo + span + 2:
            return min(1.0, max(0.0, (edge - lo) / span))
    return None


def sung_window(g):
    """(on, off, sung from, sung by) of one glyph; sung from / by are None when no singing is found."""
    rows = [l.split(',', 9) for l in g['ev']]
    on, off = min(ts(f[1]) for f in rows), max(ts(f[2]) for f in rows)
    marks = []
    for f in rows:
        head = f[9][:f[9].rfind('}') + 1]
        clips, m = [tuple(map(int, c)) for c in CLIP.findall(head)], POS.search(head)
        if not clips or not m:
            continue
        cxa = float(m.group(1))
        cxb = float(m.group(3)) if m.group(3) else cxa
        sxs = [float(v) / 100 for v in FSC.findall(head)] or [1.0]
        fa, fb = wipe_fill(clips[0], cxa, sxs[0]), wipe_fill(clips[-1], cxb, sxs[-1])
        if fa is not None and fb is not None:
            marks.append((ts(f[1]), ts(f[2]), fa, fb))
    if marks:
        top = max(m[3] for m in marks)
        if top < 0.5:
            return on, off, None, None
        def reach(v):
            return min(t0 + (t1 - t0) * max(0.0, v - fa) / max(fb - fa, 1e-6) for t0, t1, fa, fb in marks if fb >= v)
        return on, off, reach(0.03), reach(min(0.9, top))
    first = {}
    for f in rows:
        first[f[0]] = min(first.get(f[0], 1e9), ts(f[1]))
    later = sorted(t for t in first.values() if t > on + 0.05)
    return (on, off, later[0], later[0] + 0.3) if later else (on, off, None, None)


def _grow(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def _grey(img):
    return img @ np.array([0.2126, 0.7152, 0.0722], np.float32)


# Agent Notes: 未唱的字不许已带唱后的光晕, 每个字单独渲染比唱前唱后光晕 (issue #17)
# .agents/notes/implemented/bug-fix/2026-12-13-kfx-presung-halo.md
def measure(path, ren):
    """one record per glyph: times, halo colours and the verdict ('skip' names why a glyph was not judged)."""
    hdr, evs = read(path)
    recs, lines, slot = [], [], 1.0
    for key, g in sorted(glyphs(evs).items(), key=lambda kv: (kv[0][0], kv[0][2])):
        on, off, a, b = sung_window(g)
        r = {'line': key[0], 'ch': key[1], 'x': g['x'], 'y': g['y'], 'on': on, 'sung': a}
        recs.append(r)
        if a is None or b is None:
            r['skip'] = 'unsung'
            continue
        post = min(b + 0.1, off - 0.05)
        if a - on < LEAD or post <= b:
            r['skip'] = 'short'
            continue
        shift = round(slot - on, 2)
        for l in g['ev']:
            f = l.split(',', 9)
            lines.append(','.join([f[0], stamp(ts(f[1]) + shift), stamp(ts(f[2]) + shift)] + f[3:]))
        r['at'] = {'early': min(on + 0.3, a - 0.06) + shift, 'late': a - 0.06 + shift, 'post': post + shift}
        slot = round(slot + off - on + 0.5, 2)
    if not lines:
        return recs
    track = ren.load('\n'.join(hdr) + '\n' + '\n'.join(lines) + '\n')
    for r in recs:
        if 'at' not in r:
            continue
        cx, cy = int(r['x']), int(r['y'])
        box = (max(cx - BOX, 0), max(cy - BOX, 0), min(cx + BOX, W), min(cy + BOX, H))
        img = {k: ren.frame(track, t, box) for k, t in r.pop('at').items()}
        ink = np.zeros(img['post'].shape[:2], bool)
        for im in img.values():
            y = _grey(im)
            ink |= y >= max(0.45 * y.max(), 40)
        ring = _grow(ink, RING_OUT) & ~_grow(ink, RING_IN)
        if not ink.any() or not ring.any():
            r['skip'] = 'noink'
            continue
        halo = {k: im[ring].mean(0) for k, im in img.items()}
        top = float(np.linalg.norm(halo['post']))
        if _grey(halo['post']) < GLOW:
            r['skip'] = 'noglow'
            continue
        near = min(('early', 'late'), key=lambda k: np.linalg.norm(halo['post'] - halo[k]))
        r['close'] = round(float(np.linalg.norm(halo['post'] - halo[near])) / top, 3)
        r['pre'] = round(float(_grey(halo[near])), 2)
        r['post'] = round(float(_grey(halo['post'])), 2)
        r['lit'] = bool(r['close'] < CLOSE and r['pre'] >= SEEN)
    ren.free(track)
    return recs


def verdict(path, recs):
    """(failing lines, {line: (pre-lit, measured)})."""
    per = {}
    for r in recs:
        if 'lit' in r:
            n = per.setdefault(r['line'], [0, 0])
            n[0] += r['lit']
            n[1] += 1
    name = os.path.basename(path)
    bad = [ln for ln, (k, n) in sorted(per.items()) if k >= 2 and 2 * k >= n and (name, ln) not in ALLOW]
    return bad, per


def lyric_files(args):
    for a in args:
        files = [os.path.join(d, f) for d, _, fs in os.walk(a) for f in fs] if os.path.isdir(a) else [a]
        for f in sorted(files):
            if f.endswith('.ass') and any(',ly:' in l for l in open(f, encoding='utf-8-sig', errors='replace')):
                yield f


def k11(path, fonts=None):
    """problems for kfx_check: one line per failing lyric line."""
    recs = measure(path, Libass(fonts))
    bad, per = verdict(path, recs)
    return [f'K11 {ln}: {per[ln][0]}/{per[ln][1]} glyphs wear the sung glow before they are sung' for ln in bad]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--fonts')
    ap.add_argument('--json')
    a = ap.parse_args()
    ren, fail, dump = Libass(a.fonts), 0, {}
    for f in lyric_files(a.paths):
        recs = measure(f, ren)
        bad, per = verdict(f, recs)
        judged = [r for r in recs if 'lit' in r]
        lit = sum(r['lit'] for r in judged)
        for ln in bad[:8]:
            print(f'  K11 {ln}: {per[ln][0]}/{per[ln][1]} glyphs wear the sung glow before they are sung')
        print(f'{f}: K11 {len(judged)}/{len(recs)} glyphs judged, {lit} pre-lit, {len(bad)} lines -> {"FAIL" if bad else "PASS"}')
        fail += bool(bad)
        dump[f] = {'glyphs': recs, 'lines': per, 'bad': bad}
    if a.json:
        json.dump(dump, open(a.json, 'w'), ensure_ascii=False, indent=1)
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
