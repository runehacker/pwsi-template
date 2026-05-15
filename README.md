# PWSI Template

> **Project Wiki with Structured Index** — 单人 / 小团队跨项目工程数字化协作框架。
> 适合并行管理多个长周期项目、且重度使用 AI agent（Claude Code / Codex / Cursor / Aider 等）的场景。

## 是什么

PWSI 是一套基于 Markdown + git 的项目知识管理与多 agent 协作协议，由真实场景（多个并行 AI 项目 / 多 agent 同时在仓工作 / 周报与任务追踪压力）沉淀而来。核心主张：

1. **Markdown 是真相源** — frontmatter 提供结构、正文提供叙事。
2. **写入期编译 > 查询期检索** — artifacts / topics 是在创作过程中沉淀回写的已编译资产，不靠运行时查询拼接。
3. **派生层只服务快查询** — `tracker.md` / `tools/.index.db` / 周报都是视图，可重生成。
4. **复用现有协议** — AGENTS.md / Skills / GitHub Actions，不发明新格式。
5. **垂直分工** — 每层只解决一个问题（过程 / 产出 / 知识 / 事件流 / 索引）。

详细架构与日常工作流见 [AGENTS.md](AGENTS.md)。

### 不依赖任何第三方协作平台

PWSI 真相源是本地 markdown + git，**完全自闭环**。Notion / Linear / Jira / Asana / ClickUp / Trello / Monday 等外部工具**都是可选**——你可以：

- **完全不用任何外部工具** → 直接忽略 `shared/external-sync-map.md.template` 和 `tools/external_sync.py`，PWSI 跑得通
- **用其中某一个** → 把模板按需重命名（例如 `notion-sync-map.md` / `linear-sync-map.md`），通过 agent 的 MCP 工具手动同步
- **用多个** → 创建多个映射文件分别对应

模板里偶尔提到 Notion / Linear / Jira 只是举例，**没有任何一个是默认或必需**。

## 谁适合用

- 并行运行 3+ 长周期项目，跨项目 context 切换成本高
- 频繁产出文档 / 代码 / 报告，但不想被 Notion / Confluence / Jira 框死
- 重度使用 AI agent，希望 agent 跨 session 之间保持 context 连续
- 同时使用多个 agent（Claude Code + Codex CLI 等），需要协议防止互相覆盖
- 偏好"文件即源、git 即版本控制"的工程化心智

## PWSI Lite：只用三层 + tracker + health，跳过多 agent 协作

如果你**单人单 agent**用，不需要多 agent 协调，可以走 Lite 模式——只保留 PWSI 的核心价值（三层结构 + tracker 视图 + health_check），跳过：

- `coordination/`（active.md / handoff/ / conflicts.md / audit.log）— 多 agent 登记 / 留言 / 流水，单人无需
- `tools/git-hooks/commit-msg` 的 `[claude]/[codex]/[owner]` 归因强制 — 改成自由 commit message
- `tools/git-hooks/pre-push` 的 conflicts / active 校验 — 没有协作就没有冲突要校验
- `shared/agent-sync-call-protocol.md` — agent 间同步对话规则，单 agent 用不到

**Lite 模式 setup**：

1. 删除 `coordination/`（或 .gitignore）
2. `tools/install_hooks.sh` 只装 `pre-commit`（render_tracker + health_check），跳过 commit-msg / pre-push
3. AGENTS.md 中「多 Agent 协作纪律 §1-§14」整段可删 / 标"未启用"

**升级回完整版**很容易：把 coordination/ 重新建好、装全部 3 个 hook 即可——所有 PWSI 真相源都没动过。

保留完整版与切到 Lite 的取舍：完整版是给"多 agent 在仓 / 多人协作 / 频繁切 agent"场景的；Lite 是给"个人 + 单 agent"场景的。中间情况按需挑组件。

## 顶层结构

```
pwsi-template/
├── AGENTS.md                    # 主指引（PWSI 架构 + 红线 + 工作流 + 多 agent 协作协议）
├── CLAUDE.md → AGENTS.md        # symlink，向后兼容
├── README.md                    # 本文件
├── LICENSE                      # MIT
├── .gitignore
├── .github/workflows/           # GitHub Actions（health-check / weekly-report-draft）
│
├── shared/                      # 跨项目元资源
│   ├── agent-sync-call-protocol.md       # agent 间同步对话规则
│   ├── external-resources.md.template
│   ├── external-sync-map.md.template     # （可选）外部 ID 映射 — Notion/Linear/Jira 等
│   ├── project-registry.json             # 项目清单（脚本统一从这里读）
│   ├── shared-components.md.template
│   └── topics/                           # 跨项目知识沉淀（按需）
│
├── coordination/                # 多 agent 协调元层
│   ├── active.md                # 当前在跑 agent 登记
│   ├── audit.log                # 全流水（只追加）
│   ├── conflicts.md             # 真相源冲突（只追加，owner 裁决）
│   ├── handoff/                 # agent 间留言
│   └── dialogues/               # 同步对话留档
│
├── weekly-reports/              # 周报（按年组织，例如 2026/）
│
├── tools/                       # 自动化脚本（纯 Python 标准库，无外部依赖）
│   ├── health_check.py          # 5 类健康检查 + coordination 协作纪律检查
│   ├── render_tracker.py        # 从 worklines frontmatter 渲染 tracker.md
│   ├── query.py                 # SQLite FTS5 全文检索 + 结构化查询
│   ├── generate_weekly_report.py
│   ├── project_registry.py      # 项目清单读取
│   ├── external_sync.py         # 占位（可选，建议通过 MCP 手动）
│   ├── install_hooks.sh         # 把 git-hooks 软链到 .git/hooks
│   ├── sync_tools.sh            # 顶层 tools/ 单向同步到各子项目
│   └── git-hooks/
│       ├── pre-commit           # render tracker + health_check + 归因校验
│       ├── commit-msg           # 强制 [claude]/[codex]/[owner] 前缀
│       └── pre-push             # active.md 离场 + conflicts.md 待裁决校验
│
├── templates/                   # PWSI 空白模板
│   ├── workline.md
│   ├── artifact.md
│   ├── topic.md
│   ├── tracker.md
│   └── log.md
│
└── example-project/             # ★ 示范项目（来自本模板）
    ├── README.md                # 项目说明
    ├── tracker.md               # 索引视图（派生）
    ├── log.md                   # 项目级事件流
    │
    │   ── PWSI 元数据三层 ─────────────────────────
    ├── worklines/               # 第 1 层：过程追踪
    ├── artifacts/               # 第 2 层：产出索引
    ├── topics/                  # 第 3 层：知识沉淀
    │
    │   ── 推荐辅助目录（真实交付物的家）─────────
    ├── docs/                    # 文档归档（PDF / 规范 / 报告等）
    ├── code-notes/              # 代码笔记 / 工作流导出 / SQL 片段
    ├── deploy/                  # 部署中心（.env / compose / runbooks / postmortems）
    └── ops/                     # 运维（secrets / dump，大部分 .gitignored）
    # 实际项目通常还会有：<repo-name>/ — 嵌套 git 子仓（源码）
```

### 元数据 vs 真本体

PWSI 三层（worklines / artifacts / topics）只管"元数据 / 索引 / 知识沉淀"。真实交付物（PDF / 代码 / 工作流导出 / 部署脚本 / 运维凭据）放在 **docs/ code-notes/ deploy/ ops/ + 嵌套代码仓** 这些**辅助目录**——它们与三层平级，通过 `artifact.location` 字段被元数据指向。

详细布局建议与各目录用途见 [AGENTS.md «推荐项目目录布局»](AGENTS.md)。这些辅助目录都是**建议**，不强制——文档项目可以只有 docs/，纯代码项目可以只有嵌套代码仓 + deploy/，按需取舍。

## 快速开始

### 1. 克隆并改名

```bash
git clone <this-repo> my-project-hub
cd my-project-hub
```

### 2. 个性化 AGENTS.md

编辑 [AGENTS.md](AGENTS.md) 顶部"你是谁"和"项目全景"两段，把模板占位换成你自己的内容。其余协议主体可保留。

### 3. 决定 owner 名

模板里 commit / audit 用 `owner` 标识所有者（区分于 `claude` / `codex` 等 agent）。若你想用自己的名字（例如 `kevin`），在以下**四处**对齐：

- `AGENTS.md` §9 归因纪律
- `tools/git-hooks/commit-msg` 中的白名单（`[claude]` / `[codex]` / `[owner]`）
- `tools/git-hooks/pre-commit` 中的归因正则 `agent:(claude|codex|owner)`
- `tools/health_check.py` `check_coordination()` 中 audit 解析的 agent 名

```bash
# 一次性全局替换
grep -rl '\bowner\b' tools/ AGENTS.md | xargs python3 -c '
import pathlib, re, sys
for p in [pathlib.Path(x) for x in sys.argv[1:]]:
    text = p.read_text(encoding="utf-8")
    new = re.sub(r"\bowner\b", "kevin", text)
    if new != text:
        p.write_text(new, encoding="utf-8")
        print(f"updated: {p}")
'
```

### 4. 第一个项目

把 `example-project/` 复制成你真实项目目录（例如 `my-app/`），或者从 `templates/` 拷模板新建：

```bash
# 方式 A：从 example-project 起手
cp -r example-project my-app

# 改全部 frontmatter 中的 project: 字段（跨平台，不依赖 GNU/BSD sed 差异）
python3 -c '
import pathlib, re, sys
old, new = "example-project", "my-app"
root = pathlib.Path("my-app")
for p in root.rglob("*.md"):
    text = p.read_text(encoding="utf-8")
    new_text = re.sub(rf"^(project:\s*){re.escape(old)}\s*$", rf"\1{new}", text, flags=re.MULTILINE)
    if new_text != text:
        p.write_text(new_text, encoding="utf-8")
        print(f"  updated: {p}")
'

# 方式 B：从空白模板起手
mkdir -p my-app/{worklines,artifacts,topics}
cp templates/tracker.md my-app/tracker.md
cp templates/log.md my-app/log.md
# 然后从 templates/workline.md 起手写第一条 worklines/<slug>.md
```

### 5. 注册项目

编辑 `shared/project-registry.json`，把你的项目 slug 加进 `projects` 数组。这是脚本的项目清单单点真相源（health / weekly / query / sync 五处都从这里读）。

### 6. 装 git-hooks

在顶层仓库根目录跑：

```bash
bash tools/install_hooks.sh
```

会把 `tools/git-hooks/*` 软链到 `.git/hooks/`，每次 commit 自动跑 render_tracker + health_check + 归因校验。

应急绕过：`git commit --no-verify`（不建议常态化）。

### 7. 验证

```bash
python3 tools/health_check.py            # 全项目健康检查
python3 tools/render_tracker.py --check  # tracker 是否最新
python3 tools/query.py --stats           # 索引统计
python3 tools/generate_weekly_report.py --stdout  # 周报草稿到 stdout
```

**首跑预期输出**：`health_check.py` 在 example-project 上会报 **3 个 WARN**（`artifact.location` 指向 `docs/spec-v1.md` 等故意不存在的文件）+ **0 个 ERROR**。这是设计——演示 location 软引用容错（参见 example-project/docs/README.md 末段）。

当你删掉 example-project 换成自己的项目后，这些 WARN 会自动消失。如果你想立刻让 example-project 全绿，可以 `touch example-project/docs/spec-v1.md example-project/docs/research-report-v3.pdf` 并 `mkdir example-project/src/prototype` 创建占位实物。

## PWSI 三层职能（速记）

- **worklines/** — 工作线现在做到哪、阻塞、下一步（**过程**，真相源）
- **artifacts/** — 项目实际产出物的索引卡 + 关键要点提取（**产出**，真相源）
- **topics/** — 跨产出可复用的主题页，二次创作素材（**知识**，真相源，按需建）
- **log.md** — 项目级决策、跨工作线事件（**事件流**，只追加）
- **tracker.md** — 入口索引视图（部分由脚本渲染，**派生**）

详细约定与文件模板见 [AGENTS.md](AGENTS.md)。

## 双层全文检索（SQLite FTS5）

`tools/query.py` 用 SQLite FTS5 trigram 给所有真相源建本地全文索引。两种部署模式下索引落点不同：

- **Monorepo** → 只在顶层一份 `tools/.index.db`，扫所有项目
- **Multi-repo**（各子项目独立 GitHub 仓）→ 顶层一份 + 每个子项目自己一份 `<proj>/tools/.index.db`
  - 顶层那份给 owner 跨项目检索
  - 各子项目那份给子项目内开发者 / 子项目仓 CI 用
  - 通过 `tools/sync_tools.sh` 把顶层 tools/ 单向同步到 `include_in_sync=true` 的子项目

所有 `.index.db` 都 `.gitignored`，query.py 跑前自动按 markdown mtime 检查重建。详见 [AGENTS.md «Monorepo vs Multi-repo»](AGENTS.md)。

## 多 Agent 协作

PWSI 包含一套实测过的多 agent 协作协议（v4），覆盖：

- 入场登记 / 离场撤销
- 写操作的分级 fail-stop（只追加 vs 可重写）
- 协商续行（inquire handoff）替代乐观锁
- agent 间同步对话（claude → codex）与异步留言（codex → claude）的非对称设计
- audit.log 6 类事件枚举 + git commit 归因 + pre-commit 校验三层兜底

完整规则见 [AGENTS.md §1-§14](AGENTS.md)。

## 关键约定

- **真相源是 markdown** — frontmatter 结构 + 正文叙事
- **写入期编译** — 知识在每次创作中沉淀回写为 artifacts/topics
- **可重写 vs 只追加** — 派生状态可重写，事件记录只追加（详见 AGENTS.md 红线 #8）
- **不在多处复述状态** — 状态只在 worklines frontmatter + 当前状态段一处
- **agent 归因三处足够** — 只追加层条目标题 + audit.log + git commit 前缀，frontmatter 不带 agent 字段

## 不是什么

- **不是** Notion / Confluence / Jira 的替代 — 这些工具可以**作为可选派生层**通过 MCP 同步，但 PWSI 不依赖它们；你完全可以不用任何外部协作平台
- **不是** 全自动 AI 工作流编排器 — agent 仍按 owner 的指令工作，PWSI 只解决"context 在哪、状态在哪、谁动了什么"
- **不是** zero-config 工具 — 第一次 setup 需要 30 分钟到 1 小时（改 AGENTS.md / 注册项目 / 装 hook）
- **不是** 银弹 — 对单项目 / 单 agent 场景，本框架的协调开销大于收益

## License

MIT。详见 [LICENSE](LICENSE)。

## Credits

PWSI 由真实多项目场景（多个并行 AI 项目 + 多 agent 同仓工作）沉淀而来。这套模板把架构骨架与脚手架抽离出来，业务内容全部脱敏。如果你基于这套框架做了改进或扩展，欢迎反馈。
