# Agent Note: 验收台网络优化 (gzip / 304 / 监听队列 / 大块发送)

Status: implemented

Decision-ID: studio-net

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/server/net.py`

## Problem

用户 2026-11-27: "顺便你优化一下网络". 台子的大头是 10-50 MB 的 out.kfx.ass 与几 MB 的画像 / 歌词 JSON, 以前每次原样整份发 (Content-Encoding 没有), 静态文件没有 ETag, 监听队列是 ThreadingHTTPServer 默认的 5, 文件按 64 KB 一块写.

## Decision

- net.py: 文本类响应 (JSON / ASS / html / js / css / wasm) 在浏览器接受 gzip 时压缩发, 压缩结果按内容标签缓存 (上限 192 MB); 小于 1 KB 不压; 音频 / 视频本身已压缩, 不压.
- send_file 带 ETag (mtime + 大小), 无 Range 时 If-None-Match 命中回 304; Range 照旧 206; 每次写 1 MB.
- send_text 的 304 逻辑并进 net.not_modified; send_json 仍 no-store, 只加压缩.
- Server.request_queue_size 5 -> 128 (页面一开几十个并发请求: 字体 / 贴图 / 接口).

## Consequences

- 台子进程多占最多 192 MB 内存放压缩缓存.
- 第一次请求大 ASS 多花几十毫秒压缩, 之后命中缓存.

## Alternatives considered

- 什么都不做: 本机回环下几乎无感. 否决: 用户走隧道或局域网看时 10 MB 级的 ASS 每次重载都整份传.
- brotli: 否. 标准库没有, 要多一个依赖; gzip 已经把 10.2 MB 压到 0.84 MB.
- 换 uvicorn / aiohttp: 否. 动作太大, websocket 与路由都要重写.

## Verification

- 2026-11-27 本机: 果てなき風の軌跡さえ out.kfx.ass 10,233,761 B -> gzip 843,108 B (首次 61 ms, 命中缓存 12 ms); 带 ETag 再请求 304; base.mp4 Range 0-99 仍回 206.
