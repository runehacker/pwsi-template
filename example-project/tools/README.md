# tools/

PWSI 自动化脚本目录。**纯 Python 标准库 + POSIX shell，无外部依赖。**

| 脚本 | 状态 | 作用 |
|------|------|------|
| `health_check.py` | ✅ 可用 | 5 类健康检查（一致性 / 时效 / 孤儿 / 矛盾 / 断引用）+ coordination 协作纪律 5 类检查（僵尸登记 / 持锁过久 / 真相源冲突未决 / commit-audit 对账 / 待补录未消化） |
| `render_tracker.py` | ✅ 可用 | 从 worklines frontmatter 渲染 tracker.md 的 AUTOGEN 段（active-worklines / archived-worklines / dep-graph），`--check` 模式不写入仅检查差异 |
| `query.py` | ✅ 可用 | SQLite FTS5 trigram 全文检索 + 结构化查询（按 status / priority / layer / project 过滤，按工作线/产出取上下文，索引到 `tools/.index.db`） |
| `project_registry.py` | ✅ 可用 | 读取 `shared/project-registry.json`，为 health/render/query/sync/weekly 提供统一项目清单 |
| `generate_weekly_report.py` | ✅ 可用 | 从 PWSI 本地真相源生成周报草稿，保留外部任务 DB 人工核查占位 |
| `external_sync.py` | 🔲 占位 | **完全可选**。外部系统（Notion / Linear / Jira 等）同步建议通过 agent 的 MCP 工具手动调用，不写死脚本 |
| `install_hooks.sh` | ✅ 可用 | 安装 git-hooks/ 下的 pre-commit / commit-msg / pre-push 钩子到顶层仓 |
| `sync_tools.sh` | ✅ 可用 | 单向同步顶层 tools/ + .github/workflows 到各子项目仓 |

## 立即可用

```bash
# 全项目健康检查
python3 tools/health_check.py
# 只检查指定项目
python3 tools/health_check.py example-project

# tracker 渲染（自动模式：写入；--check：仅检查差异）
python3 tools/render_tracker.py
python3 tools/render_tracker.py --check

# 查询
python3 tools/query.py "搜索词"
python3 tools/query.py --workline workline-foo
python3 tools/query.py --ready
python3 tools/query.py --stats

# 周报草稿
python3 tools/generate_weekly_report.py --stdout
```

## 项目清单单点真相源

所有脚本（health / render / query / sync / weekly）都从 `shared/project-registry.json` 读项目清单。新增 / 归档项目时只改这一处。

JSON schema 见文件内 `_schema` 字段。每个项目可独立配置：

- `include_in_health` — 是否被 health_check 扫描
- `include_in_weekly` — 是否被周报草稿聚合
- `include_in_query` — 是否被 query.py FTS5 索引
- `include_in_sync` — 是否被 sync_tools.sh 同步顶层 tools/

## meta 模式 vs single 模式

- **meta 模式**：脚本在顶层仓库（包含多个子项目目录）跑 — 扫多个项目
- **single 模式**：脚本在单个项目仓库（自身就是项目）跑 — 只扫自己

自动检测：如果 ROOT 下有 `worklines/` 目录 → single；否则 meta。

`sync_tools.sh` 把顶层 tools/ 单向同步到各子项目，让每个子项目仓能独立跑 health_check（在自己的 CI 里）。

## query.py 升级路径

| 触发条件 | 启用 |
|---------|------|
| > 200 文件 | 加 sqlite-vec 语义检索（需要 pip install） |
| FTS5 trigram 对短查询不准 | query.py 已有 LIKE %k% fallback 兜底 |
| 并发崩库 | 已用 tmp + `os.replace` 原子切换，多进程 build 安全 |

## 安全：派生索引在 .gitignore

`tools/.index.db` 是派生（每次跑 query.py 自动检查 mtime 重建），永远不该进 git。
