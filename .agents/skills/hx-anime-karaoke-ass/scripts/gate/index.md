# scripts/gate 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `check_gates.py`: 门禁: 把这套流程里**不许跳, 不许悄悄降级**的步骤变成可失败的检查
- `check_lyrics_coverage.py`: 歌词覆盖审计: 拿**网络完整歌词**当参照, 反查本地 lyrics.txt 有没有漏句
- `check_motif_mono.py`: 门禁: 一句只许一套主母题 (known-gaps #14), 并核对设计中间表示与生成结果一致
- `check_steps.py`: Step contract check: the skeleton under must hold, not only read well
- `coverage_sources.py`: 歌词覆盖审计的**证据读取**: 网络歌词, 本地歌词, 跨源边界, CTC 假名密度, 人声能量
- `gates_meta.py`: 设计前门禁(source / background / notes / elements / design): 只读工程文件, 不碰 ass
- `gates_render.py`: 出片前门禁(lyrics / timing / offset / coverage / health / calib): 追加时间轴与排版判据
