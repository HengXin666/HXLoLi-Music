# 39 整曲方向

## 只做这一件事

从设计圣经发散 2-3 套整曲方向, 做换番名检查, 选定一套. 选定的方向定下主菜, 全曲高潮, 母题和行色的来源

## 命令

```bash
hx-karaoke judge/check_bible.py --project proj --stage directions   # 本步判据: 换番名检查
hx-karaoke judge/blind_bible.py --project proj --packet             # 去名盲审包, 阈值未标定只报 WARN
```

## 怎么做

- 每套写: 母题, 运动语言, 色彩 (每色有出处), 字体气质, 高潮段处理. 字段见 `steps/3-anime-bg/11-design-bible/impl/formats.md` 的 directions.json 一节
- 换番名检查是机械的: 专属母题少于 2 个, 不到一半, 或高潮没用专属母题, 就判 "换掉番名仍成立", 这一套不许选
- 定方向的方法 (调研, 主菜, 高潮, 递进, 登场, 大物件) 见 `steps/4-kfx/39-directions/impl/method.md`, 动手前读

## 产物

- `proj/bible/directions.json`: 2-3 套方向, 一套 `chosen: true`
- `proj/design.md` 的「立场」「意象」两节: 写清选定方向和出处

## 过关条件

- `check_bible.py --stage directions` 0 FAIL
- 选定方向的高潮段至少用一个专属母题
- 「立场」里写了题材两个轴和这首歌至少 3 个新动作
