# scripts/assdoc 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `__init__.py`: ASS 最小读写 (assdoc) 与单元清单/参数层 (spec). 原在 , 旧预览台删除时 (2026-11-09) 移到这里, 供 accept/ 与 selfreview/ 共用
- `assdoc.py`: ASS 的最小读写: 头部原样保留, band 登记行单独解析, 事件逐条成 dict
- `design.py`: 设计稿 (design.md) 给验收台用的视图. 格式与校验只有一份: (说明见 kfx/kfx_README.md)
- `spec.py`: 参数层 (预览台 v2): 改的是生成器的输入, 不是 ASS 文本
