# Agent Note: adrenaline!!! kfx (洗 滚筒 耶 下描 越境: エロマンガ先生 ED 洗衣机与房门)

Status: implemented

Decision-ID: kfx-adrenaline-laundry

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_verbs_laundry.py`

## Problem

用户 2026-11-28 22:35: "去把 static 黄曼老师那首歌的 ass 重做一遍 ... 以最新的 skill 版本, 按照最新的标准去把它做." 旧版是第一代 assfx. 新版要每首至少 3 个这首歌才有的动作 (SKILL 2), 每句主角是物象或意象特效 (SKILL 35), 音乐分层每层一种变化 (SKILL 36).

## Decision

- 出处: 竹下良平监督访谈 (animatetimes 2017-06-24): ED 是 "盯着一直转的洗衣机", 纱雾在洗衣机前慢慢跟上节奏跳起来; 最初构想是正宗带纱雾看外面的世界; 底片最后一镜纱雾跑出房门. MV 1:10 有漫画式 "Yeah!" 插画. 纱雾是插画师.
- 五个动作: 洗 (字在泡沫下, 唱到时泡沫滑落, 一道光泽), 滚筒 (唱到的字背后开一扇洗衣机窗, 水每拍反向倾, 字每拍翻滚; 一次只开一扇, 不压别的字), 耶 (Yeah! 的漫画爆炸框), 下描 (铅笔草稿 -> 描线 -> 上色), 越境 (房门缝的光在 境界線 前, 唱到时光涌出, 右边的字被照亮成外面的颜色; ·大 是全曲高潮).
- 分层: 段落 = 行色与离场; 小节头 = 越境 的门缝亮一下; 重音 = 滚筒 的翻滚, 耶 的一帧弹出, 下描 的上色都一帧到位; 运动量跟伴奏高频 (kfx_audit).

## Alternatives considered

- 什么都不做, 复用现有动作 (烟花 万华 扫光 粒子场): 最强理由是已经被用户看过, 风险低. 否决: 那是别的歌的意象, 坑 9 25.
- 滚筒做成整个词在一个圆里转: 否. K1 与用户禁用旋转, 圆的直径也会压到中文行.
- 越境 用一大片光当背景铺在字后: 否. オンリー 时用户禁用 "光当背景"; 光只在门缝和字自己的墨迹上.

## Consequences

- 滚筒 的窗与水是画出来的圆, 在字后面; 若用户觉得是 "自己画的圆圈", 改成只让字本身翻滚.
- 洗 的小泡是贴在笔画上的细环, 随泡沫一起落下; 同上风险.

## Verification

- 见 dev/黄漫老师/adrenaline!!!/ 的交付说明: kfx_build, kfx_check (含 K6), kfx_test, kfx_residue, kfx_tailprobe, kfx_keyprobe.
