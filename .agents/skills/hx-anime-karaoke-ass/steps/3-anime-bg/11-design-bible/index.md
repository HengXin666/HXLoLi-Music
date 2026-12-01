# 11 作品设计圣经

## 只做这一件事

把第 10 步的元素表整理成 `proj/bible/` 下四份结构化 JSON: 符号, 角色, 名场面与台词, 逐句对位. 每个符号写来源类型和专属度, 让第 39 步能做换番名检查, 让第 49 步能做落地追溯

## 命令

```bash
hx-karaoke bible_skeleton.py --project proj                      # 从 anime.elements.md 与 lyrics.txt 起骨架, 只搬运不判断
hx-karaoke judge/check_bible.py --project proj --stage bible     # 本步判据
hx-karaoke judge/selftest_bible.py                               # 改了 scripts/judge/ 的圣经判据后跑
```

## 怎么填

- 字段与例子见 `steps/3-anime-bg/11-design-bible/impl/formats.md`, 填之前读
- 来源只分四型: official (官方设定, 官网, 主创访谈), original (原作原文), community (百科, 博客, 问答, 报道), screen (只有画面证据)
- 专属度 unique 0..3: 3 = 只在本作成立, 2 = 本作赋予专门含义, 1 = 题材通用, 0 = 任何作品都成立
- 专属 (>=2) 要有 official 或 original 来源; 只有 community 来源时至少 3 个. 只有 screen 证据的符号有效专属度按 1 算. 为什么: 社区梗误传, 画面只能学形状不能编语义
- 角色卡给每个出场角色列色板 (发, 衣, 道具, 符卡光), 每色指向一个符号, 写出处. 第 47 步的行色只从这里选
- 逐句对位: 每句写 basis (direct / inferred / none) 和它对位的符号, 名场面或台词; none 要写为什么不对位
- 题材两个轴 (底片题材, 情绪) 在这一步定, 读 `shared/genres/index.md` 选两份规范, 写进 `design.md` 的「立场」

## 产物

- `proj/bible/symbols.json`: 作品名, 来源表, 符号表
- `proj/bible/characters.json`: 角色卡与色板
- `proj/bible/scenes.json`: 名场面与台词
- `proj/bible/lyric-map.json`: 逐句对位, 每句一行

## 过关条件

- `check_bible.py --stage bible` 0 FAIL
- 专属符号至少 4 个, 角色卡至少 2 张, 名场面至少 2 个 (`scripts/judge/c_bible.py` 的下限)
- 每句都在 `lyric-map.json` 里, 引用的 id 都存在
