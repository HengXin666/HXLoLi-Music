# scripts/kf 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `align.py`: `align` 阶段: LDDC 逐字形状 + 本地 CTC 行首 -> 音拍级时间轴, 并写融合报告
- `fetch.py`: `fetch` 阶段: 用 LDDC 抓网络逐字歌词 -> kf.json (可多源投票)
- `kf_timing.py`: 逐字权威时间轴(kf): 用 LDDC 抓网络逐字歌词, 与本地音频的行首锚点融合, 产出音拍级 timing
- `pool.py`: 整曲字符池兜底: 逐行匹配失败时, 在全局字符序里定位本行
- `shape.py`: 句内形状: 把 LDDC 的**字级**逐字时间摊到本地歌词的**音拍**上, 得到相对首音拍的时间
- `verify.py`: `verify` 阶段: 把 kf 融合稿与人工终稿逐音拍对比, 列出偏差最大的那些
