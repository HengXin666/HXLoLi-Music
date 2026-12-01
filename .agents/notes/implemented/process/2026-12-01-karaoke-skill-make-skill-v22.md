# Agent Note: hx-anime-karaoke-ass 按 hx-make-skill 2.2 归位

Status: implemented

Decision-ID: karaoke-skill-make-skill-v22

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/skilldoc/gen_index.py`

## Problem

2026-11-23 起的新歌经验 (规则 1-48 与已否表) 全部堆回了 SKILL.md, 254 行, 和 impl, `kfx_README.md`, `shared/motion-judgment.md` 多处重复. 这违反 2026-10-02 步骤重构的约定: SKILL.md 只留步骤表, 一条判据只存一处. 第 11 步 `11-design-bible` 与第 39 步 `39-directions` 的契约从没入库, `check_steps.py` 报两项 FAIL. hx-make-skill 2.2 的三道门禁: validate --strict 433 项错误, prose 7604 项, 多数是没有指针的文件和中文标点

## Decision

规则按号下沉到各步的 `impl/` 与 `shared/`, 号码全 skill 统一, SKILL.md 只留开工前必读, 步骤表, 规则号索引与入口页. 已否表单独成 `shared/rejected.md`. 补回第 11, 39 步契约, 字段由 `scripts/judge/` 的判据与自测样例反推. 每个 `scripts/<目录>/index.md`, `assets/<目录>.md` 与各组 `steps/<组>/index.md` 的「本组文件」一节由 `scripts/skilldoc/gen_index.py` 生成, 说明取自文件头. 金样 `examples/mushoku_ed1/kfx/` 与 `scripts/studio/web/` 声明 frozen, 不过 prose 门禁. 范围只到文本与指针: check_layout 的代码体量与注释问题不在本次

## Alternatives considered

- 手写每个脚本目录的索引: 说明更准, 但 360 个文件每次增删都要人改, 很快过期
- Do nothing / reuse existing: 规则留在 SKILL.md 改动最小, 但每次触发都整篇读入, 重复的那份会过期, 门禁也一直红

## Consequences

SKILL.md 254 行降到约 140 行, check_steps, validate --strict, prose 三项通过, kfx_test 金样不变. 代价: 规则号成了跨文件的引用键, 移动规则要保号; 加删文件后要重跑 gen_index.py; check_layout 仍有存量违规约 1100 项待另行处理
