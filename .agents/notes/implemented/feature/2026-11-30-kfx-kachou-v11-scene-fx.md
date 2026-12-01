# Agent Note: 華鳥風月 kfx v11-v14: 程序绘制的场景特效 效

Status: implemented

Decision-ID: kfx-kachou-v11-scene-fx

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_verbs_kachou6.py`

## Problem

華鳥風月 v9 的物象是画好的图 (`景`), 摆上去后只摇, 用户 2026-11-30 说像贴纸, 而且不要复用. 物象要随演唱生长, 每次出现都不一样. v14 前用户又否掉了相机取景, 满屏飞刀和静止的酒杯 (22:43: "相机出戏", "后面四处飞刀没意思", "喝酒的是静止酒杯, 要丰富")

## Decision

新动词 `效·<法>·<秒>·<秒>`: 场景特效全部程序绘制, 每次出现按起始秒数定种子, 不压字, 留在 K2 框内. 会随演唱生长的 (藤 唱到一个字开一朵花, 灯 逐个亮起) 优先. v14 把取景换成 羽 (天狗之风), 飞刀换成 怀表 (时停与恢复), 酒杯换成会倾注的 酒, 重的 树 降到 15 fps 烘焙. 动作表见 `kfx_README.md` 的 v11-v14 行, 规则见 skill 的规则 49 50

## Alternatives considered

- 继续用画好的图加摇摆: 图更精细, 但只能摆着, 不能随唱生长, 也做不到每次不同
- Do nothing / reuse existing: 沿用 v9 的 景, 改动最小, 但正是用户说像贴纸的那一版

## Consequences

物象会动, 会长, 每次不同, 和字有交互. 代价: 全曲事件数与体积上涨, 成品 107 MB, 发布前要坐标取整才能进 git (81 MB)
