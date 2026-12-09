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

## Alternatives considered

- 什么都不做: 最强理由是每首歌页面已有红线标签. 否: 用户明确说不要一首一首点, 命中散在多首歌里看不到全貌.
- 复用现有方案 (每首歌页面的红线标签, 首页只加跳转): 最强理由是不用新接口. 否: 还是逐首审, 不能跨歌批量.
- 首页每张工程卡片上加命中数: 最强理由是改动小. 否: 还是要点进去审, 不能批量.
- 前端逐首调 /s/<番>/<歌>/api/redline 拼表: 否. N 首 N 个请求, 每个还要构造 Project; 服务端一次扫完并缓存更快.

## Consequences

- 服务刚起后第一次打开首页红线要把每首成品扫一遍 (11 首约 4 s), 之后按 mtime 命中缓存 (毫秒级).
- 展示版 (pages) 不显示红线标签.
- 每首歌页面的红线标签保留不变.
