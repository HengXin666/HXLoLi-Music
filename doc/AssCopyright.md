# ASS 字幕来源与版权说明

> [!TIP]
> 本仓库一部分 ASS 歌词来自网络上的字幕作者, 一部分是自制; 这里逐首写明来源, 时间轴, 译文, 特效, 字体许可与制作工具
>
> 我只能尽量标注 (也无法确定是否是第一手出处 qwq), 如有错误或遗漏, 请联系我

## 排列与格式

- 按专辑 (番剧, 即 `static/music/<专辑>/` 目录) 分组, 专辑按其中最早收录的歌排序; 专辑内按收录时间排序
- 收录时间 = 该 ASS 第一次进入仓库的提交日期; 更新 = 最近一次改动它的提交日期
- 每首歌固定 8 项: 文件, 收录, 字幕来源, 歌词与时间轴, 中文翻译, 特效, 字体 (含许可), 工具与模型. 查不到的写 "来源未记录", 不猜
- 字体: 随仓库分发的只有开源许可 (OFL 等) 的字体, 放在专辑目录的 `fonts/`; 商用字体不进仓库
- 每次发布或更新一首歌的 ASS, 同一提交里更新这里的条目

## ヨスガノソラ

### ツナグキズナ (相连的羁绊) - Team.ねこかん[猫] featuring 天乙准花 (挿入歌)

- 文件: [Team.ねこかん[猫] - ツナグキズナ (相连的羁绊).ass](../static/music/ヨスガノソラ/Team.ねこかん%5B猫%5D%20-%20ツナグキズナ%20(相连的羁绊).ass) (kfx 特效版); [Team.ねこかん[猫] - ツナグキズナ (相连的羁绊).assfx.ass](../static/music/ヨスガノソラ/Team.ねこかん%5B猫%5D%20-%20ツナグキズナ%20(相连的羁绊).assfx.ass) (注音卡拉OK·初代)
- 收录: 2026-03-01; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: 歌词文本 uta-net 官方全文逐行核对; 逐字时间 [QQ 音乐](https://y.qq.com/n/ryqq/songDetail/1710293) 逐字歌词 (LDDC v0.9.2 抓取), 分句按 MV 自带硬字幕实测, kf_timing.py 融合本地 CTC 行首锚点; 音频从 MV 底片抽取; 初代: 旧分句漏了「寄す処での夏の日」一句, 后段与音频错位约 8 s, 保留作对照
- 中文翻译: 来源未记录 (分句参照 MV 自带的中文硬字幕, 译文是否取自该硬字幕待核)
- 特效: kfx v8c 逐句设计: 字用自己的部件长出物象 (雫 的雨点成水珠, 縁 的糸成丝线), 句与句之间物象接力, 每句的离场来自这句的词, 全部画在下方字幕带; 初代: 中日双行逐字卡拉OK
- 字体: 默认: 日文字: DFGHSMincho-W7 (DynaComware 华康, 商用字体) 的字形轮廓画成 `\p` 矢量绘图写进 ASS, 字体文件不随仓库分发; 是否允许把轮廓嵌进字幕未取得授权确认, 待核; 中文: Noto Serif SC Bold (`NotoSerifSC-Bold.otf`, SIL OFL 1.1, 许可见 `fonts/OFL-NotoSerifSC.txt`); 初代: Noto Sans CJK JP / SC (OFL, 不随仓库分发)
- 工具与模型: 本曲专用 Python 生成器 (fontTools 取字形轮廓, 25 fps 逐帧事件), ffmpeg + libass 渲染校对; 模型: Claude Opus 5.5

### 比翼の羽根 - eufonius (OP)

- 文件: [eufonius - 比翼の羽根 (OP).ass](../static/music/ヨスガノソラ/eufonius%20-%20比翼の羽根%20(OP).ass)
- 收录: 2026-10-25; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: [lrclib](https://lrclib.net/) 行时间 (比翼の羽根, eufonius, 45 行), 振假名照 UtaTen 逐字切分
- 中文翻译: 重译
- 特效: assfx 中日双语卡拉OK特效
- 字体: LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1)
- 工具与模型: assfx 生成器 (第一代 Python 生成器, 已由 kfx 取代); 模型未记录

## 乱世千金倪亚

### ときめきアン・ドゥ・トロワ♪ - 魔法映像ひろめ隊 (凶乱令嬢ニア・リストン ED)

- 文件: [魔法映像ひろめ隊 - ときめきアン・ドゥ・トロワ♪.ass](../static/music/乱世千金倪亚/魔法映像ひろめ隊%20-%20ときめきアン・ドゥ・トロワ♪.ass)
- 收录: 2026-03-01; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: 歌词 [UtaTen sz26101629](https://utaten.com/lyric/sz26101629), 行时间 [网易云 3441903887](https://music.163.com/#/song?id=3441903887), 逐字时间按能量对齐
- 中文翻译: 网易云附带译文 (鲨鱼字幕组), 原样采用
- 特效: kfx
- 字体: Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 模型未记录

## 可塑性的记忆

### 朝焼けのスターマイン (朝霞星火) - 今井麻美

- 文件: [朝焼けのスターマイン (朝霞星火) - 今井麻美.ass](../static/music/可塑性的记忆/朝焼けのスターマイン%20(朝霞星火)%20-%20今井麻美.ass)
- 收录: 2026-03-01; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: [lrclib 2144239](https://lrclib.net/api/get/2144239) 行时间, 振假名逐字自标, 逐字时间 CTC 对齐
- 中文翻译: 网易云 33684514 译文 (时空游历者), 按日文行拆合并改了少量措辞
- 特效: kfx
- 字体: Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 模型未记录

## 命运石之门

### ファティマ - いとうかなこ

- 文件: [いとうかなこ - ファティマ .ass](../static/music/命运石之门/いとうかなこ%20-%20ファティマ%20.ass)
- 收录: 2026-03-01; 更新: 2026-10-25
- 字幕来源: 第三方: [Seekladoom](https://github.com/Seekladoom/Seekladoom-ASS-Effect/blob/master/%E5%91%BD%E8%BF%90%E7%9F%B3%E4%B9%8B%E9%97%A8%200%20OP1.ass) (Seekladoom-ASS-Effect, 命运石之门 0 OP1)
- 歌词与时间轴: 随原字幕
- 中文翻译: 随原字幕
- 特效: 原字幕的特效, 本仓库未改
- 字体: 方正中粗雅宋_GBK, 方正韵动中黑_GBK, 方正楷体_GBK, FOT-MatisseV Pro B, FOT-TsukuGo Pro B, FOT-Greco Std B, FOT-TsukuMin Pro E, BO NX Bold, Faux Snow BRK; 未随仓库分发 (商用字体, 播放端没有时回退到系统字体)
- 工具与模型: Aegisub (原作者)

## 游戏人生

### オラシオン - 茅野愛衣 (ノーゲーム・ノーライフ ED)

- 文件: [茅野愛衣 - オラシオン (游戏人生 ED).ass](../static/music/游戏人生/茅野愛衣%20-%20オラシオン%20(游戏人生%20ED).ass) (kfx 特效版)
- 收录: 2026-03-01; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: [lrclib 18068664](https://lrclib.net/api/get/18068664) 行时间, 振假名照 UtaTen 逐字切分, 逐字时间 CTC 对齐
- 中文翻译: 本工程自译
- 特效: kfx v12 逐字像素式 (每句一式, 出现/唱到/唱完三刻) + 字周围的游戏物象
- 字体: Unifont / Unifont-JP (`unifont-16.0.04.otf`, `unifont_jp-16.0.04.otf`, OFL 1.1 与 GPLv2+ 双许可), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 模型未记录

## 天使の3P

### INNOCENT BLUE - 古賀葵, 大野柚布子, 遠藤ゆりか

- 文件: [INNOCENT BLUE - 古賀葵、大野柚布子、遠藤ゆりか.ass](../static/music/天使の3P/INNOCENT%20BLUE%20-%20古賀葵、大野柚布子、遠藤ゆりか.ass)
- 收录: 2026-03-07; 更新: 2026-03-15
- 字幕来源: 自制 (Heng_Xin, 提交说明 "ass为自制")
- 歌词与时间轴: 来源未记录
- 中文翻译: 来源未记录
- 特效: 自制
- 字体: 方正少儿_GBK, FOT-PopJoy Std B, Arial; 未随仓库分发 (商用字体, 播放端没有时回退到系统字体)
- 工具与模型: Aegisub; 模型未记录

### 羽ばたきのバースデイ (振翅的新生) - 大野柚布子, 遠藤ゆりか, 古賀葵

- 文件: [羽ばたきのバースデイ (振翅的新生) - 大野柚布子、遠藤ゆりか、古賀葵.ass](../static/music/天使の3P/羽ばたきのバースデイ%20(振翅的新生)%20-%20大野柚布子、遠藤ゆりか、古賀葵.ass)
- 收录: 2026-03-07; 更新: 2026-03-15
- 字幕来源: 第三方 [Seekladoom](https://assrt.net/xml/sub/608/608983.xml) (仅参考), Heng_Xin 补全为全曲歌词并加日语注音
- 歌词与时间轴: 随原字幕, 补全部分自制
- 中文翻译: 随原字幕, 补全部分自制
- 特效: 参考原字幕
- 字体: 方正少儿_GBK, FOT-PopJoy Std B, Arial; 未随仓库分发 (商用字体, 播放端没有时回退到系统字体)
- 工具与模型: Aegisub; 模型未记录

### 大切がきこえる (重要的倾听) - 古賀葵, 大野柚布子, 遠藤ゆりか

- 文件: [大切がきこえる (重要的倾听) - 古賀葵、大野柚布子、遠藤ゆりか.ass](../static/music/天使の3P/大切がきこえる%20(重要的倾听)%20-%20古賀葵、大野柚布子、遠藤ゆりか.ass)
- 收录: 2026-03-16; 更新: 2026-03-16
- 字幕来源: 来源未记录
- 歌词与时间轴: 来源未记录
- 中文翻译: 来源未记录
- 特效: 来源未记录
- 字体: 方正少儿_GBK, FOT-PopJoy Std B, Arial; 未随仓库分发 (商用字体, 播放端没有时回退到系统字体)
- 工具与模型: Aegisub; 模型未记录

### モノクローム果樹園 (黑白果树园) - 大野柚布子, 遠藤ゆりか

- 文件: [モノクローム果樹園 (黑白果树园) - 大野柚布子、遠藤ゆりか.ass](../static/music/天使の3P/モノクローム果樹園%20(黑白果树园)%20-%20大野柚布子、遠藤ゆりか.ass)
- 收录: 2026-04-27; 更新: 2026-04-27
- 字幕来源: 来源未记录
- 歌词与时间轴: 来源未记录
- 中文翻译: 来源未记录
- 特效: 来源未记录 (标题 "モノクローム果樹園 KFX")
- 字体: 更纱黑体 SC Semibold, Sarasa Gothic J Semibold (Sarasa Gothic, SIL OFL 1.1), Arial; 不随仓库分发
- 工具与模型: Aegisub; 模型未记录

## Charlotte

### Bravely You - Lia

- 文件: [Lia - Bravely You.ass](../static/music/Charlotte/Lia%20-%20Bravely%20You.ass)
- 收录: 2026-03-10; 更新: 2026-03-16
- 字幕来源: 第三方 [DHR×星冈](https://www.bilibili.com/video/BV1Js411v7nC) (原出处未知); Heng_Xin 微调 (把复述部分注明改为歌词, 如 `聴こえない`), 仿其特效拓展到全曲并加日语注音
- 歌词与时间轴: 随原字幕, 拓展部分自制
- 中文翻译: 随原字幕
- 特效: 原字幕的特效, 拓展部分仿写
- 字体: Source Han Sans Medium (OFL), 華康魏碑體, 華康POP1體W7, 華康新特明體, 華康宗楷體W7, 方正稚艺_GBK, 方正行楷_GBK, 方正中倩_GBK, 方正喵鸣, DFBiaoKaiShu, DFPFreeRyuyou-Lt, DFPHSGothic-W5, A-OTF Kyoukasho ICA Pro R, Noto Sans CJK TC Light, Arial; 未随仓库分发 (商用字体, 播放端没有时回退到系统字体)
- 工具与模型: Aegisub; 模型未记录

## 点兔

### ときめきポポロン♪ (心动泡芙♪) - チマメ隊

- 文件: [ときめきポポロン♪ (心动泡芙♪) - チマメ隊.ass](../static/music/点兔/ときめきポポロン♪%20(心动泡芙♪)%20-%20チマメ隊.ass)
- 收录: 2026-03-11; 更新: 2026-03-19
- 字幕来源: 第三方 [藤原七宝](https://github.com/Kinoshita-Shippo/Aegisub_Practice); Heng_Xin 仿其特效拓展到全曲并加日语注音
- 歌词与时间轴: 随原字幕, 拓展部分自制
- 中文翻译: 随原字幕
- 特效: 原字幕的特效, 拓展部分仿写
- 字体: Meiryo, FOT-ニューロダン Pro M; 未随仓库分发 (商用字体, 播放端没有时回退到系统字体)
- 工具与模型: Aegisub; 模型未记录

## 无职转生

### オンリー - 大原ゆい子 (無職転生 ED1)

- 文件: [大原ゆい子 - オンリー.ass](../static/music/无职转生/大原ゆい子%20-%20オンリー.ass) (魔杖·法阵); [大原ゆい子 - オンリー.assfx.ass](../static/music/无职转生/大原ゆい子%20-%20オンリー.assfx.ass) (注音卡拉OK·初代)
- 收录: 2026-04-04; 更新: 2026-12-09
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: 歌词与振假名 UtaTen, 时间 lrclib / 网易云 歌曲时间轴
- 中文翻译: 重译
- 特效: 默认: kfx3 (魔杖点字, 洛琪希的帽子, 水弹岩弹, 法阵); 初代: 第一代 Python 预渲染, 中日双行卡拉OK
- 字体: 默认: Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发); 初代: 更纱黑体 SC Semibold, Sarasa Gothic J Semibold (OFL, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 初代 assfx 生成器 (第一代 Python 生成器, 已由 kfx 取代); 模型未记录

## 东方

### 果てなき風の軌跡さえ (少女フラクタル, 双版混合)

- 文件: [果てなき風の軌跡さえ_双版混合.ass](../static/music/东方/果てなき風の軌跡さえ_双版混合.ass)
- 收录: 2026-04-27; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: 歌词 [東方同人CDの歌詞@Wiki](https://w.atwiki.jp/touhoukashi/pages/3247.html) 与 UtaTen 核对, 行时间由旧工程还原 + CTC
- 中文翻译: THBWiki 歌词:果てなき風の軌跡さえ 第二版译文, 按日文行拆分
- 特效: kfx
- 字体: Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 模型未记录

### 華鳥風月 (花鸟风月) - 幽閉サテライト

- 文件: [華鳥風月 (花鸟风月) - 幽閉サテライト.ass](../static/music/东方/華鳥風月%20(花鸟风月)%20-%20幽閉サテライト.ass) (花鸟风月·彼岸)
- 收录: 2026-10-25; 更新: 2026-12-01
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: 歌词与行时间 网易云 869119, 原文与 UtaTen iz16042510 核对, 振假名逐字自标, 逐字时间 CTC 对齐
- 中文翻译: 网易云 869119 译文 (译者 -愿你的长夏永不凋零-), 原样采用
- 特效: kfx v14 逐字书写, 字标·環, 樱树藤花, 符卡战
- 字体: Zen Old Mincho Black (`ZenOldMincho-Black.ttf`, OFL), Yuji Boku (`YujiBoku-Regular.ttf`, OFL), LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 模型未记录

## ちぃむdmp☆

### ろりこんでよかった~ - ちぃむdmp☆

- 文件: [ちぃむdmp☆ - ろりこんでよかった~.ass](../static/music/ちぃむdmp☆/ちぃむdmp☆%20-%20ろりこんでよかった~.ass) (一句一物); [ちぃむdmp☆ - ろりこんでよかった~.assfx.ass](../static/music/ちぃむdmp☆/ちぃむdmp☆%20-%20ろりこんでよかった~.assfx.ass) (粒子节拍·初代)
- 收录: 2026-10-25; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: lrclib 无结果, 歌词文本见 vocaloidlyrics.miraheze.org 与 utaten.com, 时间手工听写对齐
- 中文翻译: 来源未记录
- 特效: 默认: kfx v5 每句变出一样东西, 三次副歌落下三种糖; 初代: assfx 粒子与跳字
- 字体: Mochiy Pop One (`MochiyPopOne-Regular.ttf`, OFL), Lolita 萝莉体 (`Lolita-萝莉体.ttf`, 许可不明, 待核), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 初代 assfx 生成器 (第一代 Python 生成器, 已由 kfx 取代); 模型未记录

## 漆黑子弹

### トコハナ (常花) - やなぎなぎ (ブラック・ブレット ED)

- 文件: [やなぎなぎ - トコハナ (常花).ass](../static/music/漆黑子弹/やなぎなぎ%20-%20トコハナ%20(常花).ass); [トコハナ_v5预览.ass](../static/music/漆黑子弹/トコハナ_v5预览.ass) (v5 预览, 独立条目)
- 收录: 2026-10-25; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: [lrclib 9581958](https://lrclib.net/api/get/9581958) 行时间, 逐字时间 CTC 对齐
- 中文翻译: 来源未记录
- 特效: assfx 中日双语卡拉OK特效
- 字体: LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1)
- 工具与模型: assfx 生成器 (第一代 Python 生成器, 已由 kfx 取代); 模型未记录

## 罪恶王冠

### The Everlasting Guilty Crown - EGOIST (罪恶王冠 OP2)

- 文件: [EGOIST - The Everlasting Guilty Crown (罪恶王冠 OP2).ass](../static/music/罪恶王冠/EGOIST%20-%20The%20Everlasting%20Guilty%20Crown%20(罪恶王冠%20OP2).ass) (青晶·虚空); [EGOIST - The Everlasting Guilty Crown (罪恶王冠 OP2).assfx.ass](../static/music/罪恶王冠/EGOIST%20-%20The%20Everlasting%20Guilty%20Crown%20(罪恶王冠%20OP2).assfx.ass) (光晕浮尘·初代)
- 收录: 2026-10-25; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: [lrclib 3691857](https://lrclib.net/api/get/3691857) 行时间, 振假名逐字标注, 逐字时间按能量对齐
- 中文翻译: 来源未记录
- 特效: 默认: kfx 重制 (青色世界, ヴォイド 结晶); 初代: assfx 光晕加浮尘
- 字体: 默认: Shippori Mincho B1 (`ShipporiMinchoB1-Bold.ttf`, SIL OFL 1.1), LXGW WenKai Medium (`LXGWWenKai-Medium.ttf`, SIL OFL 1.1), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1), Dela Gothic One (OFL), Mochiy Pop One (OFL), Arial (样式默认名, 不随仓库分发); 初代: Lolita 萝莉体 (`Lolita-萝莉体.ttf`, 许可不明, 待核), Cormorant Garamond Light (`CormorantGaramond-Light.ttf`, SIL OFL 1.1)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 初代 assfx 生成器 (第一代 Python 生成器, 已由 kfx 取代); 模型未记录

## 黄漫老师

### adrenaline!!! - TrySail (エロマンガ先生 ED)

- 文件: [adrenaline!!! - TrySail.ass](../static/music/黄漫老师/adrenaline!!!%20-%20TrySail.ass)
- 收录: 2026-10-25; 更新: 2026-12-13
- 字幕来源: 自制 (Heng_Xin)
- 歌词与时间轴: [lrclib 9420646](https://lrclib.net/api/get/9420646) 行结构, 振假名逐字自标, 逐字时间 CTC 对齐
- 中文翻译: 网易云 479938319 译文 (译者 赤坂-龙之介), 按日文行拆分, 少量按原文校改
- 特效: kfx
- 字体: Mochiy Pop One (`MochiyPopOne-Regular.ttf`, OFL), ZCOOL KuaiLe (`ZCOOLKuaiLe-Regular.ttf`, OFL), Arial (样式默认名, 不随仓库分发)
- 工具与模型: kfx 生成器 (`.agents/skills/hx-anime-karaoke-ass/scripts/kfx`), libass 渲染校对; 模型未记录

## 不在仓库的条目

### 来自深渊 Made In Abyss

- 文件: 仓库里没有这首的 ASS (旧文档里链接就是空的), 只保留来源记录
- 字幕来源: 第三方 [Seekladoom](https://assrt.net/xml/sub/609/609368.xml)
