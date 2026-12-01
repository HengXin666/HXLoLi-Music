# Agent Note: 華鳥風月 kfx v7-v8 (笔演 笔写: 艺术字本身是一段动画)

Status: implemented

Decision-ID: kfx-kachou-v7-brushplay

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_verbs_kachou4.py`

## Problem

HANDOFF v6.3 第 1 步 (用户已同意): 艺术字要从 "字加特效" 升到 AE 级 "字本身的动画". v6 的 艺字 + 演·花 是一次从左往右的擦写加一张贴在字上方的图: 不按笔顺, 藤和字没有连着, 花只是淡入, 图和字没有交互. 先做 L00 的 華 (3.2-5.9 s) 定级别, 认可后同级做 鳥 風 月 与四组卡片.

## Decision

- 新动词 笔演·花·<秒>[·<秒>] 放在新模块 kfx_verbs_kachou4 (kachou3 不动, 其它歌不用就逐字节不变).
- 笔顺: 在 YujiBoku 的 華 上描的 10 笔中心线 (顺序照 KanjiVG 083ef), 存在模块里的 STROKES; 光用圆笔刷沿中心线逐帧露出, 用字的墨迹多边形做 \clip, 所以中心线只要落在笔画里. 写过的笔画填已唱色 (palette, 守规则 43 的光色), 笔头白热, 笔尖光团; 唱前写完.
- 写完后全部按字的姿态 (kfx_glyphart.total) 30 fps 逐帧画: 末笔脚下长出藤 (锥形矢量带, 按长度露出) 与卷须, 叶子随拍长出 (逐帧缩放矢量, 不用 \fscx), 苞 半开 盛放 用预缩放的 \1img 逐帧换 (known-gaps 10), 花瓣落到笔画上, 第一片落下时字一沉, 字边泛粉; 下一个字唱前退场.
- 图: generate_image 画的单朵牡丹 (盛放, 半开) 与原 b_bud, 抠绿去溢色, 出多个尺寸 art/c_bud_* c_half_* c_full_*.

- v8 (用户 19:50 认可 v7 的级别, 要全曲都到 AE / PV 级, 在 ASS 里烘焙): 笔写 让每句每个字在唱前被光按笔顺写过 (KanjiVG 笔顺 assets/kanjivg/strokes.json, CC BY-SA 3.0, 按墨迹框拟合); 光迹用已唱色并很快褪掉, 字保留自己的颜色 (规则 43: 唱没唱照样分得清). 笔演 加 鸟 (末四点化羽毛聚成鸟飞走, 羽毛落回) 风 (光流 trim path 在后面的字上方起伏, 叶子顺流, 风纹, 字被吹倾) 月 (满月升起, 月光射向每一笔, 光晕随拍呼吸).
- 体积: 笔写 每帧都带墨迹 \clip, 第一版让成品到 103 MB, render_octopus 的浏览器直接崩; clip 用 1.1 px 简化的整数坐标, 光迹合并成两档透明度, 笔刷圆 8 边, 降到 82 MB.

## Alternatives considered

- 什么都不做, 复用现有 艺字 + 演·花: 最强理由是已过门禁, 用户说过卡片 #1 "好很多了". 否决: 用户要的下一级是字本身在动, 现有做法不按笔顺, 花与字不相连.
- 在 kachou3 的 演 上加分支: 理由是少一个文件. 否决: 演 已经用在卡片 #1 并被认可, 改它会动到已认可的输出.
- 用 KanjiVG 原始笔画坐标按包围盒映射: 理由是不用手描. 否决: 毛笔体结构与楷书模板差得多 (横画数量位置都不同), 光会落到笔画外.

## Consequences

- 毛笔字只有 華 是手描笔顺, 其它毛笔字用 KanjiVG 拟合 (笔画结构差得多时光会落空一部分, 由整字一亮补上).
- 成品接近 render_octopus 的上限 (约 90 MB 崩), 后面加演出要先省体积.
- 每帧一组事件, 本曲多约 0.4 MB; 图层只有 HXLoLi libass 画得出, render_octopus 要带 --fontsdir fonts, 否则艺字回落, 光和字对不上.

## Verification

- kfx_build 出 _v7.ass, kfx_check --flash PASS, kfx_legibility 0 条 <4.5:1, PYTHONHASHSEED=0 kfx_test ALL PASS; render_octopus 24 fps 出 review/v7d (3.0-5.96 s) 逐帧看过.
