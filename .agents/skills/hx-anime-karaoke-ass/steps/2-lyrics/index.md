# 2 歌词校准

## 这一组只管歌词准不准

来源定级, 读音, 偏移, 人声分离, 音拍对齐, 逐字时间, 节拍网格, 人工校时, 排版校准. 每个音拍落在起音上才算过

| 子步骤 | 关心什么 |
|------|---------|
| `02-lyrics` | 来源定级, 标注, 读音基准 |
| `03-offset` | 用人声校准整体偏移 |
| `04-vocals` | 人声分离 |
| `05-align` | 音拍级强制对齐 |
| `06-kf-timing` | 逐字权威时间 |
| `07-grid` | 节拍网格与吸附 |
| `08-review-timing` | 人工校时与时间轴体检 |
| `09-ruby` | 注音高度实测 |

## 本组文件

每个文件一行, 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `02-lyrics/impl/format.md`: 歌词标注格式(lyrics.txt)
- `02-lyrics/impl/reading-basis.md`: 读音基准必须来自语音识别, 不是词典
- `02-lyrics/impl/source-ladder.md`: 歌词来源定级: 定序, 证据与各源实测可用性
- `02-lyrics/index.md`: 02 歌词: 来源定级 + 标注 + 读音基准
- `03-offset/impl/verdict.md`: `offset.json` 判 FAIL 时: 先分清"检出噪声"与"真剪辑差异"
- `03-offset/index.md`: 03 位置对齐校准(语音, 不靠画面)
- `04-vocals/index.md`: 04 人声分离
- `05-align/index.md`: 05 音拍级强制对齐(本地音频)
- `06-kf-timing/impl/collapse.md`: 长音造成的"字幕比声音慢几秒": 判据与修法
- `06-kf-timing/impl/pairing.md`: 逐字源与歌词行的配错: 三处失手模式
- `06-kf-timing/index.md`: 06 逐字权威时间(网络逐字歌词优先)
- `07-grid/index.md`: 07 节拍网格与吸附
- `08-review-timing/impl/kfx-timecheck.md`: kfx 工程的时间轴体检
- `08-review-timing/impl/lag-verdict.md`: 时间轴滞后: 判据与已知假阳性
- `08-review-timing/index.md`: 08 人工校时与时间轴体检(最花时间也最值钱, 必做)
- `09-ruby/index.md`: 09 排版校准(注音高度必须实测)
