# scripts/grid 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `beat_grid.py`: 从伴奏估计 BPM 与节拍相位, 输出十六分音符网格; 可把音拍起点吸附到网格(仅作建议)
- `check_timing_health.py`: 时间轴体检: 把"音拍被拖长/挤压"这类 CTC 塌缩问题变成可机械判据
- `grid_align.py`: 网格约束重对齐(快歌/齐唱专用): 每个音拍的起点只能落在节拍细分网格上
- `parity_cmp.py`: /// script
- `snap_timing.py`: 网格吸附 + 挤压段展开(自动修正 CTC 的两类典型错误)
