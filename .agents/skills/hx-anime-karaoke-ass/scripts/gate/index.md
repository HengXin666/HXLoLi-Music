# scripts/gate 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `assscan.py`: 把 kfx 成品 ASS 读成带屏幕包围盒的事件, 动作与密度门禁共用
- `check_gates.py`: 门禁: 把这套流程里**不许跳, 不许悄悄降级**的步骤变成可失败的检查
- `check_lyrics_coverage.py`: 歌词覆盖审计: 拿**网络完整歌词**当参照, 反查本地 lyrics.txt 有没有漏句
- `check_motif_mono.py`: 门禁: 一句只许一套主母题 (known-gaps #14), 并核对设计中间表示与生成结果一致
- `check_steps.py`: Step contract check: the skeleton under must hold, not only read well
- `coverage_sources.py`: 歌词覆盖审计的**证据读取**: 网络歌词, 本地歌词, 跨源边界, CTC 假名密度, 人声能量
- `g_cards.py`: 门禁: ASS 里只有歌词与物象, 没有歌名, 署名, 间奏卡
- `g_density.py`: 门禁: 一句在屏每 0.1 s 字外至少 2 个物象, 静止不超过 0.3 s
- `g_design.py`: 门禁: design.md 有情绪读解, 情绪弧, 填满的逐句设计表
- `g_motion.py`: 门禁: 每个字在出现, 唱到, 离场三段都有自己的几何变化
- `g_ruby.py`: 门禁: 一个汉字一个注音单元, 注音对正自己的字
- `g_type.py`: 门禁: 字号规范 (日 68-76, 注音 0.45-0.5 倍, 中文 0.7-0.75 倍), 基准不变, 行宽不超 90%
- `gates_meta.py`: 设计前门禁(source / background / notes / elements / design): 只读工程文件, 不碰 ass
- `gates_render.py`: 出片前门禁(lyrics / timing / offset / coverage / health / calib): 追加时间轴与排版判据
- `glyphtrack.py`: 把一句的绘图事件分成字形位置, 注音和物象 (有 Name 标签按标签, 没有按几何)
- `kfx_gates.py`: 内容门禁入口: 字动, 密度, 逐字注音, 字号, 无卡片, 设计表; 判据见 references/gates.md
- `lyricsmap.py`: 从 lyrics.txt 与 timing.json 得到每句每字的注音与唱到时间
- `selftest_kfx_gates.py`: kfx_gates 自测: 合成小歌必须各自过或不过
