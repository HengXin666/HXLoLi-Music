# Agent Note: 贴图太大时不内联进 static/info, 播放器按路径从 CDN 取

Status: implemented

Decision-ID: ass-images-by-url

## Code

- `py/music/scanner.py`

## Problem

2026-12-01 用户反馈: 新歌 華鳥風月 (幽閉サテライト) 在主站播放时, 歌词用的是内置字体, `\1img` 贴图一张都不显示。

原因是 `static/info/5316fd6cd47c.json` 有 35.7MB。`ass_detail` 把 ASS 引用的 95 张 `kachou-art/*.png` (原始 25.5MB) 全部编码成 base64 写进 `assImageData`。jsDelivr 单文件上限 20MB, CF Workers 部署时也会去掉 25MB 以上的文件, 所以主站的 `loadTrackDetail` 拿不到这份 JSON。拿不到 JSON 就没有 `fonts`, 也没有贴图。而贴图原文件在 CF 和 jsDelivr 上本来就能单独取到。

另外, 流水线的 `[LoLi-Bot]` 提交用 `GITHUB_TOKEN` 推送, 不会触发 `deploy-cf-worker.yaml` 的 push, 新歌的 gz / 切片 / info 要等下次手动部署才上 CF。

## Decision

- 新增 `inline_image_data`: 贴图原始字节合计不超过 `ASS_IMAGE_INLINE_MAX` (2MB, 在 `config.py`) 才内联。超过时只写 `assImages`, 不写 `assImageData`, 并打印一行说明。
- 前端 (HXLoLi 仓库同日提交) 对 `assImages` 里没内联的路径, 按 ASS 所在目录拼出 `/static/...` 路径, 走与字体相同的多 CDN 竞速取回, 写进 Worker 虚拟 FS 后 `setTrack` 重载。
- 本次直接从 `static/info/5316fd6cd47c.json` 去掉 `assImageData` (35.7MB 降到 4KB), 其余字段不变。之后流水线重新生成时结果相同。
- `deploy-cf-worker.yaml` 增加 `workflow_run`: 流水线成功后再部署一次; 用 `concurrency` 排队, 不取消进行中的部署。

## Alternatives considered

- 什么都不做: 最强理由是小歌 (点兔 9 张图, JSON 718KB) 一直正常。否决: 贴图多的 kfx 成品会继续超过 CDN 上限, 字体和贴图同时失效, 而且没有任何报错。
- 复用现有方案, 把 info JSON 也切片或预压缩: 能绕过大小上限。否决: 每次播放仍要下载 35MB 并解码 base64, 比按需取原图慢, 也比原图大 33%。
- 全部歌曲都不内联: 改动最统一。否决: 已发布的旧版主站只认 `assImageData`, 小歌保持内联, 新旧前端都能显示。
- 贴图打包成 zip 或雪碧图: 要改 ASS 引用和前端解包, 收益不大。

## Consequences

- 点兔 (`cb0528c0674f`) 的 `assImageData` 与原来逐字节一致, 新旧前端都能用。
- 華鳥風月要等主站新前端上线后才显示贴图; 在那之前字体能正常加载, 贴图仍不显示。
- 贴图要能从 CDN 按路径取到: `static/music/**` 的 png 不能被 CF 部署去掉 (单张远小于 25MB)。
