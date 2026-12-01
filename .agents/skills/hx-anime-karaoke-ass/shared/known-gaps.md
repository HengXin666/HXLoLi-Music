# 已知不足与待办 (未关闭)

按工程登记已知但本轮没修的问题. 每条写: 现状数字 / 参考数字 / 为什么没修 / 下一步. 修掉一条就删掉一条, 并在提交里写明. 数字口径: 亮度 = 字带区 (y740-1080) 最大通道 >60 的像素数, 取句中/句尾采样; 运动 = 相邻 0.2s 两帧的差异像素数; 门禁数字来自 `scripts/assfx/check_fx_profile.py --ref <参考>`. 只报面积会误判, 和参考比亮度时按 `shared/measure-frames.md` 同时报 99 分位与均值

## オンリー (无职转生 ED1, dev/无职转生/オンリー)  -  2026-11-09 密度收缩 / 节奏 / 颜色一轮之后

参考: `static/music/无职转生/大原ゆい子 - オンリー.ass`. 本轮收尾时门禁 10/10 OK, 第 11 项上限 WARN (每句中位 50 / 存活中位 13, 上限 60 / 10.5), validate 通过 (10208 条)

| # | 问题 | 现状 | 参考 | 状态 / 下一步 |
|---|------|------|------|---------------|
| 1 | h3 p24 (壊したい) 句中运动偏高 | 6079 (句尾 14905; 收前 16673 / 21872) | 4582 (我们约 1.33 倍) | 2026-11-09 已收: 降转速 (dps 70->20) 实测无效 (16662), 运动主要来自 burst 斜光与地阵椭圆的尺寸, 改为缩阵: 地阵半径 200->120, burst 椭圆/斜光尺寸 x0.4; 逐帧件 879 不变. 对邻句亮度比 1.86->1.75 (红线 1.2), 句中亮度 30984 (参考 30329). 余下 1.33 倍未再压, 待定是否继续 |
| 2 | B 段 (p20-p23) 偏暗 | 19878 (收缩前 20553) | 28620 | 下一个精度活 |
| 3 | C2 段 (p15-p19) 偏暗 | 22752 (收缩前 23234) | 26833 | 同上 |
| 4 | 绘图骨架种类偏少 | 15 | 19 | 门禁下限 15 刚好过线, 无余量; 需要补新母题形状 2026-11-17 降级: 新增形状来源 `assfx/draw/` (glyph 字形 / svg 精确矢量 / prop / kit), 由 `design.ir.json` 的 motifs 词汇表引用; 示例 33 句全走逃生口保持定稿, 计数仍 15. 新歌按 IR 选词即可加种类 |
| 5 | 峰值/中位 方向反了 | 8.18 | 7.45 | 收缩前 6.416 (低于参考, 用户认可不冲); 密度收缩把每句中位压到 50 后比值超过参考. 要不要往下修待定 |
| 7 | 第 11 项上限阈值未经第二首歌验证 | CAP_RATIO 1.5 (暂定), 只 WARN |  -  | 等 比翼の羽根 或另一首跑过再定是否转 BAD (见 `steps/5-verify/13-validate/index.md`) |
| 8 | 可复现性: dev 里的生成器改动未成样板 | `dev/` 整棵不入库 (见 dev-workspace 记录), fx_bed.py / fx_high.py / fx_carry.py / make_ass.py / scene.py 的改动只在工作区 |  -  | 2026-11-12 已收: dev 快照整份替换 `examples/mushoku_ed1/` (去掉 fx_alt 落选构想); 通用的 `fx_bed.py` / `motif_img.py` 进 `templates/`, `P()` / `HIGH` / `_bedded` 写进 `make_ass_template.py`; selftest_accept 依赖旧版 fx_* 结构, 改为运行时从 git 83316ec 导出旧版示例 (工作区不留副本). 验收两套数 (都在示例目录自己跑, sys.path / cwd 不指向 dev): **完整版** (自备 assets) sha256 c67225a5, 10380 条 Dialogue, validate 通过, 与 dev out.ass 逐字节一致; **干净 clone** (`examples/*/assets/` 被 gitignore 有意挡住, 不 `add -f`) sha256 bc4d35fd, 10378 条, validate 通过, p30 交叉剑 / p31 托掌回退成矢量, 其余 5 个关键帧 (67.0/69.0/165.5/190.6/215.5s) 0 像素差  -  这是样板对外的实际承诺. 要完整版需自备 assets 下 motif.json / sword_red_x.png / hand_palm_01.png / hand_reach_01.png (见示例 README). 缺件回退不再静默: motif_img.report() 终端汇总 + `<out>.motif_fallback.json` 旁证 |
| 9 | 门禁自测 `test_out_bad_9` 依赖 dev 工作文件 | 原来测 `dev/无职转生/オンリー/out.ass`, 该文件收紧到 10/10 OK 后断言必然失败 |  -  | 已在工作区改成: 由入库参考 ASS (`static/music/无职转生/大原ゆい子 - オンリー.ass`) 在测试里用 `sparse()` 现场构造稀疏样本, 不新增也不用维护 fixture 文件 (FX 留 1/8, 去逐帧, 压第 0 层, 单一骨架, JP 去 frz/fax/frx), 期望 [1-7, 9, 10] BAD + 第 8 项 SKIP, 不再依赖 dev; 单测 9/9 (含第 11 项为 10/10) 通过. 未提交: 测试文件列在门禁笔记 Code 里, 单提报 code-only-diff 1 条, 补笔记又会带出 4 条 note-only; 随"一篇笔记管多目录"那轮一起提 |
| 10 | 贴图 (`\1img`) 用 `\fscx/\fscy` 动画缩放时边缘出阶梯锯齿 | p31 水球 205s (从 30% 长到 100% 的中途) 圆边有明显台阶; 矢量水球没有 |  -  | 和 prescale 要解决的 fscx 缩放锯齿同一个根 (libass 对纹理缩放是最近邻采样). 2026-11-10 用户定: 换 MV 素材时一并解决. 候选做法: 生长动画改成多张预缩放的帧图逐段切换, 或改用 alpha 淡入代替缩放. 现在不修 2026-11-17 降级: 工具已有 `assfx/draw/frames.py` (`grow` 预缩放帧序列 LANCZOS 逐档换图, `alpha_in` 淡入代替缩放), 单测覆盖; 按用户 11-10 决定不改 p31, 换 MV 素材时接上 |
| 11 | p08 两只手从下方升起时穿过中文行 (母题压字, 既存缺陷) | 采样门禁实测 (矢量手光栅化后按原 `\move` / 起始 `\frz` 量): 左手 0.00px @69.660s 压「是」, 右手 2.44px @69.562s 压「的」; 终点 23.4 / 26.9px 不压. 旧门禁只量终点或 `\pos`, 一直没报 |  -  | 2026-11-10 用户定: 先铺完 p09 / p32, p08 单独一轮, 同时解决穿中文行, `\frz` 40→15 旋转动画 (门禁目前只按静态旋转量并报 W), 帧序列 (每 5° 一帧换 `\1img`) 三件事. 现在不修 |
| 12 | 具象素材缩到 band 尺寸后读不出来 | hand_reach_01 原图 937×1001 竖手, 缩到 80px 后手指只剩几像素, 加双色调后糊成一团灰; hand_palm_01 是掌心朝上的横向托举, 视线几乎平行于手掌侧面, 96px 也读不出是手, 看起来像一只蓝色小鸟 |  -  | 结论: 具象素材有可读性下限尺寸, 低于它就换母题形式 (例: 手托字 → 弧包字), 不是继续调参. band 硬限: 横向余量 97~103px, 竖向到 band 下界 1054 只剩约 10px; 放不下用 autofit 缩, 不硬塞. 换母题形式前不再给这两张手调参 2026-11-17 降级: `motif_img.place()` 贴图前调 `assfx/draw/legible.below_floor`: motif.json 的 slot 写 `kind` (figurative) 与 `min_px`, 缩后短边低于下限返回 False 回退矢量; 没写 kind 的 slot 不拦, `check_motif_mono` 报 WARN 提醒补 |
| 13 | 矢量母题压字没有门禁 | `motif_gap` / validate 的 [E] 母题压字只量 `\1img` 事件; 矢量母题 (`f.shape` 画的链, 剑, 弧, 心) 不在量测范围. 实例 2026-11-12 p29 铁链 (layer 0, 矢量): validate 0 E, 实渲链左端贴「逃」字框, 间隙 0.0. 0 E 只说明没有贴图压字, 不能当作前后景已经分开的证据 |  -  | 2026-11-12 用户定: 本轮视觉定稿后单独做, 现在不碰. 做时要定: 矢量件按什么取外框 (路径采样, 不按贝塞尔控制点), 背景层 (layer 0) 是否豁免压字, 失败方向偏严 2026-11-17 已对拍, 未关: `qa/calib_vector_gap.py` 在 8 份本 skill 成品上量 (见 `shared/calibration.md`): 已发布 オンリー 前景 <8px 704 件, 比翼 269 件; 示例定稿出片 front 122 + over 越界 400 (validate 520 E). 现行判据 (11-12 用户定: 前景 <8px 即 E, over 24px/50%/1s) 会把验收过的成品判 FAIL, 违反 10b; 尺子不由智能体改, 待用户定: 放宽判据, 或按规则 12 在参数层改示例 |
| 14 | 一句里两套主母题并存 | 换主母题时旧的高光函数没删, 新的又挂在它后面. 实例 2026-11-12 p29: `fx_high.fx_sword_cut` (矢量剑 + 红斜斩痕 + 红发飘带 + 红金碎火) 与 `fx_main.p29` (铁链 + 裂纹) 同窗活动; 旧件讲"斩断", 29 句讲"不逃", 叙事冲突. 像素侧的红像素扫描只抓得到配色不对, 抓不到同色系的矢量串用 |  -  | 查法: 代码侧列每句母题来源清单 (PHRASES 的 fx 函数 + 函数体里调用的 `fx_main.pNN` / `motif_img.place` slot), 一句挂两个以上不同来源的主母题就报. p29 已删旧件 (fx_high a4754fbe, 原件 scratch/bak_sword). 删剑后 190.6s 仍剩 5130 个红像素, 全在 x801-1501 y891-942, 是 JP 行未唱字的字身色 (judge/style.json role_color 艾莉丝句 29 #C8202E, 2026-11-09 用户裁定), 不是母题; 参考同位置为灰白. 是否保留 role_color 另议. `fx_bed.FX_THEME` 仍按函数名把 sword_cut 映射到 "sword" 粒子主题 (粒子色已跟句子色相走), 未单独消融 2026-11-17 已关: `gate/check_motif_mono.py` 读生成时写的 `<out>.motifs.json` (运行期 `@main_motif` 记录 + IR 声明), 一句 >1 套主母题或与 IR 声明不符 FAIL; 示例 33 单元 0 FAIL, 单测反例 (p29 复挂 sword_cut) 判 FAIL |
| 15 | 脚本把外部路径插进 sys.path / PYTHONPATH (跑到的可能不是你以为的那份代码) | 2026-11-12 样板验收时 run_proj.py 把相对的 make_ass.py 解析到 dev 并把 dev 插进 sys.path, sha 比对静默假通过. 全 skill grep: 约 35 处只插本 skill 的 scripts/ 或自身目录; 有外部插口的 4 处: `kf/fetch.py:20` 与 `gate/coverage_sources.py:114` (HX_LDDC_PATH / --lddc 指向 HX-Music pyTool), `examples/mushoku_ed1/scene.py:10` 与 `templates/make_ass_template.py:43` (ASSFX 环境变量优先), `studio/server/app.py:308` (子进程 PYTHONPATH), `setup/setup_env.py:73` (chdir 后插相对路径) |  -  | 判据: 验收必须在被验收代码自己的目录里跑, sys.path 与 cwd 都不能指向 dev/. 上面几处插口之后单独一轮处理, 现在不改 |

### 本轮的取舍 (已裁定, 不算待办)

- `judge/style.json` 红蓝冲突已按用户裁定 (2026-11-09) 解决: `role_color` 只管字身 \1c (艾莉丝句 29 #C8202E, 洛琪希句 31 #4A6FB5), `line_glow` 只管光晕/描边 \3c 按 hue.json 对比原则; 全曲重跑后核实两者各归各
- 密度收缩是直接减量: 氛围床出生率 x0.5, 逐字命中 x0.67, 光环隔字一个; 逐帧件 879 条不动. 全曲亮度 -3.4% (不算 p24 为 -1.9%), 未超 10%, 所以没用"减半但单颗放大提亮"
- 留白 Q 段 (p25-p28) 不收: 它之前单独调到 发射 6.3 / 存活 11.2, 跟着砍会掉到 6.4, 破坏"低但不断". 段间收缩按角色, 不一刀切
- 节奏轮里末句床寿命 x0.5, 余光 0.8-1.3 两处是智能体自加的, 不是用户逐条指定
- 其余已裁定不改: V1 存活高于 C1 (h1 p02 高光句), p32 存活非严格单调 (发射单调递减为主指标), h2 p08 比 p07 暗, 第 2 句保持暖色, p31 全程在转, p25 句首残留 p24 阵淡出

### 经验 (定位类问题, 下次先做)

- 2026-11-09 p24 运动: 原判断"运动主要来自逐帧转阵"是错的. 实测转速 dps 70->20 运动几乎不变 (16673->16662), 地阵半径 200->120 只降约 5% (15740); 把 burst 的椭圆与斜光尺寸缩到 x0.5 运动直接降到 8949, x0.4 + r120 到 6079. 运动来源其实是 burst 件的面积, 不是转动. 教训: 运动/亮度超标时先做单因素消融 (每次只动一件: 转速 / 半径 / 单件尺寸), 量 p 句与邻句的 mv, 找到主因再改; 不要凭"它在转"就认定是转阵. 差分掩膜 (相邻两帧差异像素的位置) 先看它落在哪一块, 能更快缩小嫌疑
- **libass 对 0 值的语义 (通用, 写任何 0 之前先查).** `\t(0,0,...)` 不是"立即", libass 把 t1=t2=0 当成整段事件时长. 实例 (2026-11-11 p31 护罩弧 v3->v4): `f.shape(fade_in=0)` 生成 `\t(0,0,\alpha..)`, 弧在整句 11s 里慢慢变亮, 207s 实测只有约四成亮度, 逐段生长的短事件和逐帧件还会每段闪一下; 肉眼只看出"发虚", 当时误以为是线太细. 规则: fade / blur / bord / `\t` 时间这类参数写 0 之前, 先确认 libass 对 0 的语义是"关闭"还是"到事件结束 / 取默认"; 要"立即"就写最小正值 (fade 写 0.01). 排查: 只渲染这一类事件 (加无效果的标记标签过滤出来), 量最亮像素, 和设定的 alpha 对不上就先查这个

## 跨曲基线阻断项 (2026-11-17 登记, 两首新歌基线前置)

只登记, 本轮未改代码. 判据同第 15 项: 验收在被验收代码自己的目录里跑, sys.path / cwd / 默认资源都不能指向 dev/ 或本仓库以外

| # | 位置 | 现状 | 为什么阻断第二首 | 下一步 |
|---|------|------|------------------|--------|
| B1 | `scripts/kf/fetch.py:20`, `scripts/gate/coverage_sources.py:114` | 把 `HX_LDDC_PATH` (默认 `~/Loli/code/HX-Music/pyTool`) 插进 sys.path | 歌词来源与覆盖审计依赖仓库外代码; 缺它时 coverage 静默退化成只查空档 | 改为显式参数, 缺失时报错而不是降级 |
| B2 | `templates/make_ass_template.py:43`, `examples/mushoku_ed1/scene.py:10` | `ASSFX` 环境变量优先于本 skill 的 scripts/ | 新工程复制模板后可能跑到别处的 assfx | 默认取本 skill, ASSFX 只做显式覆盖并打印实际路径 |
| B3 | `scripts/studio/server/app.py:470` | 子进程 PYTHONPATH 前接外部环境的 PYTHONPATH | 验收台改代码核对可能导入外部同名模块 | 子进程只给本 skill scripts/ |
| B4 | `scripts/setup/setup_env.py:73` | `os.chdir(argv[1])` 后插相对路径 `scripts` | sys.path 取决于调用参数 | 用 `__file__` 定位 |
| B5 | `scripts/render/octo_browser.py:33-34,38` | 渲染器候选含 `/data/nvme0_p4/...HX-Ass-Skill`, `~/HXLoLis/HXLoLi/static/music/ass-worker`, Playwright `/data/nvme0_p4/img-to-react/web` | 本 skill 的 `assets/octopus` 缺失时静默回落到仓库外的 libass, 抽帧结论不可复现 | 只认 skill 内副本与显式 env, 回落时报出实际路径 |
| B6 | `scripts/reverse/reverse_opcn.py:35` | 写死 `static/music/Charlotte/...` 绝对路径 | 旁路脚本, 只能对 Charlotte 一首用 | 改成参数 |
| B7 | `scripts/assfx/check_fx_profile.py` (门禁 13b) | 10 项下限全部是 "参考画像 x0.8", 第 11 项上限 x1.5; 必须给 `--ref static/music/<番>/<参考>.ass` | 新歌在库里没有同曲参考时, 唯一能用的是 オンリー 入库 ASS; 用它当跨曲参考等于把 オンリー 的密度当成通用下限. 规则 10: 用户不指定参照物不许读别的成品 ASS, 所以每首新歌的 `--ref` 是一个必须由用户定的介入点 | 基线开跑前由用户为每首歌指定 `--ref`; 跨曲参考的结论单独标注 |
| B8 | `scripts/assfx/base/core.py:91` | 默认层序注释与取值来自 "オンリー 有 49% FX 在字前" | 字前 FX 占比也是门禁项之一, 默认值与参考同源会自证 | 第二首跑完后看占比是否仍落在区间 |
| B9 | `scripts/assfx/text/placement.py:10` | 基准行距说明以 オンリー 20px 为例 | calib 自带, 只是示例数字; 低风险, 第二首验证即可 | 跑 09-ruby 时核对 |
| B10 | `scripts/studio/server/app.py:6`, `templates/fx_bed.py` | 用法与主题映射例子指向 オンリー / mushoku_ed1 | 只是文档默认, 不改行为 | 无, 记录在案 |
