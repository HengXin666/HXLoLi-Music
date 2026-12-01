# 13 强制门禁与自动校验

## 只做这一件事

在出片之前, 用**会失败的检查**把"最容易被绕过"的步骤逐条确认一遍. 退出码非 0 = 不许进第 14 步

## 13a 强制门禁(`--stage render`)

```bash
hx-karaoke check_gates.py --project proj --stage design                  # 进 4-kfx 设计之前
hx-karaoke check_gates.py --project proj --stage design --strict-design  # 新工程: 15 格缺项也 FAIL
hx-karaoke check_gates.py --project proj --stage render                  # 出片之前（追加时间轴/排版）
```

它查的是**文件在不在 + 内容够不够硬**, 不是"有没有做过样子"

| 强制项 | 缺了意味着 | 判据 |
|--------|-----------|------|
| `lyrics.source.json` | 不知道歌词是从哪来的, 网络源没查 | 来源级别只能是 `network`/`manual`(**画面截图识别不合法**); `manual` 必须带 `why` |
| `anime.background.json` | 没读番剧设定, 特效会退化成通用图形 | summary 非空且角色 ≥6 |
| `anime.notes.md` | 只交了角色表 = 没读作品在讲什么, 配色会从头就错 | **存在**且 ≥500 字(占位即 FAIL); 缺"内核/主题"或"与原作的关系", 或没写出处 → WARN |
| `anime.elements.md` + 设计表 | 母题没有白名单, 特效会退化成**通用图形** | 元素表**带来源计数**的条目 ≥4; 每句主母题必须指到表里条目, 否则须标「氛围句」, 且**氛围句占比 ≤35%** |
| 设计表 15 格 | 维度缺列: 副文本(注音/中文)从没被设计, 句间没有任何量承接 | 列齐全且每格**要么填要么写 `—`**; `主·逐字`/`副·出现` 取值 ≥3 种; `副·逐字` 填写率 ≥50%; `承上` 与上一行 `启下` 同名 ≥60%; `背景·场景` 填写率 ≥70%. 默认 WARN, 新工程加 `--strict-design` 升 FAIL(见 `steps/4-kfx/42-text-main/impl/design-table.md`) |
| `lyrics.txt` 注音率 | 振假名没做完 | 带 `[漢\|よみ]` 的行 ≥ `--min-ruby`(默认 80%) |
| `offset.json` | 没测过网络歌词时间轴与这份视频的差量 | 中位差 + 离散度; verdict 写明通过的是哪条通道 |
| `timing.json` | 人工校时(第 08 步)没做 | 音拍数必须等于 `lyrics.txt` 的音拍数; 且相对 `timing_auto.json` **必须发生过修正** |
| `fixes.json` | 没看频谱 | 存在; 0 条修正也要写 `_why` 说明"这轮结论是没问题" |
| `calib.json` | 注音高度凭感觉 | 存在 |
| `review/health.txt` | 长音/间奏被算进了歌词, 字幕会慢几秒 | **判定行**里 CTC塌缩 = 0 且 句内间奏 = 0(不是"文件在就行") |
| `review/coverage.txt` | 歌词漏句(在成片里只是一段空白, 所有别的门禁都照常通过) | 由 `check_lyrics_coverage.py` 写; 退出码非 0 = 先补齐歌词 |

`check_lyrics_coverage.py` 单独跑法(第 02 步之后, 设计之前)

```bash
hx-karaoke check_lyrics_coverage.py --project proj --vocals proj/stems/vocals16k.wav \
    --lyrics proj/lyrics.txt --timing proj/timing.json
```

**拿网络完整歌词反查本地有没有漏句**, 并检查歌词空档处是否有人声在唱. 这份报告必须落盘  不落盘时"跑过且通过"和"没跑"在门禁眼里一样

## 13b 自动校验

```bash
hx-karaoke validate_ass.py proj/out.ass --fontsdir fonts --timing proj/timing.json --report proj/validate.txt
hx-karaoke check_fx_visible.py proj/out.ass --fontsdir fonts --times 61,181,232    # 校验通过 != 看得见
```

`check_fx_profile.py`(FX 量下限, **必须 OK**, 退出码 1 = 不许出片)

```bash
hx-karaoke check_fx_profile.py proj/out.ass --ref static/music/<番>/<参考>.ass   # 默认 --ratio 0.8; --json 出明细与存活曲线
```

- 对参考算画像再乘 0.8 得下限, 10 项: FX 条数 / FX 字节 / 每句最少与中位 / 有 FX 时间占比(>=80% 且不高于参考) / 同时存活中位 / 字前 FX 占比 / 逐帧步进(<=0.15s) / 峰值÷中位(每句中位未达标时 SKIP) / 绘图骨架种类 / JP `\frz` 与 `\fax+\frx`
- validate_ass 管上限(900 同时事件), 这里管下限, 两者并存
- **口径冻结**: 不许为过关改阈值或定义; 改尺子须单独评审
- 第 11 项 **上限** (每句中位 / 同时存活中位 不超过参考 x `CAP_RATIO`, 暂定 1.5): **只报 WARN, 不进结论, 退出码不变**. 来由: 下限挡不住"比参考重好几倍" (オンリー 曾到每句中位 77 / 存活 21, 参考 40 / 7). 为什么还不判 BAD: 阈值是拿参考 x1.25 / x1.5 拍的, 只在 オンリー 一首上跑过 (收缩后 50 / 13, 参考的 1.25x / 1.86x, 与参考同一量级). 等 比翼の羽根 或另一首跑过再决定是否转 BAD 与阈值. 未决项登记在 `../../../shared/known-gaps.md`

`validate_ass.py`(必须"通过", 警告逐条过)

- [E] band 越界: fx/ly/card 事件包围盒(含缩放, 旋转透视, 边框, 模糊, clip)超出 band
- [E] band 未登记 / 超出画面; [E] 字体缺失(只统计真正渲染文字的样式); [E] 时间非法
- [W] 歌词同屏重叠 >1.2s; [W] 音拍在高亮层无对应起点; [W] 事件密度过高(>900 同时事件); [W] 未标注 Name 的事件

`check_fx_visible.py`: validate_ass 只管越界, 不管「画没画出来」. 实测踩过 clamp 仅 10 次(看着很守规矩)但整帧只有 35~1144 个亮像素的工程  **特效等于不存在, 而 validate 照样判通过**. 判据: 整帧 <2000 亮像素 = 太淡太小. 尺寸参照与透明度量级见 `impl/checklist.md`

## 出片

烧好字幕的 MP4 走 `render_video.py`(见 `../15-render/index.md`), **不要用 ffmpeg 渲字幕**  它不支持 VSFilterMod 标签, `\1img` 会变成白块

## 与盲审的关系

`13` 过的是**可机械证伪的下限**(文件在不在, 越界没有, 看得见没有). **它过了不等于能交**  实测门禁 6/6 通过, 用户仍连提三次问题. 所以出片前必须再走 `../16-blind-review/index.md`: 开子代理按 `score_kfx.py` 独立打分

    13 门禁 -> 14 目检 -> 16 盲审 -> 15 出片

## 做法 (kfx 新歌)

- `steps/5-verify/13-validate/impl/selfcheck.md`: kfx 成品交付前读, 自检工具与体积 (规则 26)

## 产物与过关条件

- `check_gates.py --stage render` 退出码 0(输出里是 `PASSED`, 不是"看着都做了")
- `validate_ass.py` 报"通过", 每条 WARN 有结论
- `check_fx_visible.py` 所有采样时刻 ≥2000 亮像素
- `check_fx_profile.py` 对本曲参考退出码 0(10 项无 BAD)
