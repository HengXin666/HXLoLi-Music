# Agent Note: 特效只画在下方字幕带, 每个绘图事件上沿不高于带顶

Status: implemented

Decision-ID: kfx-band-gate

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_band.py`

## Problem

2026-12-12, 用户 (issue #12, ツナグキズナ): 成品展示把画面裁到下方的字幕带, 带外的大光, 云, 天空层看不到, 是白做, 也是错的. skill 规则 62 定下带 = 1080p 下 y >= 770 到画面底. kfx_check K2 只在有 `ly:*` 文字事件时按歌词框判越界; 字形画成 `\p` 绘图, 全部事件都叫 `fx` 的生成器 (ツナグキズナ proto_v8) 没有歌词框可比, K2 报 "no lyric pixel rendered", 越界查不到. proto_v8 在曲目目录里写了一次性的 audit_band.py, 换歌就丢

## Decision

- `kfx_band.py` 不渲染, 直接从事件算上沿: `\pos` / `\move` 的 y (取高的一端) + 绘图最小 y x `\fscy` / 2^(N-1) (`\pN` 精度) - `\blur`; 上沿 < 770 即越界, 按事件 Name 分组报, 有越界退出 1
- 只量 `\an7` 绘图 (原点在 `\pos`, 生成器都这样画); 别的对齐计数为 skipped 并打印, 不假装量过
- ツナグキズナ v8c 成品 0 越界, 与 proto_v8/audit_band.py 结果一致; 手造一条 `\pos(100,800)\fscy200\p2` 最小 y -80 的事件报上沿 720, FAIL

## Alternatives considered

- 什么都不做, 继续每首歌在工程目录写自己的检查: 最强理由是检查只有 30 行, 写一次很快. 否: 工程目录不进仓库, 下一首歌拿不到, 规则 62 要一个能复用的门禁
- 复用 kfx_check K2 (渲染后看亮像素是否出歌词框): 能看到 blur 和描边的真实外沿. 否: K2 的框来自 `ly:*` 文字事件, 字画成绘图的生成器没有这个框; 带顶是固定的 770, 不需要渲染整首 (本地渲染限 CPU, 规则 60)
- 渲染整首后量 y < 770 的亮像素: 最准. 否: 十几万事件逐帧渲染整首耗时长, 本地还要限 CPU (规则 60); 判据只是一条水平线, 绘图坐标已经给出上沿

## Consequences

- 规则 62 的门禁写成 `python3 scripts/kfx/kfx_band.py <ass>`, 交付前 0 越界
- 描边 `\bord` 和 `\shad` 不计入上沿 (生成器在带顶附近用 blur 做软边, 描边只在字上); 若以后带顶附近出现粗描边的物, 要把 bord 加进算式
- 旋转 `\frz` 不计入: 带顶附近的物不转, 转动的物要留出半径
