# Agent Note: VBR MP3 在流水线里无损换成 MP4 容器, 修 Firefox 跳转后歌词偏移

Status: implemented

Decision-ID: music-vbr-mp3-remux

## Code

- `py/music/remux.py`

## Problem

HengXin666/HXLoLi#227 与 HengXin666/HXLoLi-Music#8: Firefox (用户主力浏览器, 160) 跳转带 Xing 头的 VBR MP3 时按 100 格 TOC 估字节位置, 实际声音与 `currentTime` 差几秒, ASS 歌词跟着错位. #7 用 libmp3lame 把 5 首 VBR 重编码成 CBR 320 临时修好, 但那是一次有损再转码.

用户 2026-12-09: "日后能不能把它规范化一下, 固定到下流水线上去? 能识别出这种音频的问题, 然后自动帮我转写, 更新可以吗?或者说, 保持原始不变, 最终部署的那种静态文件可能会分片, 你转也行啊。...主要是音质不要有变化就可以了。...那些 MP3 文件可能有些头部信息, 比如封面, 专辑信息之类的, 这些都要完整保留起来就可以了。"

## Decision

- `seekable_audio()` 判定 VBR: 首帧带 Xing / VBRI 头, 或逐帧码率不一 (带 Info 头的 CBR 不算). 结果按源文件 md5 缓存到 `.playlist_cache.json`
- VBR MP3 用 `ffmpeg -map 0:a [-map 0:v -disposition:v attached_pic] -c copy -map_metadata 0 -f mp4 -movflags +faststart` 原样拷码流进 MP4, 写到 `static/cdn/remux/<源文件相对仓库根的路径>.m4a`; 播放列表的 `audioUrl` 指向它, `id` / 元数据 / 封面仍取自源文件
- 产物路径含 `/static/music/<目录>/`, 主站按目录建树不用改; 文件名以 `.mp3.m4a` 结尾, 主站据此把格式标成 MP3
- 源文件 md5 不变且产物在就复用; `cleanup_unused()` 删掉本次没用到的产物. 转换失败用源文件
- `test/vite.config.ts` 本地测试页也代理 `/static/cdn/*`, 能播到产物 (字体子集原来也缺这条)
- `scripts/cdn-split.sh` 额外扫描 `static/cdn/remux/`, 超过 19MB 的产物同样切片 (非 AST 资源, 走 resource-review)
- `static/music/` 的源文件不动; #7 重编码的 5 首恢复为原始 VBR 文件

## Alternatives considered

- 什么都不做 / 保留 #7 的 CBR 320: 最强理由是已经修好且 CBR 在各浏览器都准. 否决: 每首新 VBR 都要人工发现再转, 且 libmp3lame 重编码是二次有损, 违背 "音质不要有变化"
- 流水线自动把 VBR 重编码成 CBR 写回 static/music: 复用 #7 的做法, 前端零改动. 否决: 同样是有损再转码, 还会改写用户的源文件
- 解码成 FLAC: PCM 与原 MP3 解码结果一致, 跳转也准. 否决: 体积是原来 4 到 5 倍, 大多要切片下载, 不能边下边播
- 去掉 Xing 头只留码流: 也不重编码. 否决: Firefox 会按首帧码率估时长和位置, 误差更大
- 复用 `audioWebUrl` (网页版副本) 字段: 主站已支持. 否决: 主站会给它挂 "无损" 开关并标 AAC, 切到 "无损" 又回到会偏的 VBR 原文件

## Consequences

- 实测 (用户机器, WebAudio 截 `<audio>` 实际送出的 PCM 与整首解码结果互相关, 每首跳到 3 到 300 s 共 12 到 14 个点; 数值含约 -0.05 s 采集延迟): Firefox 160 下 5 首 VBR 原文件最大偏差 0.58 / 4.73 / 4.51 / 7.88 / 4.51 s, 换容器后全部 ≤ 0.081 s, 与 #7 的 CBR (≤ 0.046 s) 同一量级; Chromium 158 下 VBR 原文件 1.08 s, 换容器 ≤ 0.09 s. Blob URL 与直链 (服务端不支持 Range) 结果一致. 换容器前后音频包 md5 一致, 解码 PCM md5 一致
- 产物比源文件大不到 1% (MP4 sample table); 5 首合计约 34MB, 部署产物里源文件与产物各一份
- MP4 不能承载的 ID3 帧 (少见的私有帧) 只留在源文件里; 常用标签 (标题, 歌手, 专辑, 专辑歌手, 年份, 音轨号, 流派, 注释, 编码器) 映射成 MP4 元数据, 取值不变; 封面作为 attached_pic 码流原样拷贝, 逐字节一致
- CI 的 ffmpeg 版本变化不会重写已有产物 (只在源文件变化时重转)
