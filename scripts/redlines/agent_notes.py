#!/usr/bin/env -S uv run
"""Project Agent Notes redline entry; implementation lives in the vendored skill."""
import os
import sys
from pathlib import Path

# Agent Notes: 红线入口在 git hook 里找错仓库根
# .agents/notes/implemented/bug-fix/2026-12-01-redline-entry-hook-gitdir.md
repo = Path(__file__).resolve().parents[2]
# Agent Notes: HXLoLi-Music 接入 Agent Notes v2
# 
# Agent Notes: HXLoLi-Music 接入 Agent Notes v2
# .agents/notes/implemented/process/2026-10-08-repository-agent-notes-v2-adoption.md
gate = repo / '.agents/skills/hx-agent-notes/scripts/redline'
os.execvp('uv', ['uv', 'run', '--with-requirements', str(gate / 'requirements.txt'), 'python', str(gate / 'verify.py'), '--repo', str(repo), *sys.argv[1:]])
