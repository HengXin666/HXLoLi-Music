# Agent Note: 验收台红线面板, 颜色黑名单命中由用户逐条豁免或改色

Status: implemented

Decision-ID: studio-redline-panel

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_check.py`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/server/redline.py`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/components/RedlinePanel.tsx`
- `.agents/skills/hx-anime-karaoke-ass/scripts/studio/web/src/lib/api.ts`

## Problem

2026-12-09 23:08, 用户: "主要是目前你这些所谓的黑名单, 都没有任何的对比, 或者说可视化不到位。能不能也加到这个审视台里面, 新加一列叫做'黑名单审视', '评审' 或者'红线' 之类的, 要我去确认? 不然不可视化, 我看不出来啊。"

kfx_check K5 只打一行文字. 黑名单是在 オンリー, 果てなき, 罪恶王冠 验收之后加的, 这三首现在 K5 失败, 用户看不到用了的色和黑名单色差在哪, 也没有地方记下 "这条保留". K5 同一个色只报第一句, 罪恶王冠 L40 / L41 被同色的 L38 遮住.

## Decision

- 验收台侧栏加「红线」标签 (多工程首页进入的每首歌页面里都有): 黑名单逐条 (色块, 色值, 用户原话与时间, 从 `kfx_check.BANNED` 的说明解析, 不另存一份); 这首成品的命中逐条, 同一句歌词用 "用了的色" 与 "黑名单色" 并排画在深底上, 带 ΔRGB, 行, 时间, 点行跳转; 豁免 / 改色 两个按钮; 标签上是待定条数.
- `kfx_check.k5_hits` 每 (句, 用色) 一条命中, 服务端和门禁共用它.
- 决定写 `scripts/kfx/kfx_redline.json`, 键为 ASS `[Script Info]` Title, 再按 "Lnn #RRGGBB". 门禁 K5 读同一份: 豁免打 "K5 exempt (user 时间)" 不算失败, 改色仍失败并注明.
- 服务端只接受这首真有的命中, 原子替换写文件.

## Alternatives considered

- 什么都不做: 最强理由是黑名单本身已经能拦新歌. 否: 用户明确说看不出来, 已验收的三首卡在门禁上没有出口.
- 复用现有标注 (review.jsonl): 最强理由是已有写入接口和界面. 否: 它按工程目录存, 门禁对发布库里的 ASS 读不到, 也没有用色 / 黑名单色的字段.
- 决定存在工程目录: 否. 发布库的 ASS 没有工程目录, 按 Title 存在门禁旁边两边都能读.
- 放宽 K5 距离或删掉黑名单色: 否. 用户要的是逐条确认, 不是放过整类颜色.

## Consequences

- 罪恶王冠 的命中从 4 条变 6 条 (L40 / L41 以前被同色遮住).
- ASS 改了 Title 后旧决定失效, 命中回到待定.
- 展示版 (pages) 只读, 不显示红线标签.
