# Agent Note: 字只生成一次; 唱到动作不藏字, 不再把字拼回一遍

Status: implemented

Decision-ID: kfx-reenter-built-once

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_reenter.py`

## Problem

2026-12-12, 用户 (issue #15, オラシオン): 部分字有出现动画 (像打字一样带一点抖动), 唱到中途, 已经显示出来的字又把出现动画播了一遍, 多余且干扰; 全曲很多处.

c913ee2 修掉了进场错开导致的闪现, 并认定 "剩下的中途藏字都是设计好的唱到动作 (negative, glitch, splitopen)". 这个前提是错的: 那些唱到动作正是重播. `kfx_verbs_ngnl10` 的 10 个唱到式 (negative glitch splitopen reform squeeze breathe zoomgrid cascade skew hollow) 在唱到时 `hide` 整字 0.18-0.36 s, 用字自己的像素画一个偏开的副本再收回原位, 观众看到的是字消失后由像素重新拼出来, 与 逐·<式> 的出现是同一种动作. 已发布 オラシオン 18 句 168 个字 (按生成器轨道) / 163 个字 (按渲染, 其余 5 个紧接着离场) 是这样. kfx_build `flash_errors` 只查唱到之前的藏字, kfx_check 没有任何门禁看唱到时的藏字, 所以一直放行.

## Decision

- 门禁 K10 (`kfx_reenter.py`, kfx_check 的渲染段调用): 每个歌词字只用它自己的事件单独渲染; 字身在静止格里达到最多的 60% 算生成完, 之后附近已经没有任何笔墨 (灰度 > 40 的像素不到最多的 10%) 算离开, 离开后又生成完即失败. 跳起, 滑走这类位移字仍在屏上, 不算.

## Alternatives considered

- 什么都不做: 否. 用户点名, 且 c913ee2 的前提已被渲染证伪.
- 复用现有 (把 `flash_errors` 的 0.5 s 阈值改小, 或让它也查唱到之后): 否. 它只读生成器轨道, 管不到已发布文件和其它生成路径; 判据要落在渲染出来的字上.
- (修正时) 把这 10 个唱到式换成别的不藏字的式: 否. 用户 v12 要求逐字式全部保留; 去掉藏字后动作还在, 只是字不再消失.
- (修正时) 藏字改成变暗: 否. 字暗下去再亮回来仍是一次重新出现.
- 按整行渲染测每个字的格子: 否. 实测相邻字的光晕 (bord 8, blur 10) 漏进格子, 163 处只测出 21-52 处.

## Consequences

- 已发布 オラシオン K10 163 处, kfx_check FAIL, 待生成器修正.
- 其它已发布曲目 K10 也有命中 (スターマイン L05 唱到碎成像素再拼回, 与本问题同类; 果てなき L08 創 蓄力砸入, L19 整组滑出画面再回来; ときめき 字跳出格子; 罪恶王冠 若干), 未改, 在 PR 里列出待用户定.
