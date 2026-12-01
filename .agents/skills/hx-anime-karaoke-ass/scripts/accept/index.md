# scripts/accept 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `__init__.py`: Python 模块
- `accept.py`: 验收台的命令行 (v3): "好" 的冻结, G2 改代码核对, issues 读写. 规则见
- `cands.py`: 候选 (换一个构想 -> 2-3 个候选 -> 挑选 -> 冻结). 规则见
- `g2.py`: G2 (agent 改代码版, plan 2.3): 改前预测影响集, 改后三条硬核对
- `goods.py`: "好" 的冻结: 快照是保证, 指纹是报警 (plan 2.4)
- `issues.py`: issues.json: 用户在验收台上标的每一条. 格式见
- `reviewlog.py`: review.jsonl 的处理状态 (台子写标注, accept 回写状态). 格式见 "标注记到哪里"
- `sel.py`: 选区 -> 事件. 验收台的选区是 "单元 + 句内字偏移 + 可选时间框", 不是 Name 正则
- `selftest_accept.py`: 验收台第 2 步自测: 在旧版示例 (git 83316ec 的 examples/mushoku_ed1, 由 git archive 导出到临时目录, 不在工作区留副本) 上走一遍追踪, "好" 的冻结, G2 三条
