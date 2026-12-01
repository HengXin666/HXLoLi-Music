"""kfx audit: measure the music layers before design, and the finished ASS against them after (shared/motion-judgment.md).

  python3 kfx_audit.py curve <proj> [--win 5]        density curve from the accompaniment: per window the >4 kHz energy
                                                    (dB) and total RMS (dB), with a 疏 / 中 / 密 hint by tertile of the
                                                    high band; writes <proj>/density.json and prints a table
  python3 kfx_audit.py motion <proj> [--ass F]      per window the number of effect events alive and the drawing
                                                    commands started in out.kfx.ass; prints the correlation of that
                                                    with the high-band curve (motion-design-judgment: 21/23 works
                                                    positive, median +0.47) and with RMS, plus the emptiest windows

Accompaniment: <proj>/stems/inst.wav, no_vocals.wav or accompaniment.wav (demucs); falls back to song.m4a / song.flac.
This only measures. It never edits design.md. Numbers are a check of the plan, not a pass mark.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

SR = 22050


def audio_path(proj):
    for n in ('stems/inst.wav', 'stems/no_vocals.wav', 'stems/accompaniment.wav', 'stems/other.wav', 'song.m4a', 'song.flac', 'song.wav'):
        p = os.path.join(proj, n)
        if os.path.exists(p):
            return p
    sys.exit(f'no audio in {proj} (stems/no_vocals.wav or song.*)')


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, np.float32)


def curve(proj, win):
    path = audio_path(proj)
    x = load(path)
    n = int(SR * win)
    rows = []
    freqs = np.fft.rfftfreq(4096, 1 / SR)
    hi = freqs >= 4000
    for k in range(0, len(x) // n):
        seg = x[k * n:(k + 1) * n]
        rms = float(np.sqrt(np.mean(seg ** 2)) + 1e-9)
        frames = seg[:len(seg) // 4096 * 4096].reshape(-1, 4096) * np.hanning(4096)
        spec = np.abs(np.fft.rfft(frames, axis=1)) ** 2
        hie = float(spec[:, hi].sum() / max(1, spec.sum()) * rms ** 2 + 1e-12)
        rows.append(dict(t0=k * win, t1=(k + 1) * win, rms_db=20 * np.log10(rms), high_db=10 * np.log10(hie)))
    h = np.array([r['high_db'] for r in rows])
    lo, up = np.percentile(h, [33.3, 66.7])
    for r in rows:
        r['hint'] = '疏' if r['high_db'] < lo else ('密' if r['high_db'] > up else '中')
    json.dump(dict(source=os.path.relpath(path, proj), win=win, rows=rows), open(os.path.join(proj, 'density.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(f'source {path}, window {win} s')
    print('  t0-t1     rms_dB  high_dB  hint')
    for r in rows:
        print(f"{r['t0']:5.0f}-{r['t1']:<5.0f} {r['rms_db']:7.1f} {r['high_db']:8.1f}  {r['hint']}")
    return rows


def ts(s):
    h, m, x = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(x)


def motion(proj, ass, win):
    dj = os.path.join(proj, 'density.json')
    rows = json.load(open(dj))['rows'] if os.path.exists(dj) else curve(proj, win)
    win = rows[0]['t1'] - rows[0]['t0']
    alive = np.zeros(len(rows))
    starts = np.zeros(len(rows))
    for l in open(ass, encoding='utf-8-sig'):
        if not l.startswith('Dialogue:'):
            continue
        f = l.split(',', 9)
        if not f[4].startswith('fx'):
            continue
        a, b = ts(f[1]), ts(f[2])
        k0, k1 = int(a // win), int(b // win)
        for k in range(max(0, k0), min(len(rows) - 1, k1) + 1):
            alive[k] += min(b, (k + 1) * win) - max(a, k * win)
        if 0 <= k0 < len(rows):
            starts[k0] += 1
    hi = np.array([r['high_db'] for r in rows])
    rm = np.array([r['rms_db'] for r in rows])
    use = alive > 0
    def cor(u, v):
        if use.sum() < 3 or np.std(u[use]) == 0 or np.std(v[use]) == 0:
            return float('nan')
        return float(np.corrcoef(u[use], v[use])[0, 1])
    print(f'{ass}: fx events per {win:.0f} s window')
    print('  t0-t1    high_dB  hint  fx_starts  fx_alive_s')
    for r, s, al in zip(rows, starts, alive):
        print(f"{r['t0']:5.0f}-{r['t1']:<5.0f} {r['high_db']:7.1f}  {r['hint']}   {int(s):8d}  {al:10.0f}")
    print(f'corr(fx_starts, high) = {cor(starts, hi):+.2f}   corr(fx_starts, rms) = {cor(starts, rm):+.2f}')
    order = np.argsort(starts + (~use) * 1e9)[:3]
    print('emptiest windows with lyrics:', ', '.join(f"{rows[k]['t0']:.0f}-{rows[k]['t1']:.0f}s" for k in order))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['curve', 'motion'])
    ap.add_argument('proj')
    ap.add_argument('--win', type=float, default=5)
    ap.add_argument('--ass')
    a = ap.parse_args()
    if a.cmd == 'curve':
        curve(a.proj, a.win)
    else:
        motion(a.proj, a.ass or os.path.join(a.proj, 'out.kfx.ass'), a.win)


if __name__ == '__main__':
    main()
