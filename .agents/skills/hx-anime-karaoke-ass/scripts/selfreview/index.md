# scripts/selfreview 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `__init__.py`: Python 模块
- `budget.py`: 自审的重写预算. 规则见
- `packet.py`: 一轮自审的准备: 定要审的句, 增量抽帧, 写两份盲审包和答案
- `rv.py`: 自审的共用读取: 剧本, 高光, 每句时间, 每句事件指纹, 句 -> 单元
- `score.py`: 读两份盲审结论, 按剧本与答案判每句的五项: intent / readable / style / vs_bar / unique
- `selfreview.py`: 自审 (用户看到之前): 增量抽帧, 两个盲审, 按预算自动重写. 规则见
- `selftest_selfreview.py`: 自审自测: 用 judge 自测的 6 句玩具工程 + 4 个干扰工程, ffmpeg 出帧. 盲审结论由本脚本按场景写入
