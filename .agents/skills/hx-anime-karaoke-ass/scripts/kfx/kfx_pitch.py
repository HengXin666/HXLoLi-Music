"""kfx pitch: the sung pitch of every mora, for verbs that draw the melody (晶棱). (song-agnostic)

    hx-karaoke kfx/kfx_pitch.py <工程>            # writes <工程>/pitch.json, prints the lines it covered

Why a file and not a step inside the build: YIN over a whole song takes a while in pure numpy, and the build runs on every
save in the station; the melody does not change when the design does. The build reads pitch.json into P['pitch'] when it
exists (a song without it renders exactly as before, so the golden sample does not move).

Source: the separated vocal (stems/vocals16k.wav, else stems/vocals.wav) - the mix has the band's notes in it. Each mora gets
the median semitone (above A1 = 55 Hz) of its confident frames in the middle 70 % of the note (the consonant and the glide
into the next note are left out); null when fewer than 3 frames are voiced. Octave slips (a frame 12 st away from the
mora's median) are folded back before the median.
"""
import json, os, sys
import numpy as np
from voices import read_wav, yin_track, to_semi


def mora_pitch(a, sr, s, e, pad=0.15):
    i0, i1 = max(0, int((s - pad) * sr)), min(len(a), int((e + pad) * sr))
    if i1 - i0 < 1200:
        return None
    f0, conf, fps = yin_track(a[i0:i1], sr, hop=160, win=1024, fmin=110.0, fmax=1100.0)
    t = (i0 / sr) + np.arange(len(f0)) / fps + 1024 / sr / 2
    d = e - s
    m = (t >= s + 0.15 * d) & (t <= e - 0.15 * d) & (conf > 0.55) & np.isfinite(f0)
    if m.sum() < 3:
        return None
    st = to_semi(f0[m])
    med = float(np.median(st))
    st = np.where(st - med > 8, st - 12, np.where(med - st > 8, st + 12, st))
    return round(float(np.median(st)), 2)


def main(proj):
    tm = json.load(open(os.path.join(proj, 'timing.json'), encoding='utf-8'))
    src = next(p for p in (os.path.join(proj, 'stems', n) for n in ('vocals16k.wav', 'vocals.wav')) if os.path.exists(p))
    a, sr = read_wav(src, 16000)
    out = []
    for m in tm:
        s, e = m.get('s'), m.get('e')
        out.append([s, e, None if s is None or e is None else mora_pitch(a, sr, s, e)])
    json.dump(dict(source=os.path.basename(src), unit='semitones above 55 Hz', moras=out),
              open(os.path.join(proj, 'pitch.json'), 'w'), ensure_ascii=False)
    got = sum(1 for x in out if x[2] is not None)
    print(f'pitch.json: {got}/{len(out)} moras voiced ({src})')


if __name__ == '__main__':
    main(sys.argv[1])
