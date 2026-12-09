import re
"""kfx build: python3 kfx_build.py <project dir> [--design design.md] [--out out.kfx.ass] [--fonts DIR]
Reads lyrics.txt + timing.json + the design; writes the ASS. Refuses to render a design that fails validation (exit 2).
The only generator of this skill. Golden: examples/mushoku_ed1/kfx must rebuild byte-identical (kfx_test.py)."""
import argparse, os, random, sys
SKILL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kfx_core import hexrgb, bgr, mix, WHITE, BLACK, ev, dump, ts
from kfx_glyph import render_glyph
import kfx_song as S
import kfx_design as D
import kfx_motif as M
from kfx_verbs import VERBS, Ctx, exit_line
import kfx_shatter as SH
import kfx_mvlink as MVL
import kfx_scroll as KS
import kfx_bracket as KB

HEADER = """[Script Info]
Title: {title}
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: JP,{jpf},{jp},&H00FFFFFF,&H000000FF,&H00000000,&H00000000,{jpb},0,0,0,100,100,0,0,1,2,0,5,0,0,0,1
Style: RB,{jpf},{rb},&H00FFFFFF,&H000000FF,&H00000000,&H00000000,{jpb},0,0,0,100,100,0,0,1,1.5,0,5,0,0,0,1
Style: CN,{cnf},{cn},&H00FFFFFF,&H000000FF,&H00000000,&H00000000,{cnb},0,0,0,100,100,1,0,1,2,0,5,0,0,0,1
Style: LAT,{latf},{lat},&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,{lati},0,0,100,100,0,0,1,2,0,5,0,0,0,1
Style: FX,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def globals_from(d):
    G = {}
    g = d['globals']
    if g.get('拍'):
        b0, bt = g['拍'].split()[:2]
        G['beat0'], G['beat'] = float(b0), float(bt)
    for k, key in (('日文字体', 'jp_font'), ('中文字体', 'cn_font'), ('拉丁字体', 'lat_font')):
        if g.get(k):
            G[key] = g[k].split()[0]
    if g.get('皮肤'):
        G['skin'] = g['皮肤'].split()[0]
    for k, key in (('整行离场', 'flow_whole'), ('特效跟行', 'fx_clamp'), ('特效让位', 'fx_yield')):
        if g.get(k):
            G[key] = 1.0 if g[k].split()[0] in ('是', '1', 'on', 'yes') else 0.0
    if g.get('离场'):                      # 离场: 碎 = every line leaves by a random glyph shatter (kfx_shatter); off by default
        G['exit_all'] = g['离场'].split()[0].split('·')[0]
        G['exit_mv'] = g['离场'].split()[0] == '碎·画面'        # ... that follows the break in the picture (kfx_mvlink)
        G['exit_seed'] = int((g.get('离场种子') or '1').split()[0])
        G['exit_cap'] = int((g.get('离场碎片上限') or '44').split()[0])
    if g.get('画面'):                      # 画面: mv_shots.json = the lyrics answer the picture (kfx_mvlink); off by default
        G['mv'] = g['画面'].split()[0]
        G['mv_swing'] = float((g.get('画面色摆幅') or '35').split()[0])
        G['mv_lock'] = [x.upper() for x in re.findall(r'#[0-9A-Fa-f]{6}', g.get('画面色锁', ''))]
    import kfx_core                       # 关键帧: 截断 = a verb's held pose never shows before the verb acts (坑 43); off by default
    kfx_core.KEY_CUT = (g.get('关键帧') or '').split()[:1] == ['截断']
    w = (g.get('离场时机') or '').split()       # 离场时机: 等唱完 [余量 s] = no glyph leaves before it is sung (坑 44); off by default
    if w[:1] in (['等唱完'], ['整句等唱完'], ['整句提前走'], ['换句滚动']):  # 整句* = the line leaves whole (坑 45)
        G['tail_wait'] = float(w[1]) if len(w) > 1 and re.fullmatch(r'[0-9.]+', w[1]) else 0.15
        if w[0] != '等唱完':                # 换句滚动 = the old line steps up while it is still sung (坑 47)
            G['tail_whole'] = {'整句提前走': 2.0, '换句滚动': 3.0}.get(w[0], 1.0)
    if (g.get('交叠') or '').split()[1:2] == ['整行']:
        G['flow_line'] = 1.0
    if (g.get('变装排字') or '').split()[:1] == ['墨迹']:   # 变装 face changes re-set by ink: no overlap, same width (坑 46); off by default
        G['dress_fit'] = 1.0
    if (g.get('字体配色') or '').split()[:1] == ['模板']:   # 字体配色模板 (shared/text-legibility.md): CN edge from the palette
        G['legible'] = True
    for k, key in (('日文字号', 'jp_fs'), ('中文字号', 'cn_fs'), ('行高', 'y'), ('交叠', 'overlap'), ('幅度', 'amp'),
                   ('注音字号', 'rb_fs'), ('注音高度', 'rb_dy'), ('中文距离', 'cn_dy')):
        if g.get(k):
            G[key] = float(g[k].split()[0])
    return G


def cn_events(L, P):
    out = []
    acc = L.color
    dark = mix(acc, BLACK, 0.82)
    t_in, t_out, t_end = getattr(L, 'cn_t', (L.t_in + 0.12, L.t_out, L.t_end))   # flow sets cn_t: the CN lines swap, never overlap
    mvk = getattr(L, 'acc_keys', None)
    if mvk:                                      # 全局 画面: the CN edge starts in the colour of the shot it comes in on
        acc = MVL.at(mvk, t_in)[0]
        dark = mix(acc, BLACK, 0.82)
    if P.get('legible'):                         # 字体配色模板: white CN inside the line hue's dark edge (>= 7:1)
        import kfx_legible
        acc = kfx_legible.palette(acc)['edge']
        dark = mix(acc, BLACK, 0.5)
    if getattr(L, 'cn_shatter', None):           # 离场 碎: the CN line breaks with its JP line, gone when the next CN comes
        t_out, t_end = SH.cn_window(L, t_in, t_out, t_end)
    a, b = L.s, max(g.b for g in L.glyphs)
    x = P['cx']
    y = L.cn_y
    w = len(L.cn) * P['cn_fs'] * 0.75 + 20
    x0, x1 = x - w / 2, x + w / 2
    for lay, tags in ((1, f"\\bord4\\shad0\\1c{bgr(dark)}\\3c{bgr(dark)}\\1a&HFF&\\3a&H80&\\blur4"),
                      (2, f"\\bord1.6\\shad0\\1c&HE8E4E0&\\3c{bgr(mix(dark, BLACK, .4))}\\1a&H40&\\3a&H20&\\blur0.5"),
                      (3, f"\\bord1.8\\shad0\\1c&HFFFFFF&\\3c{bgr(acc)}\\blur0.6")):
        clip = ''
        if lay == 3:
            clip = (f"\\clip({x0:.0f},{y-40:.0f},{x0:.0f},{y+40:.0f})"
                    f"\\t({int((a-t_in)*1000)},{int((b-t_in)*1000)},\\clip({x0:.0f},{y-40:.0f},{x1:.0f},{y+40:.0f}))")
        fade = f"\\fad(250,{int((t_end-t_out)*1000)})"
        if getattr(L, 'cn_shatter', None):    # 离场 碎: the CN line holds until it breaks, no fade
            fade = "\\fad(250,0)"
        e1 = t_out if getattr(L, 'cn_shatter', None) else t_end
        if mvk:
            tags += MVL.cn_transitions(L, t_in, e1, lay)
        out.append(ev(lay, t_in, e1, 'CN', f'ly:L{L.idx:02d}',
                      f"\\an5\\move({x:.1f},{y+10:.1f},{x:.1f},{y:.1f},0,300){fade}" + tags + clip, L.cn))
    if getattr(L, 'cn_shatter', None):
        out += SH.shatter_cn(L, P, L.cn_shatter, t_out, t_end, f'fx:L{L.idx:02d}')
    return out


class DesignError(Exception):
    def __init__(self, errs):
        super().__init__('\n'.join(errs))
        self.errs = errs


def check_design(proj, text, fontdir):
    """parse + validate a design against the project's lyrics; returns (design, song lines, globals, errors)"""
    d = D.parse(text)
    G = globals_from(d)
    lines, P = S.load_song(proj, fontdir, G)
    if G.get('flow_line'):                       # 交叠 <s> 整行: whole-line hand-over (kfx_bracket)
        KB.handover(lines, P)
    P['proj'] = proj                             # verbs that read the project's own data (kfx_verbs_mvfield 粒子场)
    errs = D.validate(d, lines)
    for no, Dl in sorted(d['lines'].items()):
        if Dl['fields'].get('物象'):
            errs += [f'L{no:02d}: {x}' for x in M.check(Dl['fields']['物象'], proj)]
    bp = os.path.join(proj, 'beats.json')
    if os.path.exists(bp):                       # tracked beat grid (kfx_sync.py beats): 卡点 verbs and motifs read it
        import json
        b = json.load(open(bp))
        P['beats'], P['bar0'] = b['beats'], b['bar0']
    pp = os.path.join(proj, 'pitch.json')
    if os.path.exists(pp):                       # sung pitch per mora (kfx_pitch.py): verbs that draw the melody (晶棱) read it
        import json
        P['pitch'] = json.load(open(pp))['moras']
    return d, lines, P, errs


# Agent Notes: kfx 是本 skill 唯一的生成器; オンリー v2.1 金样必须逐字节重现 (kfx_test.py)
# .agents/notes/implemented/architecture/2026-11-22-karaoke-kfx-single-generator.md
def build(proj, design_path, out_path, fontdir):
    d, lines, P, errs = check_design(proj, open(design_path, encoding='utf-8').read(), fontdir)
    G_ = globals_from(d)
    if errs:
        raise DesignError(errs)
    rnd = random.Random(7)
    skin = S.Skin(G_.get('skin', ''))
    # the area the user keeps (lyric box + 5 %, kfx_check K2), for set pieces to stay inside (kfx_verbs_pop _clip)
    P['box'] = (min(L.x0 for L in lines) - 90, P['y'] - 195, max(L.x1 for L in lines) + 90, max(L.cn_y for L in lines) + 80)
    events = []
    shat = G_.get('exit_all') == '碎'
    prev_pl, used = None, set()
    mv = MVL.load(proj, G_['mv']) if G_.get('mv') else None
    pending = None

    def finish(L, N):
        """render line L; a line that steps up (换句滚动) is measured against N, the next line as its verbs pose it."""
        out = []
        if N is not None:                         # the step: glyphs by a track, what the verbs drew event by event
            KS.plan(L, N, P)
            if os.environ.get('KFX_SCROLL_LOG'):
                print('scroll', f'L{L.idx:02d}', {k: L.scroll[k] for k in ('t', 'D', 'ay', 'top')})
            L.fx[:] = KS.fx(L.fx, L.scroll)
            for g in L.glyphs:
                KS.track(g, L.scroll)
        for g in L.glyphs:
            out += render_glyph(g, L, skin, f'ly:L{L.idx:02d}')
        out += cn_events(L, P)
        out += L.fx
        win = getattr(L, 'window', None)          # a verb that frames the whole line in a window (kfx_verbs_ngnl8 盟窗)
        if win:
            out = win(out)
        return out
    P['_lines'] = lines                           # verbs that time an entrance against the line before (kfx_verbs_mvact 登场)
    for L in lines:
        Dl = d['lines'][L.idx]
        L.color = hexrgb(Dl['fields']['色'][:7])
        if mv:                                    # 全局 画面: the line's colour leans toward the shot it is on (kfx_mvlink)
            lock = Dl['fields']['色'][:7].upper() in G_['mv_lock']
            L.acc_keys = MVL.keys(mv, L.t_in, L.t_end, L.color, G_['mv_swing'], lock)
            L.color = MVL.at(L.acc_keys, L.s)[0]
        brk = Dl['fields']['出场'].split()[0] == '括'      # 出场 括: 『』 opens and closes the line (kfx_bracket)
        for k, g in enumerate(L.glyphs):
            if not brk:
                S.entrance(g, k, skin.kind)
            S.onset(g)
        if brk:
            KB.entrance(L, P)
        flat = L.glyphs
        cmap = [k for k, g in enumerate(flat) for _ in g.ch.replace(' ', '')]   # char index -> glyph index
        name = f'fx:L{L.idx:02d}'
        n0 = [len(g.tracks) for g in flat]
        drawn = set()                             # glyphs a verb draws on in place (物象字, 虚空, 冰晶): no knock on them
        for p in Dl['patches']:
            span = flat[cmap[p['at']]:cmap[p['at'] + p['len'] - 1] + 1]
            if any(v.startswith('字') or v in MVL.DRAWN for v, _ in p['fx']):
                drawn.update(id(g) for g in span)
            for v, args in p['fx']:
                VERBS[v](Ctx(L, span, args, P, rnd, name, p['text']))
        if P['amp'] != 1.0:
            for g, k in zip(flat, n0):
                g.tracks[k:] = [scaled(tr, P['amp']) for tr in g.tracks[k:]]
        if mv:                                    # a break in the picture mid-line knocks the words once
            MVL.hits(mv, L, lambda g: id(g) in drawn or bool(g.pieces))
        sc = getattr(L, 'scroll', None)           # 离场时机 换句滚动: how far up, measured on the posed ink (kfx_scroll)
        if sc:
            KS.plan(L, lines[lines.index(L) + 1], P, final=False)
        if not shat:
            if brk:
                KB.exit_line(L, P)
            else:
                exit_line(L, Dl['fields']['出场'].split()[0], rnd)
        for b, args in M.parse(Dl['fields'].get('物象', '')):
            mc = M.MCtx(L, args, P, rnd, name, proj)
            mc.lines = lines
            M.MOTIFS[b](mc)
        for f in getattr(L, 'late', []):          # set pieces drawn where the glyphs really are (kfx_verbs_pop)
            f()
        own = getattr(L, 'own_exit', None)        # a line that leaves its own way (kfx_verbs_hope 光收) is not broken
        if own:
            own()
        if shat and not own:                      # 离场: 碎 - after every verb has posed the glyphs, break them where they are
            prev_pl = SH.plan(L.idx, G_['exit_seed'], prev_pl, used)
            b = MVL.exit_break(mv, L.idx) if G_.get('exit_mv') else None
            if b:                                 # 离场 碎·画面: this line breaks the way the picture is breaking
                prev_pl = MVL.follow_plan(prev_pl, b, L, prev_pl, G_['exit_seed'])
            SH.shatter_line(L, P, skin, prev_pl, name, cap=G_['exit_cap'])
            L.cn_shatter = prev_pl
        if mv:
            MVL.recolor(L)
        if G_.get('fx_clamp'):                    # 特效跟行: nothing outlives its line
            L.fx[:] = [e if e.get('_free') else dict(e, e=min(e['e'], L.t_end)) for e in L.fx if e.get('_free') or e['s'] < L.t_end - 0.02]
        if pending:                               # 换句滚动: the line before steps up now that this one is posed
            events += finish(pending, L)          # (its verbs, late set pieces and all; finish draws no random)
            pending = None
        if sc:                                    # ... rendered once the next line is posed (finish)
            pending = L
            continue
        events += finish(L, None)
    if pending:                                   # (a last line never steps up: nothing comes after it)
        events += finish(pending, None)
    bad = [e for L in lines for e in order_errors(L) + flash_errors(L)]
    if bad:
        raise DesignError(bad)
    if G_.get('fx_yield'):                        # 特效让位: a line's set pieces are gone once the next line starts to come in
        events = fx_yield(events)
    events.sort(key=lambda e: (e['s'], e['L']))
    title = d['globals'].get('标题', os.path.basename(os.path.abspath(proj)))
    F = P['fonts']
    head = HEADER.format(title=title, jp=int(P['jp_fs']), rb=int(P['rb_fs']), cn=int(P['cn_fs']), lat=int(P['lat_fs']),
                         jpf=F['JP'][1], jpb=-F['JP'][2], cnf=F['CN'][1], cnb=-F['CN'][2],
                         latf=F['LAT'][1], lati=0 if F['LAT'][0] != 'CormorantGaramond-Light.ttf' else -1)
    open(out_path, 'w', encoding='utf-8-sig').write(head + '\n'.join(dump(e) for e in events) + '\n')
    write_manifest(out_path, lines, design_path)
    return len(events), len(lines)


def fx_yield(events):
    """特效让位 (用户 2026-12-02 21:57: "很多元素都重叠在一起了, 尤其是上一句和下一句"): one row of lyrics, so a
    line's effects end where the next line's first glyph appears; its held last word stays, bare."""
    import re
    first = {}
    for e in events:
        m = re.match(r'ly:L(\d+)', e['n'])
        if m:
            i = int(m.group(1))
            first[i] = min(first.get(i, 1e9), e['s'])
    out = []
    for e in events:
        m = re.match(r'fx:L(\d+)', e['n'])
        cut = first.get(int(m.group(1)) + 1) if m else None
        if cut is not None and e['e'] > cut:
            if e['s'] >= cut - 0.02:
                continue
            e = dict(e, e=cut)
        out.append(e)
    return out


def order_errors(L, step=1 / 24):
    """字序门禁: 歌词要能读. 任何时刻, 同一行看得见的字从左到右的顺序不许颠倒 (用户 2026-11-23 否决 换位:
    "读着读着发现它逆序了, 这吓不吓人"). 动作可以跳, 可以挤, 不可以让后一个字跑到前一个字左边."""
    from kfx_core import total
    gl = [g for g in L.glyphs if g.kind != 'space']
    t = L.t_in
    while t < L.t_end:
        xs = []
        for g in gl:
            if g.t_in <= t <= g.t_out:
                v = total(g.tracks, t)
                if v.get('am', 0) > -0.5:
                    xs.append((g, g.x + v.get('dx', 0)))
        for (g1, x1), (g2, x2) in zip(xs, xs[1:]):
            if x2 < x1 - 2:
                return [f'L{L.idx:02d}: {t:.2f}s 字序颠倒 ({g1.ch} 跑到了 {g2.ch} 右边); 动作不许改变阅读顺序']
        t += step
    return []


FLASH_SHOWN = 0.5   # s; a glyph hidden again sooner than this after it first showed reads as a flash


def flash_errors(L, step=0.01):
    """闪现门禁 (issue #10): 字露出来不到 FLASH_SHOWN 秒就在唱到前整字藏起, 再出现时就是 "特效又快速重播一遍":
    逐·<式> 曾经按错开的生成起点才藏字, 靠后的字先整字闪 0.03-0.4 s 再被像素重新生成. 唱到时及以后的藏字是唱到
    动作; 字已经稳稳读了一阵 (>= FLASH_SHOWN) 再在唱前收起蓄力 (果てなき L08 創 从两倍大砸下, 罪恶王冠 L35 罪) 是
    设计的一次砸入, 不算闪."""
    from kfx_core import total
    for g in L.glyphs:
        if g.kind == 'space':
            continue
        shown, t, end = None, g.t_in, min(g.a, g.t_out) - 0.03
        while t < end:
            am = total(g.tracks, t).get('am', 0)
            if am > -0.5 and shown is None:
                shown = t
            elif am <= -0.95 and shown is not None and t - shown < FLASH_SHOWN:
                return [f'L{L.idx:02d}: {g.ch} {shown:.2f}s 已露出, {t:.2f}s 唱到前又被藏起 (唱到 {g.a:.2f}s); '
                        f'进场要藏字就从字的第一帧藏 (issue #10)']
            t += step
    return []


def scaled(tr, amp):
    """幅度: a verb's movement (dx dy rz sx sy) times amp; fades and blur stay."""
    from kfx_core import Track
    return Track([(t, {n: (x * amp if n in ('dx', 'dy', 'rz', 'sx', 'sy') else x) for n, x in v.items()}) for t, v in tr.keys])


# Agent Notes: 验收台左侧歌词 / 设计稿跟随读 out.<x>.manifest.json 的 phrase 单元; kfx 必须同时写它, 否则新工程台子歌词为空
# .agents/notes/implemented/architecture/2026-11-23-kfx-manifest-for-studio.md
def write_manifest(out_path, lines, design_path):
    import json
    units = []
    for L in lines:
        chars = [[g.ch, round(g.a, 3), round(g.b, 3), round(g.x - g.w / 2, 1), round(g.w, 1)] for g in L.glyphs]
        ys = [g.y for g in L.glyphs] or [0]
        units.append(dict(key=f'kfx#{L.idx}', kind='phrase', name=f'L{L.idx:02d}', label=f'L{L.idx:02d}',
                          lines=[L.idx], t=[round(L.t_in, 3), round(L.t_end, 3)],
                          band=[round(L.x0, 1), round(min(ys) - 80, 1), round(L.x1, 1), round(L.cn_y + 40, 1)],
                          chars=chars, cn=L.cn, params=dict(fx='kfx')))
        if getattr(L, 'scroll', None):            # 换句滚动: kfx_residue checks the old line against the new one's ink
            units[-1]['params']['scroll'] = {k: L.scroll[k] for k in ('t', 'dur', 'D', 's', 'nxt')}
    m = dict(format='hx-assfx-manifest', version=1, generator='kfx_build',
             inputs=dict(design=os.path.basename(design_path)), meta=dict(text_lift=0), units=units)
    mp = re.sub(r'\.ass$', '', out_path) + '.manifest.json'
    with open(mp, 'w', encoding='utf-8') as fh:
        json.dump(m, fh, ensure_ascii=False, indent=1)
    return mp


def default_fonts(proj):
    f = os.path.join(proj, 'fonts')
    return f if os.path.isdir(f) else os.path.join(SKILL, 'fonts')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('proj')
    ap.add_argument('--design', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--fonts', default=None)
    a = ap.parse_args()
    out = a.out or os.path.join(a.proj, 'out.kfx.ass')
    try:
        n, k = build(a.proj, a.design or os.path.join(a.proj, 'design.md'), out, a.fonts or default_fonts(a.proj))
    except DesignError as e:
        print('设计稿没过校验, 不渲染:')
        print('\n'.join('  ' + x for x in e.errs))
        sys.exit(2)
    print(f'{out}: {n} events, {k} lines')
