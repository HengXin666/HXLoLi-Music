"""kfx_keyprobe.py (坑 43). Run from scripts/kfx: python3 kfx_keyprobe.py <proj> [build args]: build with kfx_core.Track patched; list Tracks whose authored key times go backwards
(the verb's hold-until-exit key is earlier than its act key), with line, glyph, verb, and whether the held pose shows
before the act (severe: a key earlier than the first one)."""
import sys, runpy, inspect, collections
sys.path.insert(0, '.')
import kfx_core
rows = []
_init = kfx_core.Track.__init__
def init(self, keys):
    keys = list(keys)
    ts = [k[0] for k in keys]
    if any(b < a - 1e-6 for a, b in zip(ts, ts[1:])):
        li, ch, vb = '?', '?', '?'
        for f in inspect.stack()[1:8]:
            lo = f.frame.f_locals
            if vb == '?' and f.function.startswith('V_'):
                vb = f.function
            if 'g' in lo and ch == '?' and hasattr(lo['g'], 'ch'):
                ch = lo['g'].ch
            if 'c' in lo and hasattr(lo['c'], 'line') and li == '?':
                li = lo['c'].line.idx
        sev = min(ts[1:]) < ts[0] - 1e-6 and any(abs(x) > 1e-6 for k in keys for x in k[1].values())
        rows.append((li, ch, vb, round(ts[0], 2), round(min(ts[1:]), 2), sev))
    _init(self, keys)
kfx_core.Track.__init__ = init
sys.argv = ['kfx_build.py'] + sys.argv[1:]
try:
    runpy.run_path('kfx_build.py', run_name='__main__')
finally:
    print('TOTAL', len(rows), 'severe', sum(r[5] for r in rows))
    by = collections.defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    for li in sorted(by, key=lambda x: (str(type(x)), x)):
        print(f'L{li:02d}' if isinstance(li, int) else li, ' '.join(f"{r[1]}:{r[2][2:]}@{r[3]}->{r[4]}{'!' if r[5] else ''}" for r in by[li]))
