"""kfx_tailprobe.py (坑 44). Run from scripts/kfx: python3 kfx_tailprobe.py <proj> [--out /tmp/x.ass] [--margin 0.1] [--json f]
Builds the song and lists every glyph that leaves before it is sung: its exit starts (t_out) earlier than the end of its
karaoke wipe (b) + margin, or a verb has faded it out by then. Also lists hand-over collisions: a glyph of the next
line visible on the spot of an old glyph that is still standing (old t_in..t_out vs new t_in..t_end, x overlapping).
And (v9) lists the lines that are complete on screen less than 0.4 s before their first note (LEAD).
换句滚动 (坑 47): the step's own dimming is not a verb fading the glyph, and a stepped-up old line is checked against the
new line by kfx_residue PRESS (pixels), here only up to the step."""
import sys, runpy, json
sys.path.insert(0, '.')
import kfx_glyph, kfx_core
margin, jout, lead_min = 0.1, None, 0.4
args = sys.argv[1:]
if '--margin' in args:
    i = args.index('--margin'); margin = float(args[i + 1]); del args[i:i + 2]
if '--json' in args:
    i = args.index('--json'); jout = args[i + 1]; del args[i:i + 2]
seen = {}
_rg = kfx_glyph.render_glyph
def rg(g, L, *a, **k):
    seen.setdefault(L.idx, (L, []))[1].append(g)
    return _rg(g, L, *a, **k)
kfx_glyph.render_glyph = rg
sys.argv = ['kfx_build.py'] + args
runpy.run_path('kfx_build.py', run_name='__main__')
early, clash = [], []
for li in sorted(seen):
    L, gl = seen[li]
    for g in gl:
        if g.kind == 'space':
            continue
        tv = min(g.t_out, g.b + margin)
        own = [tr for tr in g.tracks if getattr(tr, 'kind', '') != 'scroll']     # 换句滚动 dims on purpose (坑 47)
        am = kfx_core.total(own, tv).get('am', 0) if own else 0
        if g.t_out < g.b + margin - 1e-6 or am <= -0.5:
            early.append(dict(L=li, ch=g.ch, a=round(g.a, 2), b=round(g.b, 2), t_out=round(g.t_out, 2),
                              short=round(g.b + margin - g.t_out, 2), faded=am <= -0.5))
    if li + 1 in seen:
        for g in seen[li][1]:
            for h in seen[li + 1][1]:
                if g.kind == 'space' or h.kind == 'space' or abs(g.x - h.x) >= (g.w + h.w) / 2:
                    continue
                sc = getattr(L, 'scroll', None)      # 换句滚动: from the step on the old line is out of the way;
                lim = sc['t'] if sc else 1e9          # whether its pixels still touch the new ink is kfx_residue PRESS
                ov = min(g.t_out, h.t_end, lim) - max(g.t_in, h.t_in)
                if ov > 0.02:
                    clash.append(dict(L=li, old=g.ch, new=h.ch, t=round(max(g.t_in, h.t_in), 2), dur=round(ov, 2)))
print(f'EARLY {len(early)} glyphs in {len(set(r["L"] for r in early))} lines (exit < sung end + {margin} s)')
for r in early:
    print(f"  L{r['L']:02d} {r['ch']} sung {r['a']:.2f}-{r['b']:.2f} out {r['t_out']:.2f} short {r['short']:.2f}{' FADED' if r['faded'] else ''}")
print(f'CLASH {len(clash)} (new glyph shows on an old glyph still standing)')
for r in clash:
    print(f"  L{r['L']:02d}->{r['L']+1:02d} {r['old']}/{r['new']} @{r['t']:.2f} {r['dur']:.2f}s")
# v9 (坑 45): the price of a whole-line hand-over - how long each line stands complete before its first note
lead = []
for li in sorted(seen):
    gl = [g for g in seen[li][1] if g.kind != 'space']
    if li == min(seen) or not gl:
        continue
    fa = min(g.a for g in gl)
    lead.append(dict(L=li, lead=round(fa - max(g.t_in for g in gl), 2)))
short = [r for r in lead if r['lead'] < lead_min]
print(f'LEAD<{lead_min} {len(short)} lines (whole line on screen less than {lead_min} s before its first note)')
for r in short:
    print(f"  L{r['L']:02d} lead {r['lead']:+.2f}")
if jout:
    json.dump(dict(early=early, clash=clash, lead=lead), open(jout, 'w'), ensure_ascii=False, indent=1)
