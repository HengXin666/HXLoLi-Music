---
name: hx-ass-music
description: "只给一首番剧歌的歌名, 先吃透番剧, 歌词, MV 与旋律, 再设计并做出 PV 级的卡拉OK ASS 字幕 (日文 + 假名注音 + 中文)"
license: MIT
disable-model-invocation: true
metadata:
  author: Heng_Xin
  version: "1.0"
---

# hx-ass-music

做 ASS 界的 PV。歌词栏是这部番世界里的一个物件, 字是主角演员, 特效是这支 PV 本身。观众在博客 500×350 的悬浮小窗里跟唱, 任取一帧都要像这部番本来就有的东西, 并且永远能提前读到下一句。

用户通常只给歌名。番剧, 版本, MV 由你推出来, 只在真有歧义时问一句。目标是每一首都稳定达到奇迹级; 本 skill 管的是下限和稳定性, 靠的是三件事: 先理解再设计, 每个效果都能指回理解档案, 每一步都有用户能叫停的产物。

## 每一首都守的六条

1. **只做单行。** 歌词一次只显示当前这一句, 像普通歌词播放器, 不做上下两行。
2. **可读是否决项。** 任何一帧读不了, 整句不过, 特效再好也不算。字号每首自己定, 底线和展示约束见 `shared/display.md`。
3. **每句十五维全做, 像多边形评分一样全面。** 出场, 出现, 唱到, 唱完, 离开, 逐字, 跟随, 卡点, 动词, 形容词副词, 物象, 意象, 艺术字, 绘制, 动效, 每句都有, 同一维的做法全曲不复用; 一句的分数取最低那一维。以往的成品都不是标准, 只当技术参考。见 `shared/imagery.md` 的十五维。
4. **特效是物象对字出手。** 每句的字自己演出歌词, 物象在拍上碰到字, 对上意象 (歌词本意, 此刻奏乐, 此刻 MV 画面三样合起来的感觉); 不画框, 不垫色块, 不放不碰字的装饰。定义与公式见 `shared/imagery.md`。
5. **来源列为空就不准渲染。** 设计表每一行都写出它来自理解档案的哪一条 (歌词, 剧情, MV 第几秒, 卡点)。指不回档案的效果是装饰, 删掉。
6. **每首原创。** 旧作只当参考, 外观和机制不复用; 工具可以复用, 观众看不出。

## 步骤

| 步 | 只做这件事 | 契约 |
|---|---|---|
| 0 | 从歌名推出作品, 版本, 音频与 MV, 建工作目录 | `steps/0-intake/index.md` |
| 1 | 理解档案: 番剧, 歌词逐句, 歌与剧情, MV 分镜, 卡点, 物象, 主动发现 | `steps/1-understand/index.md` |
| 2 | 基调: 150 字以内发给用户, 发出不停等 | `steps/2-tone/index.md` |
| 3 | 全曲设计: 版式, 声部, 段落弧, 逐句表 | `steps/3-design/index.md` |
| 4 | 样张: 主歌, 副歌, 高潮各一帧真实渲染 | `steps/4-samples/index.md` |
| 5 | 一段副歌做到成品 (vertical slice) | `steps/5-slice/index.md` |
| 6 | 全曲制作与多角色盲审, 修到无缺陷 | `steps/6-full-review/index.md` |
| 7 | 体积, 门禁, 验收台, 交付 | `steps/7-deliver/index.md` |

每一步开始先读它的契约。第 1 步没全部达到完成条件, 不进第 2 步; 第 5 步没过盲审, 不铺全曲。

## 跨步骤参考

- `scripts/check_lines.py`: 第 3 步写完逐句表后运行, 查十五列是否填满, 同列有无重复
- `shared/imagery.md`: 第 3 步之前必读, 每次设计一句都对照, 定义特效, 物象, 意象与逐句公式
- `shared/craft.md`: 第 2, 3, 5, 6 步做设计与制作判断时读, 是从三支参考 PV, 夏洛特 OP, 四位评审与历次纠正沉淀下来的做法, 每条附出处
- `shared/ugly.md`: 第 3 步写完设计后, 以及第 4 到 6 步每次看帧时逐条过, 是一眼怪清单与硬标准
- `shared/display.md`: 第 3 步定版式与字号时读, 是博客悬浮窗的尺寸, 注音规则与可读底线
- `shared/reviewers.md`: 第 5, 6 步派盲审时读, 是五个评审角色各自看什么和怎么报
- `shared/legacy/emotion-design.md`: 第 3 步写逐句表前读, 是旧 skill 的情绪到每个字动作的流程与对照表
- `shared/legacy/art-lettering.md`: 第 3 步设计艺术字和物象时读, 是旧作里物象必须和字交互, 一拍一件事的实例
- `shared/legacy/rejected.md`: 第 3 到 6 步看设计和帧时对照, 是用户否决过的做法
- `shared/legacy/motion-judgment.md`: 第 3 步排卡点分层与密度时读, 是音乐分层和进场退场的判断
- `shared/legacy/text-legibility.md`: 定字色和描边时读, 是字色模板。旧作只取方法, 不取外观
- `shared/size.md`: 第 7 步 ASS 超过 50 MB 时读, 是复用而不显复用的打包办法

## 门禁

只在修改本 skill 时用, 做歌时不用: 本 skill 写进自己目录的 Markdown 要过 `uv run /home/hx/Loli/code/HX-Home/.agents/skills/hx-make-skill/scripts/prose_rules.py --check .agents/skills/hx-ass-music`。
