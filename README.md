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

详细架构与协作契约见 [AGENTS.md](AGENTS.md)；日常工作流见 [.skill/pwsi-write/SKILL.md](.skill/pwsi-write/SKILL.md)。

### 不依赖任何第三方协作平台

PWSI 真相源是本地 markdown + git，**完全自闭环**。Notion / Linear / Jira / Asana / ClickUp / Trello / Monday 等外部工具**都是可选**——你可以：

- **完全不用任何外部工具** → 直接忽略 `shared/external-sync-map.md.template` 和 `tools/external_sync.py`，PWSI 跑得通
- **用其中某一个** → 把模板按需重命名（例如 `notion-sync-map.md` / `linear-sync-map.md`），通过 agent 的 MCP 工具手动同步
- **用多个** → 创建多个映射文件分别对应

模板里偶尔提到 Notion / Linear / Jira 只是举例，**没有任何一个是默认或必需**。

### 文档分三层加载（progressive disclosure）

v0.2.0 起，本仓的文档按「多久读一次」分层，而不是全塞进一个文件：

| 层 | 在哪 | 加载时机 | 大小 |
|----|------|---------|:----:|
| **契约** | [`AGENTS.md`](AGENTS.md) | 每次会话必读 | 几百行 |
| **教学** | [`.skill/*/SKILL.md`](.skill/README.md) | 按需——对话命中 skill 的 description 才加载 | 每个 100-200 行 |
| **模板** | [`shared/templates/`](shared/templates/README.md) | 真要新建文件时才 copy | 每个几十行 |

起因很实际：v0.1.0 的 `AGENTS.md` 是 562 行的单体文件，
把「怎么写 artifact 的关键内容段」这类 90% 会话用不到的教学也塞在里面，
每次会话都要为它付加载成本。

> ⚠️ **不支持 skill 机制的 CLI 怎么办**：`AGENTS.md` 顶部的「分层导航」表列全了所有 skill 的
> 路径，agent 按需自己 Read 即可。所以那张表**必须保持完整**——归档某个 skill 时同步删掉它的行。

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
4. `.skill/` **不用删** —— 五个 skill 里只有 work-tracking 的调度表提到多 agent，
   其余四个（workline-update / weekly-report / pwsi-write / pwsi-review）单人单 agent 一样用
5. `tools/session_reflect.py` **也不用删** —— 它只读 audit.log，没有 coordination/ 就静默跳过

**升级回完整版**很容易：把 coordination/ 重新建好、装全部 3 个 hook 即可——所有 PWSI 真相源都没动过。

保留完整版与切到 Lite 的取舍：完整版是给"多 agent 在仓 / 多人协作 / 频繁切 agent"场景的；Lite 是给"个人 + 单 agent"场景的。中间情况按需挑组件。

## 顶层结构

```
pwsi-template/
├── AGENTS.md                    # 顶层契约（协作纪律 + 红线 + 教训）— 每次会话必读
├── CLAUDE.md → AGENTS.md        # symlink，向后兼容
├── README.md                    # 本文件
├── LICENSE                      # MIT
├── CHANGELOG.md
├── .gitignore
├── .github/workflows/           # GitHub Actions（health-check / weekly-report-draft «已降级为手动»）
│
├── .skill/                      # ★ 操作教学层（按需加载，progressive disclosure）
│   ├── README.md                # 分层理由 + 各 CLI 怎么接
│   ├── work-tracking/           # 调度中枢：自然语言 → slug，分发到下面四个
│   │   └── references/          #   各项目业务上下文（按需读，不占常驻预算）
│   ├── workline-update/         # 最高频：进展追加到变更日志
│   ├── weekly-report/           # 三源交叉核对生成周报
│   ├── pwsi-write/              # 新建 / 归档 / 沉淀 / 二次创作 / 健康检查
│   ├── pwsi-review/             # 半年度架构自审（输出删 / 改 / 留清单）
│   └── _archived/               # 归档的 skill（只进不出）
│
├── shared/                      # 跨项目元资源
│   ├── templates/               # ★ PWSI 文件模板真相源（v0.2.0 从顶层 templates/ 移来）
│   │   ├── workline.md / artifact.md / topic.md / tracker.md / log.md
│   │   ├── handoff.md / inquire.md          # 多 agent 协作用
│   │   └── skill.md                         # 新建 skill 用
│   ├── agent-sync-call-protocol.md       # agent 间同步对话规则 + 接入第 N 个 agent 的方向矩阵
│   ├── external-resources.md.template
│   ├── external-sync-map.md.template     # （可选）外部 ID 映射 — Notion / Linear / Jira 等
│   ├── project-registry.json             # 项目清单（脚本统一从这里读）
│   ├── shared-components.md.template
│   └── topics/                           # 跨项目知识沉淀（按需）
│
├── coordination/                # 多 agent 协调元层
│   ├── active.md                # 当前在跑 agent 登记
│   ├── audit.log                # 全流水（只追加）
│   ├── conflicts.md             # 真相源冲突（只追加，owner 裁决）
│   ├── handoff/                 # agent 间留言
│   │   └── _archived/           #   已消化的 handoff（防重复 ack）
│   ├── dialogues/               # 同步对话留档
│   └── _archived/               # 历史过程文件
│
├── weekly-reports/              # 周报（按年组织，例如 2026/）
│
├── tools/                       # 自动化脚本（纯 Python 标准库，无外部依赖）
│   ├── health_check.py          # 结构组 + 协作组 + 运营组（--structural 跳过运营组）
│   ├── render_tracker.py        # 从 worklines frontmatter 渲染 tracker.md
│   ├── query.py                 # SQLite FTS5 全文检索 + 结构化查询（读侧双向合并）
│   ├── session_reflect.py       # ★ 会话末反思（各 CLI 的 Stop / SessionEnd hook 共用）
│   ├── generate_weekly_report.py
│   ├── project_registry.py      # 项目清单读取
│   ├── external_sync.py         # 占位（可选，建议通过 MCP 手动）
│   ├── install_hooks.sh         # 把 git-hooks 软链到 .git/hooks
│   ├── sync_tools.sh            # 顶层 tools/ 单向同步到各子项目
│   ├── tests/
│   │   └── test_agent_identity.py   # ★ AGENTS.md §9「12 类扩面清单」的可执行回归
│   └── git-hooks/
│       ├── pre-commit           # tracker 渲染 + 索引刷新 + health_check + secret 扫描 + 归因校验
│       ├── commit-msg           # 强制 [claude] / [codex] / [owner] 前缀
│       └── pre-push             # active.md 离场 + conflicts.md 未裁决校验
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

### 3. 决定 owner 名（以及 agent 名单）

模板里 commit / audit 用 `owner` 标识所有者（区分于 `claude` / `codex` 等 agent）。
想用自己的名字（例如 `kevin`），或想加入第三个 CLI agent —— **名单改动要走 12 处**。

先改这两个：

- `AGENTS.md` §9 的「12 类扩面清单」表（真相源，读它就知道要改哪些）
- `tools/tests/test_agent_identity.py` 顶部的 `ROSTER`

然后跑测试，它会逐类告诉你还有哪些没改：

```bash
python3 tools/tests/test_agent_identity.py
```

全绿之后再提交。**为什么不做成一个配置项**：名单几个月才变一次，
抽配置源的 ROI 为负；代价就是这 12 处，而这个测试就是代价的对冲。
漏改的后果不是报错而是**静默漏检**（例如 `health_check.py` 的对账正则不匹配 →
那个 agent 的 commit 永远不被对账，且没有任何提示）——所以要有回归测试。

批量改名可以先跑一次全局替换，再用测试收口：

```bash
grep -rl '\bowner\b' tools/ .skill/ shared/ AGENTS.md coordination/ | xargs python3 -c '
import pathlib, re, sys
for p in [pathlib.Path(x) for x in sys.argv[1:]]:
    text = p.read_text(encoding="utf-8")
    new = re.sub(r"\bowner\b", "kevin", text)
    if new != text:
        p.write_text(new, encoding="utf-8")
        print(f"updated: {p}")
'
python3 tools/tests/test_agent_identity.py
```

### 4. 第一个项目

把 `example-project/` 复制成你真实项目目录（例如 `my-app/`），或者从 [`shared/templates/`](shared/templates/README.md) 拷模板新建：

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
mkdir -p my-app/{worklines/_archived,artifacts,topics}
cp shared/templates/tracker.md my-app/tracker.md
cp shared/templates/log.md my-app/log.md
# 然后从 shared/templates/workline.md 起手写第一条 worklines/<slug>.md
# 别忘了给 my-app/ 写一份带「父契约桥接段」的 AGENTS.md —— 抄 example-project/AGENTS.md 的头部
```

### 5. 注册项目

编辑 `shared/project-registry.json`，把你的项目 slug 加进 `projects` 数组。这是脚本的项目清单单点真相源（health / weekly / query / sync 五处都从这里读）。

### 6. 装 git-hooks

在顶层仓库根目录跑：

```bash
bash tools/install_hooks.sh
```

会把 `tools/git-hooks/*` 软链到 `.git/hooks/`。每次 commit 自动跑：
渲染 tracker → 刷新 FTS5 索引 → health_check（`--structural`）→ **secret 扫描** → 归因校验。

应急绕过：`git commit --no-verify`（不建议常态化；确认误报时请在 commit body 注明理由）。

> multi-repo 模式下改了顶层 `tools/` 或 `tools/git-hooks/` 之后，**必须跑一次
> `bash tools/sync_tools.sh`**，否则子仓的副本与 hook 会漂移。
> `health_check.py` 有逐字节对账兜底，漂移了会 WARN。

### 7.（可选）装会话末 hook

`tools/session_reflect.py` 是 AGENTS.md §13 的第四层兜底：会话结束时扫本次的
audit 增量，把「值得人确认一下」的事顶到眼前（capability_decline 该不该提级成教训、
是否疑似改写了只追加层、新工作线缺不缺里程碑表）。无事则**完全静默**。

各 CLI 的注册机制不同，跑的是同一个脚本。Claude Code 例（`.claude/settings.local.json`）：

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "python3 $CLAUDE_PROJECT_DIR/tools/session_reflect.py" }
        ]
      }
    ]
  }
}
```

其他 CLI 找它们各自的 `SessionEnd` / `on_session_end` 配置。

> ⚠️ hook 配置在用户目录 / gitignored 目录里，**不进 git、换机器会丢**。
> `health_check.py` 的「会话末 hook 注册存在性」检查就是为了发现它悄悄掉线。

### 8. 验证

```bash
python3 tools/health_check.py                  # 三组检查（结构 / 协作 / 运营）
python3 tools/health_check.py --structural     # 跳过运营组（CI / pre-commit 用）
python3 tools/render_tracker.py --check        # tracker 是否最新
python3 tools/query.py --stats                 # 索引统计
python3 tools/query.py --workline workline-beta   # 看读侧双向合并的效果
python3 tools/tests/test_agent_identity.py     # agent 名单 12 类一致性
python3 tools/generate_weekly_report.py --stdout  # 周报草稿到 stdout
```

**首跑预期：0 个 ERROR + 若干 WARN。** 这些 WARN 全是**故意**的，每一条演示一个检查项：

| WARN 类别 | 数量 | 演示什么 |
|-----------|:----:|---------|
| `location 指向的文件不存在` | 4 | `artifact.location` 是**软引用**——可能指向嵌套 git / 大 dump / 本地未同步，所以只 WARN 不 ERROR |
| `N 天未更新` | 随时间增长 | 时效性检查。example-project 的日期冻结在模板发布日，所以这类 WARN 会**随时间变多**——这本身就是它在干活的证据 |
| `[op] workline-gamma next_review 已到期` | 1 | 运营组的 `next_review` 复核提醒（该字段在 `workline-gamma` 里故意设成过去的日期） |

换成你自己的项目后这些会自动消失。想立刻让 example-project 全绿：

```bash
mkdir -p example-project/docs example-project/src/prototype \
         example-project/deploy/runbooks/postmortems
touch example-project/docs/spec-v1.md example-project/docs/research-report-v3.pdf \
      example-project/deploy/runbooks/postmortems/2026-05-10-integration-outage.md
```

（时效性与 `next_review` 那两类要改 frontmatter 日期才会消，不建议——它们正是活的演示。）

## Monorepo vs Multi-repo（项目仓自治）

PWSI 支持两种部署模式，**取决于「各项目是否独立托管」**：

**模式 A · Monorepo** —— 所有项目在顶层一个 git 仓里。`tools/` 只在顶层一份就够，
子项目目录不需要自带 `tools/`。

**模式 B · Multi-repo** —— 各项目是**独立 git 仓**，嵌套在顶层仓里
（见 [AGENTS.md «嵌套 git 子仓库»](AGENTS.md)）。每个子仓必须**自带 `tools/` 副本**，
否则子项目自己的 CI checkout 时看不到顶层 `tools/`。

模式 B 的同步链：

```
<root>/tools/  (真相源)
       │
       │  sync_tools.sh  单向，只推 include_in_sync=true 的项目
       ▼
example-project/tools/  (副本)
my-app/tools/           (同上)
```

**双层 `.index.db`**：

- 顶层 `tools/.index.db` —— owner 跨项目检索（query.py meta 模式扫所有项目）
- 子项目 `<proj>/tools/.index.db` —— 子项目内开发者 cd 进去后本地检索（single 模式只扫自己）
- 两份都 `.gitignored`，query.py 跑前自动判过期重建（mtime **和文件集合**双判据）

`sync_tools.sh` 推的范围（刻意**不推** git-hooks / generate_weekly_report / external_sync /
session_reflect / install_hooks / sync_tools 自身——这些只在顶层用，
或依赖只有顶层才有的 `coordination/`）：

- `health_check.py` / `render_tracker.py` / `query.py` / `project_registry.py` / `README.md`
- `.github/workflows/health-check.yml`

**怎么选**：1 个项目 + 个人用 → monorepo；多项目 + 独立权限 / 独立 CI → multi-repo；
混合（部分公开部分私有）→ multi-repo。

example-project 在模板里**默认演示 multi-repo 布局**（自带 `tools/` + 自带 workflows）。
用 monorepo 的话，把它的 `tools/` 和 `.github/` 删掉、registry 里改 `include_in_sync: false` 即可。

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

所有 `.index.db` 都 `.gitignored`，重建判据两条（**只看 mtime 不够**）：

1. 任何 markdown 的 mtime 晚于索引 → 重建
2. **文件集合与索引里的路径集合不一致（新增 / 删除 / 改名）→ 重建**
   —— 删除和改名不改变任何存量文件的 mtime，只看 mtime 的话被删掉的文档会永久留在索引里被检索到

索引还在 **commit 时由 pre-commit hook 顺手刷新**（best-effort），
落实核心原则 2「写入期编译 > 查询期检索」——否则长期无人查询时索引会静默陈旧，query-first 名存实亡。

**读侧双向合并**：`--workline <slug>` 会把 worklines 侧的正向边与 artifacts 侧
`related_worklines` 声明的反向边**一并输出**（反向独有项标「（反向声明）」）。
所以 `related_artifacts` 的反向回填是建议而非强制——漏填不影响检索。
`example-project` 里 `artifact-postmortem-2026-05` 就是故意留的单向边示范，
跑 `python3 tools/query.py --workline workline-beta` 能看到效果。

详见 [«Monorepo vs Multi-repo»](#monorepo-vs-multi-repo项目仓自治)。

## 多 Agent 协作

PWSI 包含一套实测过的多 agent 协作协议（v4），覆盖：

- 入场登记 / 离场撤销；handoff 消化后归档（防例行任务重复 ack）
- 写操作的分级 fail-stop（只追加 vs 可重写）
- 协商续行（inquire handoff）替代乐观锁
- race window 兜底：N 方同时撞同一文件时**全局收敛到 `started` 最早的一名**
  （不是 pairwise「看到谁就撤」——那在三方以上会互撤或全撤空）
- agent 间同步对话（claude → codex）与异步留言（codex → claude）的非对称设计，
  以及接入第 N 个 agent 时怎么补 N×(N-1) 条有向边
- **agent 名单的 12 类扩面清单** + `tools/tests/test_agent_identity.py` 可执行回归
- **四层工程兜底**：软约定 → git-hooks → health_check（结构 / 协作 / 运营三组）→ 会话末反思 hook
- 「哪些纪律自动强制、哪些靠自律」的明确边界（AGENTS.md §13a）——
  不假装脚本能管住语义级的东西

完整规则见 [AGENTS.md §1-§14](AGENTS.md)；操作教学在 [`.skill/`](.skill/README.md)。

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
