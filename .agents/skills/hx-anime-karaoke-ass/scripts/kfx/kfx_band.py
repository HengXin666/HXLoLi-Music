"""kfx band (rule 62): every drawing must stay inside the lower subtitle band, its top edge at y >= TOP (1080p).

  python3 kfx_band.py <ass>... [--top 770]     exit 1 when any drawing event reaches above the band

Top edge of a drawing event = its \\pos or \\move y (the higher of the two) + the drawing's lowest y scaled by \\fscy and
the \\pN precision, minus \\blur. Only \\an7 drawings are measured (origin at \\pos); other alignments are counted as skipped.
Results are grouped by the event Name so a builder sees which line module overshoots.
"""
import argparse, re, sys

TOP = 770
POS = re.compile(r'\\(?:pos|move)\((-?[\d.]+),(-?[\d.]+)(?:,(-?[\d.]+),(-?[\d.]+))?')
DRAW = re.compile(r'\\p([1-9])\}')


def event_top(text):
    """top edge of one drawing event, or None when it is not a measurable \\an7 drawing."""
    m = DRAW.search(text)
    if not m:
        return None
    tags, path = text[:m.end()], text[m.end():]
    if '\\an7' not in tags:
        return 'skip'
    pos = POS.search(tags)
    ys = [int(float(v)) for v in re.findall(r'-?[\d.]+', path)[1::2]]
    if not pos or not ys:
        return None
    y = float(pos.group(2)) if pos.group(4) is None else min(float(pos.group(2)), float(pos.group(4)))
    sy = re.search(r'\\fscy([\d.]+)', tags)
    blur = re.search(r'\\blur([\d.]+)', tags)
    scale = (float(sy.group(1)) / 100 if sy else 1.0) / 2 ** (int(m.group(1)) - 1)
    return y + min(ys) * scale - (float(blur.group(1)) if blur else 0.0)


# Agent Notes: 特效只画在下方字幕带, 每个绘图事件上沿不高于带顶 (规则 62)
# .agents/notes/implemented/feature/2026-12-13-kfx-band-gate.md
def audit(path, top=TOP):
    """{name: (events above the band, highest top)} and the number of skipped non-an7 drawings."""
    over, skipped = {}, 0
    for raw in open(path, encoding='utf-8-sig'):
        if not raw.startswith('Dialogue:'):
            continue
        f = raw.rstrip('\n').split(',', 9)
        t = event_top(f[9])
        if t == 'skip':
            skipped += 1
        elif t is not None and t < top:
            n, worst = over.get(f[4], (0, t))
            over[f[4]] = (n + 1, min(worst, t))
    return over, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--top', type=float, default=TOP)
    a = ap.parse_args()
    fail = 0
    for p in a.paths:
        over, skipped = audit(p, a.top)
        for name, (n, worst) in sorted(over.items()):
            print(f'{name or "-":<10} {n:6d} drawing events above y={a.top:.0f} (highest top {worst:.0f})')
        print(f'{p}: {sum(n for n, _ in over.values())} events above the band, {skipped} non-an7 drawings skipped'
              + (' -> FAIL' if over else ' -> PASS'))
        fail |= bool(over)
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
