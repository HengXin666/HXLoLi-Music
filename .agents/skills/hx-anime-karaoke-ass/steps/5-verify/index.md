# 5 门禁检验

## 这一组只做拦截

前面三组产出输入, `4-kfx` 产出成品, **这一组决定"能不能交"**

| 子步骤 | 关心什么 |
|------|---------|
| `12-station` | **预览台**: 按单元改生成器参数 (隔离校验只动这一单元), 参数锁, 单元内抽签; 输出层补丁只作逃生口 |
| `13-validate` | 硬门禁 + 自动校验 + 可见性(退出码非 0 = 不许出片) |
| `14-inspect` | 抽帧目检(**必须用真渲染器**) |
| `15-render` | 封装出片(外挂 MKV / 烧录 MP4) |
| `16-blind-review` | **开子代理盲审**, 按判据独立打分; 不过门槛不许出片 |

## 顺序不是可选的

    12 预览台 -> 13 门禁 -> 14 目检 -> 16 盲审 -> 15 出片

12 可以来回多轮: 每轮参数锁住满意的单元, 只改剩下的. 改完的 `out.ass` 再从 13 往下走

**16 必须在 15 之前.** 盲审没过就出片, 等于把"用户来当评审"当成流程的一环  实测代价是用户连提三次同一个问题(特效太多 / 图形粗糙 / 尺寸太大), 而每一次都返工重出

## 盲审为什么必须是子代理

主代理是设计者, **会替自己的设计找理由**. 2026-10-03 的实测: 门禁 6/6 通过, 自评"效果更好了", 用户看完连提三次问题. 盲审的价值不是"多一双眼睛", 是**切断作者为自己辩护这条路径**  子代理没参与设计, 它读到的只有判据与数字

## 本组文件

每个文件一行, 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `12-station/impl/cands.md`: 候选 (换一个构想 -> 挑选 -> 冻结)
- `12-station/impl/deps-code.md`: 代码依赖与 G2 (验收台 v3)
- `12-station/impl/issues.md`: issues.json (验收台 v3)
- `12-station/impl/manifest.md`: 清单契约: 生成器怎么接入参数层
- `12-station/impl/presets.md`: 预设: 有名字, 有理由, 有校验
- `12-station/index.md`: 12 验收台: 固定产物 + 按单元精确调整
- `13-validate/impl/checklist.md`: 校验清单与踩坑记录
- `13-validate/impl/overlap.md`: 卡片/装饰与歌词重叠: 判据与修法
- `13-validate/impl/selfcheck.md`: kfx 成品交付前的自检
- `13-validate/index.md`: 13 强制门禁与自动校验
- `14-inspect/impl/still-compare.md`: still 对照: 与原版逐帧并排
- `14-inspect/index.md`: 14 抽帧目检: 必须用真渲染器
- `15-render/index.md`: 15 封装出片
- `16-blind-review/impl/self-review.md`: 自审: 用户看到之前
- `16-blind-review/index.md`: 16 盲审(出片前的最后一关, 必须开子代理)
