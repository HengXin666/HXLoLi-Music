# 设计圣经六份 JSON 的格式

`scripts/judge/bible_io.py` 读这六份, `scripts/judge/selftest_bible.py` 的 `base()` 是一份能过全部判据的完整样例. 字段有疑问时以那两个文件为准

## symbols.json (第 11 步)

```json
{"version": 1,
 "work": {"title": "作品名", "aliases": ["别名"]},
 "sources": [{"id": "O", "type": "official", "name": "官网", "url": "https://..."}],
 "symbols": [{"id": "gem", "name": "王冠宝石", "kind": "token", "unique": 3, "unique_why": "只此一部",
              "form": "额前红宝石", "refs": [{"src": "O", "quote": "原文摘句"}]}]}
```

- `type` 只许 official / original / community / screen
- 每条 `refs` 指向来源表, 带原文摘句 `quote`
- `form` 写画出来的样子, 第 49 步和盲审读它

## characters.json (第 11 步)

```json
{"version": 1, "characters": [{"name": "アリス", "aliases": [], "temperament": ["静"], "motion": "慢",
  "type_mood": "细明朝", "colors": [{"hex": "#112233", "what": "发色", "symbol": "gem"}]}]}
```

- `name` 要能在 `anime.background.json` 的 characters 里找到
- 每个颜色的 `symbol` 指向符号表

## scenes.json (第 11 步)

```json
{"version": 1,
 "scenes": [{"id": "sc1", "what": "加冕", "where": "第1话", "symbols": ["gem"], "refs": [{"src": "O", "quote": "..."}]}],
 "quotes": [{"id": "q1", "text": "剣を抜け", "speaker": "アリス", "refs": [{"src": "P", "quote": "..."}],
             "echo": [{"line": 1, "how": "同一动作"}]}]}
```

## lyric-map.json (第 11 步)

```json
{"version": 1, "lines": [
  {"line": 0, "text": "星を見た", "basis": "direct", "plot": "加冕夜", "refs": ["gem", "sc1"]},
  {"line": 3, "text": "さよなら", "basis": "none", "why": "告别, 不对位"}]}
```

## directions.json (第 39 步)

```json
{"version": 1, "directions": [{"id": "A", "name": "王冠", "chosen": true,
  "motifs": ["gem", "blade", "tower", "rain"], "motion": "上升",
  "palette": [{"hex": "#112233", "from": "アリス"}], "type_mood": "细明朝",
  "climax": {"lines": [1], "motifs": ["blade"], "treatment": "剑光"},
  "swap_test": {"swap_to": "别的番", "holds": false, "why": "宝石与剑只在本作"}, "reject_reason": ""}]}
```

- 2-3 套, 只有一套 `chosen: true`; 两套母题的 Jaccard 不超过 0.6
- `swap_test.holds` 是自评, 和机械结果矛盾判 FAIL

## landing.json (第 49 步之后)

```json
{"version": 1, "gen": ["生成器源文件"], "items": [
  {"symbol": "gem", "fx": "fx_star", "lines": [0], "marker": "\"crown_gem\"", "what": "额前红宝石"}]}
```

- `fx` 要在 `gen` 的源码里存在, 函数体里有 `marker`; manifest 或设计表把这个 fx 绑到 `lines`. 认一层间接调用
- 至少 3 个专属符号走通
