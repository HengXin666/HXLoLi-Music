# scripts/source 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `bible_skeleton.py`: 从已有考据产物起一份设计圣经的骨架, 省去手抄. 只搬运, 不判断
- `cutout.py`: 抠图: 把 MV 帧 / 素材图变成带 alpha 的干净 PNG, 供 `\1img` 图片层用
- `fetch_anime_bg.py`: 抓番剧设定(原作背景)落成结构化证据, 供逐句特效设计引用
- `find_lyrics.py`: 歌词多源获取: **一律从网络取文本**, 并把"这份歌词从哪来"落成可校验的证据文件
- `find_source.py`: 多源搜番剧歌曲 MV, 按"像不像真完整版"打分排序
- `scene_timeline.py`: 镜头时间线: 从 MV 抽帧算主色与亮暗, 供背景层与色彩系统驱动
