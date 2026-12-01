# scripts/karetpl 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `CONTRACT.md`: karetpl 执行 ASS 内嵌模板程序
- `__init__.py`: karetpl 执行 ASS 内嵌模板程序(Karaoke Templater 的运行时)
- `bezier.py`: 贝塞尔等速采样 原程序 `bezier_n_uniform_speed` 的 Python 等价实现
- `directives.py`: 模板指令: maxloop / multiloop / retime
- `evaluator.py`: Evaluator 模板里 `!expr!` 与 `$name` 的求值门面
- `example.py`: karetpl 用法示例: 读一份带模板的 ASS, 执行它, 写出结果
- `expander.py`: Expander 执行 Program, 产出 Event
- `lua.py`: Karaoke Templater `code` 行的执行器 Lua 语句的一个足够子集
- `metrics.py`: 度量: 把"一个字多宽"与"整行放哪"抽出来, 让字体可替换
- `model.py`: karetpl 的数据模型 ASS 被拆成"程序"与"数据"两层
- `parse.py`: 把 ASS 文本解析成 Program
- `verify.py`: karetpl 自检: 拿一份**带模板的成品**, 看展开结果与原文件里的事件是否逐字节一致
- `writer.py`: AssWriter 把 Event 列表落成 ASS
