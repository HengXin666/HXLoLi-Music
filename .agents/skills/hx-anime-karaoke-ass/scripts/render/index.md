# scripts/render 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `octo_browser.py`: 渲染器环境: 定制版 libass / chromium / playwright 的探测, 以及承载它的浏览器页面
- `octo_probe.py`: `--probe`: 只体检不出图 渲染器在不在, `\1img` 引用的图片能不能找到, 用了哪些字体
- `render.sh`: 渲染: 把视频流, 音频流, ASS 字幕轨, 字体封装进一个 MKV(字幕外挂, 不烧录)
- `render_burn.sh`: 烧录: libass 把 ASS 烙进画面 → x264 编码. 用于不支持外挂字幕的场景
- `render_octopus.py`: 用**真正的**渲染器出图: HXLoLi 定制版 libass (SubtitlesOctopus / WASM)
- `render_video.py`: 出片: 用**定制版 libass** 逐帧渲染字幕, 叠加到 MV, 编成视频
