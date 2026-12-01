"""字体配色模板 (shared/text-legibility.md): one palette per line colour that stays readable on any frame.

用户 2026-11-29 華鳥風月 v4.2: "这个字体的配色还是有问题, 有些字根本就看不清楚 ... 去学习一下市面上常见的那些优秀作品";
"把这种东西做成模板化, 让人去学习, 去参考吧". Sources: Aegisub typesetting docs (higher fill/border contrast is better,
white fill + black border is the tried combo, half-transparent black shadow), unanimated.github.io ts-styles (border
1.5-2.5 px at 720p, never thicker than the stroke), Karaoke Mugen docs (sung vs unsung must differ in greyscale),
WCAG 1.4.3 as used for lyric video (fill vs edge >= 4.5:1, aim 7:1; sung never weaker than unsung).

palette(acc) -> dict(unsung, sung, edge, shadow): fixed polarity, light fill inside a dark edge, the hue from the line.
"""
import colorsys

UNSUNG_L, SUNG_L, EDGE_L = 0.94, 0.70, 0.11
MIN_RATIO, GOOD_RATIO = 4.5, 7.0
SPLIT = 1.8                           # sung vs unsung, greyscale (Karaoke Mugen)


def lum(c):
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return (round(r * 255), round(g * 255), round(b * 255))


def palette(acc):
    r, g, b = (v / 255.0 for v in acc)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    edge = _hls(h, EDGE_L, min(s, 0.55))
    sat = min(max(s, 0.55), 0.85)
    sl = SUNG_L
    sung = _hls(h, sl, sat)
    unsung = _hls(h, UNSUNG_L, min(s, 0.30))
    while ratio(sung, edge) < 5.0 and sl < 0.86:             # blue / violet hues are dark at the same L: lift them
        sl += 0.02
        sung = _hls(h, sl, sat)
    while ratio(sung, unsung) < SPLIT and ratio(_hls(h, sl - 0.02, sat), edge) >= 5.0:   # yellow / green: sung must
        sl -= 0.02                                                                       # still read apart from unsung
        sung = _hls(h, sl, sat)
    return dict(unsung=unsung, sung=sung, edge=edge, ink=_hls(h, 0.05, min(s, 0.4)), shadow=(0, 0, 0))
