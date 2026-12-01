# Agent Note: kfx 关联画面 (kfx_mv 画面分析 + kfx_mvlink 字色跟镜头 / 碎裂跟画面) / 罪恶王冠 v6

Status: implemented

Decision-ID: kfx-mv-link

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_mvlink.py`

## Problem

用户 2026-11-25 (罪恶王冠 OP2 v5 之后): "这首歌非常适合贴合 MV 去做: 歌词的颜色、各种物象和意象. 不要跟画面重复, 但特效可以关联画面里的内容. 比如画面里有非常多东西破碎, 或者从哪里到哪里破碎、怎么样——都可以去分析, 然后做到 ASS 里. 这也是学习过程, 要沉淀到 skill 里." v5 的换句碎裂按行随机, 行色按段落全曲固定, 与底片无关.

## Decision

- 代码: kfx_mv.py (新, 画面分析 scan / sheet / motion / table), kfx_mvlink.py (新, 关联), kfx_build.py kfx_shatter.py kfx_song.py kfx_glyph.py kfx_design.py (接线); kfx_README.md 坑 38, SKILL.md 方法 20, shared/reference-library.md; 工程 dev/罪恶王冠/The Everlasting Guilty Crown 的 mv_shots.json, mv_analysis.md, review/mv_annotate.py, mkdesign.py -> design.md.

- 先分析: kfx_mv scan 出 223 个镜头 (36 个溶镜/闪白软切), 主色, 歌词带亮暗, 运动; 接触表 + 每个可疑段 6 帧人眼看, 标 17 个破碎/结晶/爆散事件 (B1-B17), 写进 mv_shots.json breaks, mv_analysis.md 出表.
- 字色: 段落色往镜头主光色相靠 (<=35 度, 补色不动), 亮底描边压深、外缘几乎不透明、未唱字暗边加宽; 切镜 0.25 s 过渡; <0.7 s 快切不换; いのり红 锁住. 动作自己画的部件 (物象字 swap, 虚空, 冰晶) 用 recolor 跟着换, 交接帧看不出.
- 换句碎: 14 句跟画面 (L01 05 08 09 22 23 26 28 29 34 35 40 41 42), 方向 / 形态 (FORMS) / 先后 / 起点照画面; 其余 34 句仍随机.
- 句中一震: 6 处 (L05 09 12 18 26 46), 4 px 0.2 s, 顺画面方向; 被动作画着的字不震.
- 全部默认关; ときめき / ろりこん / オンリー 与本曲 v5 设计稿用新代码重建逐字节等于旧代码.

## Alternatives considered

- 什么都不做 (维持 v5 随机): 否. 用户点名要关联画面; 随机碎会和画面反向 (塔往左下崩, 字往右上飞).
- 在字旁边画玻璃 / 结晶 / 碎石 呼应画面: 否. 画面已经有, 是用户否过的 "和背景重复" (坑 16).
- 字色直接取镜头主色: 否. 等于把画面的颜色重复一遍, 而且红底红字读不出; 改为邻近色偏移 + 补色不动 + 亮暗调深浅.
- 每个切镜都换色: 否. 混剪 1 s 内常有 3-4 刀, 描边会闪; <0.7 s 的镜头继承前色.
- 全自动从光流判断碎裂方向和形态: 否. 低分辨率块匹配在白底 / 粒子场景里方向会反, 碎感分数在雪景花田也高; 机器出候选, 人眼定, 写进 breaks.
- 画面碎时在字上画裂纹: 没做. "穿过字的线" 是オンリー时期的禁用项, 留给用户决定.

## Consequences

- 本曲 42.1k -> 44.5k 事件, 13.7 -> 14.5 MB; kfx_check PASS, kfx_test ALL PASS.
- 有底片的新歌要多一步画面分析 (scan 约 1 分钟 + 看接触表); breaks 是人工标注, 换底片要重标.
- 字色变化克制 (35 度), 用户若要更明显, 调 画面色摆幅.
- 上浮碎片在 t_end 前仍会叠在新句上 (淡出中), 与 v5 相同.
