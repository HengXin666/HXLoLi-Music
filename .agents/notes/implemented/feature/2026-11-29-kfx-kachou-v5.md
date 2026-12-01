# Agent Note: 華鳥風月 kfx v5-v6 (映姫 登场 逐帧, 角色色, 艺术字, 画好的图)

Status: implemented

Decision-ID: kfx-kachou-v5

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_verbs_kachou3.py`

## Problem

用户 2026-11-29 17:20: 0:55 映姫 登场是全曲最神圣的高潮, v4.3 却是紫色, 很朴素, 也没按 skill (规则 4 6 7) 逐帧做. 17:56: 只在字旁边做特效没有效果, 画的元素太少. 18:19: 代码堆的多边形太粗糙, 镜框没意义, 棒和她手里的不一样. 18:30: 字体不行, 配色奇怪. 18:33: 同意 2 号字体加艺术字, 要艺术字一出场就带特效, 卡片配意象并卡点.

## Decision

- v5: 12 fps 逐帧拆 0:51.8-1:01, 新动词 雷劈 金镜 花爆 棒身 菊轮 (棒身 不叫 悔悟棒: 那是 kfx_verbs_eiki v3 的挥棒). 紫系行色按角色换 (SKILL 44).
- v6: 大物件用 generate_image 照 MV 帧画成图 (白菊, 悔悟棒, 卡片的牡丹 白百合 稻穗 花菖蒲), 抠绿, 放工程 art/, 用 \1img 贴 (动词 花图); 毛笔艺术字 (动词 艺字, YujiBoku) 到时从左往右写出; 正文字体 ZenOldMincho-Black.
- kfx_glyphart.comps 认 g.font, 让 艺字 的描边/光层跟毛笔字形走; 其它歌没有 g.font, 行为不变.
- kfx_check K7: \1img 只许 fx 事件, 图必须在 ass 旁, 绘图矩形必须等于图尺寸 (否则纹理平铺). K2/K6 用系统 libass 只看到图的方块, 所以图层用 render_octopus 验.

## Alternatives considered

- 什么都不做, 复用现有方案 (v4.3 的 白卡 烙 刻纹 字光): 最强理由是已经过门禁, 风险低. 否决: 用户 17:20 / 17:56 直接否掉, "好朴素", "只在文本附近做没有效果".
- 代码画多边形 (mock.py): 用户 "太粗糙".
- 从 MV 抠图再矢量化: 发光的棒抠出来是一团, 花被丝带挡住.

## Consequences

- 图层只在 HXLoLi 定制 libass (预览台, 网站) 里看得到; ffmpeg 预览和 kfx_check 的 K2/K6 只看到方块, 审片必须用 render_octopus.
- 每张图都要抠干净 (四边不贴边), 否则会切出硬边; 新图放进工程 art/ 后才能用.
- 其它歌不用 艺字 / 花图, 行为不变 (g.font 不存在时 comps 走原路径).

## Verification

- kfx_build, kfx_check --flash PASS (含 K7), kfx_legibility 0 条 <4.5:1, PYTHONHASHSEED=0 kfx_test ALL PASS; 图层用 render_octopus 出 review/v6.
