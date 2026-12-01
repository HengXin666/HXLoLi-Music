# scripts/qa 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `calib_vector_gap.py`: 矢量件母题压字门禁的标定 (硬规则 10b): 在一批真实成品上量分布, 再定 FAIL / WARN 的分界
- `calibrate_ruby.py`: 用 libass 实测字形"墨迹"位置, 计算振假名 / 中文行的精确 y 坐标
- `check_fx_visible.py`: 检查特效到底看不看得见 补 validate_ass.py 管不到的那半边
- `check_lag.py`: 量"歌词比人声慢多少" 把可从音频测出的量一次测死, 以后不再重算
- `review_spectrogram.py`: 人工复核卡拉OK时间: 人声频谱(0-1500Hz, 看谐波=音符)+ 音拍起点竖线
- `snapshots.py`: 抽帧目检: 在指定时间点用 libass 渲染"视频+字幕", 拼成网格图. 可叠加 band 边框(--bands)检查特效范围
- `still_compare.py`: still 对照: 原版与本产物的同刻帧并排 + 分区读数
- `validate_ass.py`: ASS 特效字幕自动校验
