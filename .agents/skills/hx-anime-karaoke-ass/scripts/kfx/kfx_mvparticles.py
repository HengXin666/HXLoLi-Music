"""kfx mvparticles: read the MV's own bullets, lasers, fireflies and sparkles frame by frame, so a line can carry them as a
particle field behind it (kfx_verbs_mvfield 粒子场).

    python3 kfx_mvparticles.py scan <工程> <t0-t1>[:线][,...] [--video base.mp4] [--fps 30] [--rows 0.093,0.905] [--big]   # -> <工程>/mv_particles.json
    python3 kfx_mvparticles.py sheet <工程> <输出.png> <t>[,<t>...]                              # what was found, over the frame

Why (用户 2026-11-27 21:57, 果てなき): "弹幕在那里, 你为什么不直接去复用它的弹幕特效呢? 直接围绕这一整句去做一个背景, 并且
每一帧都可以让它呈现不同的样子, 去关联背后的效果 ... 我要做的是那种粒子特效, 你不要一直围绕着文字去做." The tool does not
draw anything of its own: it finds what in each MV frame is a small bright thing on its surroundings (a bullet, a bokeh
dot, a firefly, a star) or a thin bright stroke (a laser, a streak), and keeps it as points with the colour the MV gave it.

Per frame at the MV's own 1280x720 (用户 22:56: 在能播放 4K 内容的地方用 128x128 的 GIF 缩放上去有什么意义; v6.1 read
it at 384x216 and 192x108), sizes below given at 384 wide and scaled by S: brightness above the local mean (21 px box) > 0.10 and brightness > 0.42 is a candidate;
connected parts that are small (4-40 px), round (fill >= 50 % of their box) and strong (> 0.16) are one point at their
centre, sized by area (a glint along hair or line art is thin and is dropped); in a span marked :线 (a battle with lasers, lightning)
long bright parts are also kept as beams with their real centre line and width (beams(): lasers, lightning); anything else is dropped. The letterbox and the
MV's own burnt-in lyrics (rows below 0.52 of the picture) are never read. At most 240 points a frame, strongest first.
Stored: {"fps", "lum": {"<t>": mean brightness}, "frames": {"<t>": [[x, y, r, R, G, B, s], ...]},
"beams": {"<t>": [[R, G, B, [x, y, width, ...]], ...]}} with x, y in 0..1 of the read area, r in px at 384 wide


numpy + Pillow + scipy + ffmpeg (run through hx-karaoke).
"""
import json, math, os, subprocess, sys
import numpy as np

W, H = 1280, 720                   # the MV's own resolution (base.mp4); nothing is read smaller than it is
S = W / 384.0                      # the rules below were tuned at 384 wide; areas and windows scale by S
ROWS = (0.135, 0.52)               # read area for dots: below the top letterbox, above the burnt-in lyrics
BROWS = (0.135, 0.87)              # read area for beams: the whole picture (a lyric stroke is too short to be a beam)
MAXP = 240
MAXA = 40                          # largest dot, px at 384 wide (--big: 200)
SW, SH = 768, 432                  # one tile of the sheet


def frames(video, t0, t1, fps):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', video, '-vf',
           f'fps={fps},scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def points(f, lines=False):
    """the small bright things of one frame at the MV's own resolution (thresholds scaled by S from the 384 wide rules,
    centres brightness-weighted, so they sit to a fraction of a pixel)."""
    from scipy import ndimage as nd
    y0, y1 = int(ROWS[0] * H), int(ROWS[1] * H)
    img = f[y0:y1].astype(np.float32) / 255.0
    lum = img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114
    top = lum - nd.uniform_filter(lum, int(21 * S) | 1)
    mask = (top > 0.10) & (lum > 0.42)
    lab, n = nd.label(mask)
    out = []
    hh = y1 - y0
    if n:
        area = nd.sum(mask, lab, index=np.arange(1, n + 1))
        for k, sl in enumerate(nd.find_objects(lab)):
            a = area[k]
            if a < 4 * S * S or a > MAXA * S * S:
                continue
            sub = lab[sl] == k + 1
            if a / float(sub.size) < 0.5:                  # glints along hair and line art are thin, bokeh and bullets round
                continue
            tw = top[sl] * sub
            st = float(tw.max())
            if st < 0.16:
                continue
            ys, xs = np.nonzero(sub)
            wgt = np.maximum(tw[ys, xs], 1e-4)
            cy = float((ys * wgt).sum() / wgt.sum()) + sl[0].start
            cx = float((xs * wgt).sum() / wgt.sum()) + sl[1].start
            px = img[sl][sub]
            c = px[px.sum(1).argmax()]
            out.append([cx / W, cy / hh, float(np.sqrt(a) * 0.75) / S, *c, st])
    out.sort(key=lambda p: -p[6])
    dots = [[round(p[0], 5), round(p[1], 5), round(p[2], 2), int(p[3] * 255), int(p[4] * 255), int(p[5] * 255), round(p[6], 3)]
            for p in out[:MAXP]]
    return dots, (beams(f) if lines else [])


def beams(f):
    """lasers, lightning and slashes with their real shape, at the MV's own resolution: the white-hot cores (brightness
    > 0.82; two lasers' glows run together, their cores do not); a core of >= 600 px that is >= 3.5 times as long as it
    is wide and >= 260 px long is a beam. Its centre line is read along its main axis every 8 px (the mean of the core
    there) with the core's width there (its pixel count over 8), so a curved laser stays curved and a bolt of lightning
    keeps its own zigzag; coloured by the strongly coloured pixels (saturation > 0.45, brightness > 0.5) within 24 px
    of it, white when there are almost none (lightning); dropped when the 24 px around it are bright on average
    (> 0.6: the edge of a cloud or a lit sky). x, y in 0..1 of BROWS, width in px of the MV.
    [R, G, B, [x, y, width, x, y, width, ...]] (longest first, at most 8)."""
    from scipy import ndimage as nd
    y0, y1 = int(BROWS[0] * H), int(BROWS[1] * H)
    img = f[y0:y1].astype(np.float32) / 255.0
    hh, ww = img.shape[:2]
    lum = img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114
    sat = img.max(2) - img.min(2)
    col = (sat > 0.45) & (lum > 0.5)
    lab, n = nd.label(lum > 0.82)
    out = []
    for k, sl in enumerate(nd.find_objects(lab)):
        if sl is None:
            continue
        sub = lab[sl] == k + 1
        if sub.sum() < 600:
            continue
        ys, xs = np.nonzero(sub)
        P = np.stack([xs + sl[1].start, ys + sl[0].start], 1).astype(np.float32)
        m = P.mean(0)
        e, V = np.linalg.eigh(np.cov((P - m).T))
        if e[0] <= 0 or math.sqrt(e[1] / e[0]) < 3.5 or 4 * math.sqrt(e[1]) < 260:
            continue
        s_ = (P - m) @ V[:, 1]
        bins = np.floor((s_ - s_.min()) / 8).astype(int)
        line = []
        for b in range(bins.max() + 1):
            sel = bins == b
            if sel.sum() < 2:
                continue
            line += [round(float(P[sel, 0].mean()) / ww, 5), round(float(P[sel, 1].mean()) / hh, 5), round(float(sel.sum()) / 8, 1)]
        if len(line) < 9:
            continue
        g0, g1 = max(0, sl[0].start - 24), min(hh, sl[0].stop + 24)        # its colour is in its glow, not its core
        h0, h1 = max(0, sl[1].start - 24), min(ww, sl[1].stop + 24)
        near = nd.distance_transform_edt(lab[g0:g1, h0:h1] != k + 1) <= 24
        cpx = img[g0:g1, h0:h1][near & col[g0:g1, h0:h1]]
        if float(lum[g0:g1, h0:h1][near & (lab[g0:g1, h0:h1] != k + 1)].mean()) > 0.6:   # an edge of a bright sky / cloud, not a beam
            continue
        c = cpx.mean(0) if len(cpx) > 0.15 * sub.sum() else np.array([1.0, 1.0, 1.0])
        out.append([float(4 * math.sqrt(e[1])), [int(c[0] * 255), int(c[1] * 255), int(c[2] * 255), line]])
    out.sort(key=lambda x: -x[0])
    return [x[1] for x in out[:8]]


def path(proj):
    return os.path.join(proj, 'mv_particles.json')


def scan(proj, spans, video=None, fps=30.0):
    video = video or os.path.join(proj, 'base.mp4')
    d = {'fps': fps, 'frames': {}, 'lum': {}}
    if os.path.exists(path(proj)):
        d = json.load(open(path(proj)))
    d.setdefault('lum', {})
    d.setdefault('beams', {})
    for t0, t1, lines in spans:
        F = frames(video, t0, t1, fps)
        for i, f in enumerate(F):
            d['frames'][f'{t0 + i / fps:.3f}'], bm = points(f, lines)
            if bm:
                d['beams'][f'{t0 + i / fps:.3f}'] = bm
            d['lum'][f'{t0 + i / fps:.3f}'] = round(float(f.mean()) / 255.0, 3)     # a flash / a blow: the frame jumps bright
        print(f'{t0:.2f}-{t1:.2f}: {len(F)} frames, {sum(len(d["frames"][f"{t0 + i / fps:.3f}"]) for i in range(len(F)))} points')
    json.dump(d, open(path(proj), 'w'), separators=(',', ':'))
    return d


def load(proj):
    p = path(proj)
    if not os.path.exists(p):
        raise FileNotFoundError(f'{p} 不存在 (先跑 kfx_mvparticles.py scan <工程> <t0-t1>)')
    d = json.load(open(p))
    ts = sorted((float(k), v) for k, v in d['frames'].items())
    return (d['fps'], ts, {float(k): v for k, v in d.get('lum', {}).items()},
            {float(k): v for k, v in d.get('beams', {}).items()})


def sheet(proj, out, times, video=None):
    from PIL import Image, ImageDraw
    video = video or os.path.join(proj, 'base.mp4')
    fps, ts, _, bms = load(proj)
    keys = np.array([t for t, _ in ts])
    tiles = []
    for t in times:
        f = frames(video, t, t + 1.0 / fps, fps)[0]
        im = Image.fromarray(f).resize((SW, SH))
        dr = ImageDraw.Draw(im)
        y0 = ROWS[0] * SH
        hh = (ROWS[1] - ROWS[0]) * SH
        dr.rectangle([0, y0, SW - 1, y0 + hh], outline=(255, 255, 0))
        for x, y, r, R, G, B, s in ts[int(np.abs(keys - t).argmin())][1]:
            X, Y = x * SW, y0 + y * hh
            dr.ellipse([X - r * 2 - 2, Y - r * 2 - 2, X + r * 2 + 2, Y + r * 2 + 2], outline=(0, 255, 255))
        bk = min(bms, key=lambda k: abs(k - t), default=None)
        by0, bhh = BROWS[0] * SH, (BROWS[1] - BROWS[0]) * SH
        for R, G, B, ln in (bms[bk] if bk is not None and abs(bk - t) < 0.5 / fps else []):
            dr.line([(ln[i] * SW, by0 + ln[i + 1] * bhh) for i in range(0, len(ln), 3)], fill=(255, 0, 255), width=3)
        dr.text((6, 6), f'{t:.2f}', fill=(255, 255, 0))
        tiles.append(im)
    s = Image.new('RGB', (SW * 2, SH * ((len(tiles) + 1) // 2)))
    for i, im in enumerate(tiles):
        s.paste(im, ((i % 2) * SW, (i // 2) * SH))
    s.save(out)


if __name__ == '__main__':
    a = sys.argv[1:]
    vid = a[a.index('--video') + 1] if '--video' in a else None
    fps = float(a[a.index('--fps') + 1]) if '--fps' in a else 30.0     # the MV's own frame rate (was 24 until 2026-11-28)
    if '--rows' in a:                    # this MV's picture rows (its letterbox; rows with burnt-in lyrics left out)
        ROWS = tuple(map(float, a[a.index('--rows') + 1].split(',')))
        BROWS = ROWS
    if '--big' in a:                     # big soft bokeh (lanterns, out-of-focus lights) counts too
        MAXA = 200
    if a[0] == 'scan':
        sp = []
        for x in a[2].split(','):
            rng, _, mode = x.partition(':')
            sp.append((*map(float, rng.split('-')), mode == '线'))
        scan(a[1], sp, vid, fps)
    elif a[0] == 'sheet':
        sheet(a[1], a[2], [float(x) for x in a[3].split(',')], vid)
