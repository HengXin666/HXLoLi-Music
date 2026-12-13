# Agent Note: 卡拉OK 成品的字动, 密度, 逐字注音, 字号, 无卡片由脚本判

Status: implemented

Decision-ID: karaoke-content-gates

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/gate/kfx_gates.py`

## Problem

用户 2026-12-13 看完 比翼の羽根 proto_op2 (issue #24): 照 skill 做的 ASS 字不动, 一句里有长段空白, 情绪没出来, 还在用开头字卡和过小的注音与中文. skill 里有对应的文字规则 (54 56 63, hx-lessons), 但没有一条能拦: 现有门禁 (`check_gates.py`, kfx_check K8-K11, `kfx_band.py`) 只查唱前发亮, 重入, 越界, 不查字有没有动, 字外有没有东西, 字号多大.

## Decision

新增 `scripts/gate/kfx_gates.py`, 读成品 ASS, `lyrics.txt`, `timing.json`, `design.md`, 每句按 0.1 s 取样, 六项任一 FAIL 退出码 1:

- `glyph_motion`: 每个字在出现, 唱到, 离场三段各有位移, 旋转, 缩放或形变; 擦色与透明度不算
- `density`: 字在屏期间每个样本字外至少 2 个物象, 几何静止不超过 0.3 s
- `ruby_per_kanji`: `lyrics.txt` 不合并汉字的读音单元, 屏上注音对正自己的字
- `typography`: 1080p 日 68-76, 注音 0.45-0.5 倍且不小于 30, 中文 0.7-0.75 倍且不小于 46, 任何字不小于 28, 基准不变, 行宽不超 90%
- `no_cards`: 没有歌名, 署名, 间奏卡
- `design_table`: `design.md` 有情绪读解, 情绪弧, 填满的逐句设计表

字, 注音, 物象按事件 Name 标签分 (`fx:g:` `fx:r:` `fx:m:`); 没标签按几何猜 (`glyphtrack.py`). 自测 `selftest_kfx_gates.py` 用合成小歌覆盖过与不过两边.

## Alternatives considered

- 什么都不做, 继续在 skill 里加文字规则. 最强理由: 规则 54 56 63 已经写了要求. 否决: 写了仍被跳过, proto_op2 照规则做仍是字不动, 文字规则没有可失败的出口.
- 复用 `check_gates.py` 加 stage. 最强理由: 门禁一个入口. 否决: 它读工程产物与旧 assfx 的 `fx:<band>` 命名, kfx 成品是逐帧绘图事件, 分类方法完全不同.
- 复用 kfx_check 的渲染像素法. 最强理由: 看的就是观众看到的. 否决: 逐字逐帧渲染要几十分钟并占满 CPU (规则 60), 几何量够判 "动没动, 有没有物".
- 阈值按 ツナグキズナ v8c 放宽到让它过. 最强理由: v8c 被用户认可. 否决: v8c 被认可早于这些要求; 要求来自用户对同类问题的最新抱怨. 标定数字写在 `references/gates.md`.

## Consequences

- v8c 与 proto_op2 在字动, 密度, 字号上都不过; 新工程要满足这些才能交
- 物象数 (>= 2) 在 v8c 与 proto_op2 之间没有区分力, 是用户要求不是标定所得, 第一份满足的成品出来后补标定
- 无标签时靠几何猜, 字形部件分得很开或字飞出字行很远会认错; 新工程打 Name 标签

## Verification

- `python3 scripts/gate/selftest_kfx_gates.py`: 12 项全对
- v8c: glyph_motion 4/35 句过, density 6/36, typography 不过 (注音 0.42 倍, 中文 44), ruby 与 no_cards 过
- proto_op2 (19:31 版): glyph_motion 0/45, density 10/45, ruby 不过 (8 字合并), typography 不过, no_cards 过
