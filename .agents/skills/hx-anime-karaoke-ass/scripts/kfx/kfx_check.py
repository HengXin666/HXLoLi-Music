"""kfx check: gates every kfx output must pass before it is shown or published. Exit code 1 on any failure.

  python3 kfx_check.py out.kfx.ass --fonts DIR [--fps 2] [--only band|tags]

K1 tags  : only standard libass tags; no spinning (one \\t turning >= 90 deg), no flicker (alpha up/down >= 4 times in 1 s).
K2 band  : real render on black. The lyric box is the union of everything the lyric events (Name ly:*) light up over the
           song; every lit pixel of the whole file must sit inside that box grown by 5 % of the frame (96 px left/right,
           54 px up/down at 1080p).
           The user crops the lyric area when using the subtitle, so anything outside is cut off.
K3 names : every event is a lyric event (ly:Lnn) or an effect event (fx:Lnn or fx); nothing else (no wx / scene objects).
K4 size  : file size. > 50 MB -> FAIL (too heavy for the blog player); < 15 MB -> WARN only (exit code unchanged): a finished
           kfx song is expected to be 15-50 MB, under 15 MB usually means the effects were not worked hard enough
           (user rule 2026-11-26). Skip with --no-size for synthetic / test files.
K6 flash : (only with --flash) real render at 24 fps; inside the lyric box grown 5 %, the mean grey level of each frame is
           compared with the last; a rise or a fall of >= FLASH_DELTA levels is a transition, an opposite pair is one flash.
           More than 3 flashes inside any 1 s fails (photosensitivity; WCAG 2.3.1 three-flash rule, motion-design-judgment
           2026-11-28 "大面积闪任意一秒 <= 3 次"). A box-wide mean is a coarse proxy: small bright sparks never trip it.
K7 image : \\1img (HXLoLi libass only; 2026-11-29 華鳥風月 v6, painted set pieces) is allowed on fx events only; the PNG must
           exist beside the ass and the drawing must be a rectangle of exactly its size (a bigger one tiles the texture).
           K2 / K6 render with system libass, which fills it flat: they see its box, not the picture.
K8 sliver: (issue #10) no lyric glyph event whose rect clip is parked just outside the glyph (57*sx wide, at
           cx -/+ (hw+3)*sx, i.e. a karaoke wipe at fill 0 or 1) for more than 0.08 s: it lights only the glow's fringe or
           a stray stroke on one side of a glyph that is not being sung. A real wipe leaves that spot within a few cs.
K5 colour: no lyric fill (\\1c of a ly:* event) within 16 (RGB distance) of a colour on the blacklist BANNED below.
           A hit the user reviewed in the studio 红线 panel and kept is listed in kfx_redline.json (keyed by the ASS
           [Script Info] Title, the line and the fill used); such a hit prints as info and does not fail.
"""
import argparse, json, math, os, re, subprocess, sys, tempfile
import numpy as np

W, H = 1920, 1080
GROW_X, GROW_Y = 96, 54
LIT = 40          # grey level that counts as a drawn pixel
SLACK = 40        # lit pixels allowed outside the box per frame (blur fringe)
STD = set('b i u s bord xbord ybord shad xshad yshad be blur fn fs fscx fscy fsp fe frx fry frz fr fax fay c 1c 2c 3c 4c '
          'alpha 1a 2a 3a 4a an a k K kf ko q r pos move org fad fade clip iclip p pbo t'.split())
TAG = re.compile(r'\\(\d?[a-z]+)')
SIZE_MIN_MB, SIZE_MAX_MB = 15, 10 ** 9   # K4: < MIN warns; no upper cap (用户 2026-11-29 16:44 "我的文件大小是无上限")
# K5 colour blacklist: (rgb, why). Add a colour here the moment the user calls it ugly; it then fails every song.
BANNED = [
    ((246, 210, 122), '盟约金光 #F6D27A (オラシオン v1 行色, 压出褐边): 用户 2026-12-02 01:24 "颜色太丑了 ... 这个奖杯是一个屎的颜色"'),
    ((240, 176, 60), '金瞳 #F0B03C (オラシオン v1 行色, 同一族): 用户 2026-12-02 01:24 "颜色太丑了 ... 配色也很出戏"'),
    ((168, 186, 214), '灰蓝 (失温 v4-v6 的冷色, 粉色光晕上发脏): 用户 2026-11-27 22:27 "34秒处温情这个词的颜色非常难看, 请将其加入黑名单"'),
]
C1 = re.compile(r'\\1?c&H([0-9A-Fa-f]{6})&')


REDLINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kfx_redline.json')
DECISIONS = ('exempt', 'recolor')


def rgb_hex(rgb):
    return '#%02X%02X%02X' % tuple(rgb)


def redline_key(line, used):
    return f'{line} {used}'


def load_redline():
    """{title: {"Lnn #RRGGBB": {banned, decision, note, at}}}; a missing file is no decision"""
    try:
        with open(REDLINE, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        return {}
    return d if isinstance(d, dict) else {}


# Agent Notes: 红线面板与 K5 豁免共用这份命中和决定文件
# .agents/notes/implemented/feature/2026-12-09-studio-redline-panel.md
def k5_hits(evs):
    """one hit per (lyric line, fill colour) within 16 of a BANNED colour: event index, line, used / banned hex, distance"""
    hits, seen = [], set()
    for i, (name, text) in enumerate(evs):
        if not name.startswith('ly:'):
            continue
        for m in C1.finditer(text):
            v = m.group(1).upper()
            rgb = (int(v[4:6], 16), int(v[2:4], 16), int(v[0:2], 16))
            if (name, v) in seen:
                continue
            seen.add((name, v))
            for ban, why in BANNED:
                d = math.dist(rgb, ban)
                if d <= 16:      # 16: the muddy colour itself, not every grey (オンリー golden has #A7B4C2)
                    hits.append(dict(event=i, name=name, line=name[3:], used=rgb_hex(rgb), banned=rgb_hex(ban),
                                     dist=round(d, 1), why=why))
    return hits


def k5(evs, title=''):
    bad, dec = [], load_redline().get(title, {})
    for h in k5_hits(evs):
        d = dec.get(redline_key(h['line'], h['used'])) or {}
        if d.get('decision') == 'exempt':
            print(f"K5 exempt (user {d.get('at', '?')}) {h['line']} fill {h['used']} near {h['banned']}: {d.get('note', '')}")
            continue
        tail = f" (user {d['at']}: needs recolour)" if d.get('decision') == 'recolor' else ''
        bad.append(f"K5 event {h['event']} ({h['name']}): fill {h['used']} is on the colour blacklist: {h['why']}{tail}")
    return bad


def title_of(path):
    for raw in open(path, encoding='utf-8-sig'):
        if raw.startswith('Title:'):
            return raw[6:].strip()
        if raw.startswith('[Events]'):
            break
    return ''


def events(path):
    out = []
    for raw in open(path, encoding='utf-8-sig'):
        if raw.startswith('Dialogue:'):
            f = raw.rstrip('\n').split(',', 9)
            out.append((f[4], f[9]))
    return out


def tag_names(text):
    names = []
    for blk in re.findall(r'\{([^}]*)\}', text):
        for m in TAG.finditer(blk):
            n = m.group(1)
            k = next((s for s in sorted(STD, key=len, reverse=True) if n.startswith(s)), None)
            names.append(k or n)
    return names


CLIP_R = re.compile(r'\\clip\((-?\d+),(-?\d+),(-?\d+),(-?\d+)\)')


def _parked(rect, cx, sx):
    x0, y0, x1, y1 = rect
    if abs((x1 - x0) - 57 * sx) > 1.5 or y1 - y0 < 400 * min(1, sx):
        return False
    hw = ((cx - x1) if x1 < cx else (x0 - cx)) / sx - 3
    return 4 < hw < 120


def k8(path):
    """parked karaoke-wipe clips (see K8 in the module doc)."""
    bad = []
    for i, raw in enumerate(l for l in open(path, encoding='utf-8-sig') if l.startswith('Dialogue:')):
        f = raw.rstrip('\n').split(',', 9)
        tx = f[9]
        if not f[4].startswith('ly:') or '\\p1' in tx or ts(f[2]) - ts(f[1]) <= 0.08:
            continue
        head = tx[:tx.find('}') + 1]
        m = (re.search(r'\\move\((-?[\d.]+),(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)', head)
             or re.search(r'\\pos\((-?[\d.]+),(-?[\d.]+)', head))
        clips = [tuple(map(int, c)) for c in CLIP_R.findall(head)]
        if not m or not clips or len(clips) > 2:
            continue
        cxa = float(m.group(1))
        cxb = float(m.group(3)) if m.lastindex >= 3 else cxa
        sxs = [float(v) / 100 for v in re.findall(r'\\fscx([\d.]+)', head)] or [1.0]
        if _parked(clips[0], cxa, sxs[0]) and (len(clips) == 1 or _parked(clips[1], cxb, sxs[-1])):
            bad.append(f'K8 event {i} ({f[4]}) {f[1]}-{f[2]}: wipe clip parked beside {tx[tx.rfind("}") + 1:]!r}, '
                       f'one side of an unsung glyph lights up (issue #10)')
    return bad


def k7(evs, ass_path):
    from PIL import Image
    bad, base = [], os.path.dirname(os.path.abspath(ass_path))
    for i, (name, text) in enumerate(evs):
        m = re.search(r'\\1img\(([^)]+)\)', text)
        if not m:
            continue
        p = os.path.join(base, m.group(1))
        if not os.path.exists(p):
            bad.append(f'K7 event {i} ({name}): image {m.group(1)} not found beside the ass')
            continue
        w, h = Image.open(p).size
        if os.path.basename(p).startswith('tx_'):         # 纹 (kfx_verbs_kachou5): a texture fills the glyph ink, tiling is the point
            continue
        r = re.search(r'\\p1\}m 0 0 l (\d+) 0 l \d+ (\d+)', text)
        if not r or (int(r.group(1)), int(r.group(2))) != (w, h):
            bad.append(f'K7 event {i} ({name}): drawing is not the image size {w}x{h} (the texture would tile)')
    return bad


def k1(evs):
    bad = []
    for i, (name, text) in enumerate(evs):
        for n in set(tag_names(text)):
            if n == '1img' and name.startswith('fx'):
                continue
            if n not in STD:
                bad.append(f'K1 event {i} ({name}): non-standard tag \\{n}')
        base = 0.0
        m = re.search(r'\\frz?(-?[\d.]+)', text.split('\\t(')[0])
        if m:
            base = float(m.group(1))
        for t in re.findall(r'\\t\(([^()]*(?:\([^()]*\)[^()]*)*)\)', text):
            r = re.search(r'\\frz?(-?[\d.]+)', t)
            if r and abs(float(r.group(1)) - base) >= 90:
                bad.append(f'K1 event {i} ({name}): spins {abs(float(r.group(1)) - base):.0f} deg in one \\t')
        flips = re.findall(r'\\t\((-?\d+),(-?\d+),[^()]*?\\alpha&H([0-9A-Fa-f]{2})&', text)
        if len(flips) >= 4:
            seq = sorted((int(a), int(x, 16)) for a, _, x in flips)
            dirs = [1 if b[1] > a[1] else -1 for a, b in zip(seq, seq[1:]) if b[1] != a[1]]
            turns = sum(1 for a, b in zip(dirs, dirs[1:]) if a != b)
            if turns >= 3 and seq[-1][0] - seq[0][0] <= 1000:
                bad.append(f'K1 event {i} ({name}): alpha flickers {turns + 1} times within 1 s')
    return bad


def k3(evs):
    bad = [f'K3 event {i}: name {n!r} is not ly:Lnn / fx:Lnn / fx' for i, (n, _) in enumerate(evs)
           if not re.fullmatch(r'(ly|fx):L\d\d|fx', n)]
    return bad[:20]


def frames(ass, fonts, dur, fps):
    vf = f"ass={ass}:fontsdir={fonts},format=gray"
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black:s={W}x{H}:r={fps}:d={dur}',
                          '-vf', vf, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    n = 0
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H:
            break
        yield n / fps, np.frombuffer(b, np.uint8).reshape(H, W) > LIT
        n += 1
    p.wait()


BOX = []   # grown lyric box from the last k2 run (X0, Y0, X1, Y1); K6 measures inside it


def k2(path, fonts, fps):
    lines = open(path, encoding='utf-8-sig').read().split('\n')
    ly = [l for l in lines if not l.startswith('Dialogue:') or l.split(',', 9)[4].startswith('ly:')]
    end = max(ts(l.split(',', 9)[2]) for l in lines if l.startswith('Dialogue:'))
    lyp = os.path.join(tempfile.mkdtemp(), 'ly.ass')
    open(lyp, 'w', encoding='utf-8-sig').write('\n'.join(ly))
    x0 = y0 = 10 ** 6
    x1 = y1 = -1
    for _, b in frames(lyp, fonts, end + 0.5, fps):
        if b.any():
            ys, xs = np.nonzero(b)
            x0, y0, x1, y1 = min(x0, xs.min()), min(y0, ys.min()), max(x1, xs.max()), max(y1, ys.max())
    if x1 < 0:
        return ['K2: no lyric pixel rendered (fonts missing?)']
    print(f'K2 lyric box {x0},{y0}-{x1},{y1}; allowed {x0 - GROW_X},{y0 - GROW_Y}-{x1 + GROW_X},{y1 + GROW_Y}')
    X0, X1, Y0, Y1 = max(0, x0 - GROW_X), min(W, x1 + GROW_X + 1), max(0, y0 - GROW_Y), min(H, y1 + GROW_Y + 1)
    BOX[:] = [X0, Y0, X1, Y1]
    bad = []
    for t, a in frames(path, fonts, end + 0.5, fps):
        out = int(a.sum() - a[Y0:Y1, X0:X1].sum())
        if out > SLACK:
            ya, xa = np.nonzero(a)
            bad.append(f'K2 t={t:.1f}s: {out} px outside the allowed box (drawn {xa.min()},{ya.min()}-{xa.max()},{ya.max()})')
    return bad


FLASH_DELTA = 20   # K6: grey levels (0-255) of the box mean that count as one transition
FLASH_MAX = 3      # K6: flashes allowed in any 1 s window


def grey_frames(ass, fonts, dur, fps, box):
    X0, Y0, X1, Y1 = box
    vf = f"ass={ass}:fontsdir={fonts},crop={X1 - X0}:{Y1 - Y0}:{X0}:{Y0},format=gray"
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black:s={W}x{H}:r={fps}:d={dur}',
                          '-vf', vf, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    n, sz = 0, (X1 - X0) * (Y1 - Y0)
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        yield n / fps, float(np.frombuffer(b, np.uint8).mean())
        n += 1
    p.wait()


def k6(path, fonts, box, fps=24):
    """Count opposite pairs of big box-mean jumps; > FLASH_MAX inside any 1 s -> problem."""
    end = max(ts(l.split(',', 9)[2]) for l in open(path, encoding='utf-8-sig') if l.startswith('Dialogue:'))
    prev, last_dir, flashes = None, 0, []
    for t, m in grey_frames(path, fonts, end + 0.5, fps, box):
        if prev is not None and abs(m - prev) >= FLASH_DELTA:
            d = 1 if m > prev else -1
            if last_dir and d != last_dir:
                flashes.append(t)
            last_dir = d
        prev = m
    bad, i = [], 0
    for j, t in enumerate(flashes):
        while flashes[i] < t - 1.0:
            i += 1
        if j - i + 1 > FLASH_MAX:
            bad.append(f'K6 t={t:.2f}s: {j - i + 1} flashes in 1 s (box mean jumps >= {FLASH_DELTA} levels)')
    print(f'K6 flashes: {len(flashes)} over the song, {len(bad)} windows over {FLASH_MAX}/s')
    return bad


def ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ass')
    ap.add_argument('--fonts', required=True)
    ap.add_argument('--fps', type=float, default=2)
    ap.add_argument('--only', choices=['tags', 'band'])
    ap.add_argument('--no-size', action='store_true', help='skip K4 file size check')
    ap.add_argument('--flash', action='store_true', help='also run K6 (24 fps render, slow): <= 3 big flashes per second')
    a = ap.parse_args()
    evs = events(a.ass)
    bad = []
    if not a.no_size:
        mb = os.path.getsize(a.ass) / 1e6
        if mb > SIZE_MAX_MB:
            bad.append(f'K4: file is {mb:.1f} MB > {SIZE_MAX_MB} MB, too heavy; simplify outlines / merge events')
        elif mb < SIZE_MIN_MB:
            print(f'K4 WARN: file is {mb:.1f} MB < {SIZE_MIN_MB} MB; finished kfx songs are expected at {SIZE_MIN_MB}-{SIZE_MAX_MB} MB '
                  '(more worked effects), not a failure')
    if a.only != 'band':
        bad += k1(evs) + k3(evs) + k5(evs, title_of(a.ass)) + k7(evs, a.ass) + k8(a.ass)
    if a.only != 'tags':
        bad += k2(a.ass, a.fonts, a.fps)
        if a.flash and BOX:
            bad += k6(a.ass, a.fonts, BOX)
    for b in bad[:60]:
        print(b)
    print(f'{a.ass}: {len(evs)} events, {len(bad)} problems' + (' -> FAIL' if bad else ' -> PASS'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
