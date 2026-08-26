# 本目录是顶层 `tools/` 的副本（不要手改）

> **本目录的 `*.py` 文件由顶层 `tools/sync_tools.sh` 单向同步而来**。手改会被下次 sync 覆盖。

## 为什么子项目需要自带 tools/

PWSI 模板支持两种部署模式：

### 模式 A · Monorepo

所有项目放在同一个 git 仓内：

```
pwsi-template/                ← 单一 git 仓
├── tools/                    ← 唯一一份 SOT
├── example-project/
└── my-app/                   ← 也在同一仓
```

这种模式下子项目**不需要**自带 tools/——顶层一份就够。

### 模式 B · Multi-repo（**pwsi-template 默认演示此模式**）

各项目独立 GitHub 仓托管：

```
pwsi-template/                ← 顶层 meta 仓（这一份）
├── tools/                    ← SOT
├── example-project/          ← 嵌套 git，独立 GitHub 仓
│   └── tools/                ← 副本（由 sync_tools.sh 推送）
└── my-app/                   ← 嵌套 git，独立 GitHub 仓
    └── tools/                ← 副本
```

子项目独立 GitHub 仓的 CI（`.github/workflows/health-check.yml`）只 checkout 那一个子项目仓，**看不到顶层**。所以子项目仓内**必须自带 tools/ 副本**才能独立跑 health_check + render_tracker + query。

## 维护流程

1. 在**顶层** `tools/<script>.py` 改逻辑
2. 在**顶层**跑 `bash tools/sync_tools.sh`
3. 脚本把顶层 tools/ 复制到所有 `include_in_sync=true` 的子项目 tools/
4. 各子项目 commit + push 自己的副本

应急：如果在子项目 tools/ 里临时改了什么，下次 sync 会覆盖——记得提交回顶层。

## 同步范围

`sync_tools.sh` 复制以下文件：

- `health_check.py`
- `render_tracker.py`
- `query.py`
- `project_registry.py`
- `README.md`

以及 `.github/workflows/health-check.yml`。

**子项目副本缺以下脚本**（设计如此，不是 bug）：

| 缺失脚本 | 为什么 | 子项目要用怎么办 |
|----------|--------|------------------|
| `generate_weekly_report.py` | 周报默认是 owner 跨项目聚合，meta 模式跑 | 真有子仓级周报需要时手动 `cp` 顶层副本过来 |
| `external_sync.py` | 外部同步建议通过 MCP 手动，不写脚本 | 同上 |
| `git-hooks/` + `install_hooks.sh` | 子项目仓不装本地 hooks——靠 CI workflow 兜底（见下） | 同上 |
| `sync_tools.sh` | 单向同步是顶层职责，子仓不该反向 push | n/a |
| `session_reflect.py` | 只读顶层 `coordination/audit.log`，子仓没有那个目录 | n/a——会话末反思是 meta 层的事 |
| `tests/test_agent_identity.py` | 检查的是顶层 `AGENTS.md` §9 / `coordination/active.md` / `shared/templates/`，子仓里这些都不存在 | n/a——同步过来只会产生假失败。CI 里那一步有 `else` 分支优雅跳过 |

## 子项目仓的 git-hooks 策略

**默认：子项目仓不装 hooks**。理由：

1. 子项目仓的 commit 已被 `.github/workflows/health-check.yml`（本目录同步过来的 CI）在 push 时校验
2. 多 agent 协作纪律（`coordination/` 相关）只在顶层 meta 仓有意义——子项目仓没有 active.md / conflicts.md 要校验
3. 强装 hooks 会让子项目仓本地 commit 慢、对协议外贡献者不友好

**如果**你的子项目仓也想要本地 hooks（例如 owner 自己 commit 时立即看到 render_tracker / health_check 反馈）：

```bash
# 在子项目仓内手动安装（从顶层复制脚本）
cp ../tools/install_hooks.sh tools/
cp -r ../tools/git-hooks tools/
bash tools/install_hooks.sh
# 注意：commit-msg 钩子的 [claude]/[codex]/[owner] 白名单可能与子项目协作风格不符，按需删
```

## 双层 .index.db

- 顶层 `tools/.index.db`：owner 跨项目检索（query.py meta 模式，扫所有项目）
- 子项目 `tools/.index.db`：子项目内开发者 cd 进去后本地检索（query.py single 模式，只扫自己）

两份都 `.gitignored`。重建判据两条（**只看 mtime 不够**）：

1. 任何 markdown 的 mtime 晚于索引
2. **文件集合与索引里的路径集合不一致（新增 / 删除 / 改名）**
   —— 删除和改名不改变存量文件的 mtime，只看 mtime 的话被删掉的文档会永久留在索引里被检索到

索引还会在 commit 时由 `pre-commit` hook 顺手刷新（**如果**你在子仓装了 hooks；默认不装，见上一节）。
