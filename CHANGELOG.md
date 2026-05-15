# Changelog

PWSI 模板的变更记录。遵循 [Keep a Changelog](https://keepachangelog.com/) 思路：按版本倒序，每版分 Added / Changed / Fixed / Removed。

## [Unreleased]

### Added (codex 第 2 轮评审落地)
- `tools/query.py --workline <slug> --full`：默认输出定位器；`--full` 加上工作线「当前状态」+「下一步」段 + 各 artifact 标题 / 摘要——给二次创作 query 闭环用
- `tools/generate_weekly_report.py` 扫 `tracker.md`「项目级里程碑」表（AGENTS.md §F 三源核对要求的"跨工作线里程碑"）
- `coordination/handoff/2026-05-15-0930-claude-to-codex-inquire.md` demo handoff 示例
- `shared/topics/cross-project-pattern-foo.md` 跨项目 topic 示例
- `templates/skill.md` Agent skill 定义模板（可选用 Claude Code / Codex / Cursor 等）
- AGENTS.md 新增「Agent Skills（可选）」段
- AGENTS.md §13a「哪些纪律是自动强制的，哪些靠 agent 自律」明确列表（4 项自动 + 4 项自律）
- `example-project/tools/SYNC_NOTE.md` 「子项目副本缺以下脚本」差异表 + 「子项目仓的 git-hooks 策略」段

### Changed (codex 第 2 轮评审落地)
- `tools/health_check.py`：registry 启用项目但目录不存在从静默跳过改为 WARN
- `tools/generate_weekly_report.py`：缺目录改为 stderr WARN（不静默漏聚合）
- `.github/workflows/health-check.yml` paths 加 `shared/project-registry.json` / `AGENTS.md` / `CLAUDE.md` / `.github/workflows/**`
- `tools/generate_weekly_report.py` strftime `%-m` → 手动 `monday.month` 拼接（Windows Python 兼容）
- `tools/sync_tools.sh` 注释 "同步到 3 个子项目仓库" → "include_in_sync=true 的子项目"
- `example-project/README.md` `sed -i ''` macOS-only → cross-platform python3 + 加 `--full` 示例输出段
- `example-project/tools/SYNC_NOTE.md` 「Monorepo 默认演示」修正为「Multi-repo 默认演示」
- `templates/README.md` 模板表加 skill.md 行
- `README.md` owner 改名说明从三处改名扩为四处（补 `tools/git-hooks/pre-commit` 归因正则）

### Added (后续)
- Multi-repo 部署模式显式演示：example-project 现在自带 `tools/` 副本 + `.github/workflows/health-check.yml` + `.gitignore`，作为"独立 GitHub 仓子项目"布局参考
- `example-project/tools/SYNC_NOTE.md`：解释 tools/ 是顶层副本、维护流程、双层 .index.db 机制
- AGENTS.md 新增「Monorepo vs Multi-repo（项目仓自治）」段：双层 .index.db 设计 + sync_tools.sh 同步链 + 两种模式取舍
- README.md 新增「双层全文检索（SQLite FTS5）」段：解释 query.py 在两种模式下的索引落点

### Changed (后续)
- `shared/project-registry.json`：example-project `include_in_sync: false → true`
- `.gitignore`：`tools/.index.db` → `**/tools/.index.db` 以覆盖子项目副本

### Added
- 推荐项目目录布局段（AGENTS.md + README.md）：`docs/` `code-notes/` `deploy/` `ops/` + 嵌套代码仓
- example-project 落地 4 个辅助目录（docs / code-notes / deploy / ops），各含说明 README
- PWSI Lite 路径（README.md）：单人单 agent 场景可跳过 coordination + 多 agent 协议
- `tools/project_registry.py` 增加 `slug_to_path()` / `load_paths()` 帮助函数：脚本通过 `path` 字段解析项目目录，slug 与 path 解耦
- `tools/generate_weekly_report.py` 增加 single 模式：子项目独立仓库内无 registry 也能跑
- `tools/health_check.py` 显式传入不存在的 target 现在报 ERROR（而非静默跳过）
- `.github/workflows/weekly-report-draft.yml` 加 upload-artifact 步骤，CI 产物保留 30 天
- 根目录 `CHANGELOG.md`（本文件）

### Changed
- `coordination/conflicts.md` 改为**严格只追加**：H3 不删不移；裁决方式从"移到已关闭段"改为"原地追加 H4 resolved 段"。`tools/git-hooks/pre-push` 与 `tools/health_check.py` 同步识别新规则
- `shared/agent-sync-call-protocol.md` §2 标题从"双向对称"改为"命令形态示例"，开头声明"当前模板只保证 claude→codex 单向同步"
- `shared/external-sync-map.md.template` 同步触发源从 tracker.md 改为真相源（worklines / log.md），与 AGENTS.md 工作流 E 对齐
- `README.md` quick-start 改 `sed -i ''`（macOS 专属）为 cross-platform `python3 -c`
- `README.md` 验证段落明示首跑预期 3 个 WARN + 0 ERROR
- `templates/artifact.md` 的 `external_refs` 从多行 list 改为 inline list；AGENTS.md 文件模板段加 parser 限制说明
- `example-project/tracker.md` 过期注释（"模板项目未含 deploy/"）更正

### Fixed
- `tools/generate_weekly_report.py` 移除私有项目残留注释（"生产 Dify 升级至 1.13.3" → 中性示例）

## [0.1.0] — 2026-05-15 模板首次发布

### Added
- PWSI 架构主协议：worklines / artifacts / topics 三层 + log.md 事件流 + tracker.md 派生视图
- 多 Agent 协作纪律 v4：active / handoff / conflicts / audit + 入场 / 离场 / 写操作 / 协商续行 / 同步对话协议
- `shared/project-registry.json` 项目清单单点真相源
- `tools/`：health_check / render_tracker / query (FTS5) / generate_weekly_report / project_registry / external_sync (placeholder) / install_hooks / sync_tools
- `tools/git-hooks/`：pre-commit / commit-msg / pre-push 三件套
- `.github/workflows/`：health-check + weekly-report-draft
- `templates/`：workline / artifact / topic / tracker / log 5 个空白模板
- `example-project/`：4 worklines (active / blocked / archived) + 3 artifacts + 1 topic + log + tracker 完整示范
- 文档：AGENTS.md / README.md / LICENSE (MIT) / coordination/README.md / templates/README.md / tools/README.md / weekly-reports/README.md
