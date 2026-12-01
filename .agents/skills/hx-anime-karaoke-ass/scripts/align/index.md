# scripts/align 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `apply_fixes.py`: 把人工复核的修正应用到自动对齐结果, 并重算终点
- `calibrate_offset.py`: 歌词时间轴的**本地语音校准**: 把网络歌词(歌曲时间轴)对齐到手上这份视频
- `check_sync.py`: 音画同步自动体检: 找出"字先亮, 声后到"(抢拍)或"声先到, 字后亮"(拖拍)的音拍
- `separate_vocals.py`: 人声分离(demucs htdemucs_ft, CPU 可跑)
