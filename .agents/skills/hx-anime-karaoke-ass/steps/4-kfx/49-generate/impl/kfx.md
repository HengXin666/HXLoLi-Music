# kfx: 本 skill 唯一的生成器 (2026-11-22 定, 蓝本 オンリー kfx3 v2.1)

**先读 `scripts/kfx/kfx_README.md` 的「已经踩过的坑」.** 不许另写生成器 (kara2-13, pvfx, kfx3 v4/v5 都因为这个被删了: 每次换一套, 用户认可过的版本反而重现不出来). 效果不够就给 kfx 加一个动作

一首歌 = `lyrics.txt` + `timing.json` + `design.md`. 设计稿原文就是歌词, 每行在词上打补丁 `[词]{动作 动作}`, 写清色 / 意境 / 出场 / 为什么. 渲染器只照设计稿做, 设计稿没写的不出现; 改效果先改设计稿

```bash
hx-karaoke kfx/kfx_build.py dev/<番>/<歌>                    # design.md -> out.kfx.ass; 设计稿不过校验退出码 2
hx-karaoke kfx/kfx_check.py dev/<番>/<歌>/out.kfx.ass --fonts static/music/<番>/fonts   # K1 标签 K2 越界(实渲染) K3 事件名
hx-karaoke kfx/kfx_test.py                                   # 改了 scripts/kfx/kfx_*.py 必须跑: オンリー 金样逐字节重现
python3 scripts/studio/server/app.py --port 5390              # 验收台: 一个服务挂 dev/ 下全部歌, 首页选歌, 每首一个标签页 /s/<番>/<歌>/
# 验收台没在跑 (curl http://127.0.0.1:5390/ 不是 200) 就替用户起 (setsid nohup 挂后台, 日志 /tmp/studio5390.log), 并在回复里给出这首歌的链接 http://127.0.0.1:5390/s/<番>/<歌>/ (用户 2026-11-29: "如果你判断本地的预览台没有启动, 就帮用户启动一下, 并且给出这个链接")
```

- 金样 `examples/mushoku_ed1/kfx/` = 用户认可的 オンリー v2.1. 金样变了就是用户认可的歌变了: 先给用户看, 同意后才 `kfx_test.py --bless`
- 验收台设计稿面板 (侧栏 "设计稿"): 跟随播放头显示当前行, 编辑一节保存 -> 服务端校验 -> 约 1-2 s 重建 `out.kfx.ass` -> 监视器热更新. 校验不过不重建, 错误显示在面板顶上
- 验收台的解析与重建在子进程里跑, 用的是磁盘上最新的 kfx 代码: 改了动作表不用重启台子. 有人在看的歌, 设计稿一改 (面板或文件) 就自动重建; 只改了 kfx 代码时首页标「待重建」, 点一下用新代码重建 (几首歌共用 kfx, 不悄悄改别的歌的成品; 工程 `studio.json` 写 `"auto_rebuild": "all"` 可让代码一改也自动重建)
- 只用标准 libass 标签时, 系统 ffmpeg 抽帧就是观众所见. 用了 `\1img` 等扩展标签就只能用 `render_octopus.py` 审片 (见下一节)

## 绘图坐标

42. **缩放的绘图写成中心局部坐标.** `\fscx` `\frz` 绕 `\pos` 缩放旋转; 画在 `\pos(0,0)` 的图形一弹就飞走. 要弹出, 点头的图形, 路径以图形中心为原点, 再 `\pos` 到中心

## 渲染器

本仓库的 ASS 由 **HXLoLi 定制版 libass** (SubtitlesOctopus WASM, 本 skill 内的副本在 `assets/octopus/`, 软链到 HX-Ass-Skill) 渲染, 原生支持VSFilterMod 扩展标签(`\1img` 图片纹理 / `\fsvp` / `\distort` / `\moves3` 等); **系统 ffmpeg 的 libass 不支持**, 遇到这些标签会**静默退化成纯色**, 不报错

所以抽帧目检与图片层验证**必须**走

```bash
hx-karaoke render_octopus.py proj/out.ass --probe               # 先体检
hx-karaoke render_octopus.py proj/out.ass --times 60,120,195 --out proj/review/shots/
```

用 `ffmpeg -vf subtitles=` 截图会得到与观众实际所见**不一致**的结论

## 改成品用验收台, 不要整首重跑碰运气

随机数按单元 key (句子文字哈希) 取种子, 只换一句的随机本来就成立. 用户在验收台上看成品, 标问题, agent 按单元改生成器

```bash
python3 scripts/studio/server/app.py --port 5390                   # 浏览器验收台 (全部工程), 标注写进各工程 review.jsonl
python3 scripts/studio/server/app.py --project <工程> --port 5199   # 只看一首 (旧用法, 仍可用)
hx-karaoke accept/accept.py init .                                 # v3: "好" 的冻结 + 改代码核对 (G2)
```

不行就改这一句对应的 fx 函数 (`accept.py where` 指到函数与源文件), 好就冻结, 改完 `accept.py verify` 核对没有波及别的单元. 详见 `steps/5-verify/12-station/index.md`
