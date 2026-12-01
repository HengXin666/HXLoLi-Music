# -*- coding: utf-8 -*-
"""kfx_timecheck: 找出 timing.json 里 "没对齐只是插值" 的行, 用 CTC 锚点重排, 再出频谱图人工复核.  (通用工具)

为什么要有它 (罪恶王冠 OP2, 2026-11-24 用户: "3:39 起歌词完全对不上"):
- 时间轴流水线 (CTC -> kf -> 拍网格吸附) 在快段会塌: CTC 没把握的音被均分或吸到同一个 1/8 拍格, 一行十几个音间距一样
  (0.19 0.19 0.19 ...), 或者几个音挤在 60 ms 里, 甚至顺序颠倒. 读起来整句提前/拖后 0.3~0.7 s.
- kfx_sync lag 看不出来: 它在每个音 ±0.25 s 里找人声通量峰, 快段每个音只有 0.15~0.2 s, 窗口里总有邻居的峰, 中位数接近 0.
  桥段 L32 实际早了 0.3 s, lag 报 -0.006. 所以要换一种证据: 模型听到的假名 (CTC) 在哪一帧.
- CTC 也会错: 合声/长音/气声处它会把字拉到后面的长音里 (副歌 いのちある... 报 +0.9 s, 频谱看是对的). 所以只用高置信 token
  当锚点, 其余按旧间距插值, 最后一定要出频谱图看 (辅音 = 能量谷/噪声, 促音っ = 明显的静音缺口, か/た = 闭塞).

  uv run kfx_timecheck.py scan   <工程>                 # 每行: 等距串长度, 挤压/颠倒, CTC 高置信偏差中位数 -> 嫌疑行
  uv run kfx_timecheck.py anchor <工程> 31-36 [--write] # 这几行连唱一起对齐, 锚点重排 + 吸到能量谷; --write 前备份
  uv run kfx_timecheck.py spec   <工程> 221.8 226.2 [out.png] [对照.json]   # 频谱 + 现在的字 (青) + 对照 (绿虚线)

约定: 工程有 stems/vocals16k.wav 与 stems/ctc_lp.npz (ctc/ctc_read.py 缓存的整首后验: lp[T,V], fd, vocab).
偏差 d = CTC 时刻 - 记号时刻: d > 0 = 字比人声早亮.
"""
import json, os, shutil, sys, time, wave
from collections import defaultdict
import numpy as np


def _load(P):
    t = json.load(open(os.path.join(P, 'timing.json'), encoding='utf-8'))
    L = defaultdict(list)
    for i, u in enumerate(t):
        L[u['line']].append(i)
    return t, L


def _lp(P):
    z = np.load(os.path.join(P, 'stems', 'ctc_lp.npz'), allow_pickle=True)
    V = {c: i for i, c in enumerate(z['vocab'])}
    return z['lp'], float(z['fd']), V, V.get('<pad>', V.get('[PAD]', 0))


def _viterbi(lp, toks, blank):
    T, S = lp.shape[0], 2 * len(toks) + 1
    lab = np.array([blank if s % 2 == 0 else toks[s // 2] for s in range(S)])
    skip = np.zeros(S, bool)
    for s in range(2, S):
        skip[s] = lab[s] != blank and lab[s] != lab[s - 2]
    NEG = -1e18
    dp = np.full(S, NEG)
    dp[0], dp[1] = lp[0, lab[0]], lp[0, lab[1]]
    bp = np.zeros((T, S), np.int32)
    idx = np.arange(S)
    for f in range(1, T):
        c1 = np.concatenate([[NEG], dp[:-1]])
        c2 = np.where(skip, np.concatenate([[NEG, NEG], dp[:-2]]), NEG)
        st = np.stack([dp, c1, c2])
        arg = st.argmax(0)
        dp = st[arg, idx] + lp[f, lab]
        bp[f] = idx - arg
    s = S - 1 if dp[S - 1] > dp[S - 2] else S - 2
    path = [s]
    for f in range(T - 1, 0, -1):
        s = bp[f, s]
        path.append(s)
    return path[::-1]


def ctc_block(P, t, L, lines, pre=0.45, cap=None):
    """一块连唱的行一起做强制对齐; 窗口 = [块首旧起点 - pre, 下一行旧起点 - 0.05]. 返回 {unit: (时刻, 置信)}"""
    LP, FD, V, BL = _lp(P)
    idx = [i for k in lines for i in L[k]]
    toks, own = [], []
    for i in idx:
        for ch in t[i]['text']:
            if ch in V:
                toks.append(V[ch])
                own.append(i)
    w0 = t[idx[0]]['s'] - pre
    nk = lines[-1] + 1
    w1 = t[L[nk][0]]['s'] - 0.05 if nk in L else t[idx[-1]]['e'] + 0.5
    if cap:
        w1 = min(w1, cap)
    f0, f1 = int(w0 / FD), int(w1 / FD)
    if not toks or f1 - f0 < 2 * len(toks):
        return {}
    path = _viterbi(LP[f0:f1], toks, BL)
    Pr = np.exp(LP[f0:f1])
    out = {}
    for f, s in enumerate(path):
        if s % 2 == 1:
            i = own[s // 2]
            tt, c = w0 + f * FD, float(Pr[f, toks[s // 2]])
            out[i] = (out[i][0], max(out[i][1], c)) if i in out else (tt, c)
    return out


def _energy(P):
    w = wave.open(os.path.join(P, 'stems', 'vocals16k.wav'))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    n = len(a) // 160
    r = np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1))
    return np.convolve(20 * np.log10(r + 1e-9), np.ones(5) / 5, 'same')


def onsets(DB, depth=5):
    """能量谷的回升点 (辅音闭塞结束, 元音起): 局部最小且两侧 ±60 ms 内高出 depth dB, 取回升到 60% 处."""
    out = []
    for f in range(6, len(DB) - 6):
        w = DB[f - 6:f + 7]
        if DB[f] == w.min() and w.max() - DB[f] >= depth:
            g = f
            while g < len(DB) - 1 and DB[g] < DB[f] + 0.6 * (w.max() - DB[f]):
                g += 1
            out.append(g / 100)
    return np.array(out)


def scan(P):
    t, L = _load(P)
    has_ctc = os.path.exists(os.path.join(P, 'stems', 'ctc_lp.npz'))
    print('行   起点    音  等距串  挤压/颠倒   CTC高置信(n) 中位偏差   判定')
    for k in sorted(L):
        ii = L[k]
        g = [round(t[ii[j + 1]]['s'] - t[ii[j]]['s'], 2) for j in range(len(ii) - 1)]
        run = cur = 1
        for j in range(1, len(g)):
            cur = cur + 1 if abs(g[j] - g[j - 1]) <= 0.012 else 1
            run = max(run, cur)
        bad = sum(1 for x in g if x < 0.07)
        neg = sum(1 for x in g if x < 0)
        med, n = None, 0
        if has_ctc:
            r = ctc_block(P, t, L, [k], cap=t[ii[-1]]['s'] + 2.5)
            d = [r[i][0] - t[i]['s'] for i in ii if i in r and r[i][1] >= 0.5]
            n = len(d)
            med = float(np.median(d)) if d else None
        why = []
        if run >= 5:
            why.append('等距')
        if bad or neg:
            why.append('挤压' if not neg else '颠倒')
        if med is not None and n >= 5 and abs(med) > 0.15:
            why.append('CTC偏%s' % ('早' if med > 0 else '晚'))
        print(f"L{k:02d} {t[ii[0]]['s']:7.2f} {len(ii):3d}  {run:4d}    {bad:2d}/{neg:<2d}       "
              f"{n:3d}    {('%+.2f' % med) if med is not None else '  -  '}    {' '.join(why) or '-'}")
    print('判定只是嫌疑: 用 spec 看频谱再改 (合声/长音处 CTC 会错).')


def anchor(P, lines, write=False, conf=0.5):
    """连唱块一起对齐: 高置信 CTC 当锚点, 中间按旧间距比例插值, 尾部沿用最后锚点的偏移, 再吸到 [-0.12, +0.06] 内的能量谷回升点."""
    t, L = _load(P)
    r = ctc_block(P, t, L, lines)
    idx = [i for k in lines for i in L[k]]
    old = {i: t[i]['s'] for i in idx}
    A = [i for i in idx if i in r and r[i][1] >= conf]
    new = {}
    for i in idx:
        if i in A:
            new[i] = r[i][0]
            continue
        pv = [a for a in A if a < i]
        nx = [a for a in A if a > i]
        if pv and nx and old[nx[0]] - old[pv[-1]] < 1.2:
            a, b = pv[-1], nx[0]
            new[i] = new.get(a, r[a][0]) + (old[i] - old[a]) / (old[b] - old[a]) * (r[b][0] - r[a][0])
        else:
            near = pv[-1] if pv and (not nx or t[pv[-1]]['line'] == t[i]['line']) else (nx[0] if nx else None)
            new[i] = old[i] + (r[near][0] - old[near] if near is not None else 0)
    D = onsets(_energy(P))
    for i in idx:
        c = D[(D >= new[i] - 0.12) & (D <= new[i] + 0.06)]
        if len(c):
            new[i] = float(c[np.argmin(np.abs(c - new[i]))])
    for k in lines:
        ii = L[k]
        for a, b in zip(ii, ii[1:]):
            if new[b] < new[a] + 0.09:
                new[b] = new[a] + 0.09
        print(f'L{k:02d} ' + ' '.join(f"{t[i]['text']}{new[i]:.2f}({new[i] - old[i]:+.2f}{'*' if i in A else ''})" for i in ii))
    print('* = 锚点. 先 spec 复核, 个别音手改 (例: 句首气声上的字 CTC 没把握).')
    cand = os.path.join(P, 'review', 'timing.anchor.cand.json')
    json.dump([dict(text=t[i]['text'], s=round(new[i], 3), line=t[i]['line']) for i in idx], open(cand, 'w', encoding='utf-8'), ensure_ascii=False)
    print('候选 (给 spec 当对照):', cand)
    if write:
        shutil.copy(os.path.join(P, 'timing.json'), os.path.join(P, 'review', f'timing.preanchor.{int(time.time())}.json'))
        for k in lines:
            ii = L[k]
            for j, i in enumerate(ii):
                t[i]['s'] = round(new[i], 3)
            for a, b in zip(ii, ii[1:]):
                t[a]['e'] = t[b]['s']
            t[ii[-1]]['e'] = round(max(t[ii[-1]]['e'], t[ii[-1]]['s'] + 0.2), 3)
        json.dump(t, open(os.path.join(P, 'timing.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('已写 timing.json (备份在 review/)')


def spec(P, a0, a1, out=None, ref=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'DejaVu Sans']
    w = wave.open(os.path.join(P, 'stems', 'vocals16k.wav'))
    w.setpos(int(a0 * 16000))
    x = np.frombuffer(w.readframes(int((a1 - a0) * 16000)), np.int16).astype(float)
    fig, ax = plt.subplots(2, 1, figsize=(22, 7), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
    ax[0].specgram(x, NFFT=512, Fs=16000, noverlap=384, xextent=(a0, a1), cmap='magma', vmin=-20)
    ax[0].set_ylim(0, 4000)
    n = len(x) // 160
    ax[1].plot(a0 + np.arange(n) / 100, 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9))
    for f, col, y, ls in ((os.path.join(P, 'timing.json'), 'cyan', 3800, '-'), (ref, 'lime', 3400, '--')):
        if not f:
            continue
        for m in json.load(open(f, encoding='utf-8')):
            if a0 <= m['s'] <= a1:
                ax[0].axvline(m['s'], color=col, lw=0.8, ls=ls)
                ax[0].text(m['s'], y, m['text'], color=col, fontsize=11)
    ax[1].set_xticks(np.arange(int(a0), a1, 0.5))
    plt.tight_layout()
    out = out or os.path.join(P, 'review', f'spec_{a0:.0f}.png')
    plt.savefig(out, dpi=70)
    print(out)


if __name__ == '__main__':
    cmd, P = sys.argv[1], sys.argv[2]
    a = sys.argv[3:]
    if cmd == 'scan':
        scan(P)
    elif cmd == 'anchor':
        lo, hi = (int(x) for x in a[0].split('-'))
        anchor(P, list(range(lo, hi + 1)), '--write' in a)
    elif cmd == 'spec':
        spec(P, float(a[0]), float(a[1]), a[2] if len(a) > 2 else None, a[3] if len(a) > 3 else None)
