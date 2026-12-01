# kfx 成品交付前的自检

规则号全 skill 统一. 工具表与通过标准在 `scripts/kfx/kfx_README.md` 的「自检工具」一节

26. **交付前逐帧自审, 跑完自检工具链.** 工具与通过标准见 `kfx_README.md`「自检工具」表: `kfx_check` PASS, `kfx_test` ALL PASS, `kfx_residue` 0, `kfx_tailprobe` EARLY/CLASH 0 (物象字 FADED 除外), `kfx_legibility` 0 条低于 3:1 (字体配色模板, 规则 43), `kfx_keyprobe` 严重 0. 再用真渲染出带时间戳的 1:1 拼图 (进场, 唱中, 换句, 收尾, 每个高潮), 自己逐帧看过, 回复里写看了哪几处, 还剩什么拿不准. 成品体积 >= 15 MB, 没有上限 (用户 2026-11-26: "越大越好 ... 希望大于 15 MB, 这能看出你是否用心做特效"; 用户 2026-11-29: "我的文件大小是无上限", 不许为体积砍特效; kfx_check K4 < 15 MB 警告). 截图没看过不交付

体积上限只有一条: 进 git 的单个文件小于 100 MB (GitHub 拒收), 见 `steps/1-source/00-env/index.md` 的「发布」. 设计不为体积砍特效
