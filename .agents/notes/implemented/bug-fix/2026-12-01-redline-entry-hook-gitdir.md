# Agent Note: 红线入口在 git hook 里找错仓库根

Status: implemented

Decision-ID: redline-entry-hook-gitdir

## Code

- `scripts/redlines/agent_notes.py`

## Problem

入口原来用 `git -C scripts/redlines rev-parse --show-toplevel` 求仓库根. 在 pre-commit 钩子 (以及 hxoa 提交前检查) 里 git 已经设了 `GIT_DIR`, 这时 git 不再向上找工作树, 而是把 `-C` 指的目录当成工作树根, 得到 `scripts/redlines` 自己. 门禁随后去找 `scripts/redlines/.agents/skills/hx-agent-notes/scripts/redline/requirements.txt`, uv 报 File not found, 所有提交都被拒. 手动跑 `uv run scripts/redlines/agent_notes.py` 没有 `GIT_DIR`, 所以一直没暴露.

## Decision

仓库根按入口文件的位置算: 入口固定放在 `<repo>/scripts/redlines/`, 取 `Path(__file__).resolve().parents[2]`. 不再调用 git, 也就不受钩子环境变量影响. 入口被挪到别的深度时要同步改这里.

## Alternatives considered

- 子进程里清掉 `GIT_DIR` / `GIT_INDEX_FILE` 再跑 rev-parse: 保留"问 git"的写法, 但 verify.py 的 `--staged` 正要靠钩子给的 index, 清环境只能清在这一次调用上, 绕且容易误伤
- Do nothing / reuse existing: 不改, 遇到就 `--skip-check`; 省事, 但等于红线在提交时永远不生效

## Consequences

钩子, hxoa 检查, 手动运行三种场景结果一致, git worktree 里也对 (仓库根是工作树自己). 代价是入口位置写死了深度.
