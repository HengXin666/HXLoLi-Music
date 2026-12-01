# Agent Note: 華鳥風月 kfx v4 (MV 的卡片 灯笼 取景框 天色 镜 金棒)

Status: implemented

Decision-ID: kfx-kachou-v4

## Code

- `.agents/skills/hx-anime-karaoke-ass/scripts/kfx/kfx_verbs_kachou2.py`

## Problem

用户给 v2 打 20/100, v3 试做 "粗糙, 元素与原作无关, 華鳥風月 盖印设计莫名". 要求先逐帧读 MV, 答清创作背景与情感, 设计过目后再写代码. 2026-11-29 04:21 用户看过 design.v4-draft.md 后说 "直接开始做".

## Decision

- 新动作都照 MV 里那一帧在做的事, 由字自己做: 卡 (MV 四次 華鳥風月 卡片, 每字一人一花, 逐字换装), 刻纹 (1:00 悔悟棒菱格), 灯晕 (3:31.5 屋台灯笼, 小町 搂住 映姫), 取景 (3:50 文 的取景框), 天色 (4:09-4:15 夜到黎明一镜到底), 镜面 (5:05.5 浄玻璃の鏡 爆白), 石面 (1:56 地藏), 金棒 (5:37 写满小字的金色悔悟棒, 全曲唯一的字外物件).
- kfx_verbs_hope._fade_others 跳过 _free 事件 (金棒 不随 光收 淡掉); 其它 6 首重建 md5 不变.
- 换装都走现有的 g.looks (kfx_verbs_mvact.dress), soft 不白闪; 只有 镜面 第一帧白闪.

- v4.1 (用户 04:52: "配色太难看, 字体边缘调得太大, 字都看不清, 全都粘在一起; 特效都集中于战斗"): kfx_song 皮肤 雅 的外边 6.5 -> 3.0 px, 行色带 4.5 -> 2.4 px (只有本曲用 雅); 本模块换装 bs 0.55 halo 0.7, 填色近白; 刻纹 点 2.3 px 间距 8; 金棒 加宽, 字号 13.
- v4.2 (用户 16:44: 白填加亮蓝边看不清; 意象太少; 歌词不灵动, 参考 乱世千金; 文件大小无上限): 皮肤 雅 唱后 = 饱和色填 + 深色带; 换装 fill 0.3 white, edge 0.5 black; kfx_check K4 去掉上限 (只留 < 15 MB 警告); SKILL 26 体积条与 SKILL 35 改写 (陪衬动态每组都要有).
- v4.3 字体配色模板 (用户 16:51: "有些字根本就看不清楚, 去学习市面上的优秀作品 ... 做成模板化"): 新增 shared/text-legibility.md (出处: Aegisub typesetting 文档, unanimated ts-styles, Karaoke Mugen, WCAG 高对比歌词文), kfx_legible.py (palette), kfx_legibility.py (验收: 字事件 填 vs 边 WCAG 比); 皮肤 雅 与 kachou2 look 改用 palette; kfx_build cn_events 在 全局 `字体配色: 模板` 下边色取 palette (DEFAULT legible=False, 其它歌逐字节不变, 6 首 md5 核过); SKILL 43 + 自检条加 kfx_legibility; kfx_README 两行.
- 17:20 用户否: 0:55 映姫登场 配色紫 + 朴素, 未按 SKILL 4/6/7 做. SKILL 加 44 (行色先取角色) 45 (角色首次登场全套) 46 (题材规范), 已否表加 5 行; 新建 shared/genres/ 七份草案. L05 v5 方案与全曲换色方案在 dev/东方/華鳥風月/plan.v5.md, 等用户过目, 未动代码.
- v5 (17:35 用户 "对的" 同意 plan.v5.md): 新模块 kfx_verbs_kachou3 (雷劈 金镜 花爆 棒身 菊轮; 棒身 不叫 悔悟棒, 那是 kfx_verbs_eiki v3 的挥棒), 注册进 kfx_verbs.py, README 加一行. design.md: L05 重写 (51.99 雷劈显形 -> 金镜 -> 53.33 花爆 -> 唱到成棒, 拍上热光, し 菊轮, 59.4 冷成深金); 紫系行色按角色换 (L04 L07 L08 L25 L30 藏青 #1A4080, L05 朱金, L06 金, L11 辉夜 桃, L26 魔理沙 黑金, L31 妖梦 若緑); 卡片 L08 L20 L29 改角色色. 门禁 PASS, legibility 0 <4.5, kfx_test ALL PASS, residue 只剩 L36 金棒. 审片 review/v5 (12 fps 51.5-61.25) review/v5c (换色各句). 快照 saved-v5-pre / saved-v5.
- v6 (18:33 用户: 元素精美可以, 字体换 2 号, 艺术字出场就有特效, 卡片配意象卡点): 日文字体 ZenOldMincho-Black (OFL, 放进工程 fonts 与 static fonts); 新动词 艺字 花图 (kfx_verbs_kachou3); kfx_glyphart.comps 认 g.font; kfx_check 加 K7 (\1img 只许 fx 事件, 图要在, 矩形=图尺寸). 图 (generate_image 照 MV 帧画, 抠绿) 在 dev/东方/華鳥風月/art/a_*.png: 白菊 悔悟棒 牡丹 白百合 稻穗 花菖蒲. L05 正しさ 艺字·金·大 + 白菊/悔悟棒 图; L08 卡 #1 每字卡点写出 + 卡上的花. 审片 review/v6 (render_octopus, 黑底). 快照 saved-v6-pre / saved-v6.

## Alternatives considered

- 什么都不做, 复用现有方案 (v3 的 开花 落英 尺 天秤 盖印 断台): 最强理由是已写好且过 kfx_test; 否, 用户逐条否决, 说粗糙且与原作无关.
- 复用 快切: 它按每个字唱到的时刻换色, 卡片的时刻是画面切点, 不跟唱; 否.
- 金棒 做成字后横条: 原大看是下划线 (坑 6 39 40); 改成行尾竖立.

## Consequences

- 金棒 标 _free, 活过行尾到 5:44 logo 前, 仍在歌词框内.
- 新动作默认不用, 其它歌 md5 不变.

## Verification

- kfx_test, kfx_check, 其它歌 md5 见当次交付记录.
