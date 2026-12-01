# scripts/setup 文件索引

本目录每个文件一行, 说明取自文件头. 由 `scripts/skilldoc/gen_index.py` 生成, 不要手改

- `device.py`: 统一的 torch 设备选择: **默认自动用 GPU**, 探测不到才回 CPU
- `device_check.py`: 实测同一段音频在 GPU 与 CPU 上的对齐差异, 回答"默认开 GPU 会不会改变结果"
- `env.py`: 运行环境的位置与依赖清单 (从各脚本头部的 inline 依赖块汇总)
- `fetch_fonts.py`: 下载本 skill 需要的字体到 <skill>/fonts/
- `fonts_check.py`: 字体是否需要补齐 (与 fetch_fonts.py 的下载目标同一份名单)
- `setup_env.py`: 一键建好本 skill 的运行环境 (venv + 依赖 + 字体 + 设备自检)
