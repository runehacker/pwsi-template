# example-project（PWSI 示范项目）

> **这是 PWSI 模板自带的示范项目**。所有 slug / 内容均为虚构占位，用于演示 PWSI 的三层结构（worklines / artifacts / topics）+ 一流（log）+ 一索引（tracker）如何配合。
>
> 真实使用时建议：复制本目录改名 → 改 frontmatter `project` 字段 → 改 `shared/project-registry.json`。

## 看什么

```
example-project/
├── README.md                          # 本文件
├── tracker.md                         # 入口索引视图（含 AUTOGEN marker）
├── log.md                             # 项目级事件流
│
│   ── PWSI 元数据三层（管"索引 / 状态 / 知识"）──
├── worklines/
│   ├── workline-alpha.md              # active, P0
│   ├── workline-beta.md               # active, P1, deps_on alpha
│   ├── workline-gamma.md              # blocked（演示阻塞态）
│   └── _archived/
│       └── workline-omega.md          # archived（演示归档态）
├── artifacts/
│   ├── artifact-spec-v1.md            # 规范文档（来自 alpha）
│   ├── artifact-prototype.md          # 原型（来自 alpha + beta）
│   └── artifact-research-report.md    # 研究报告（来自 omega）
├── topics/
│   └── topic-patterns-foo.md          # 跨产出可复用主题
│
│   ── 推荐辅助目录（管"真实交付物"）─────────────
├── docs/                              # 文档归档（artifact.location 指向这里）
│   └── README.md
├── code-notes/                        # 代码笔记 / 工作流导出 / SQL 片段
│   └── README.md
├── deploy/                            # 部署中心（envs / compose / runbooks / postmortems）
│   └── README.md
├── ops/                               # 运维（secrets / dump，大部分 .gitignored）
│   ├── README.md
│   └── .gitignore                     # 示范：默认排除所有，只保留 README
│
│   ── Multi-repo 子项目自治（演示用）─────────────
├── .gitignore                         # 子项目自己的 .gitignore
├── tools/                             # 顶层 tools/ 的副本，由 sync_tools.sh 维护
│   ├── SYNC_NOTE.md                   # 解释这是副本、不要手改
│   ├── health_check.py / render_tracker.py / query.py / project_registry.py
│   └── README.md
└── .github/workflows/health-check.yml # 子项目独立 CI（独立 GitHub 仓时启用）
# 真实项目通常还会有：<repo-name>/ — 嵌套 git 子仓（源码）
```

**为什么 example-project 自带 tools/ 和 .github/**：模板默认演示 **multi-repo 布局**（各项目是独立 GitHub 仓的场景）。如果你用 **monorepo 模式**（所有项目都在 pwsi-template 顶层一个 git 仓），可以直接删 example-project/tools/ 和 example-project/.github/，改 `shared/project-registry.json` 里 example-project 的 `include_in_sync` 为 `false`。详见 [AGENTS.md «Monorepo vs Multi-repo»](../AGENTS.md)。

## 这个示范演示了什么

- **PWSI 三层职能**：过程（workline）/ 产出（artifact）/ 知识（topic）各管一段
- **元数据 vs 实物**：三层管"索引 / 状态 / 知识"，辅助目录（docs / code-notes / deploy / ops）管"真实交付物"，通过 `artifact.location` 链接
- **跨层引用**：`workline.related_artifacts` ↔ `artifact.related_worklines` 双向链
- **依赖图**：`beta.deps_on: [alpha]` 在 tracker 中自动渲染成依赖图
- **状态多样**：active / blocked / archived 三种状态同时存在
- **只追加纪律**：worklines 的"变更日志"段用 H3 日期条目，带 agent 归因
- **AUTOGEN marker**：tracker.md 用 HTML 注释 marker，render_tracker.py 只覆盖 marker 之间的内容
- **断引用是 WARN 不是 ERROR**：artifact 的 `location` 指向 `docs/spec-v1.md` 等故意不存在的文件，演示 health_check 的容错行为

## 试一下

在仓库根目录跑：

```bash
# 渲染 tracker.md
python3 tools/render_tracker.py example-project
cat example-project/tracker.md  # 看看 AUTOGEN 段被填充了

# 健康检查
python3 tools/health_check.py example-project

# 全文检索
python3 tools/query.py "示范"
python3 tools/query.py --workline workline-alpha
python3 tools/query.py --ready

# 周报草稿（需要真实日期落在本周才有内容）
python3 tools/generate_weekly_report.py --stdout
```

## 改成自己的项目

```bash
# 1. 拷贝目录
cp -r example-project my-app

# 2. 改 frontmatter 中的 project 字段
find my-app -name "*.md" -exec sed -i '' 's/project: example-project/project: my-app/g' {} \;

# 3. 在 shared/project-registry.json 中注册 my-app

# 4. 改 my-app/tracker.md 中的项目显示名
```

或者从空白模板起手（推荐）：

```bash
mkdir -p my-app/{worklines,artifacts,topics}
cp templates/tracker.md my-app/tracker.md
cp templates/log.md my-app/log.md
# 然后从 templates/workline.md 起手写第一条 worklines/<slug>.md
```
