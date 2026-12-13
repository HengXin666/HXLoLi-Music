---
name: hx-anime-karaoke-ass
disable-model-invocation: true
description: "为番剧与同人曲的 MV 制作字幕组级的卡拉OK 特效字幕 (ASS), 从找源, 歌词校准, 原作考据到 kfx 出片与验收"
---

# 番剧卡拉OK 特效字幕 (ASS)

目标: 一份堪比 PV 的特效歌词 ASS. 歌词卡得准 (每个音拍落在起音上), 排得稳 (注音贴字, 中文不抢画面), 特效有意义 (每句说得出对应哪个镜头, 哪句词义, 作品的哪个设定), 不越界 (只在歌词块外扩 5% 的框里)

**交付物是一个 ASS 文件.** MV 只是设计素材, 成品要在任意底片上成立, 不许依赖 MV 里的元素存活

## 开工前

- `shared/hard-rules.md`: 跨步骤铁律, 每次开工先读; 违反任一条都要返工. 第 4c 条是写作规范 (STE), 第 14 条是改动纪律
- `templates/song-brief.md`: 第 10 步填的歌曲调研模板. 进入 `4-kfx` 的每一步前重读工程里那份
- `shared/rejected.md`: 用户否决过的做法. 设计前读, 设计稿不许出现
- **优先: 每句先定逐字像素式, 再配字周围会动的东西** (规则 54 55 56, `steps/4-kfx/42-text-main/impl/read-first.md`). 用户认可的做法 (オラシオン v12), 比字外物象高一档: 设计稿每句先写 逐·<式>, 再写物象

跑任何脚本一律 `hx-karaoke <脚本>`, 不用裸 `python` 与 `uv run`

```bash
hx-karaoke --check                      # 体检环境与字体
hx-karaoke scripts/setup/setup_env.py   # 缺什么补什么, 幂等
```

工程放 `dev/<番名>/<歌曲名>/`, 发布到 `static/music/<番名>/`, 做法见第 00 步契约的「发布」. 用户审核通过前不 commit

## 这套 skill 是什么, 不是什么

**是** 一条可验证的流程骨架: 每一步有输入, 产物, 判据与过关条件, 再加一批带实测数字的坑. 判据定下限, 不定上限

**不是** 可以照抄的模板库. 数字是量级参照, 参数要从这首歌自己量出来. 每一步都是先量, 再决定, 再记下为什么. 觉得某条判据不适合这首歌, 在产物里写明理由, 不许因为不好过就删掉它

## 五组步骤

按顺序做, 每步的契约是它的 `index.md`, 四节: 只做这一件事, 命令, 产物, 过关条件. 同级 `impl/` 放本步的做法, 契约点名何时读. 组页列出组内全部文件

- `steps/1-source/index.md`: 第 1 组, 素材
- `steps/2-lyrics/index.md`: 第 2 组, 歌词校准
- `steps/3-anime-bg/index.md`: 第 3 组, 作品调研
- `steps/4-kfx/index.md`: 第 4 组, 特效设计与出片, 观众看到的东西全在这一组
- `steps/5-verify/index.md`: 第 5 组, 验收, 门禁, 目检, 盲审, 出片

| 步骤 | 关心什么 | 契约 |
|---|---|---|
| `00-env` | 环境, 字体, 设备, 工作区与发布 | `steps/1-source/00-env/index.md` |
| `01-source` | 多源找完整版 1080p MV, 清理画面 | `steps/1-source/01-source/index.md` |
| `02-lyrics` | 歌词来源定级, 标注, 读音基准 | `steps/2-lyrics/02-lyrics/index.md` |
| `03-offset` | 用人声校准整体偏移 | `steps/2-lyrics/03-offset/index.md` |
| `04-vocals` | 人声分离 | `steps/2-lyrics/04-vocals/index.md` |
| `05-align` | 音拍级强制对齐 | `steps/2-lyrics/05-align/index.md` |
| `06-kf-timing` | 逐字权威时间 | `steps/2-lyrics/06-kf-timing/index.md` |
| `07-grid` | 节拍网格与吸附 | `steps/2-lyrics/07-grid/index.md` |
| `08-review-timing` | 人工校时与时间轴体检 | `steps/2-lyrics/08-review-timing/index.md` |
| `09-ruby` | 注音高度实测 | `steps/2-lyrics/09-ruby/index.md` |
| `10-anime-bg` | 原作内涵, 元素表, song-brief | `steps/3-anime-bg/10-anime-bg/index.md` |
| `11-design-bible` | 设计圣经: 符号专属度, 角色色板, 逐句对位, 题材 | `steps/3-anime-bg/11-design-bible/index.md` |
| `39-directions` | 整曲方向与换番名检查, 定主菜与高潮 | `steps/4-kfx/39-directions/index.md` |
| `40-music-events` | 音乐事件表与卡点网格 | `steps/4-kfx/40-music-events/index.md` |
| `41-channels` | 副文本通道清点 | `steps/4-kfx/41-channels/index.md` |
| `42-text-main` | 主文本层: 出场, 唱中, 离场 | `steps/4-kfx/42-text-main/index.md` |
| `43-text-sub` | 副文本层 | `steps/4-kfx/43-text-sub/index.md` |
| `44-beat` | 卡点层, 跟音乐不跟字 | `steps/4-kfx/44-beat/index.md` |
| `45-bg` | 背景层: 镜头, 情感, 作品 | `steps/4-kfx/45-bg/index.md` |
| `46-image` | 图片层与物象 | `steps/4-kfx/46-image/index.md` |
| `47-color` | 色彩系统与字体配色 | `steps/4-kfx/47-color/index.md` |
| `48-thread` | 句间关联 | `steps/4-kfx/48-thread/index.md` |
| `49-generate` | 写设计稿, 用 kfx 出片 | `steps/4-kfx/49-generate/index.md` |
| `50-reverse` | 旁路: 只有成品时反推规格 | `steps/4-kfx/50-reverse/index.md` |
| `12-station` | 验收台: 按单元标注与修改 | `steps/5-verify/12-station/index.md` |
| `13-validate` | 硬门禁与自动校验 | `steps/5-verify/13-validate/index.md` |
| `14-inspect` | 真渲染器抽帧目检 | `steps/5-verify/14-inspect/index.md` |
| `16-blind-review` | 子代理盲审, 在出片之前 | `steps/5-verify/16-blind-review/index.md` |
| `15-render` | 封装出片 | `steps/5-verify/15-render/index.md` |

出片只用 kfx, 说明在 `steps/4-kfx/49-generate/impl/kfx.md`. 不许另写生成器

## 规则号

做 kfx 新歌的规则全 skill 统一编号, 别的文件按号引用. 每条在下面这一处, 不在别处重复

| 规则 | 在哪 | 管什么 |
|---|---|---|
| 1-6, 45, 47, 53, 66 | `steps/4-kfx/39-directions/impl/method.md` | 调研, 主菜与高潮, 递进, 高潮按段, 角色登场, 高潮大物件, 先设计完再渲染, 情绪时间线 |
| 7-8, 28-31, 40 | `steps/4-kfx/45-bg/impl/mv-action.md` | 逐句读 MV, 字演画面动作, 粒子, 大战, 换景, 精度 |
| 9-13, 20-22, 34-35, 51-52, 54-60, 63-64 | `steps/4-kfx/42-text-main/impl/read-first.md` | 出场与可读, 离场 (按句设计), 框, 字的动态 (不抖, 连续曲线), 每句样式, 注音, 每句逐字特效, 逐字像素式 (优先), 周围要动, 唱前不亮不闪 (门禁 K8 + K9 + flash_errors), 字只生成一次 (门禁 K10), 唱前不带唱后光晕 (门禁 K11), 本地跑渲染门禁限 CPU |
| 14-16, 49-50, 61-62, 65 | `steps/4-kfx/46-image/impl/motifs.md` | 物象做在字上, 字外物件要活着, 句间物象接力, 只画在下方字幕带 (门禁 kfx_band), 不撒装饰光点 |
| 17 | `steps/2-lyrics/08-review-timing/impl/kfx-timecheck.md` | 时间轴先查再做特效 |
| 18, 27 | `steps/1-source/00-env/index.md` | 播放链路, 重做旧歌备份 |
| 19 | `steps/4-kfx/40-music-events/impl/beats.md` | 全部卡点 |
| 23-25, 33 | `shared/hard-rules.md` 第 14 条 | 只改点名处, 快照, 新开关默认关, 否掉的一类全改 |
| 26 | `steps/5-verify/13-validate/impl/selfcheck.md` | 交付前自检与体积 |
| 32, 41, 43-44 | `steps/4-kfx/47-color/impl/legible-color.md` | 字体配色模板, 行色取角色, 颜色黑名单 |
| 36-39 | `shared/motion-judgment.md` | 音乐分层, 一帧到位, 三个数一个形状, 依据等级 |
| 42 | `steps/4-kfx/49-generate/impl/kfx.md` | 缩放绘图用中心局部坐标 |
| 46 | `steps/3-anime-bg/11-design-bible/index.md` | 开工先定题材 |
| 48 | `shared/art-lettering.md` | 艺术字, 字标, 逐字设计的用量与规矩 |

## 其余共用文件

- `shared/motion-judgment.md`: 设计动态时的判断, 设计稿写「分层」前读
- `shared/text-legibility.md`: 字体配色模板, 定配色前读
- `shared/art-lettering.md`: 艺术字, 字标, 画好的图, 做字的设计前读
- `shared/genres/index.md`: 题材两个轴和各题材规范的入口, 第 11 步读
- `shared/reference-library.md`: 人做的特效 ASS 的共同点, 调研时读
- `shared/judge-formats.md`: 判断档与剧本产物的格式, 填 `proj/judge/` 时查
- `shared/measure-frames.md`: 和参考比亮度, 厚度, 缺不缺东西时读
- `shared/calibration.md`: 门禁阈值的标定记录, 改阈值前读
- `shared/known-gaps.md`: 已知缺口, 遇到相同现象时查
- `shared/note-split-proposal.md`: 一篇 note 管多个目录时的拆分提案, 未实施, 维护 notes 时读

脚本按职责分目录, 每个目录的索引页列出全部文件; 每步契约点名要跑哪一个

- `scripts/accept/index.md`: 验收台后端: 冻结, 改代码核对, issues
- `scripts/align/index.md`: 偏移校准, 人工修正, 同步体检, 人声分离
- `scripts/assdoc/index.md`: ASS 最小读写与单元清单
- `scripts/assfx/index.md`: 旧逐句 fx 流程与验收台用的绘图库, 新歌不用
- `scripts/ctc/index.md`: 音拍级 CTC 对齐
- `scripts/gate/index.md`: 硬门禁, 歌词覆盖, 步骤契约体检
- `scripts/skilldoc/index.md`: 本 skill 的文件索引生成器
- `scripts/grid/index.md`: 节拍网格, 吸附, 重复段对比
- `scripts/judge/index.md`: 判断档, 剧本与设计圣经的判据
- `scripts/karetpl/index.md`: 执行别人成品里的模板程序
- `scripts/kf/index.md`: 网络逐字歌词与本地锚点融合
- `scripts/kfx/index.md`: 唯一生成器 kfx, 门禁与自检工具, 动作表与坑在 kfx_README.md
- `scripts/qa/index.md`: 注音定位, 越界校验, 频谱复核
- `scripts/render/index.md`: 真渲染器抽帧与出片
- `scripts/reverse/index.md`: 从无生成器的成品反推规格
- `scripts/selfreview/index.md`: 自审: 增量抽帧, 盲审, 重写预算
- `scripts/setup/index.md`: 环境, 字体, 算力设备
- `scripts/source/index.md`: 找源, 找歌词, 作品设定, 镜头时间线, 抠图, 圣经骨架
- `scripts/studio/index.md`: 浏览器验收台
- `assets/kanjivg.md`: KanjiVG 笔顺数据, 笔写类动作用
- `assets/octopus.md`: HXLoLi 定制 libass 的 WASM 副本, `render_octopus.py` 用

## 维护本 skill

改了步骤契约或任何 Markdown 后, 在仓库根跑

```bash
hx-karaoke skilldoc/gen_index.py   # 加, 删, 挪文件后重写索引页
hx-karaoke check_steps.py
uv run ../.agents/skills/hx-make-skill/scripts/prose_rules.py --check .agents/skills/hx-anime-karaoke-ass
uv run ../.agents/skills/hx-make-skill/scripts/validate_skill.py .agents/skills/hx-anime-karaoke-ass --strict
```
