# Agent Note: 音乐与歌词只走 CF 纯静态资源, 歌词 .gz 预切分片

Status: implemented

Decision-ID: music-static-cdn

## Code

- `scripts/cdn_split_gzip.py`

## Problem

2026-12-03 用户需求: 主站加载歌曲和歌词不消耗 Workers 额度, 歌词要压缩, 下载要并行, 断网后能续传, 浏览器要能缓存。

- jsDelivr 对 HXLoLi-Music@<tag> 的很多文件返回 403 "Package size exceeded the configured limit of 50 MB", 主站只能用 CF 节点 https://hxloli-music.woa.qzz.io。
- `deploy-cf-worker.yaml` 带 `main = "./worker.js"`。没命中静态文件的请求 (hx-cdn-forge 探测不存在的 info.yaml / info-zip.yaml) 和所有 OPTIONS 都会跑脚本, 计入 Workers 额度。
- CF 静态资源忽略 `Range`, 总是返回 200 整个文件, 靠 Range 的并行和续传在 CF 上不成立。
- CF 默认 `Cache-Control: public, max-age=0, must-revalidate`, 每次重播都要回源校验。

## Decision

- 部署成纯静态资源 Worker: `wrangler.toml` 没有 `main` 和 `binding`, `[assets]` 只有 `directory` 和 `not_found_handling = "none"`。404 和 OPTIONS (405) 都由静态资源层直接返回, 不跑脚本。
- `_headers` 给 `/*` 加 `Access-Control-Allow-Origin: *` 和 expose 头; `/static/*` 加 `Cache-Control: public, max-age=604800`; `/playlist.json` 用 `public, max-age=300`。主站给每个 CF URL 加 `?v=<MUSIC_CDN_TAG>`, 静态资源忽略查询串, 换 tag 就换浏览器缓存键。
- `cdn-compress.sh` 压完 .gz 后调 `cdn_split_gzip.py`, 把每个 `static/cdn/gzip/<m>/<file>/<file>.gz` 用 `hx-cdn-split --prefix static` 切到 `static/cdn/all/cdn/gzip/<m>/<file>/<file>.gz/` (`info.yaml` + `<i>-<file>.gz`)。单片最大 1MiB; 不足两片的对半切, 保证每个 .gz 都有 `info.yaml`。主站用 `reqByCDNAuto('/static/cdn/gzip/<m>/<file>/<file>.gz')` (splitStoragePath `static/cdn/all`, mappingPrefix `static`) 并行下分片, 再 gunzip。
- 幂等: `.gz` 的 sha256 与分片目录 `.cache.yaml` 的 `sourceHash` 一致就跳过; 不一致先删整个分片目录再切, 不留旧分片; 对应 .gz 已不存在的分片目录整个删掉。
- 保留部署前删除超过 25MB 文件的步骤。
- `scripts/cdn-compress.sh` 与 `.github/workflows/deploy-cf-worker.yaml` 是非 AST 资源, 由本 note 的 Decision 描述, 走 resource-review。

## Alternatives considered

- 什么都不做: 最强理由是 CF 节点现在能用, 静态文件命中时本来就不跑脚本。否决: 探测 404 和 OPTIONS 仍跑脚本计额度; 浏览器每次重播都回源; 大歌词只能整文件下, 断网从头再来。
- 复用现有 Worker 脚本, 只加缓存头: 改动最小。否决: 只要有 `main`, 未命中的请求就会跑脚本, 额度问题还在。
- 复用 Range 并行 (forge 的 info-zip.yaml 路径): 不用新产物。否决: CF 静态资源忽略 Range, 每个 Range 请求都返回整个文件, 并行反而多下 N 倍。
- 直接切原始 .ass 不压缩: 产物更少。否决: 歌词压缩率约 1/5 到 1/10, 不压缩传输量大好几倍。
- 小 .gz 不切, 让主站 404 后直接 GET: 少约 5MB 产物。否决: 每首小歌词多一次 404 往返, 前端要两套路径。

## Consequences

- 仓库多出 `static/cdn/all/cdn/gzip/` 下与 `static/cdn/gzip/` 等大的分片 (约 43MB), 每次 .gz 变化分片跟着重写。
- 预检请求 (OPTIONS) 现在返回 405, 主站请求 CF 时不能带触发预检的自定义头。
- 用户直接推 `static/**` 而流水线没出新 tag 时, 已缓存的客户端最多晚 7 天看到新文件。
- hx-cdn-compress 从不更新已存在的 `.cache.yaml`, 每次流水线都会重压所有 .gz; 同一版本 Node 输出不变, 分片不会被重写, 换 Node 版本时 .gz 和分片会一起变。
