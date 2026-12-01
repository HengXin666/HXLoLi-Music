# Agent Note: 验收台接入 HX-UI 2 + 首页重做 (封面 / 最近编辑 / 版本历史 / 发布库目录树 / 发布到 static / 内封导出)

Status: implemented

Decision-ID: studio-hub-hxui

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/server/hubapi.py`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/vite.config.ts`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/main.tsx`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/components/HubActions.tsx`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/lib/timelineDraw.ts`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/shared/hubApi.ts`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/hub/HubApp.tsx`

## Problem

用户 2026-11-27: 验收台的 UI 要接入 HX-UI (HXLoLis/components/HX-UI) 的组件, 现代, 响应式; 同一首歌要能看到最近的 ASS 编辑位置与历史版本; 工程能直接归到发布库 (static); 发布库是成品, 要树形浏览; 工程按最近编辑排序并用歌曲封面或 MV 封面识别; 要能导出 MV + 歌词的内封视频 (投稿用, 先做朴素版); 所有 UI 用 React + TS, 单文件不超过 500 行, 禁止文本表情.
原状: 首页是 176 行手写 HTML + 字符串拼接 (hub_index.html), 用了 ✓ ✗ ● 这类字符当图标; 台子是自写 CSS 模块, Timeline.tsx 688 行; 历史版本 (saved-* / backup-* / .ass.bak-*) 只能去文件夹里翻; 发布要手动 cp + make.sh; 没有导出.

## Decision

- 前端: web/ 变成两个入口 (Vite 多页). index.html = 单首歌的台子, hub.html = 首页. 都建在 HX-UI 2 (@hx/ui 2.2.0, shadcn/ui + Tailwind v4) 上: ThemeProvider / Tooltip / Sonner / Badge / Button / Card / Tabs / Sheet / Dialog / Select / Switch / Progress / Collapsible / Skeleton, 图标统一 lucide-react. 依赖用仓库里 vendor/hx-ui-2.2.0.tgz (npm 12 默认拒绝远程 tgz, 与 HX-CF-Drive 的做法一致).
- 首页 (src/hub): 在做的工程按最近编辑排 (设计稿 / mkdesign.py / 各版本 ASS / 快照目录的最新 mtime, 并写出是哪个文件), 卡片封面依次取 工程 cover.* / folder.* > 发布库同名图 > MV 截帧 (20%-70% 六个时刻取 jpg 最大的一帧, 避开白场黑场, 缓存 dev/review/covers). 发布库是 static/music 的目录树, 同名 .ass / 音频 / 视频 / 图 / .bak 归成一首, fonts 目录与只有图片的素材不列.
- 版本 (src/shared/VersionsSheet): 一首歌的全部 ASS = 工程顶层 *.ass + saved-* / backup-* 快照 + 发布库文件名含歌名的 .ass 与 .ass.bak-*, 新的在前, 第一份标「最近编辑」. 历史版本用 /s/ver:<番>/<歌>|<仓库相对路径>/ 只读打开 (VersionProject: 用工程的音频 / 视频 / 字体, 不自动重建, 设计稿与位置不许写).
- 发布 (hubops.publish): 复制成 static/music/<番>/<名字>.ass, 名字默认沿用已发布的那份; 同名已存在先改名 .ass.bak-<时间>, 不覆盖不删; 发布库没有同名音频 / 封面时顺带复制; 默认跑 make.sh 重生成 playlist. 先 GET 预览计划, 确认后 POST.
- 导出 (hubops.export): ffmpeg 封装 mkv 到 dev/<番>/<歌>/export/, 视频流音频流 -c copy, ASS 作默认字幕轨, ASS 用到的字体作附件 (与台子字体检查同一口径). 默认台子时间轴 (base.mp4 + 台子放的音频), 另列工程里其它视频 / 音频并标画质最高 / 音质最好, 选了时间轴以外的源会提示可能错位. 没有 MV 用黑底 1080p.
- 图标: web/public/favicon.ico (16-64) / favicon-192.png / favicon-512.png / apple-touch-icon.png, 2026-11-27 晚按用户要求换成《乱世千金》封面 (dev/乱世千金倪亚/ときめきアン・ドゥ・トロワ/cover.jpg) 左边红发与白发两人的圆角裁切; 首页左上角原来的 HX 字块换成同一张图 (public/logo.png). 首页, 台子, 展示版共用.
- 接口都在 /api/hub/* (hubapi.py 只读, hubops.py 写盘与分发), app.py 只加了路由转发与注入; 单首歌页面带 /s/ 前缀调用也能命中 (route 按子串转).
- 台子: 顶栏状态签改成 HX-UI Badge / Button (Chip.tsx, data-testid 与 data-* 原样保留给 e2e), 加 回首页 / 版本 / 发布 / 导出; 侧栏标签换 HX-UI Tabs; 文本符号图标 (▶ ❚❚ ⟲ ▸ ✓ ⚠ →) 换 lucide. Timeline.tsx 拆出 lib/timelineRows.ts (轨道布局) 与 lib/timelineDraw.ts (静态层绘制), 688 -> 401 行. 台子变量 --accent 改名 --st-accent, 免得盖掉 HX-UI 的同名令牌.

## Alternatives considered

- 什么都不做 / 复用现有 hub_index.html 加功能: 最强理由是它能用而且零依赖 (python 直接发). 否决: 用户点名要接入 HX-UI 和 React + TS; 字符串拼 HTML 加上版本 / 发布 / 导出三个对话框会变成第二个难维护的前端. hub_index.html 保留为 dist 还没 build 时的后备.
- 首页单独一个前端工程: 否. 版本 / 发布 / 导出对话框首页和台子都要, 一个 Vite 工程两个入口才能共用 src/shared.
- 台子整体重写成 HX-UI 布局 (SidebarProvider / ResizablePanels): 否. 时间线 / 监视器是画布, 布局和零滚动条约束有 check_viewports 与 e2e 守着, 换外壳收益小风险大; 这次只换顶栏 / 标签 / 图标这类有现成组件的部分.
- 版本用 git 历史: 否. 成品 ASS 大多在 gitignore 的 dev/ 里, 真正的历史是 saved-* / backup-* / .bak-* 这些文件.
- 导出时直接选音质最好的音频: 否. 字幕对着台子时间轴调, 别的源 (例如另找的 flac) 开头可能差几百毫秒; 默认时间轴, 最好的那份只标出来让人选.
- 发布直接覆盖同名文件: 否. 发布库是网站的成品, 覆盖了就找不回; 改名 .bak 与现有习惯 (.ass.bak-kara1) 一致.

## Consequences

- 首页地址不变 (/ ), 但要先 `npm --prefix .agents/skills/hx-anime-karaoke-ass/scripts/studio/web install && npm --prefix ... run build`; 没 build 时自动退回老首页.
- 台子页面多了 Tailwind Preflight; 台子原有 CSS 模块不分层, 优先级高于它, 截图核对过布局没变. 新增的 UI 一律用 HX-UI 组件和语义令牌.
- dev/review/covers 是封面缓存, 可随时删. 导出文件在 dev/<番>/<歌>/export/ (dev/ 已在 gitignore).
- app.py 仍有 1400 行 (历史), 这次没拆; 新代码都在 hubapi.py / hubops.py (各 < 400 行).

## Verification

- 本机起第二个台子 (5391) 实测: /api/hub/projects 7 首按最近编辑排; 罪恶王冠 封面截帧避开了 35% 处的白场; 版本 7 份 (发布库 2 / 当前 / saved-v9c / backup 3), ver: 只读页 /api/project /api/ass/out /api/lyrics 200; 发布预览给出同名备份与封面复制; 导出 罪恶王冠 196 MB mkv, ffprobe 见 h264 + aac + ass + 4 个 ttf 附件, 下载接口 206.
- Playwright 截图: 首页 1440x900 与 390x844, 发布库树, 台子 1600x900, 版本抽屉, 发布 / 导出对话框, 无页面错误. `tsc -b` 与 `vite build` 通过.
