# scripts/judge 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `__init__.py`: Python 模块
- `bible_io.py`: 作品设计圣经的共用读取. 产物在 proj/bible/, 格式见
- `blind_bible.py`: 专属性盲审: 只给设计, 不给番名, 看审稿人能不能认出作品
- `c_arc.py`: arc.json 判据: 全曲剧本. 强度预算 + 每句角色/构想/锚点 + 句间状态. 格式见
- `c_bar.py`: bar.json 判据: 定标. 格式见 的 bar 一节
- `c_bible.py`: 设计圣经前四份的判据: symbols / characters / scenes / lyric-map. 只查能机械证伪的项
- `c_concepts.py`: concepts.json 判据: 高光句发散. 每个高光 2-3 个不同构想, 选一个, 落选的写理由. 格式见
- `c_directions.py`: 整曲设计方向 (directions.json) 与落地追溯 (landing.json) 的判据
- `c_shots.py`: shots.json 判据: 视频元素, 逐镜头. 格式见
- `c_style.py`: style.json 判据: 风格表. 每条都要指向一条证据 (原作或 MV 的具体画面). 格式见
- `c_visual.py`: lines.visual.json 判据: 歌词视觉化, 逐句. 格式见
- `check_bible.py`: 作品设计圣经判据. 产物在 proj/bible/, 格式见
- `check_judge.py`: 判断档与剧本产物的判据. 产物在 proj/judge/, 格式见
- `common.py`: 判断档产物的共用读取与结果收集
- `selftest_bible.py`: check_bible 自测: 造一个 4 句的玩具工程. 合格版必须 0 FAIL, 每个坏版必须在指定项上 FAIL
- `selftest_judge.py`: check_judge 自测: 造一个 6 句的玩具工程. 合格版必须 0 FAIL, 每个坏版必须在指定项上 FAIL
