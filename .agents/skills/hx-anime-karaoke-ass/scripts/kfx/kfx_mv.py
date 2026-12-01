"""kfx mv: read the picture under the lyrics (the MV / base video) so effects can answer it without repeating it.

    python3 kfx_mv.py scan  <工程> [--video base.mp4]   # shots + colours + motion + break candidates -> <工程>/mv_shots.json
    python3 kfx_mv.py sheet <工程> <输出目录> [--per 3]  # contact sheets (frames per shot, labelled) to look at by eye
    python3 kfx_mv.py table <工程>                       # <工程>/mv_analysis.md from mv_shots.json (+ the eye notes)

Why (用户 2026-11-25, 罪恶王冠 v6): "这首歌非常适合贴合 MV 去做: 歌词的颜色、各种物象和意象. 不要跟画面重复, 但特效可以
关联画面里的内容. 比如画面里有非常多东西破碎, 或者从哪里到哪里破碎、怎么样". The tool measures what a machine can measure
(cuts, colours, brightness under the lyrics, which way things move, how 'shattered' a frame looks); what is breaking and in
which form (glass / crystal / light / feathers) is decided by eye from the sheets and written into mv_shots.json by hand
(`shots[i].what`, `breaks[]`). scan keeps those hand fields when it is run again.

numpy + Pillow + ffmpeg only (the project venv has no OpenCV). Times are video time = audio time = subtitle time.
"""
import json, math, os, subprocess, sys
import numpy as np

W, H, FPS = 160, 90, 24.0
BAND = (0.68, 0.98)              # rows of the frame the lyric box sits on (y 735-1060 of 1080): 亮底/暗底 is measured here


# ---------------------------------------------------------------- decode + per-frame features

def frames(video, fps=FPS, w=W, h=H):
    cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={w}:{h}:flags=area', '-f', 'rawvideo',
           '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def luma(f):
    return (f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114) / 255.0


def hist(f, b=8):
    q = (f // (256 // b)).astype(np.int32)
    k = (q[..., 0] * b + q[..., 1]) * b + q[..., 2]
    hh = np.bincount(k.ravel(), minlength=b ** 3).astype(np.float32)
    return hh / hh.sum()


def frag(y):
    """how 'shattered' a frame looks: share of strong edges, and the count of small bright isolated points
    (sparks, shards catching light, crystal dust)."""
    gx = np.abs(np.diff(y, axis=1))[:-1, :]
    gy = np.abs(np.diff(y, axis=0))[:, :-1]
    g = gx + gy
    edges = float((g > 0.18).mean())
    c = y[1:-1, 1:-1]
    nb = np.max(np.stack([y[:-2, :-2], y[:-2, 1:-1], y[:-2, 2:], y[1:-1, :-2], y[1:-1, 2:], y[2:, :-2], y[2:, 1:-1], y[2:, 2:]]), 0)
    mean = (y[:-2, 1:-1] + y[2:, 1:-1] + y[1:-1, :-2] + y[1:-1, 2:]) / 4
    pts = int(((c >= nb) & (c > mean + 0.12) & (c > 0.35)).sum())
    return edges, pts


def flow(a, b, blk=8, R=6):
    """block matching a -> b (grayscale, small): per block (dx, dy) in px of this size. numpy, every shift at once."""
    hh, ww = a.shape
    by, bx = hh // blk, ww // blk
    A = a[:by * blk, :bx * blk]
    P = np.pad(b, R, mode='edge')
    best = np.full((by, bx), np.inf)
    vec = np.zeros((by, bx, 2))
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            S = P[R + dy:R + dy + by * blk, R + dx:R + dx + bx * blk]
            sad = np.abs(A - S).reshape(by, blk, bx, blk).sum((1, 3)) + 0.002 * (dx * dx + dy * dy)
            m = sad < best
            best[m] = sad[m]
            vec[m] = (dx, dy)
    tex = A.reshape(by, blk, bx, blk).std((1, 3))
    return vec, tex > 0.04                     # flat blocks match anywhere: ignore them


# ---------------------------------------------------------------- shots

def cuts(F, thr=0.42, ratio=3.0, min_len=4, soft=0.6, win=8):
    """[(frame index, 'cut' | 'soft')] where a new shot starts. Hard cut: a colour-histogram jump that also stands out
    from its neighbours (a fast pan changes the picture steadily; a cut changes it at once). Soft: a dissolve / flash
    the frame-to-frame test misses (OP footage dissolves a lot): inside a stretch >= 2 s, the point where the mean
    histogram of the `win` frames before and after differs most, if that is > soft; repeated until nothing is left."""
    hs = np.array([hist(f) for f in F])
    d = np.concatenate([[0.0], np.abs(np.diff(hs, axis=0)).sum(1)])
    out = [(0, 'cut')]
    for i in range(1, len(F)):
        nb = np.concatenate([d[max(1, i - 6):i], d[i + 1:i + 7]])
        base = float(np.median(nb)) if len(nb) else 0.0
        if d[i] > thr and d[i] > ratio * max(base, 0.05) and i - out[-1][0] >= min_len:
            out.append((i, 'cut'))
    edges = [i for i, _ in out] + [len(F)]
    todo = list(zip(edges, edges[1:]))
    while todo:
        a, b = todo.pop()
        if b - a < 2 * FPS:
            continue
        best, bi = 0.0, None
        for i in range(a + win + 4, b - win - 4):
            x = float(np.abs(hs[i - win:i].mean(0) - hs[i:i + win].mean(0)).sum())
            if x > best:
                best, bi = x, i
        if bi is not None and best > soft:
            out.append((bi, 'soft'))
            todo += [(a, bi), (bi, b)]
    return sorted(out), d


def kmeans(px, k=3, it=12, seed=0):
    r = np.random.default_rng(seed)
    c = px[r.choice(len(px), k, replace=False)].astype(np.float32)
    for _ in range(it):
        lab = ((px[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        for j in range(k):
            if (lab == j).any():
                c[j] = px[lab == j].mean(0)
    w = np.bincount(lab, minlength=k) / len(px)
    o = np.argsort(-w)
    return c[o], w[o]


def hexc(c):
    return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)


def arrow(dx, dy):
    if math.hypot(dx, dy) < 1e-6:
        return '·'
    a = math.degrees(math.atan2(dy, dx)) % 360        # screen: 0 = right, 90 = down
    return '→↘↓↙←↖↑↗'[int(((a + 22.5) % 360) // 45)]


def motion(F, i0, i1, fps=FPS, step=2):
    """(camera vector, object vector, zoom) over frames i0..i1, in 1080p px per second. Used by scan per shot and by
    the `motion` command for a hand-picked window (a break inside a long shot)."""
    G = [luma(f) for f in F[i0:i1]]
    cam, obj, zoom = [], [], []
    for i in range(0, len(G) - step, step):
        v, ok = flow(G[i], G[i + step])
        if ok.sum() < 6:
            continue
        vv = v[ok]
        med = np.median(vv, 0)
        cam.append(med)
        res = vv - med
        mag = np.hypot(res[:, 0], res[:, 1])
        q = mag >= max(1.0, np.percentile(mag, 75))
        if q.sum() >= 3:
            obj.append(res[q].mean(0))
        by, bx = v.shape[:2]
        yy, xx = np.mgrid[0:by, 0:bx]
        rx, ry = (xx - (bx - 1) / 2)[ok], (yy - (by - 1) / 2)[ok]
        rr = rx * rx + ry * ry
        if rr.sum() > 0:
            zoom.append(float(((vv[:, 0] - med[0]) * rx + (vv[:, 1] - med[1]) * ry).sum() / rr.sum()))
    k = (1920 / W) * fps / step
    cm = np.mean(cam, 0) * k if cam else np.zeros(2)
    om = np.mean(obj, 0) * k if obj else np.zeros(2)
    zm = float(np.mean(zoom)) * fps / step if zoom else 0.0
    return cm, om, zm


def shot_features(F, i0, i1, fps):
    G = [luma(f) for f in F[i0:i1]]
    pick = np.linspace(i0, i1 - 1, min(8, i1 - i0)).astype(int)
    px = np.concatenate([F[i].reshape(-1, 3)[::3] for i in pick]).astype(np.float32)
    cols, wts = kmeans(px, 3)
    y0, y1 = int(H * BAND[0]), int(H * BAND[1])
    band = np.stack([G[i - i0][y0:y1] for i in pick])
    bl = float(band.mean())
    b75 = float(np.percentile(band, 75))
    fr = [frag(g) for g in G]
    ed = [e for e, _ in fr]
    pt = [p for _, p in fr]
    cm, om, zm = motion(F, i0, i1, fps)
    return dict(colors=[hexc(c) for c in cols], weights=[round(float(w), 2) for w in wts],
                band_luma=round(bl, 3), band_p75=round(b75, 3), bright=bool(bl > 0.5 or b75 > 0.68),
                edges=round(float(np.mean(ed)), 4), edges_rise=round(float(max(ed) - ed[0]), 4),
                sparks=round(float(np.mean(pt)), 1), sparks_max=int(max(pt)),
                spark_peak=round(float(i0 + int(np.argmax(pt))) / fps, 2),
                cam=[round(float(cm[0])), round(float(cm[1]))], cam_dir=arrow(*cm) if math.hypot(*cm) > 40 else '·',
                obj=[round(float(om[0])), round(float(om[1]))], obj_dir=arrow(*om) if math.hypot(*om) > 60 else '·',
                zoom=round(zm, 3), zoom_kind='推' if zm > 0.08 else '拉' if zm < -0.08 else '')


def line_spans(proj):
    """[(line, first sung s, last sung e)] from timing.json."""
    T = json.load(open(os.path.join(proj, 'timing.json')))
    sp = {}
    for u in T:
        a, b = sp.get(u['line'], (1e9, -1e9))
        sp[u['line']] = (min(a, u['s']), max(b, u['e']))
    return [(k, round(a, 2), round(b, 2)) for k, (a, b) in sorted(sp.items())]


def lines_over(spans, t0, t1):
    return [k for k, a, b in spans if a < t1 and b > t0]


def cached(proj, video, fps=FPS):
    cache = os.path.join(proj, '.mvframes.npy')       # decoded once (~350 MB for 5 min); delete it after the analysis
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(os.path.realpath(video)):
        return np.load(cache)
    F = frames(video, fps)
    np.save(cache, F)
    return F


def scan(proj, video=None, fps=FPS):
    video = video or os.path.join(proj, 'base.mp4')
    F = cached(proj, video, fps)
    cs, d = cuts(F)
    spans = line_spans(proj)
    old = load(proj, quiet=True) or {}
    keep = {round(s['t0'], 1): s for s in old.get('shots', [])}
    shots = []
    for j, (i0, kind) in enumerate(cs):
        i1 = cs[j + 1][0] if j + 1 < len(cs) else len(F)
        t0, t1 = round(i0 / fps, 3), round(i1 / fps, 3)
        s = dict(i=j, t0=t0, t1=t1, lines=lines_over(spans, t0, t1), cut=kind)
        s.update(shot_features(F, i0, i1, fps))
        o = keep.get(round(t0, 1))
        for k in ('what', 'thing', 'break'):
            if o and o.get(k):
                s[k] = o[k]
        shots.append(s)
    out = dict(source=os.path.basename(video), fps=fps, size=[W, H], band=BAND, shots=shots,
               breaks=old.get('breaks', []), notes=old.get('notes', ''))
    save(proj, out)
    return out


# ---------------------------------------------------------------- read / look up (kfx_build, verbs)

def path(proj):
    return os.path.join(proj, 'mv_shots.json')


def load(proj, quiet=False):
    p = path(proj)
    if not os.path.exists(p):
        if quiet:
            return None
        raise FileNotFoundError(p + ' (先跑 kfx_mv.py scan)')
    return json.load(open(p, encoding='utf-8'))


def save(proj, d):
    with open(path(proj), 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)


def shot_at(mv, t):
    for s in mv['shots']:
        if s['t0'] <= t < s['t1']:
            return s
    return mv['shots'][-1]


def cuts_in(mv, t0, t1):
    return [s['t0'] for s in mv['shots'] if t0 < s['t0'] < t1]


def break_near(mv, t0, t1):
    """the hand-annotated break (breaks[]) that is happening in [t0, t1], the one whose onset is closest to t0."""
    bs = [b for b in mv.get('breaks', []) if b['t0'] < t1 and b.get('t1', b['t0'] + 1) > t0]
    return min(bs, key=lambda b: abs(b['t0'] - t0)) if bs else None


# ---------------------------------------------------------------- sheets + table

def sheet(proj, outdir, per=3, video=None, cols=6, tw=320):
    from PIL import Image, ImageDraw, ImageFont
    mv = load(proj)
    video = video or os.path.join(proj, 'base.mp4')
    os.makedirs(outdir, exist_ok=True)
    th = tw * 9 // 16
    try:
        font = ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', 15)
    except Exception:
        font = ImageFont.load_default()
    tiles = []
    for s in mv['shots']:
        n = per if s['t1'] - s['t0'] > 0.6 else 1
        for k in range(n):
            t = s['t0'] + (s['t1'] - s['t0']) * (k + 0.5) / n
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf',
                                  f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            if len(raw) < tw * th * 3:
                continue
            im = Image.frombytes('RGB', (tw, th), raw[:tw * th * 3])
            dr = ImageDraw.Draw(im)
            lab = f"#{s['i']} {t:.1f}s L{','.join(map(str, s['lines']))} {s['obj_dir']}{s['cam_dir']}{s['zoom_kind']} sp{s['sparks']:.0f}"
            dr.rectangle((0, 0, tw, 20), fill=(0, 0, 0))
            dr.text((4, 1), lab, fill=(255, 255, 0), font=font)
            tiles.append(im)
    rows = 5
    page = cols * rows
    names = []
    for p in range(0, len(tiles), page):
        T = tiles[p:p + page]
        S = Image.new('RGB', (cols * tw, ((len(T) + cols - 1) // cols) * th), (20, 20, 20))
        for j, im in enumerate(T):
            S.paste(im, ((j % cols) * tw, (j // cols) * th))
        nm = os.path.join(outdir, f'mv_sheet_{p // page:02d}.jpg')
        S.save(nm, quality=82)
        names.append(nm)
    return names


def table(proj):
    mv = load(proj)
    L = ['# MV 画面分析 (kfx_mv.py; 机器量: 切点 主色 歌词带亮度 运动 碎感; 人眼标: 内容 碎裂事件)', '',
         f"底片 {mv['source']}, {len(mv['shots'])} 个镜头. 运动: 镜=镜头摇移方向, 物=画面里运动最快的东西 (去掉镜头运动后) 的方向, "
         "推/拉=缩放. 底=歌词带 (画面下 68%-98%) 亮/暗. 碎感 sp=每帧亮碎点数.", '']
    if mv.get('breaks'):
        L += ['## 破碎 / 结晶 / 爆散事件 (人眼标注)', '', '| 事件 时间 | 驱动哪句 | 形态 | 从哪到哪 | 方向 | 速度 | 说明 |', '|---|---|---|---|---|---|---|']
        for b in mv['breaks']:
            ln = ' '.join([f'离场 L{x:02d}' for x in b.get('exit', ())] + [f'一震 L{x:02d}' for x in b.get('hit', ())])
            L.append(f"| {b['id']} {b['t0']:.2f}-{b.get('t1', b['t0']):.2f} | {ln} | {b.get('form', '')} | {b.get('path', '')} | "
                     f"{b.get('dir', '')} | {b.get('speed', '')} | {b.get('note', '')} |")
        L.append('')
    L += ['## 镜头表', '', '(时间前的 ~ = 溶镜/闪白切入, 不是硬切)', '', '| # | 时间 | 行 | 主色 | 底 | 镜 | 物 | 推拉 | 碎感 | 画面 |', '|---|---|---|---|---|---|---|---|---|---|']
    for s in mv['shots']:
        L.append(f"| {s['i']} | {'~' if s['cut'] == 'soft' else ''}{s['t0']:.2f}-{s['t1']:.2f} | {','.join('L%02d' % x for x in s['lines'])} | "
                 f"{' '.join(s['colors'])} | {'亮' if s['bright'] else '暗'} {s['band_luma']:.2f} | {s['cam_dir']} | {s['obj_dir']} | "
                 f"{s['zoom_kind']} | {s['sparks']:.0f} | {s.get('what', '')}{(' **' + s['break'] + '**') if s.get('break') else ''} |")
    if mv.get('notes'):
        L += ['', '## 走向', '', mv['notes']]
    open(os.path.join(proj, 'mv_analysis.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(2)
    if a[0] == 'scan':
        v = a[a.index('--video') + 1] if '--video' in a else None
        d = scan(a[1], v)
        print(len(d['shots']), 'shots')
    elif a[0] == 'sheet':
        per = int(a[a.index('--per') + 1]) if '--per' in a else 3
        print('\n'.join(sheet(a[1], a[2], per)))
    elif a[0] == 'motion':                      # motion <工程> t0 t1: which way things move in a hand-picked window
        F = cached(a[1], os.path.join(a[1], 'base.mp4'))
        cm, om, zm = motion(F, int(float(a[2]) * FPS), int(float(a[3]) * FPS))
        print(f'镜 {arrow(*cm)} {cm.round()}  物 {arrow(*om)} {om.round()}  缩放 {zm:+.3f}')
    elif a[0] == 'table':
        table(a[1])
        print(os.path.join(a[1], 'mv_analysis.md'))
