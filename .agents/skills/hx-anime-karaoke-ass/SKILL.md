---
name: hx-anime-karaoke-ass
disable-model-invocation: true
description: "为番剧与同人曲做 PV 级卡拉OK 特效字幕 (ASS): 先读懂歌的情绪, 逐句设计会动的字和物象, 用库出片, 过机器门禁, 看真渲染帧, 子 Agent 盲审到过线"
---

# 番剧卡拉OK 特效字幕 (ASS)

成品: 一份只有歌词和歌词物象的 ASS. 观众要看到这首歌的情绪 (难过, 思念, 雀跃), 不是一堆特效. 每个字在出现, 唱到, 离场时都自己在动; 一句唱着的时候, 字周围始终有跟词义有关的物在动, 没有空着的时刻

规则只有一份: `references/rules.md` (R1-R34, 每条写了做什么和哪个门禁拦). 开工先读完它. 旧规则号 1-66 与 hx-lessons 的对应也在那里. 规则之间冲突时按 `references/rules.md` 的「冲突裁定」, 用户最新的话优先

跑脚本一律 `hx-karaoke <脚本>`. 工程在 `dev/<番名>/<歌名>/`, 发布到 `static/music/<番名>/`, 用户审核通过前不 commit

## 流程 (按顺序, 每步有产物和过关条件, 不许跳)

### A. 读懂这首歌 (产物: `design.md` 的 `## 情绪读解` 和 `## 情绪弧`)

1. 输入先齐: 完整版片源, 网络歌词, 逐字时间轴, 逐字注音. 做法在 `steps/1-source/`, `steps/2-lyrics/` (R1-R5)
2. 作品调研: `steps/3-anime-bg/` 产出 `anime.notes.md` (内核, 主题, 改编改了什么, 情绪曲线, 有出处)
3. 写 `## 情绪读解`: 只读歌词时它在说什么, 转折在哪一句; 放回番剧里它是谁的哪段经历 (点名角色); 观众听完该带走的一种情绪
4. 写 `## 情绪弧`: 按段 (主歌, 预副歌, 副歌, 桥, 末副歌) 一行, 列 `段 | 句 | 情绪 | 强度 | 转折 | 主线物`. 强度 1-5, 高潮是一整段 (R7)

格式和例子: `references/emotion-design.md`. 模板: `templates/design.md`

### B. 逐句设计表 (产物: `design.md` 的 `## 逐句设计`)

每句一行, 列 `句 | 歌词 | 情绪 | 意境 | 主母题 | 辅助母题 | 出现 | 唱到 | 离场 | 物象`, 全部填满

- 情绪和意境从 A 来, 主母题从意境来, 不从图形菜单来. 一句 = 1 意境 + 1 主母题 + 最多 3 个辅助母题 (R8)
- 出现, 唱到, 离场写的是字本身怎么动 (位移, 旋转, 缩放, 形变, 部件分合), 每个字三刻都有, 全程走连续曲线, 不抖不停 (R12)
- 唱着的整段时间里, 每 0.1 s 字外至少 2 个和词义有关的物在场, 且始终有东西在动 (R19)
- 物象写生成图片的文件名 (`art/<名>.png`), 具象物一律用生成图片走 `\1img` (R20)
- 整首写完再动代码 (R11)

### C. 构建 (产物: 工程里的生成代码和 ASS)

- 用 `scripts/kfx/` 的库 (字形轮廓, 墨迹, 排程, 带内兜底, 合并事件) 写本曲模块, 不裸拼 ASS 标签模板 (R26). 库的入口: `scripts/kfx/index.md`
- 字号照 `references/typography.md`: 1080p 日文 72, 注音 34, 中文 52, 全曲同一基准 (R17)
- 事件 Name 打标: `fx:g:<句>:<字>` 字形, `fx:r:<句>:<字>` 注音, `fx:m:<句>` 物象, `cn` 中文行. 门禁按标签分类, 没标签才按几何猜
- 图片按 R20 预缩放成一串尺寸, 用定制 libass 渲染

### D. 机器门禁 (全部 0 退出才往下)

```bash
hx-karaoke kfx_gates.py --project dev/<番>/<歌> --ass <成品.ass> --design <design.md> --json review/gates.json
python3 scripts/kfx/kfx_band.py <成品.ass>          # 只画在下方字幕带 (R22)
hx-karaoke kfx_check.py ...                        # K8-K11: 唱前不亮, 字只出现一次, 光晕随唱 (R14)
hx-karaoke kfx_legibility.py <成品.ass>            # 配色对比度 (R16)
hx-karaoke check_lyrics_coverage.py ...            # 歌词逐句都在 (R2)
```

`kfx_gates.py` 管六件事: `glyph_motion` (每个字三刻都在动), `density` (每 0.1 s 至少 2 个物象, 静止不超过 0.3 s), `ruby_per_kanji` (一字一注音并对正), `typography` (字号规范), `no_cards` (没有歌名署名卡), `design_table` (情绪读解, 情绪弧, 逐句表齐全). 判据与标定在 `references/gates.md`. 报错就改设计或代码, 不改门禁, 不删报错

### E. 渲染看帧 (产物: `review/look.md` 与拼图)

- 只用验收台同一个定制 libass: `hx-karaoke render_octopus.py`. 系统 ffmpeg 渲不出 `\1img`, 不算数
- 每句至少 4 帧 (出现中, 唱到一半, 最后一个字唱到, 离场中), 叠在 MV 上, 拼图逐张看
- `review/look.md` 每句一行: 看到的情绪是否就是 A 写的那种, 字在不在动, 物在不在, 有没有空着的帧. 发现问题回 B 或 C

做法与坑: `steps/5-verify/14-inspect/index.md`

### F. 子 Agent 盲审, 不过线就改 (产物: `review/blind-<n>.md`)

- 开一个全新子 Agent, 只给打分表 `references/review-rubric.md`, 成品路径, E 的拼图; 不给设计意图
- 七项每项 0-10 分; 任一项低于 7 或均分低于 8 即不过. 按它列的最该先修的三条改, 回 D 重跑, 再开新的子 Agent 审, 直到过线 (R31)
- 迭代中不停下来问用户 A/B 选项, 直接改, 复验 (R30)

## 交付

- 成品只有歌词行和它们的物象; 歌名, 作词作曲, 制作者写在 `doc/AssCopyright.md` 和发布文档, 不进 ASS (R25)
- 发布做法在 `steps/1-source/00-env/index.md` 的「发布」

## 各步详细做法

流程 A-F 用到的各步契约 (`index.md` 四节: 只做这一件事, 命令, 产物, 过关条件). 与 `references/rules.md` 冲突的旧段落以 rules 为准

| 步骤 | 属于 | 关心什么 | 契约 |
|---|---|---|---|
| `00-env` | A | 环境, 字体, 设备, 工作区与发布 | `steps/1-source/00-env/index.md` |
| `01-source` | A | 多源找完整版 1080p MV, 清理画面 | `steps/1-source/01-source/index.md` |
| `02-lyrics` | A | 歌词来源定级, 标注, 读音基准 | `steps/2-lyrics/02-lyrics/index.md` |
| `03-offset` | A | 用人声校准整体偏移 | `steps/2-lyrics/03-offset/index.md` |
| `04-vocals` | A | 人声分离 | `steps/2-lyrics/04-vocals/index.md` |
| `05-align` | A | 音拍级强制对齐 | `steps/2-lyrics/05-align/index.md` |
| `06-kf-timing` | A | 逐字权威时间 | `steps/2-lyrics/06-kf-timing/index.md` |
| `07-grid` | A | 节拍网格与吸附 | `steps/2-lyrics/07-grid/index.md` |
| `08-review-timing` | A | 人工校时与时间轴体检 | `steps/2-lyrics/08-review-timing/index.md` |
| `09-ruby` | A | 注音高度实测 | `steps/2-lyrics/09-ruby/index.md` |
| `10-anime-bg` | A | 原作内涵, 元素表, song-brief | `steps/3-anime-bg/10-anime-bg/index.md` |
| `11-design-bible` | A | 设计圣经: 符号专属度, 角色色板, 逐句对位, 题材 | `steps/3-anime-bg/11-design-bible/index.md` |
| `39-directions` | A | 整曲方向与换番名检查, 定主菜与高潮 | `steps/4-kfx/39-directions/index.md` |
| `40-music-events` | B | 音乐事件表与卡点网格 | `steps/4-kfx/40-music-events/index.md` |
| `41-channels` | B | 副文本通道清点 | `steps/4-kfx/41-channels/index.md` |
| `42-text-main` | B | 主文本层: 出场, 唱中, 离场 | `steps/4-kfx/42-text-main/index.md` |
| `43-text-sub` | B | 副文本层 | `steps/4-kfx/43-text-sub/index.md` |
| `44-beat` | B | 卡点层, 跟音乐不跟字 | `steps/4-kfx/44-beat/index.md` |
| `45-bg` | B | 背景层: 镜头, 情感, 作品 | `steps/4-kfx/45-bg/index.md` |
| `46-image` | B | 图片层与物象 | `steps/4-kfx/46-image/index.md` |
| `47-color` | B | 色彩系统与字体配色 | `steps/4-kfx/47-color/index.md` |
| `48-thread` | B | 句间关联 | `steps/4-kfx/48-thread/index.md` |
| `49-generate` | C | 写设计稿, 用 kfx 出片 | `steps/4-kfx/49-generate/index.md` |
| `50-reverse` | 旁路 | 旁路: 只有成品时反推规格 | `steps/4-kfx/50-reverse/index.md` |
| `12-station` | E | 验收台: 按单元标注与修改 | `steps/5-verify/12-station/index.md` |
| `13-validate` | D | 硬门禁与自动校验 | `steps/5-verify/13-validate/index.md` |
| `14-inspect` | E | 真渲染器抽帧目检 | `steps/5-verify/14-inspect/index.md` |
| `16-blind-review` | F | 子代理盲审, 在出片之前 | `steps/5-verify/16-blind-review/index.md` |
| `15-render` | 交付 | 封装出片 | `steps/5-verify/15-render/index.md` |

## 参考目录

- `references/rules.md`: 全部规则, 旧号对照, 冲突裁定
- `references/emotion-design.md`: A 与 B 的写法, 情绪到动作的对照
- `references/typography.md`: 字号, 行宽, 安全区
- `references/gates.md`: 新门禁的判据, 标定数字, 已知局限
- `references/review-rubric.md`: 盲审打分表与子 Agent 任务模板
- `steps/`: 各步的详细做法 (素材, 歌词, 调研, kfx, 验收). 与 `references/rules.md` 冲突的旧段落以 rules 为准
- `shared/`: 背景资料 (动态判断, 艺术字, 配色模板, 被否决的做法 `shared/rejected.md`)
- `scripts/*/index.md`: 每个脚本目录的索引

## 维护本 skill

改了任何 Markdown 或脚本后在仓库根跑

```bash
hx-karaoke skilldoc/gen_index.py
hx-karaoke selftest_kfx_gates.py
hx-karaoke check_steps.py
```
