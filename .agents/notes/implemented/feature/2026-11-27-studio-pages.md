# Agent Note: 验收台静态展示版 (GitHub Pages, 只放发布库成品, 只读) + 首页去掉 "在做的工程"

Status: implemented

Decision-ID: studio-pages

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/server/pages_export.py`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/lib/base.ts`

## Problem

用户 2026-11-27: 验收台页面去掉视频 (或者在线加载) 就能直接部署到 GitHub Pages, 里面放成品项目. MV 不能在线加载: 要么外链, 要么不渲染, 告知只能在本地运行, 给黑屏就行. 首页里 "在做的工程" 这类说法要换掉, 不要让人觉得已经放进 static 的东西还在进行中.
原状: 台子每个画面都靠 python 服务现算的接口 (/api/project, /api/profile?which=, /api/ass/out ...) 和 /api/watch 推送, 纯静态托管打不开; 首页标签写 "在做的工程".

## Decision

- 首页标签 "在做的工程" 改成 "工程" (dev/ 下的, 发布过的也在里面), 注释同步.
- 展示版 = vite build --mode pages (base 为仓库子路径, 默认 /HXLoLi-Music/, 输出 dist-pages/) + server/pages_export.py. 导出脚本在进程里起一个多工程验收台 (同一份 app.py), 按页面会读的接口逐个 GET 存成文件, JSON 里的地址改写成站点内地址; 查询串并进文件名 (profile?which=out -> profile@which=out), 前后端同一条规则 (base.ts staticKey / pages_export.static_key).
- 只放发布库 (static/music) 里有 ASS 的歌, 地址不带 "static:" 前缀; dev/ 工程不进. octopus (定制 libass) 与字体全站一份.
- 前端 PAGES 模式: fetch 包一层, 非 GET 一律拒绝 (只读); 不连 /api/watch; 首页只有 "作品" 一个标签, 标题 "HXLoLi-Music 字幕作品"; 台子不显示版本 / 发布 / 导出, 顶栏标 "展示版 · 只读"; 监视器黑屏并写 "MV 仅在本地运行 · 这里只渲染字幕". explain / hit / events 这类按选区现算的接口不提供 (取不到时面板照常报错).
- 部署在本机做: studio/pages.sh 构建 + 导出, --push 把站点作为 gh-pages 的单个提交强推 (不留历史). 不用 Actions: 定制 libass (assets/octopus) 与 skill 字体不在 git 里, CI 拿不到.

## Consequences

- 发布库换了 ASS 要重跑 pages.sh 才会更新展示版; 展示版不自动跟.
- 站点体积随发布库涨 (现在 436 MB, Pages 上限 1 GB, 单文件 100 MB): flac 与 20 MB 级的 ASS 是大头.
- 前端新增读接口时要同时加进 pages_export.SONG_EPS, 否则展示版那块是空的.

## Alternatives considered

- 什么都不做, 只在本地看: 最强理由是零维护. 否决: 用户要拿成品出去展示.
- MV 放 Release 或外链在线加载: 否. 用户明确不要在线加载 MV; 体积也大 (单个 33 MB 起).
- Actions 里构建: 否 (见上, 依赖不在仓库); 等 octopus 与字体进 git 后可以换.
- 前端改成直接解析 ASS 自己算画像 / 歌词: 否. 那是第二份实现, 与本地台子会漂; 导出现成接口的结果保证两边一模一样.

## Verification

- 2026-11-27 本机: pages_export 导出 15 首, 301 个文件, 436 MB, 无超过 100 MB 的文件; python -m http.server 挂在 /HXLoLi-Music/ 下, playwright 打开首页 (作品树正常) 与 無職転生 オンリー (libass 就绪, 黑屏 + 说明, 波形 / 时间线 / 歌词正常). 唯一 404 是没有参考画像的 profile@which=ref, 与本地服务一致.
