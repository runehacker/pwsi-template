# 本目录是顶层 `tools/` 的副本（不要手改）

> **本目录的 `*.py` 文件由顶层 `tools/sync_tools.sh` 单向同步而来**。手改会被下次 sync 覆盖。

## 为什么子项目需要自带 tools/

PWSI 模板支持两种部署模式：

### 模式 A · Monorepo（pwsi-template 默认演示）

所有项目放在同一个 git 仓内：

```
pwsi-template/                ← 单一 git 仓
├── tools/                    ← 唯一一份 SOT
├── example-project/
└── my-app/                   ← 也在同一仓
```

这种模式下子项目**不需要**自带 tools/——顶层一份就够。

### 模式 B · Multi-repo（更常见的真实场景）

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

`sync_tools.sh` 复制以下文件（不复制 git-hooks / install_hooks / sync_tools / external_sync / weekly_report——这些只在顶层用）：

- `health_check.py`
- `render_tracker.py`
- `query.py`
- `project_registry.py`
- `README.md`

以及 `.github/workflows/health-check.yml`。

## 双层 .index.db

- 顶层 `tools/.index.db`：owner 跨项目检索（query.py meta 模式，扫所有项目）
- 子项目 `tools/.index.db`：子项目内开发者 cd 进去后本地检索（query.py single 模式，只扫自己）

两份都 `.gitignored`，每次 query.py 自动检查 mtime 重建。
