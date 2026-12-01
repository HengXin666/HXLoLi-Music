"""kfx_residue.py (坑 45). python3 kfx_residue.py <out.kfx.ass> [--manifest m.json] [--json f] [--px 40] [--fonts DIR]
Residue = something of a line still on screen after that line is over. Every line is rendered alone (only its own events:
Name ly:Lnn / fx:Lnn) on black with the same libass the shots use, and its lit pixels are counted
  STUCK   in (t_end + 0.05 .. t_end + 1.0]   t_end = the line's own end in the manifest (the generator's idea of 'gone')
  OVERLAP in (next.t_in + 0.2 .. next.t_in + 1.0]   the next line is already readable there, nothing old may stand
Lit = luma > 24 inside the frame; a line is flagged when a frame has more than --px lit pixels (a glyph is ~1500) that
are not on their way out: a halo / motes / shards whose light is >= 10 % less 0.3 s later are an exit in progress, not
residue (except in OVERLAP over 1500 px: a whole glyph standing beside the new line is residue however it fades).
Each flag names the time, the pixel count, the bbox, and which of the line's glyphs the bbox sits on (from the manifest
chars), so the cause can be told: a whole glyph (孤字), small blobs off the glyphs (碎片/晶簇/光晕).
Why: 用户 2026-11-26 "前面的一些句子, 尾部部分又会有一些残留" - v8c 只留尾字等唱完, 孤字挂在新句旁边像残留;
every exit change must be followed by this probe (0 flags) besides kfx_tailprobe (no glyph leaves unsung).
  PRESS   (离场时机 换句滚动, 坑 47) instead of OVERLAP for a line that steps up: from next.t_in + 0.2 to its own end, its lit
          pixels lying on the next line's lit pixels (grown 4 px) - the stepped-up line pressing on the new rubies / glyphs."""
import sys, os, re, json, subprocess, tempfile
import numpy as np

W, H = 1920, 1080


def parse(path):
    head, ev = [], {}
    with open(path, encoding='utf-8-sig') as f:
        for ln in f:
            if ln.startswith('Dialogue:'):
                p = ln.split(',', 9)
                m = re.search(r'L(\d+)$', p[4])
                if m:
                    ev.setdefault(int(m.group(1)), []).append(ln)
            elif not ln.startswith('Comment:'):
                head.append(ln)
    return ''.join(head), ev


def tsec(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def render(head, evs, times, tmp):
    """lit-pixel masks of these events at these times (one ffmpeg per call, frames 0.05 s apart)."""
    p = os.path.join(tmp, 'one.ass')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(head)
        f.writelines(evs)
    t0, t1 = times[0], times[-1]
    fps = 20
    n = int(round((t1 - t0) * fps)) + 1
    cmd = ['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=black:s={W}x{H}:r={fps}:d={n / fps + 0.01}',
           '-vf', f'setpts=PTS+{t0}/TB,ass={p}' + (f':fontsdir={FONTS}' if FONTS else '') + ',format=gray',
           '-frames:v', str(n), '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
    out = {}
    for t in times:
        k = int(round((t - t0) * fps))
        if k < len(fr):
            out[round(t, 2)] = fr[k]
    return out


def _grow(m, r):
    """binary dilation by r px (square), numpy only."""
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx or dy:
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def main():
    global FONTS
    a = sys.argv[1:]
    opt = {}
    for k in ('--manifest', '--json', '--px', '--fonts'):
        if k in a:
            i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    ass = a[0]
    FONTS = opt.get('--fonts') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts')
    px = int(opt.get('--px', 40))
    man = opt.get('--manifest') or re.sub(r'\.ass$', '.manifest.json', ass)
    units = {int(u['name'][1:]): u for u in json.load(open(man))['units']}
    head, ev = parse(ass)
    flags = []
    with tempfile.TemporaryDirectory() as tmp:
        for li in sorted(ev):
            u = units.get(li)
            if not u:
                continue
            t_end = u['t'][1]
            nx = units.get(li + 1)
            win = [('STUCK', t_end + 0.05, t_end + 1.0)]
            sc = (u.get('params') or {}).get('scroll')
            if nx and sc:
                # 换句滚动 (坑 47): the old line is meant to stand (stepped up, paler) until it is sung; what may not
                # happen is any of it lying on the new line's ink: PRESS = old lit pixels on the new line's lit pixels
                # (grown by 4 px) from the new line's entrance + 0.2 s to the old line's end
                win.append(('PRESS', nx['t'][0] + 0.2, max(nx['t'][0] + 0.25, t_end)))
            elif nx:
                win.append(('OVERLAP', nx['t'][0] + 0.2, nx['t'][0] + 1.0))
            last = max(tsec(e.split(',', 9)[2]) for e in ev[li])
            for kind, w0, w1 in win:
                if last <= w0:
                    continue
                ts_ = [round(w0 + 0.05 * k, 2) for k in range(int((w1 - w0) / 0.05) + 1)]
                live = [e for e in ev[li] if tsec(e.split(',', 9)[2]) > w0 and tsec(e.split(',', 9)[1]) < w1]
                if not live:
                    continue
                lumas = render(head, live, ts_ + [round(ts_[-1] + 0.05 * k, 2) for k in range(1, 7)], tmp)
                keys = sorted(lumas)
                if kind == 'PRESS':
                    nl = [e for e in ev.get(li + 1, []) if ',ly:' in e and tsec(e.split(',', 9)[2]) > w0 and tsec(e.split(',', 9)[1]) < w1]
                    nm = render(head, nl, ts_, tmp) if nl else {}
                    for t in ts_:
                        if round(t, 2) not in nm:
                            continue
                        grow = _grow(nm[round(t, 2)] > 24, 4)
                        m = (lumas[round(t, 2)] > 24) & grow
                        c = int(m.sum())
                        if c > px:
                            ys, xs = np.nonzero(m)
                            flags.append(dict(L=li, kind=kind, t=t, px=c, bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                                              glyphs='', sung_end=round(max(c_[2] for c_ in u['chars']), 2), t_end=t_end))
                            break
                    continue
                for t in ts_:
                    m = lumas[round(t, 2)] > 24
                    c = int(m.sum())
                    if c <= px:
                        continue
                    # still leaving (fades / flies away: the light 0.3 s later is >= 10 % less) is an exit, not residue -
                    # unless, in OVERLAP, a whole glyph's worth is still standing beside the new line
                    later = lumas[min(keys, key=lambda k: abs(k - (t + 0.3)))]
                    s0, s1 = float(lumas[round(t, 2)].astype(np.float64).sum()), float(later.astype(np.float64).sum())
                    if s1 < 0.9 * s0 and not (kind == 'OVERLAP' and c > 1500):
                        continue
                    ys, xs = np.nonzero(m)
                    bb = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
                    on_g = [ch for ch, ca, cb, cx, cw in u['chars'] if ((xs >= cx) & (xs < cx + cw)).mean() > 0.15]
                    flags.append(dict(L=li, kind=kind, t=t, px=c, bbox=bb, glyphs=''.join(on_g),
                                      sung_end=round(max(c_[2] for c_ in u['chars']), 2), t_end=t_end))
                    break                   # first offending frame per window is enough
    print(f'RESIDUE {len(flags)} (lines with something left after they are over)')
    for f in flags:
        print(f"  L{f['L']:02d} {f['kind']:7s} @{f['t']:.2f} {f['px']:6d}px bbox{f['bbox']} on[{f['glyphs']}] "
              f"sung_end {f['sung_end']:.2f} t_end {f['t_end']:.2f}")
    if opt.get('--json'):
        json.dump(flags, open(opt['--json'], 'w'), ensure_ascii=False, indent=1)
    return 1 if flags else 0


FONTS = None
if __name__ == '__main__':
    sys.exit(main())
