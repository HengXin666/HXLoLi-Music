# Agent Note: 验收台首页红线总表, 全部歌的颜色黑名单命中一表审, 批量豁免 / 改色

Status: implemented

Decision-ID: studio-hub-redline

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/server/redline_hub.py`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/hub/RedlineBoard.tsx`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/lib/hashSeek.ts`

## Problem

2026-12-09 23:25, 用户: "这一点都不明显啊! 你专门在主页就列一个 table 项或者什么的单独列出来让我去审, 难道我还要一个一个点吗? 我有 1 亿条歌, 我一个一个去给你点吗?"

红线面板 (studio-redline-panel) 只在每首歌页面的侧栏里, 要审全部命中得逐首打开.

## Decision

- 首页加「红线」标签, 带待定数徽标; 有待定时标签上方一条红色横幅 "红线: N 条待你审 (M 首歌)", 点了进标签.
- 一张表列全部歌 (首页列的 dev/<番>/<歌>, 看台子显示的那份成品, hub.pick_ass) 的 K5 命中: 歌曲, 行, 时间, 歌词 (用了的色, 深底), 对比 (同一句用黑名单色 + 两个色块), ΔRGB, 用户原话与日期, 决定. 上面紧凑列黑名单本身 (色块, 色值, 原话, 日期, 命中 / 待定数).
- 默认只看待定; 按歌, 按黑名单色筛; 可按黑名单色分组 (组行可整组勾选); 行勾选 + 全选 + 批量 全部豁免 / 全部改色, 也可逐行.
- 点时间在新标签页打开这首: `/s/<番>/<歌>/#t=<秒>&tab=redline`, 歌页载入后跳到那一刻并打开红线侧栏 (lib/hashSeek.ts, 等 loadedmetadata 再 seek).
- 接口 `GET /api/hub/redline`, `POST /api/hub/redline {items:[{a,s,line,hex_used,banned_hex}], decision, note}`. 校验和原子写复用 redline.py (`check` / `save`): 每条都必须是那首成品真有的命中, 有一条不对整批不写.
- 扫描结果按成品文件 (mtime, size) 缓存在进程里: 没改过的歌每次只 stat; 只有有命中的歌才去取歌词面板的整句歌词.
- 两首歌 ASS Title 重名时决定会串 (决定按 Title 存), 表上标出来.

### 真实渲染截帧 (2026-12-09 23:50 起)

用户 2026-12-09 23:50: "你这不行啊, 你要配上当时的那个样式, 就是你要真实地做 ASS 渲染才行。" 原来 歌词 / 对比 两格是 CSS 给整句文字上色, 看不出那一刻的效果长什么样.

- 两格换成那一刻的真实渲染: render/render_octopus.py (定制版 libass, 与播放器同一个, `HXOCTO_ALPHA=1` 出透明字幕层) 叠在台子时间轴的片源帧上 (EDL 的 orig 段 / studio.json video / base.mp4 + video_offset; 没有片源用发布库 mp4, 再用封面, 再用深色底), 裁歌词带 (画面高 45%, 以这句 `\pos`/`\move` 的 y 中位数为中心), 小图 960 宽, 放大用 1920 宽.
- `GET /api/hub/redline/shot?a=&s=&line=&used=&banned=&mode=used|banned[&t=][&size=full]`. used = 成品原样; banned = 只把这句 (`ly:<行>`) 事件里的命中色换成黑名单色: 覆盖标签 `\c \1c..\4c` (含 `\t` 里的) 精确等于命中色的换掉, 样式色等于命中色的在事件开头补覆盖标签.
- 截帧时刻: 这句里带命中色的事件, 取各事件中点为候选, 选同时在场且可见度 (开头 `\1a`/`\3a`/`\alpha`) 总和最大的那一刻. K5 记的 t0 常是全透明的入场第一帧, 截出来看不到色. 总表每条命中带 `shot_t` (显示为 "截于") 和 `shot_v` (成品 mtime, 拼进图 URL).
- 渲染前把 ASS 裁成只含这批时刻在场的 Dialogue (28 MB 的 ASS 变几百 KB, 渲染结果相同), 贴图按原相对路径软链过去, 字体用导出同一口径 (hubops._fonts_for) 链进临时目录.
- 缓存 `~/.cache/hx-studio/redline/<sha1>.jpg|.full.jpg`, 键含 ASS 路径 + (mtime, size) + 时刻 + 模式 + 色 + 裁带 + 底图 (路径, mtime, 时刻). 2 个工人的线程池渲, 只占发请求的那个线程; 同一张图并发请求共用一次渲染; 失败 60 s 内不重试.
- 服务起来 (app.py main) 3 s 后后台线程把全部待定命中的两种图预先渲好: 同一首同一模式合成一次 render_octopus (一次浏览器); banned 模式只把彼此时刻上不同时在场的句子合批, 免得改色串到别的命中的图里.
- 网页: 两格是 `ShotImg` (等渲染时闪动占位, 失败显示原因), 下面保留色块与色值; 点图打开 `ShotLightbox`, 同一刻 原样 / 换色 两张全宽并排.
- 实测 (2026-12-10 00:00, 本机): 冷渲染一张约 5 s, 渲染期间 `/api/hub/projects` 4.8 ms 返回; 缓存命中 6-8 ms. 11 首里 8 条待定命中 16 张图预热 6 批. 果てなき L33 原样 / 换色两张图只在歌词那一块有差 (18128 像素差 > 12, 包围盒 627..1279 x 240..415), 罪恶王冠 L12 同样只差在歌词行.

## Alternatives considered

- 什么都不做: 最强理由是每首歌页面已有红线标签. 否: 用户明确说不要一首一首点, 命中散在多首歌里看不到全貌.
- 复用现有方案 (每首歌页面的红线标签, 首页只加跳转): 最强理由是不用新接口. 否: 还是逐首审, 不能跨歌批量.
- 首页每张工程卡片上加命中数: 最强理由是改动小. 否: 还是要点进去审, 不能批量.
- 前端逐首调 /s/<番>/<歌>/api/redline 拼表: 否. N 首 N 个请求, 每个还要构造 Project; 服务端一次扫完并缓存更快.
- 截帧用系统 ffmpeg 的 `subtitles=` 滤镜: 最强理由是一条命令出图, 不用开浏览器. 否: 系统 libass 不支持定制版的 VSFilterMod 标签 (`\1img` 等), 出图和播放器不一样 (render_octopus.py 的说明).
- 截帧在浏览器里用 SubtitlesOctopus 现场渲 (表里每格一个播放器): 最强理由是不用服务端缓存. 否: 每格都要加载整份 ASS (最大约 100 MB) 和字体, 首页几十条命中会卡死.

## Consequences

- 服务刚起后第一次打开首页红线要把每首成品扫一遍 (11 首约 4 s), 之后按 mtime 命中缓存 (毫秒级).
- 截帧缓存在仓库外, 成品一改键就变, 旧图不自动删 (每张 20-120 KB); 要清就删 `~/.cache/hx-studio/redline/`.
- 没预热到的命中 (已定的, 或预热后新出现的) 第一次看要等约 5 s 现场渲染.
- 展示版 (pages) 不显示红线标签.
- 每首歌页面的红线标签保留不变.
