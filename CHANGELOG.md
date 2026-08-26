# Changelog

PWSI 模板的变更记录。遵循 [Keep a Changelog](https://keepachangelog.com/) 思路：按版本倒序，每版分 Added / Changed / Fixed / Removed。

## [0.2.0] — 2026-08-26 · 分层化 + 四层兜底

> 这一版把上游真实仓库三个多月的迭代脱敏回灌进模板。主线是三件事：
> **文档分层加载**、**工程兜底从三层扩到四层**、**把「增删 agent」这件事从口口相传变成可执行回归**。

### Added — 新的 `.skill/` 教学层（progressive disclosure）

- `.skill/` 五件套：`work-tracking`（调度中枢）/ `workline-update`（最高频）/
  `weekly-report` / `pwsi-write` / `pwsi-review`，外加 `.skill/README.md`（分层理由 + 各 CLI 怎么接）
  与 `.skill/_archived/README.md`（归档纪律）
- `.skill/work-tracking/references/proj-example-project.md`：演示「slug 映射表放 SKILL.md、
  业务上下文放 references/」的拆法——后者按需读，不占常驻预算
- AGENTS.md 新增「**本仓 AGENTS.md 分层导航**」段：契约 / 教学 / 模板三层的加载时机表

### Added — 协议

- **§5a 自动 commit / push 授权** + **§5b agent 的自主处置范围**（4 类自主 + 5 类明确排除），
  含「授权进契约 = 永久生效且跨 agent；停在 handoff = 一次性」的理由
- **§9「agent 名单真相源」+ 12 类扩面清单**：增删 agent 要改哪 12 处、漏改各自的后果
  （第 3 类漏改 = **静默漏检**，最危险）
- **§12 race window 的 N≥3 推广**：全局收敛到 `started` 最早的一名，
  而非 pairwise「看到谁就撤」（后者在三方以上会互撤或全撤空）
- **§13 工程兜底从三层扩到四层**：新增「会话末 hook + `session_reflect.py`」，
  并如实声明 CI 覆盖边界（项目目录被 gitignore / 是独立仓时，远端 CI 只能看到元层）
- **§14 接入第 N 个 agent 的方向矩阵**：N×(N-1) 条有向边逐边实测，
  状态词只用「✓ 已验证 / 未验证 / **不可测**」三个且不得混用；细节移到
  `shared/agent-sync-call-protocol.md` §9-§10（该文档升到 v1.2）
- **红线 11**：顶层与子目录 AGENTS.md 不得删改对方约定，例外必须显式列出
- **「查询优先（query-first）」段**：先查已编译索引再 grep，是核心原则 2 的执行面
- 「反复发生的教训」新增第四条（通用，建议保留）：**commit 配置 / 凭据相邻内容前必须 diff 扫敏感信号**
- 「关键拒绝」段补「过度工程原则」：几个月才变一次的东西，配置化 ROI 通常为负

### Added — 工具

- `tools/session_reflect.py`：agent-agnostic 的会话末反思。扫本次 audit 增量，
  提示 capability_decline 该不该提级成教训 / 是否疑似改写只追加层 / 新工作线缺不缺里程碑表。
  无事静默，200ms 内完成。session_id 游标**分键**（不分键的话并发会话会互相吃掉增量）
- `tools/tests/test_agent_identity.py`：§9 那 12 类的**可执行回归**。
  写完当场就抓出 2 处真实遗漏（`shared/templates/` 的 workline.md 与 README.md 未列全名单）
- `tools/git-hooks/pre-commit` 新增 **staged-diff secret 扫描**：
  凭据模式任何文件命中即拦；IP 模式在 `coordination/` 内 WARN 放行、其他文件拦。
  `CRED_RE` 要求值是**字面量**而非代码表达式——宽松写法会把压缩 JS 的
  `var Token = require_Token();` 全量误报。所有读 diff 的 grep 加 `-a`，
  让扫描面不依赖 PATH 上是哪个 grep（ugrep 带 `-I` 会跳过含 NUL 的输入）
- `tools/git-hooks/pre-commit` 新增 **commit 时刷新 FTS5 索引**（best-effort）——
  否则长期无人查询时索引静默陈旧，query-first 名存实亡

### Added — health_check 从 2 组扩到 3 组

- **协作组**从 5 类扩到 10 类，新增：audit.log 格式 lint + `enter`/`exit` 缺 session 检测、
  **子目录 AGENTS.md 桥接段完整性**（ERROR）、**各仓 `.git/hooks` 与 `tools/git-hooks/` 逐字节对账**、
  会话末 hook 注册存在性、handoff 未归档堆积
- **运营组**（全新）：正式周报新鲜度（**不被 drafts 遮蔽**）/ 草稿堆积 /
  `next_review` 复核到期 / 看板数据新鲜度。`--structural` 旗标整组跳过。
  **单独分节的理由：0 结构 WARN ≠ 管理健康**

### Added — 协调元层

- `coordination/handoff/_archived/`（已消化 handoff 归档，防例行任务重复 ack）
  与 `coordination/_archived/`（历史过程文件）
- `example-project/AGENTS.md`：演示强制的「父契约桥接段」（health_check 会检查它存在）
- `example-project/artifacts/artifact-postmortem-2026-05.md`：**故意留的单向边示范**，
  演示反向回填是建议而非强制

### Changed

- **`templates/` → `shared/templates/`**（破坏性路径变更），并新增 `handoff.md` / `inquire.md` 两份模板
- `shared/templates/workline.md` 新增可选字段 `next_review`（paused / blocked 的复核提醒日）
- `query.py`：
  - 过期判定加**文件集合比对**——只看 mtime 的话，删除 / 改名不改变存量 mtime，
    被删的文档会永久留在索引里被检索到
  - stale 检测改用只收路径的 `collect_markdown_paths()`——旧实现每次查询都全量
    read_text + 解析 frontmatter，I/O 成本约等于重建一次索引
  - `--workline` / `--artifact` **读侧双向合并**：正向边 ∪ artifacts 侧 `related_worklines`
    反向声明，反向独有项标「（反向声明）」
- 四份 frontmatter 解析器统一剥 YAML 行内注释（`\s+#\s` 后缀）
- `.github/workflows/weekly-report-draft.yml` 的 **cron 被注释掉，降级为手动触发**：
  顶层 CI 的 checkout 多半不含项目数据，草稿恒空且随 runner 丢弃——**假绿灯比没有更有害**。
  文件头写明什么情况下才值得打开它（monorepo 模式）
- `.github/workflows/health-check.yml` 改用 `--structural`（运营组在 CI 里恒为噪音），
  并新增 agent identity 回归步骤；paths 补 `.skill/**` 与 `shared/templates/**`
- README「决定 owner 名」从「四处改名」改为「12 类扩面 + 跑回归测试收口」
- README 新增「文档分三层加载」段；「Monorepo vs Multi-repo」从 AGENTS.md 移来
  （setup 时的一次性读物，不该占每次会话的加载量）
- README 首跑预期从「3 个 WARN」更新为分类说明表：4 条 location 软引用 +
  随时间增长的时效性 + 1 条 `next_review` 到期，每条都在演示一个检查项
- `AGENTS.md` 移出「日常工作流 A-F」「文件模板」「Agent Skills」「周报」四段
  （分别去了 `.skill/pwsi-write/`、`shared/templates/`、`.skill/README.md`、`.skill/weekly-report/`）

### Fixed

- 全仓 `templates/` 旧路径引用与「AGENTS.md 日常工作流 X 段」失效引用（7 处）

### Known / 有意保留

- **本模板自带的 `AGENTS.md` 是 617 行，超过 `pwsi-review` 自己定的 400 行阈值。**
  这是有意的：超出部分是给模板读者的教学注释（约 45 行 `> **Why**` 类）+
  「推荐项目目录布局」（约 63 行一次性 setup 读物）+ 两处 `（占位）`。
  AGENTS.md 顶部与 `pwsi-review` §1 都写明了这一点，并把「删掉它们」列为**第一次自审的第一条候选删除项**
- `example-project` 的日期冻结在模板发布日，所以「N 天未更新」WARN 会随时间变多——
  这本身就是时效性检查在干活的证据，不是模板坏了

## [0.1.1] — 2026-05-15 · codex 两轮评审落地

> 这批改动当时挂在 `[Unreleased]` 下、**从未单独打 tag**，随 0.2.0 一起发布。
> 按时间归位到这里，以免读者以为它们是 0.2.0 的内容。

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
