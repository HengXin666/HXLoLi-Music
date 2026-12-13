# 4 字幕特效设计制作

流程入口是 `SKILL.md` 的 A-F. 本组文件是 B, C 两步的详细做法; 与 `references/rules.md` 冲突处以 rules 为准

## 这一组是整条链路的重心

前面三组(素材/歌词/考据)产出的都是**输入**; 后面一组只做**拦截**. **观众能看到的东西全部在这一组里产生**  所以它是唯一被拆成十一个子步骤的组

## 子步骤

按顺序做. 每个 `<key>` 对应目录 `steps/4-kfx/<key>/`, 其 `index.md` 是那一步的契约

| 子步骤 | 关心什么 |
|------|---------|
| `39-directions` | 从设计圣经发散 2-3 套整曲方向, 过换番名检查, 选定一套 |
| `40-music-events` | 从伴奏抽卡点网格(十六分/八分), 起音, 低频峰, 段落边界 |
| `41-channels` | 清点**副文本通道**: 振假名/译文/和声/唱者标注 各有没有, 各自的时间逻辑 |
| `42-text-main` | 主文本层: 出现 / 消失 / 逐字 / 字词组关联 / 意象 |
| `43-text-sub` | 副文本层: 按通道各写各的, 不与主文本共用时钟 |
| `44-beat` | **卡点层**: 跟音乐事件的脉冲层(不跟字) |
| `45-bg` | 背景层: 镜头 / 情感 / 番剧符号 |
| `46-image` | **图片层**: 抠图 + `\1img` 嵌入, 左右元素在卡点出现 |
| `47-color` | 色彩系统: 段落色系 / 声部色 / 句内折返 / 背景跟随 |
| `48-thread` | 句间关联: 跨句状态传递表 |
| `49-generate` | 把上面九步翻译成生成器, 出 `out.ass` |

旁路 (不在主线上, 不计入十一步): `50-reverse`. 手上只有参考成品, 没有生成器时才走它

## 五层的时钟必须分开

这是本组的**地基**, 定错了后面全是在一个层里叠图形

| 层 | 时钟来源 | 段落间是否停 |
|---|---|---|
| 主文本 | 人声音拍 | 停(跟句) |
| 副文本 | 各通道自己的逻辑 | 按通道 |
| **卡点** | 音乐事件网格(十六分) | **不停** |
| 背景 | 镜头切换 | **不停** |
| 图片 | 卡点时刻 | 停(少量) |

**存在感曲线也相反**: 卡点是脉冲(窄峰, 高), 背景是平坦(宽, 低). 合成一层会让"空气"和"脉搏"互相吃掉  这就是必须分成两组的原因

## 一条不许破的边界

**卡点层不许长成"字".** 它是伴奏触发, 必然与人声错位; 一旦看起来像文字, 观众会拿它判断"唱到哪了", 结果是觉得字幕错了. 它只做光/粒子/形变/位移

## 本组文件

每个文件一行, 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `39-directions/impl/method.md`: 定方向的方法
- `39-directions/index.md`: 39 整曲方向
- `40-music-events/impl/beats.md`: 全部卡点
- `40-music-events/index.md`: 40 音乐事件表(卡点层的输入)
- `41-channels/index.md`: 41 副文本通道清点
- `42-text-main/impl/color.md`: 句内配色: 段落色系 · 声部 · 折返点
- `42-text-main/impl/density.md`: 特效密度: 下限, 分层, 与"看不看得见"
- `42-text-main/impl/design-table.md`: 设计表: 15 格怎么落成一张表
- `42-text-main/impl/layers.md`: 特效层次: 文本对象 × 生命周期(两个正交轴)
- `42-text-main/impl/layout.json`: 配置或数据
- `42-text-main/impl/motif-catalog.md`: 特效设计方法
- `42-text-main/impl/per-line.md`: 逐句设计: 从词义到图形
- `42-text-main/impl/precise-shapes.md`: 精细图形: 从网络矢量图转 ASS 绘图代码
- `42-text-main/impl/read-first.md`: 歌词首先是要读的: 出场, 可读, 离场
- `42-text-main/impl/thread.md`: 句间关联: 让相邻句共用一个视觉变量(可机械判)
- `42-text-main/impl/three-layers.md`: 三层特效: 定义, 判据与已核实的事实
- `42-text-main/index.md`: 42 主文本层设计
- `42-text-main/shape_gallery.png`: 图片
- `43-text-sub/index.md`: 43 副文本层设计
- `44-beat/index.md`: 44 卡点层设计(跟音乐, 不跟字)
- `45-bg/impl/mv-action.md`: 有 MV 的歌: 字幕演画面正在发生的动作
- `45-bg/index.md`: 45 背景层设计(镜头 / 情感 / 番剧)
- `46-image/impl/motifs.md`: 物件与物象
- `46-image/index.md`: 46 图片层设计(抠图 + `\1img`)
- `47-color/impl/legible-color.md`: 字体配色与行色
- `47-color/index.md`: 47 色彩系统
- `48-thread/index.md`: 48 句间关联(跨句状态)
- `49-generate/impl/kfx.md`: kfx: 本 skill 唯一的生成器 (2026-11-22 定, 蓝本 オンリー kfx3 v2.1)
- `49-generate/impl/library.md`: 生成器怎么写: 库的分工与两条几何铁律
- `49-generate/index.md`: 49 生成 ASS
- `50-reverse/impl/karetpl.md`: karetpl: 执行成品里的模板程序
- `50-reverse/impl/reverse-spec.md`: 规格实例: Charlotte ED 的 `OPCN`(反推)
- `50-reverse/index.md`: 50 反推: 只有成品, 没有生成器时怎么办
