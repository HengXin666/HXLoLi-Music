"""kfx prelit: no lyric glyph lights up before it is sung, nor keeps a pale strip after (issue #10, #14).

  python3 kfx_prelit.py <ass or dir>... [--fonts DIR] [--no-render]   K8 + K9 on every lyric ASS, exit 1 on any failure
  python3 kfx_prelit.py <ass>... --strip                              drop the K8 events in place (published repair)

A karaoke wipe draws each glyph twice per segment (kfx_glyph._wrect): the sung layers clipped to
cx-(hw+60)*sx .. edge, the pale layers to edge .. cx+(hw+60)*sx, with edge = cx-(hw+3)*sx + (2*hw+6)*sx*fill.
The clip's outer side gives hw, so the fill can be read back from the ASS alone, also when the clip moves or
scales with the glyph (the old 57*sx width test missed those).

K8 parked: a sung clip at fill 0 or a pale clip at fill 1 (edge within EDGE_PX of the glyph side at both ends of the
           event) for more than PARK_S. A sung layer at fill 0 shows only its glow and the strokes that cross the glyph's
           left side: a vertical strip of light beside a glyph nobody sings yet.
K9 lit   : real render (libass, black frame) of the K8 events alone, each at its own start; any pixel brighter than
           LIT_GREY is light on a glyph before its syllable. More than FRINGE_PX such pixels in one frame fails.
"""
import argparse, os, re, subprocess, sys, tempfile
import numpy as np

W, H = 1920, 1080
EDGE_PX = 2.0      # clip ends are rounded to whole pixels and the glyph centre to 0.1 px
PARK_S = 0.08      # a real wipe leaves the glyph side within a few centiseconds
LIT_GREY = 8       # a glow at 8/255 over black still reads on a dark MV frame
FRINGE_PX = 0
CLIP = re.compile(r'\\clip\((-?\d+),(-?\d+),(-?\d+),(-?\d+)\)')
POS = re.compile(r'\\(?:move|pos)\((-?[\d.]+),(-?[\d.]+)(?:,(-?[\d.]+),(-?[\d.]+))?')


def ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def stamp(t):
    cs = int(round(t * 100))
    return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def side_gap(rect, cx, sx):
    """('sung', px from fill 0) or ('pale', px from fill 1) for a karaoke wipe clip; None for any other clip."""
    x0, y0, x1, y1 = rect
    if y1 - y0 < 300 * min(1.0, sx):
        return None
    if x1 < cx:
        hw = (cx - x0) / sx - 60
        return ('sung', abs(x1 - (cx - (hw + 3) * sx))) if 4 < hw < 140 else None
    if x0 > cx:
        hw = (x1 - cx) / sx - 60
        return ('pale', abs(x0 - (cx + (hw + 3) * sx))) if 4 < hw < 140 else None
    return None


# Agent Notes: 擦字比例从裁剪几何反算, 随字移动缩放的框也判得出 (issue #14)
# .agents/notes/implemented/bug-fix/2026-12-12-kfx-prelit-gate-geometry-render.md
def parked(raw):
    """the side ('sung' / 'pale') when this Dialogue line is a wipe clip parked beside its glyph, else None."""
    f = raw.rstrip('\n').split(',', 9)
    tx = f[9]
    if not f[4].startswith('ly:') or '\\p1' in tx or ts(f[2]) - ts(f[1]) <= PARK_S:
        return None
    head = tx[:tx.find('}') + 1]
    m = POS.search(head)
    clips = [tuple(map(int, c)) for c in CLIP.findall(head)]
    if not m or not clips or len(clips) > 2:
        return None
    cxa = float(m.group(1))
    cxb = float(m.group(3)) if m.group(3) else cxa
    sxs = [float(v) / 100 for v in re.findall(r'\\fscx([\d.]+)', head)] or [1.0]
    ends = [side_gap(clips[0], cxa, sxs[0]), side_gap(clips[-1], cxb, sxs[-1])]
    if None in ends or ends[0][0] != ends[1][0] or max(e[1] for e in ends) > EDGE_PX:
        return None
    return ends[0][0]


def k8(path):
    bad = []
    for i, raw in enumerate(l for l in open(path, encoding='utf-8-sig') if l.startswith('Dialogue:')):
        kind = parked(raw)
        if kind:
            f = raw.split(',', 9)
            what = 'sung layer at fill 0 lights one side of an unsung' if kind == 'sung' else 'pale layer at fill 1 dims one side of a sung'
            bad.append(f'K8 event {i} ({f[4]}) {f[1]}-{f[2]}: {what} glyph {f[9][f[9].rfind("}") + 1:].strip()!r}')
    return bad


def k9(path, fonts=None):
    """render the K8 events alone; returns (problems, lit pixels per probe frame)."""
    lines = open(path, encoding='utf-8-sig').read().split('\n')
    hdr = [l for l in lines if not l.startswith('Dialogue:')]
    hits = [l for l in lines if l.startswith('Dialogue:') and parked(l) == 'sung']
    if not hits:
        return [], []
    slots = {}
    for l in hits:
        slots.setdefault(l.split(',', 9)[1], []).append(l)
    evs = []
    for k, (t0, group) in enumerate(sorted(slots.items(), key=lambda kv: ts(kv[0]))):
        for l in group:
            f = l.split(',', 9)
            evs.append(','.join([f[0], stamp(k * 0.1), stamp(k * 0.1 + 0.1)] + f[3:]))
    tmp = os.path.join(tempfile.mkdtemp(), 'k9.ass')
    open(tmp, 'w', encoding='utf-8-sig').write('\n'.join(hdr + evs) + '\n')
    vf = f'ass={tmp}' + (f':fontsdir={fonts}' if fonts else '') + ',format=gray'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black:s={W}x{H}:r=10:d={len(slots) * 0.1:.1f}',
                        '-vf', vf, '-f', 'rawvideo', '-'], capture_output=True, check=True)
    frames = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W)
    lit = [int((fr > LIT_GREY).sum()) for fr in frames[:len(slots)]]
    starts = sorted(slots, key=ts)
    bad = [f'K9 {starts[k]}: {n} px lit on unsung glyphs ({len(slots[starts[k]])} parked sung events)'
           for k, n in enumerate(lit) if n > FRINGE_PX]
    return bad, lit


def strip(path):
    data = open(path, 'rb').read()
    bom = data.startswith(b'\xef\xbb\xbf')
    keep, n = [], 0
    for l in data.decode('utf-8-sig').split('\n'):
        if l.startswith('Dialogue:') and parked(l):
            n += 1
            continue
        keep.append(l)
    if n:
        open(path, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='').write('\n'.join(keep))
    return n


def lyric_files(args):
    for a in args:
        files = [os.path.join(d, f) for d, _, fs in os.walk(a) for f in fs] if os.path.isdir(a) else [a]
        for f in sorted(files):
            if f.endswith('.ass') and any(',ly:' in l for l in open(f, encoding='utf-8-sig', errors='replace')):
                yield f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--fonts')
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--strip', action='store_true')
    a = ap.parse_args()
    fail = 0
    for f in lyric_files(a.paths):
        if a.strip:
            print(f'{f}: dropped {strip(f)} parked wipe events')
            continue
        bad = k8(f)
        k9bad, lit = ([], []) if a.no_render else k9(f, a.fonts)
        for b in (bad + k9bad)[:8]:
            print('  ' + b)
        print(f'{f}: K8 {len(bad)} parked, K9 {sum(lit)} lit px in {len(lit)} probes -> {"FAIL" if bad or k9bad else "PASS"}')
        fail += bool(bad or k9bad)
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
