#!/usr/bin/env bash
# sync_tools.sh — 把顶层 tools/ + .github/workflows 同步到 include_in_sync=true 的子项目仓库
#
# 在 Project 顶层运行：
#   bash tools/sync_tools.sh
#
# 同步内容：
#   tools/{health_check.py, render_tracker.py, query.py, project_registry.py, README.md}
#       → <project>/tools/
#   .github/workflows/health-check.yml
#       → <project>/.github/workflows/health-check.yml
#
# 同时确保 <project>/.gitignore 含 tools/.index.db 与 tools/__pycache__/。
#
# 这是单向同步：顶层是 source of truth，每次 tools/ 有更新就跑一次。

set -euo pipefail

cd "$(dirname "$0")/.."   # → Project 顶层
ROOT=$(pwd)

# 项目清单从 shared/project-registry.json `include_in_sync=True` 读取。
# 取 `path` 字段（不是 slug）——slug 是稳定 ID，path 是文件系统位置，两者可解耦。
# 已收官项目（include_in_sync=false）自动不在此列。
# 兼容 macOS 默认 bash 3.2（无 mapfile/readarray），用 while-read 循环代替。
PROJECTS=()
while IFS= read -r line; do
  [ -n "$line" ] && PROJECTS+=("$line")
done < <(python3 tools/project_registry.py --include sync --field path)
if [ "${#PROJECTS[@]}" -eq 0 ]; then
  echo "  ⚠️  shared/project-registry.json 中无 include_in_sync=true 的项目，退出" >&2
  exit 1
fi

# ─── 同步 tools/ ────────────────────────────────────────────────────
TOOLS_FILES=(health_check.py render_tracker.py query.py project_registry.py README.md)
for proj in "${PROJECTS[@]}"; do
  if [ ! -d "$proj" ]; then
    echo "  ⚠️  跳过 $proj（目录不存在）"
    continue
  fi
  echo "  → 同步 tools/ → $proj/tools/"
  mkdir -p "$proj/tools"
  for f in "${TOOLS_FILES[@]}"; do
    if [ -f "tools/$f" ]; then
      cp "tools/$f" "$proj/tools/$f"
    fi
  done
  # tools/.index.db 是派生索引，不复制（每个仓自己生成）

  # ─── 同步 .github/workflows ──────────────────────────────────────
  echo "  → 同步 .github/workflows → $proj/.github/workflows/"
  mkdir -p "$proj/.github/workflows"
  if [ -f ".github/workflows/health-check.yml" ]; then
    cp ".github/workflows/health-check.yml" "$proj/.github/workflows/health-check.yml"
  fi

  # ─── 确保 .gitignore 含派生索引和 cache ──────────────────────────
  GI="$proj/.gitignore"
  for entry in "tools/.index.db" "tools/__pycache__/"; do
    if [ -f "$GI" ] && ! grep -qF "$entry" "$GI"; then
      echo "" >> "$GI"
      echo "# 自动生成（sync_tools.sh）" >> "$GI"
      echo "$entry" >> "$GI"
      echo "    + 加 .gitignore: $entry"
    fi
  done
done

echo ""
echo "✅ 同步完成。各项目仓现可独立跑："
echo "   cd <project> && python3 tools/health_check.py"
echo "   cd <project> && python3 tools/render_tracker.py --check"
echo ""
echo "📦 提醒：各子项目仓需要 commit + push 同步后的更改。"
