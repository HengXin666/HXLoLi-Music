#!/usr/bin/env bash
# 验收台展示版: 构建 + 导出发布库成品 (+ 可选推到 gh-pages 分支, GitHub Pages 选 "Deploy from a branch: gh-pages /").
#   bash pages.sh            # 只生成到 $HX_PAGES_OUT (默认 /tmp/hx-pages), 可用 python3 -m http.server 在子路径下预览
#   bash pages.sh --push     # 生成后把站点作为 gh-pages 的单个提交强推 (不留历史, 仓库不会越推越大)
# 为什么在本机做而不是 Actions: 定制 libass (assets/octopus) 与 skill 字体不在 git 里, CI 拿不到.
# 站点根默认 /HXLoLi-Music/ (仓库名), 换仓库或自定义域名时设 HX_PAGES_BASE=/ 之类.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(git -C "$HERE" rev-parse --show-toplevel)"
OUT="${HX_PAGES_OUT:-/tmp/hx-pages}"
export HX_PAGES_BASE="${HX_PAGES_BASE:-/HXLoLi-Music/}"
npm --prefix "$HERE/web" run build -- --mode pages
python3 "$HERE/server/pages_export.py" --out "$OUT" --site "$HX_PAGES_BASE"
if [ "${1:-}" = "--push" ]; then
  URL="$(git -C "$ROOT" remote get-url origin)"
  cd "$OUT"
  rm -rf .git
  git init -q -b gh-pages
  git add -A
  git -c user.name="$(git -C "$ROOT" config user.name)" -c user.email="$(git -C "$ROOT" config user.email)" \
      commit -qm "pages: $(date '+%F %T')"
  git push -f "$URL" gh-pages
  rm -rf .git
fi
