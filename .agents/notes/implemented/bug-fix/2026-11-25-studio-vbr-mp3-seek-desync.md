# Agent Note: 验收台 VBR mp3 seek 后声音与字幕差 3~4 s

Status: implemented

Decision-ID: studio-vbr-mp3-seek-desync

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/server/app.py`

## Problem

用户 2026-11-25 (此前也说过 "3:39 起完全对不上"): 罪恶王冠 后半段歌词在验收台延迟至少 5~10 s. 上一轮只修了几百毫秒级的逐字误差.

## Decision

- 查清: 台子的时钟是 `<audio>.currentTime`, 声音来自工程 song.*, 视频 (base.mp4 -> base_raw.mp4) 静音并跟着音频时钟, video_t = song_t (无 studio.json / mv.edl.json / judge/shots.json). song.mp3 是 `ffmpeg -q:a` 从底片转出的 VBR mp3 (171 kbps, 带 Xing).
- 时间轴没错: song.mp3 与底片音轨逐 5 s 窗互相关, 全程 0.00 s; 人声分轨与 song 0.000 s; CTC 贪心识别与 timing.json 逐句对得上 (含 3:39 桥段). offset.json 只是 lrc 与起音的校准记录, 台子不用它.
- 真因: 用户用 Firefox (机器默认浏览器). 真 Firefox 160 里用 WebAudio 截 `<audio>` 实际送出的 PCM 与 song 互相关, 对比 currentTime (扣掉 -0.48 s 采集延迟): VBR mp3 seek 后 120 s 处 -0.3 s, 219 s 处 -2.7 s, 250 s 处 -2.7 s, 285 s 处 -3.9 s (声音比字幕晚), 连续播放不漂 (Chromium 连续 305 s 恒定, seek 误差 ~1 s). 同一工具测 song.m4a (底片 AAC 直拷) 与 CBR mp3: 全程误差 < 0.03 s.
- 修: 工程放 song.m4a (`ffmpeg -i base_raw.mp4 -vn -c:a copy -movflags +faststart song.m4a`), `audio()` 改为 m4a > flac > wav > mp3; 重启了 5390 的台子.

## Alternatives considered

- 什么都不做 / 让用户别拖进度条: 否. 拖到后半段看是验收的常规操作; 连续播放也要从头等 3 分多钟.
- 改 timing.json / offset 把后半段整体挪 3 s: 否. 时间轴对底片是准的, 挪了以后出片 (ffmpeg/libass 用帧时间) 反而错; 而且误差随 seek 位置变, 不是常数.
- 把 song.mp3 转 CBR: 可行 (实测准), 但又是一次有损转码; m4a 直拷与画面同一音轨, 零损失.
- 前端改用视频自带音轨当时钟: 改动大, 且无视频的工程仍要音频时钟.

## Consequences

- 罪恶王冠 工程多了 song.m4a (13 MB), song.mp3 保留 (kfx_sync / timecheck 读的仍是 stems 与 song.*). 其它只有 song.mp3 的工程照旧可用, 但同样有 seek 误差, 新工程按 README 先放 m4a.
- 复核脚本当时在 .hxw/gca/ (probe.js 走台子页面 + Chromium; fft/ 是一页静态测试 + 真 Firefox), 不在仓库里; 2026-11-26 按用户要求清理过程文件时已删除.
