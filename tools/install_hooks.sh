#!/bin/sh
# install_hooks.sh — 把 tools/git-hooks/* 软链到 .git/hooks/
#
# 在仓库根目录运行：
#   sh tools/install_hooks.sh
#
# 行为：
# - 把 tools/git-hooks/pre-commit 软链到 .git/hooks/pre-commit
# - 软链方式让 hook 改一处所有仓库自动生效（如果 hook 内容更新，
#   只需要 git pull 各仓即可，不用重装）
# - 如果 .git/hooks/pre-commit 已存在且不是软链，备份成 .bak 后再装

set -e

if [ ! -d .git ]; then
  echo "❌ 当前目录不是 git 仓库根" >&2
  exit 1
fi

if [ ! -d tools/git-hooks ]; then
  echo "❌ tools/git-hooks/ 不存在（请先 sync 工具）" >&2
  exit 1
fi

mkdir -p .git/hooks

for src in tools/git-hooks/*; do
  name=$(basename "$src")
  dst=".git/hooks/$name"

  # 已经是预期的软链 → 跳过
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "../../$src" ]; then
    echo "  ✓ $name 已安装（软链）"
    continue
  fi

  # 已存在但不是预期目标 → 备份
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    bak="$dst.bak.$(date +%Y%m%d-%H%M%S)"
    mv "$dst" "$bak"
    echo "  ⚠️  备份原 $name → $(basename "$bak")"
  fi

  ln -s "../../$src" "$dst"
  chmod +x "$src"
  echo "  ✓ 安装 $name → $dst （→ $src）"
done

echo ""
echo "✅ 安装完成。试试改一个 worklines/*.md 然后 commit，"
echo "   pre-commit hook 会自动跑 render_tracker + health_check。"
echo "   应急绕过：git commit --no-verify"
