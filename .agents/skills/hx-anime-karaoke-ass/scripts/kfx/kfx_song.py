"""kfx3: song loading, layout, skin, schedule. Song-agnostic: every number comes from design globals or defaults."""
import os, re
from fontTools.ttLib import TTFont
import kfx_lyrics as LM
from kfx_core import Glyph, Ruby, Line, hexrgb, bgr, mix, WHITE, BLACK, kf

FONTS = {
    'JP': ('ShipporiMinchoB1-Bold.ttf', 'Shippori Mincho B1', 1),
    'RB': ('ShipporiMinchoB1-Bold.ttf', 'Shippori Mincho B1', 1),
    'CN': ('LXGWWenKai-Medium.ttf', 'LXGW WenKai Medium', 0),
    'LAT': ('CormorantGaramond-Light.ttf', 'Cormorant Garamond Light', 0),
}


def song_fonts(fontdir, G):
    """per-song faces: design globals 日文字体 / 中文字体 name a font file in the fonts dir; the family is read from it.
    The face is part of the song's look (a Mincho suits a ballad, a round pop face suits a comic song), so it is a
    design choice, not a constant. Default = the faces the golden sample was made with."""
    F = dict(FONTS)
    for key, sts in (('jp_font', ('JP', 'RB')), ('cn_font', ('CN',)), ('lat_font', ('LAT',))):
        fn = G.get(key)
        if fn:
            nm = TTFont(os.path.join(fontdir, fn))['name']
            fam = nm.getDebugName(1) or nm.getDebugName(4)
            for st in sts:
                F[st] = (fn, fam, 0)
    return F


class Metrics:
    def __init__(self, fontdir, fonts=None):
        self.f = {}
        for st, (fn, _, _) in (fonts or FONTS).items():
            t = TTFont(os.path.join(fontdir, fn))
            o = t['OS/2']
            self.f[st] = (t.getBestCmap(), t['hmtx'], t['head'].unitsPerEm, o.usWinAscent + o.usWinDescent)

    def width(self, st, text, fs):
        cmap, hmtx, upem, h = self.f[st]
        w = 0
        for c in text:
            gn = cmap.get(ord(c))
            w += hmtx[gn][0] if gn else upem
        return w / h * fs


DEFAULT = dict(jp_fs=86, rb_fs=34, cn_fs=48, lat_fs=74, y=905, cn_dy=76, rb_dy=-56, gap=0.42, maxw=1640,
               enter=0.55, exit=0.55, hold=0.35, handover=0.12, beat0=0.0, beat=0.0, cx=960,
               overlap=0.0, amp=1.0, flow_whole=0.0, tail_wait=0.0, tail_whole=0.0, dress_fit=0.0,
               legible=False)   # 全局 字体配色: 模板 (shared/text-legibility.md)


def load_song(proj, fontdir, G):
    P = dict(DEFAULT)
    P.update({k: v for k, v in G.items() if k in DEFAULT})
    P['fonts'] = song_fonts(fontdir, G)
    P['fontdir'] = fontdir
    M = Metrics(fontdir, P['fonts'])
    src = LM.load(os.path.join(proj, 'lyrics.txt'), os.path.join(proj, 'timing.json'))
    lines = []
    for ln in src:
        gl = []
        fs = P['jp_fs']
        widths = []
        for g in ln.glyphs:
            if g.kind == 'space':
                widths.append(fs * 0.69 * P['gap'])
            elif g.kind == 'latin':
                widths.append(M.width('LAT', g.ch, P['lat_fs']) + 10)
            else:
                widths.append(M.width('JP', g.ch, fs))
        tot = sum(widths)
        sc = min(1.0, P['maxw'] / tot) if tot else 1
        x = P['cx'] - tot * sc / 2
        for g, w in zip(ln.glyphs, widths):
            w *= sc
            if g.kind != 'space':
                st = 'LAT' if g.kind == 'latin' else 'JP'
                size = (P['lat_fs'] if st == 'LAT' else fs) * sc
                G_ = Glyph(g.ch, g.kind, x + w / 2, P['y'], w, size * 0.69, g.a, g.b, style=st)
                G_.fs = size
                n = len(g.rubies)
                for k, r in enumerate(g.rubies):
                    rw = P['rb_fs'] * 0.69
                    ox = (k - (n - 1) / 2) * rw
                    G_.rubies.append(Ruby(r.ch, ox, P['rb_dy'] * sc, r.a, r.b, rw))
                gl.append(G_)
            x += w
        L = Line(ln.idx, ''.join(g.ch.replace(' ', '') for g in ln.glyphs if g.kind != 'space'), ln.cn, gl, ln.s, ln.e)
        L.raw_text = ln.text
        L.cn_y = P['y'] + P['cn_dy']
        L.x0 = P['cx'] - tot * sc / 2
        L.x1 = P['cx'] + tot * sc / 2
        lines.append(L)
    schedule(lines, P)
    if P['overlap'] > 0:
        flow(lines, P)
    return lines, P


# Agent Notes: 快歌行间几乎无空隙, 单行轮换时新行只能在开唱时才出现; overlap>0 时逐字让位 (仍是单行, 见 flow)
# .agents/notes/implemented/architecture/2026-11-23-kfx-two-rows-and-stage-verbs.md
def flow(lines, P):
    """fast songs, still one row: every glyph of the next line enters `overlap` s before it is sung; the old line's glyphs
    standing where it lands step out just before (left glyphs, sung first, leave first)."""
    lead, ex = P['overlap'], 0.3
    for i in range(len(lines) - 1):
        A, B = lines[i], lines[i + 1]
        if B.s - max(g.b for g in A.glyphs) > lead + 0.6:
            continue                                    # enough gap: the normal hand-over already works
        for g in A.glyphs:
            hit = [h.a for h in B.glyphs if h.kind != 'space' and abs(h.x - g.x) < (h.w + g.w) / 2 + 12]
            if hit:
                g.t_out = max(g.b + 0.08, min(g.t_out, min(hit) - lead - ex))
                g.t_end = g.t_out + ex
        if P.get('flow_whole'):
            # 整行离场: the old line leaves as one, on the moment the first glyph had to step aside (left first by a hair),
            # so no glyph of it is left standing beside the new line (用户 2026-11-24: 消失时间没对齐, 残留在那里)
            # a sustained last note may not hold the old line on screen into the new one: by the new line's first
            # note everything of the old line is on its way out (the wipe of a long tail is nearly full by then)
            fa = min(h.a for h in B.glyphs if h.kind != 'space')
            lim = fa - 0.45
            # it holds whole until its last glyph is sung (never thins out while it is still being sung), then goes
            t0 = min(lim, max(max(g.b for g in A.glyphs) + 0.08, fa - lead - ex))
            for k, g in enumerate(A.glyphs):
                g.t_out = max(t0 + min(0.08, 0.008 * k), min(g.a + 0.12, fa - 0.05))
                g.t_end = g.t_out + ex
            if P.get('tail_whole', 0) >= 3 and P.get('tail_wait'):      # 换句滚动 (坑 47)
                tail_scroll(A, B, fa, P['tail_wait'], ex)
            elif P.get('tail_whole') and P.get('tail_wait'):
                tail_whole(A, fa, P['tail_wait'], ex, early=P['tail_whole'] >= 2)
        held = tail_hold(A, P['tail_wait'], ex) if P.get('tail_wait') and not P.get('tail_whole') else []
        A.t_out = min(g.t_out for g in A.glyphs)
        A.t_end = max(g.t_end for g in A.glyphs)
        for h in B.glyphs:
            old = [g.t_end for g in A.glyphs if abs(h.x - g.x) < (h.w + g.w) / 2 + 12]
            h.t_in = max([h.a - lead] + old)
        if P.get('flow_whole'):
            # ... and the new line comes in whole, as the old one's last glyph starts to leave (a cross-fade, never a
            # line that builds itself up glyph by glyph and looks half missing)
            # 用户 2026-11-24 01:14 "02:28 从这里开始就有点跟不上": in the fast part the two lines stood half-faded on top of
            # each other for the whole hand-over. The new line now waits until the old one is gone.
            tin = max(fa - lead, min(g.t_out for g in A.glyphs) + ex)
            stg = (0.012, 0.12)
            if P.get('tail_whole', 0) >= 3 and P.get('tail_wait'):    # 换句滚动: on its own place, never late
                tin, stg = fa - SCROLL_LEAD - SCROLL_STAGGER, (SCROLL_STAGGER / 10, SCROLL_STAGGER)
                if getattr(A, 'scroll', None) is None:          # the old line is gone in time (a gap): never earlier
                    tin = max(tin, max(g.t_end for g in A.glyphs if g.kind != 'space'))
                B.lead = round(fa - tin - min(stg[1], stg[0] * (len(B.glyphs) - 1)), 3)
            elif P.get('tail_whole') and P.get('tail_wait'):      # 整句等唱完: in only when the whole old line is gone
                tin = max(fa - lead, max(g.t_end for g in A.glyphs if g.kind != 'space'))
                B.lead = round(fa - tin - min(0.12, 0.012 * (len(B.glyphs) - 1)), 3)
            for k, h in enumerate(B.glyphs):
                h.t_in = tin + min(stg[1], stg[0] * k)
            if held:
                tail_yield(held, B)
                A.t_end = max(g.t_end for g in A.glyphs)
        B.t_in = min(h.t_in for h in B.glyphs)
        sw = max(B.t_in, A.cn_t[0] + 0.3 if hasattr(A, 'cn_t') else A.t_in + 0.4)
        A.cn_t = (getattr(A, 'cn_t', (A.t_in + 0.12,))[0], sw - 0.15, sw)
        B.cn_t = (sw, B.t_out, B.t_end)


# Agent Notes: 离场时机 等唱完 (坑 44): 没唱完的字不跟整行走, 在原位唱完 + 余量再离场; 撞位的新字等它走完再进. 默认关
# .agents/notes/implemented/feature/2026-11-26-kfx-tail-wait.md
def tail_hold(A, m, ex):
    """离场时机: 等唱完 (用户 2026-11-26: 字没唱完就被下一句顶走, 等于没唱). A glyph whose exit was set before its
    karaoke wipe is over (+ m s for the finished colour to be seen) stays where it is until then and leaves alone; the
    glyphs already sung still leave with the line on time. Returns the held glyphs."""
    held = []
    for g in A.glyphs:
        if g.kind != 'space' and g.t_out < g.b + m - 1e-6:
            g.t_out = round(g.b + m, 3)
            g.t_end = g.t_out + ex
            held.append(g)
    return held


# Agent Notes: 离场时机 整句等唱完 (坑 45): 整句一起等最后一个字唱完 + 余量再走, 不留孤字; 新句整行等它走完再进. 默认关
# .agents/notes/implemented/feature/2026-11-26-kfx-residue-whole-wait.md
def tail_whole(A, fa, m, ex, lead_min=0.4, ex_min=0.12, early=False):
    """离场时机: 整句等唱完 (用户 2026-11-26 v8c 之后: "前面的一些句子, 尾部部分又会有一些残留" - 只留尾字等唱完, 那个
    孤字挂在新句旁边就是残留). The old line stays whole until its last glyph is sung + m s, then leaves as one (left first
    by a hair, as before); it never leaves earlier than the plain hand-over had it. The next line comes in whole once it
    is gone. To keep >= lead_min s for the new line to be read before it is sung, the stagger and then the exit itself
    are made quicker (never under ex_min); A.lead_short records a line that still could not get there.
    early (离场时机: 整句提前走): the new line's lead comes first - a tail still sounding when the line has to start
    leaving gets its wipe finished by then, but is always seen being sung for >= 0.2 s (L32 か must light up)."""
    gl = [g for g in A.glyphs if g.kind != 'space']
    if early:
        tgt = fa - lead_min - 0.12 - ex          # 0.12 = the new line's own left-to-right stagger
        for g in gl:
            nb = round(max(tgt - m, g.a + 0.2), 3)      # wipe done + m s seen in its sung colour, then out
            if nb < g.b - 1e-6:
                k = (nb - g.a) / max(1e-6, g.b - g.a)
                for r in g.rubies:
                    r.a, r.b = round(g.a + max(0, r.a - g.a) * k, 3), round(g.a + max(0, r.b - g.a) * k, 3)
                g.b = nb
    t0 = round(max(g.b for g in gl) + m, 3)
    if not early:
        t0 = max(min(g.t_out for g in gl), t0)
    room = fa - lead_min - 0.12 - t0
    st, e = 0.08, ex
    if room < st + e:
        st = max(0.0, room - e)
        if room < e:
            e = max(ex_min, room)
    n = max(1, len(A.glyphs) - 1)
    for k, g in enumerate(A.glyphs):
        g.t_out = round(t0 + st * min(1.0, k / n), 3)
        g.t_end = round(g.t_out + e, 3)
    A.lead_short = fa - 0.12 - (t0 + st + e) < lead_min - 1e-6
    A.exit_cut = round(ex - e, 3)


SCROLL_LEAD, SCROLL_STAGGER, SCROLL_PRE = 0.42, 0.1, 0.04


# Agent Notes: 离场时机 换句滚动 (坑 47): 无缝换句时旧句整句上退变淡唱完再走, 新句原位提前进场; 默认关
# .agents/notes/implemented/feature/2026-11-26-kfx-scroll-handover.md
def tail_scroll(A, B, fa, m, ex):
    """离场时机: 换句滚动 (用户 2026-11-26 选做法 3). The old line is sung to its end where it is - never cut, never
    hurried - and leaves whole at last sung + m s (its own exit: 碎 / 光收 ...). When that is later than the new line has
    to come in (fa - SCROLL_LEAD - stagger), the old line steps up out of the way at that moment (A.scroll; the step
    itself is kfx_scroll, done in kfx_build once the verbs have posed the glyphs), so the new line comes in on its own
    place in time. Punctuation that only got the loader's 0.2 s wipe (L09 争うの? : ? 71.93-72.13 over この 71.94) ends
    before the next first note."""
    gl = [g for g in A.glyphs if g.kind != 'space']
    for g in gl:
        if g.kind == 'punct' and g.b > fa - 0.02:
            g.b = round(max(g.a + 0.06, fa - 0.02), 3)
    t0 = round(max(g.b for g in gl) + m, 3)
    n = max(1, len(A.glyphs) - 1)
    for k, g in enumerate(A.glyphs):
        g.t_out = round(t0 + 0.08 * min(1.0, k / n), 3)
        g.t_end = round(g.t_out + ex, 3)
    tin = fa - SCROLL_LEAD - SCROLL_STAGGER
    A.scroll = None
    if max(g.t_end for g in gl) > tin + 0.02:
        A.scroll = dict(t=round(tin - SCROLL_PRE, 3), nxt=B.idx)


def tail_yield(held, B, lead_min=0.25, gap=0.04):
    """the new line still comes in whole and early, except a glyph that would land on a held glyph: it comes in as the
    held one finishes leaving (never two glyphs on one spot). If that would leave it less than lead_min s to be read
    before it is sung, the held glyph's exit is made quicker instead (it still stays until it is sung)."""
    for h in B.glyphs:
        if h.kind == 'space':
            continue
        on = [g for g in held if abs(h.x - g.x) < (h.w + g.w) / 2 + 12]
        if not on:
            continue
        latest = h.a - lead_min
        for g in on:
            if g.t_end - gap > latest:
                g.t_end = max(g.t_out + 0.12, latest + gap)
        h.t_in = max(h.t_in, max(g.t_end for g in on) - gap)


def schedule(lines, P):
    """one line on screen at a time; the old line has left before the next first syllable."""
    for i, L in enumerate(lines):
        last_b = max(g.b for g in L.glyphs)
        nxt = lines[i + 1].s if i + 1 < len(lines) else last_b + 3
        L.t_exit_dur = P['exit']
        t_out = min(last_b + P['hold'], nxt - P['handover'] - P['exit'])
        if t_out < last_b:                       # tight: shorten the exit, never cut the singing
            t_out = last_b
            L.t_exit_dur = max(0.2, nxt - P['handover'] - last_b)
        L.t_out = t_out
        L.t_end = t_out + L.t_exit_dur
        prev_end = lines[i - 1].t_end if i else 0
        L.t_in = max(prev_end, L.s - P['enter'] - 0.25)
        n = len(L.glyphs)
        for k, g in enumerate(L.glyphs):
            g.t_in = L.t_in + min(0.25, 0.022 * k)
            g.t_out = L.t_out + min(0.25, 0.018 * k)
            g.t_end = g.t_out + L.t_exit_dur * 0.8
            L.t_end = max(L.t_end, g.t_end)


# ---------------------------------------------------------------- skin
class Skin:
    """unsung = pale ink with a dark edge; singing fills the glyph from the bottom (the feeling fills the word);
    sung = white (or the highlight tint) with the line colour edge and a soft line-colour glow."""

    def __init__(self, kind=''):
        self.kind = kind

    def glyph_layers(self, g, line):
        if getattr(line, 'looks', None) or getattr(g, 'looks', None):   # 变装 / 快切: an outfit from a time on (kfx_verbs_mvact)
            import kfx_verbs_mvact
            return kfx_verbs_mvact.dress(self._layers(g, line), g, line)
        return self._layers(g, line)

    def _layers(self, g, line):
        if getattr(line, 'acc_keys', None) and not self.kind:    # 全局 画面: the edge follows the shot (kfx_mvlink)
            import kfx_mvlink
            return kfx_mvlink.skin_layers(g, line)
        if self.kind == '贴纸':
            return self.sticker(g, line)
        if self.kind == '糖':
            return self.candy(g, line)
        if self.kind == '雅':
            return self.grace(g, line)
        if self.kind == '游':
            return self.logo(g, line)
        if self.kind == '盟':
            return self.oath(g, line)
        if self.kind == '像':
            return self.pixel(g, line)
        if self.kind == '跟色':
            return self.follow(g, line)
        acc = line.color
        dark = mix(acc, BLACK, 0.82)
        def L(is_rb):
            k = 0.6 if is_rb else 1.0
            bold = g.glow
            return [
                (1, lambda t, c: f"\\bord{6 * k:.1f}\\shad0\\1c{bgr(dark)}\\3c{bgr(dark)}", 'all'),
                (2, lambda t, c: f"\\bord{2.4 * k:.1f}\\shad0\\1c{bgr((244, 241, 236))}\\3c{bgr(mix(dark, BLACK, .4))}", 'pale'),
                (3, lambda t, c: f"\\bord{(6 + 4 * bold) * k:.1f}\\shad0\\1c{bgr(acc)}\\3c{bgr(acc)}", 'sung'),
                (4, lambda t, c: f"\\bord{2.6 * k:.1f}\\shad0\\1c{bgr(c)}\\3c{bgr(acc)}", 'sung'),
            ]
        return L

    def follow(self, g, line):
        """皮肤 跟色: the default skin (white when sung, line colour edge and glow), except that a glyph given its own
        colour (糖果, 警, 大字) takes an edge and glow of the same hue, a shade darker. No white rims anywhere
        (用户 2026-11-24: 白色作为描边或边框不好看; 红字配蓝边难看)."""
        acc = line.color
        dark = mix(acc, BLACK, 0.82)
        tinted = lambda c: sum(c) < 560          # a strong own colour, not white or 亮's pale tint
        def L(is_rb):
            k = 0.6 if is_rb else 1.0
            bold = g.glow
            return [
                (1, lambda t, c: f"\\bord{6 * k:.1f}\\shad0\\1c{bgr(dark)}\\3c{bgr(dark)}", 'all'),
                (2, lambda t, c: f"\\bord{2.4 * k:.1f}\\shad0\\1c{bgr((244, 241, 236))}\\3c{bgr(mix(dark, BLACK, .4))}", 'pale'),
                (3, lambda t, c: f"\\bord{(6 + 4 * bold) * k:.1f}\\shad0\\1c{bgr(c if tinted(c) else acc)}\\3c{bgr(c if tinted(c) else acc)}", 'sung'),
                (4, lambda t, c: f"\\bord{2.6 * k:.1f}\\shad0\\1c{bgr(c)}\\3c{bgr(mix(c, BLACK, 0.3) if tinted(c) else acc)}", 'sung'),
            ]
        return L

    def sticker(self, g, line):
        """皮肤 贴纸 (a telop PV's look): sung glyphs are filled with the line colour (or their tint) inside a thick white
        rim and a dark outer edge, like a sticker; unsung glyphs are pale with a dark edge. Every coloured fill sits on
        white, so a tint never meets the line colour edge to edge (用户 2026-11-24: 红字配蓝边, 太难看)."""
        acc = line.color
        ink = (42, 30, 58)
        hl = mix(acc, WHITE, 0.62)                # 亮's pale tint: on a sticker the highlight is the full colour
        def L(is_rb):
            k = 0.6 if is_rb else 1.0
            return [
                (1, lambda t, c: f"\\bord{9 * k:.1f}\\shad0\\1c{bgr(ink)}\\3c{bgr(ink)}", 'all'),
                (3, lambda t, c: f"\\bord{2.4 * k:.1f}\\shad0\\1c{bgr((244, 241, 236))}\\3c{bgr(ink)}", 'pale'),
                (4, lambda t, c: f"\\bord{(5.5 + 1.5 * g.glow) * k:.1f}\\shad0\\1c&HFFFFFF&\\3c&HFFFFFF&", 'sung'),
                (5, lambda t, c: f"\\bord{1.2 * k:.1f}\\shad0\\1c{bgr(acc if c in (WHITE, hl) else c)}\\3c&HFFFFFF&", 'sung'),
            ]
        return L

    def candy(self, g, line):
        """皮肤 糖 (adrenaline!!! v2, 2026-11-28; 用户 23:32: "字体 ... 很模糊, 就像是在 4K 的屏幕上去渲染 72P 的字幕"):
        crisp, no soft glow. Every edge is a hard line (blur <= 0.6). Unsung: cream fill, a 2.6 px edge in the line's
        deep tone, a 7 px ink outer rim with a 3 px drop to the lower right (a printed pop sticker). Sung: the fill turns
        the line colour, a 4 px white rim between it and the ink rim. Only the line's own hue family and white/ink are
        used, so no glyph ever carries two opposite colours (用户: 蓝色里面又配个橙色 ... 好难看)."""
        acc = line.color
        ink = mix(acc, BLACK, 0.78)
        deep = mix(acc, BLACK, 0.35)
        cream = mix(acc, WHITE, 0.9)
        hl = mix(acc, WHITE, 0.55)
        def L(is_rb):
            k = 0.55 if is_rb else 1.0
            return [
                (1, lambda t, c: f"\\bord{7 * k:.1f}\\shad{3 * k:.1f}\\1c{bgr(ink)}\\3c{bgr(ink)}\\4c{bgr(ink)}", 'all'),
                (2, lambda t, c: f"\\bord{2.6 * k:.1f}\\shad0\\1c{bgr(cream)}\\3c{bgr(deep)}", 'pale'),
                (3, lambda t, c: f"\\bord{(4 + 1.5 * g.glow) * k:.1f}\\shad0\\1c&HFFFFFF&\\3c&HFFFFFF&", 'sung'),
                (4, lambda t, c: f"\\bord{1.4 * k:.1f}\\shad0\\1c{bgr(acc if c in (WHITE, hl) else c)}\\3c{bgr(deep)}", 'sung'),
            ]
        return L

    def grace(self, g, line):
        """皮肤 雅 (華鳥風月, 2026-11-29): the 糖 crispness (every edge a hard line, blur <= 0.6, no glow) for a solemn
        Mincho song: no drop shadow; unsung = washi cream with a thin deep edge; sung = white fill inside a 4.5 px band
        of the line colour, the outer rim a dark tone of the same hue."""
        acc = line.color
        import kfx_legible                 # v4.3 字体配色模板 (shared/text-legibility.md): light fill inside a dark edge
        pal = kfx_legible.palette(acc)
        ink, deep, cream, sung = pal['ink'], pal['edge'], pal['unsung'], pal['sung']
        def L(is_rb):
            k = 0.55 if is_rb else 1.0
            return [
                # v4.1 (用户 2026-11-29 04:52 "字的边缘调得太大, 字都看不清, 全都粘在一起"): 6.5/4.5 px -> 3.0/2.4 px
                # v4.3 (用户 16:51 "有些字根本就看不清楚"): unsung near-white, sung the line hue lifted to >= 5:1 on the edge
                (1, lambda t, c: f"\\bord{3.0 * k:.1f}\\shad0\\1c{bgr(ink)}\\3c{bgr(ink)}", 'all'),
                (2, lambda t, c: f"\\bord{1.4 * k:.1f}\\shad0\\1c{bgr(cream)}\\3c{bgr(deep)}", 'pale'),
                (3, lambda t, c: f"\\bord{(2.4 + 0.8 * g.glow) * k:.1f}\\shad0\\1c{bgr(deep)}\\3c{bgr(deep)}", 'sung'),
                (4, lambda t, c: f"\\bord{0.8 * k:.1f}\\shad0\\1c{bgr(sung)}\\3c{bgr(deep)}", 'sung'),
            ]
        return L

    def logo(self, g, line):
        """皮肤 游 (オラシオン v2, 2026-12-02; 用户: "颜色太丑了 ... 符合这个番剧字形的设计"): the look of the show's
        title logo. Unsung = white fill inside a rim of the line colour mixed toward the logo pink, a navy outer rim;
        sung = the fill turns the line colour inside a white rim and the same navy rim (light / dark never flips)."""
        acc = line.color
        navy = (28, 22, 56)
        rim = mix(acc, (255, 76, 129), 0.5) if acc != (255, 76, 129) else acc
        def L(is_rb):
            k = 0.55 if is_rb else 1.0
            return [
                (1, lambda t, c: f"\\bord{7 * k:.1f}\\shad0\\1c{bgr(navy)}\\3c{bgr(navy)}", 'all'),
                (2, lambda t, c: f"\\bord{3 * k:.1f}\\shad0\\1c&HFFFFFF&\\3c{bgr(rim)}", 'pale'),
                (3, lambda t, c: f"\\bord{(3.4 + 1.2 * g.glow) * k:.1f}\\shad0\\1c&HFFFFFF&\\3c&HFFFFFF&", 'sung'),
                (4, lambda t, c: f"\\bord0\\shad0\\1c{bgr(acc if sum(c) > 700 else c)}", 'sung'),
            ]
        return L

    def oath(self, g, line):
        """皮肤 盟 (オラシオン v3, 2026-12-02; 用户: "参考 MV 里面的十条盟约, 用他们那种字体以及那种颜色"): the look of
        the Ten Covenants card in the MV (0:31-0:34): a light Mincho, pale lavender-white fill with a thin deep edge,
        a soft halo of the line colour round it; sung = pink-white fill, the halo turns magenta and brighter."""
        acc = line.color
        deep = mix(acc, (18, 8, 40), 0.72)
        sung_glow = mix(acc, (255, 79, 192), 0.55)
        sung_deep = mix(sung_glow, (30, 6, 34), 0.7)
        def L(is_rb):
            k = 0.55 if is_rb else 1.0
            return [
                (1, lambda t, c: f"\\bord{5.5 * k:.1f}\\shad0\\1c{bgr(acc)}\\3c{bgr(acc)}", 'all'),
                (2, lambda t, c: f"\\bord{1.5 * k:.1f}\\shad0\\1c&HFFEEF6&\\3c{bgr(deep)}", 'pale'),
                (3, lambda t, c: f"\\bord{(5 + 1.5 * g.glow) * k:.1f}\\shad0\\1c{bgr(sung_glow)}\\3c{bgr(sung_glow)}", 'sung'),
                (4, lambda t, c: f"\\bord{1.4 * k:.1f}\\shad0\\1c{bgr((255, 232, 250) if sum(c) > 700 else c)}\\3c{bgr(sung_deep)}", 'sung'),
            ]
        return L

    def pixel(self, g, line):
        """皮肤 像 (オラシオン v7, 2026-12-02; 用户 19:51: "像素方块风格的字体, 应该是在 OP 里面出过 ... 字体风格包括阴影,
        描边, 炫光等效果, 好像都不像"): the OP title card (ノーゲーム・ノーライフ, p96 0:12 / 1:28) on a pixel face: no shadow,
        every edge hard. Unsung = standby: pale lavender-white blocks in a thin deep magenta rim, a faint bloom.
        Sung = powered on: white blocks in a thick bright magenta rim, the title card's full magenta bloom."""
        mag = (232, 21, 125)
        deep = (118, 12, 70)
        def L(is_rb):
            k = 0.5 if is_rb else 1.0
            return [
                (0, lambda t, c: f"\\bord{8 * k:.1f}\\shad0\\1c{bgr(mag)}\\3c{bgr(mag)}", 'pale'),
                (1, lambda t, c: f"\\bord{8 * k:.1f}\\shad0\\1c{bgr(mag)}\\3c{bgr(mag)}", 'sung'),
                (2, lambda t, c: f"\\bord{2.2 * k:.1f}\\shad0\\1c{bgr((236, 226, 246))}\\3c{bgr(deep)}", 'pale'),
                (3, lambda t, c: f"\\bord{(3.4 + 1.2 * g.glow) * k:.1f}\\shad0\\1c{bgr(mag)}\\3c{bgr(mag)}", 'sung'),
                (4, lambda t, c: f"\\bord0\\shad0\\1c{bgr(c if sum(c) < 600 else (255, 255, 255))}", 'sung'),
            ]
        return L

    def alphas(self, layer, is_rb, line=None, t=None):
        if line is not None and layer == 1 and not self.kind and getattr(line, 'acc_keys', None):
            import kfx_mvlink                     # 全局 画面: on a bright ground the dark outer rim is nearly opaque
            if kfx_mvlink.at(line.acc_keys, t)[1]:
                return (255, 0x30)
        if self.kind == '贴纸':
            return {1: (0x30, 0x30), 3: (0x10, 0x10), 4: (0, 0), 5: (0, 0)}[layer]
        if self.kind == '糖':
            return {1: (0x10, 0x10), 2: (0x00, 0x00), 3: (0, 0), 4: (0, 0)}[layer]
        if self.kind == '雅':
            return {1: (0x30, 0x30), 2: (0x00, 0x00), 3: (0, 0), 4: (0, 0)}[layer]
        if self.kind == '游':
            return {1: (0x18, 0x18), 2: (0x00, 0x00), 3: (0, 0), 4: (0, 0)}[layer]
        if self.kind == '盟':
            return {1: (0x9A, 0x9A), 2: (0x00, 0x00), 3: (0x58, 0x58), 4: (0, 0)}[layer]
        if self.kind == '像':
            return {0: (0xFF, 0xD8), 1: (0xC8, 0x48), 2: (0x00, 0x00), 3: (0, 0), 4: (0, 0)}[layer]
        return {1: (255, 0x78), 2: (0x48, 0x10), 3: (255, 0x88), 4: (0, 0)}[layer]

    def blur(self, layer, is_rb):
        if self.kind == '贴纸':
            return {1: 2.5, 3: 0.6, 4: 0.8, 5: 0.5}[layer]
        if self.kind == '游':
            return {1: 0.8, 2: 0.45, 3: 0.5, 4: 0.4}[layer]
        if self.kind == '盟':
            return {1: 6.0, 2: 0.5, 3: 5.0, 4: 0.5}[layer]
        if self.kind == '像':
            return {0: 10.0, 1: 10.0, 2: 0.0, 3: 0.3, 4: 0.0}[layer]
        if self.kind in ('糖', '雅'):
            return {1: 0.6, 2: 0.4, 3: 0.5, 4: 0.4}[layer]
        return {1: 6, 2: 0.6, 3: 7, 4: 0.9}[layer]


def entrance(g, k, kind=''):
    t = g.t_in
    if kind == '像':                  # 皮肤 像: a pixel screen has no fades, the glyph comes on in three steps
        g.tracks.append(kf((t, dict(am=-1)), (t + 0.059, dict(am=-1)), (t + 0.06, dict(am=-0.6)), (t + 0.119, dict(am=-0.6)),
                           (t + 0.12, dict(am=-0.25)), (t + 0.179, dict(am=-0.25)), (t + 0.18, {})))
        return
    g.tracks.append(kf((t, dict(dy=16, am=-1, bl=4, sy=0.12)), (t + 0.28, {})))


def onset(g):
    """the moment a glyph is sung: a small press (not a pop)."""
    a = g.a
    g.tracks.append(kf((a - 0.001, {}), (a + 0.04, dict(dy=3, sx=0.05, sy=0.05)), (a + 0.24, {})))
