# scripts/ctc 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `align_ctc.py`: 音拍级强制对齐(CTC Viterbi): 分离人声 + 平假名 wav2vec2 → 每个音拍起止
- `ctc_read.py`: /// script
- `emis.py`: CTC 后验的读取与"听到的音拍 vs 歌词音拍"相似度
