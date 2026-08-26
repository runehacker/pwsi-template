# Project Agent 协议（PWSI 架构）

> 本文件遵循 [agents.md](https://agents.md/) 协议，对 Claude Code / Codex / Cursor / Aider / opencode / Gemini CLI 等所有 AI agent 通用。
> `CLAUDE.md` 是本文件的 symlink，向后兼容。
>
> 这是 **PWSI 模板**。用本文件前，请先把「你是谁」和「项目全景」两段改成你自己的内容。

## 本仓 AGENTS.md 分层导航

> **任何动手类 agent 入场前必须读到本节。**
>
> v0.2.0 起本仓按 progressive disclosure 拆成分层结构：契约（每次会话必读）/ 教学（按需加载）/ 模板（真要建文件时才 copy）。
> 起因很实际——v0.1.0 的 AGENTS.md 是 562 行的单体文件，把「怎么写 artifact 的关键内容段」这类
> 90% 会话用不到的教学也塞在里面，每次会话都要为它付加载成本。

| 层 | 文件 | 加载场景 |
|----|------|---------|
| **顶层契约**（本文件） | `<root>/AGENTS.md` | 跨项目协作纪律 / 红线 / 教训——所有 agent 必读 |
| **项目本地约定** | `<project>/AGENTS.md`（按需，每个项目 / 代码子仓一份） | 进入对应项目工作时必读，**头部必须桥接回本文件** |
| **PWSI 操作教学** | [`.skill/`](.skill/README.md)：[work-tracking](.skill/work-tracking/SKILL.md)（调度中枢）→ 分发到 [workline-update](.skill/workline-update/SKILL.md)（最高频：进展更新）/ [weekly-report](.skill/weekly-report/SKILL.md)（周报）/ [pwsi-write](.skill/pwsi-write/SKILL.md)（新建·归档·二次创作·健康检查）/ [pwsi-review](.skill/pwsi-review/SKILL.md)（半年自审） | 按需加载；5 个 skill 全列于此，不确定用哪个先读 work-tracking |
| **文件模板真相源** | [`shared/templates/`](shared/templates/README.md) | 新建 worklines / artifacts / topics / handoff / inquire 时 copy |
| **外部资源索引** | `shared/external-resources.md` | 涉及外部系统 / 嵌套子仓时按需查 |

> **关于本文件的长度**：`.skill/pwsi-review/` 的自审判据是「顶层 AGENTS.md > 400 行 → 警告」，
> 而这份模板自带的 AGENTS.md 有 610 行——**它故意超标，并且这就是你第一次自审要处理的第一件事**。
> 超出的部分是给模板读者的：`> **Why**` / `> 实战观察` 类教学注释（约 45 行）、
> 「推荐项目目录布局」整段（约 63 行，一次性 setup 读物）、以及两处 `（占位）`。
> 落地到你自己的仓之后，把占位段换成真内容、把用不上的教学注释删掉，正文会回到 400 行量级。
> 删教学注释**不算**违反红线 2——那条针对的是别人写的实质内容，不是模板给你的脚手架。

### ⚠️ 子目录 AGENTS.md 必须有「父契约桥接段」

**多数 CLI agent 从 cwd 的 git root 向上就停，不会跨 git root 加载上层 AGENTS.md。**
（Codex CLI 实测如此。）如果你的项目是嵌套的独立 git 仓，agent 在那个目录启动时
**只读得到那一份 AGENTS.md**——顶层契约对它完全不存在。

因此每个项目 / 代码子仓的 `AGENTS.md` **头部必须有桥接段**，强制要求 agent 先读本文件的
「多 Agent 协作纪律」「行为红线」「反复发生的教训」三段。**不读到就停**，按 §7 输出
`capability_decline`，不得静默继续。

`tools/health_check.py` 会扫所有子目录 AGENTS.md 的桥接段完整性，缺失报 ERROR。
桥接段样板：

```markdown
> **父契约桥接**：本文件只补充本项目的本地约定。
> 动手前必须先读 `<root>/AGENTS.md` 的「多 Agent 协作纪律」「行为红线」「反复发生的教训」三段。
> 本地 CLI 若不会跨 git root 加载上层 AGENTS.md，请手动 Read 那份文件——读不到就停手，按 §7 声明 capability_decline。
```

## 你是谁（占位）

> 这里填一段关于你（owner）的简介：身份、专业方向、对 agent 的核心要求（例如「会逐行审查产出」）。
> Agent 会用这段来调整沟通方式与质量门槛。

示例：
> 张三，全栈工程师，并行管理多个业务系统与 AI 项目。技术功底扎实，会逐行审查产出，不容许偷工减料。

## 项目全景（占位）

所有项目平级独立 git 仓库，建议托管 GitHub（公开 / 私有按需）。

| 目录 | 项目 | GitHub 仓库 | 状态 |
|------|------|------------|------|
| `example-project/` | 示范项目（来自本模板） | `example-project` | active |
| 顶层（本目录） | 跨项目元层 | `project-meta` | — |

其他目录：`weekly-reports/` 周报、`shared/` 跨项目共享（含 `shared/templates/`）、`tools/` 自动化脚本、`coordination/` 多 agent 协调元层、`.skill/` 操作教学。

---

## PWSI 架构（Project Wiki with Structured Index）

每个项目按「三层 + 一流 + 一索引」组织：

| 层 | 文件 | 真相源 | 解决的问题 |
|----|------|:----:|----------|
| **过程**（worklines） | `worklines/<slug>.md` | ✓ | 工作线现在做到哪、阻塞、下一步 |
| **产出**（artifacts） | `artifacts/<slug>.md` | ✓ | 交付物在哪、要点是什么、关联谁 |
| **知识**（topics） | `topics/<slug>.md` | ✓ | 跨产出的可复用主题、二次创作素材 |
| **事件流**（log） | `log.md` | ✓ | 项目级决策、跨工作线事件 |
| **索引**（tracker） | `tracker.md` | ✗ 视图 | 入口；由脚本从 frontmatter 渲染 |

### 五条核心原则

1. **Markdown 是真相源** — frontmatter 提供结构、正文提供叙事
2. **写入期编译 > 查询期检索** — artifacts / topics 是已编译资产；索引也在 commit 时刷新，不等查询时才建
3. **派生层只服务快查询** — tracker / `tools/.index.db` / 周报都是视图
4. **复用现有协议** — AGENTS.md / Skills / GitHub Actions，不发明（外部协作平台按需选用）
5. **垂直分工** — 每层只解决一个问题

> **文件模板**见 [shared/templates/](shared/templates/README.md)。
> **日常工作流**（追踪 / 归档 / 二次创作 / 健康检查 / 时间规范）见 [.skill/pwsi-write/SKILL.md](.skill/pwsi-write/SKILL.md)。
> **周报**见 [.skill/weekly-report/SKILL.md](.skill/weekly-report/SKILL.md)。
> **半年自审**见 [.skill/pwsi-review/SKILL.md](.skill/pwsi-review/SKILL.md)。
## 推荐项目目录布局

PWSI 三层（worklines / artifacts / topics）+ 一流（log）+ 一索引（tracker）是**元数据层**——记录"做了什么、产出在哪、知识是什么"。真实交付物（PDF / 代码仓 / 工作流导出 / 部署脚本 / 运维凭据等）建议放在以下**辅助目录**，与三层平级。`artifact.location` 字段指向这些目录里的实际文件。

| 目录 | 用途 | 进 git? | 备注 |
|------|------|:------:|------|
| `<project>/worklines/` | PWSI 过程层 | ✓ | 元数据 |
| `<project>/artifacts/` | PWSI 产出层 | ✓ | 元数据 |
| `<project>/topics/` | PWSI 知识层 | ✓ | 元数据 |
| `<project>/log.md` | 项目级事件流 | ✓ | 元数据 |
| `<project>/tracker.md` | 入口视图（派生） | ✓ | 元数据 |
| `<project>/docs/` | 文档归档（PDF / 规范 / 报告等"产出本体"） | ✓ 视体积 | `artifact.location` 常指向这里 |
| `<project>/code-notes/` | 代码笔记 / 工作流导出（Dify yml / n8n / Zapier 等）/ SQL 片段 / 配置笔记 | ✓ | 不是源码仓，是面向 owner / agent 的可读笔记 |
| `<project>/deploy/` | 部署中心（.env / compose / runbooks / postmortems） | 部分 ✓（secrets 走 .gitignore） | 红线 6 要求：所有部署相关产出必须落这里 |
| `<project>/ops/` | 运维（secrets / DB dump / 连接工具 / 临时调试材料） | 大部分 .gitignored | 强敏感目录，常态化 .gitignore |
| `<project>/<repo-name>/` | 嵌套 git 子仓库（实际源码仓，可多个） | 嵌套 .gitignore 排除整体 | 大多场景比 git submodule 更轻；详见下文 |

**这些都是建议，不是强制**。如果你的项目根本没有部署需求 / 没有源代码 / 全是文档，对应目录可以不建。

### 与 PWSI 三层的关系

辅助目录管"实物"，PWSI 三层管"元数据 / 索引 / 知识沉淀"，两者通过 `artifact.location` 字段链接：

- `docs/spec-v1.md` 这份 PDF → `artifacts/spec-v1.md` 元卡的 `location: docs/spec-v1.md`
- `deploy/runbooks/prod-deploy-2026-05.md` 这份 runbook → `artifacts/deploy-prod-2026-05.md` 元卡索引
- `code-notes/dify-exports/workflow-v1.0.15.yml` 这份导出 → `artifacts/dify-workflow-v1.0.15.md` 元卡索引
- `ops/secrets/.env.prod` → **不进 git**，但 owner 知道路径；可在 artifact 元卡里只记 location 不附正文

### 嵌套 git 子仓库

适合的场景：项目下有一个或多个**独立托管**的代码仓（例如前端在 GitHub、后端在公司内部 GitLab），不想把它们的 commit history 合进 PWSI 顶层仓。

做法：

1. `<project>/<repo-name>/` 里 `git clone` 子仓
2. `<project>/.gitignore` 加一行 `<repo-name>/`（或在嵌套 git 自己根目录加 `.gitignore` 排除自身）
3. 子仓的源码与提交历史归子仓管，PWSI 顶层只通过 artifact 元卡的 `location` + `external_refs` 引用它

不用 git submodule 的理由：submodule 的 commit pinning 与多远程协作摩擦大；嵌套 + .gitignore 在多数小团队场景下更轻。

### Monorepo vs Multi-repo（项目仓自治）

PWSI 支持两种部署模式，取决于「各项目是否独立托管」：**monorepo**（tools/ 只在顶层一份）
与 **multi-repo**（各项目是独立 git 仓，每个子仓自带 `tools/` 副本，由 `tools/sync_tools.sh`
单向同步；`.index.db` 因此是双层的）。这是 setup 时的一次性选择，
完整取舍与同步链见 [README.md «Monorepo vs Multi-repo»](README.md)。

对 agent 的唯一影响：**改了顶层 `tools/` 或 `tools/git-hooks/` 之后必须跑一次
`bash tools/sync_tools.sh`**，否则各子仓的副本与 hook 会漂移
（`health_check.py` 有逐字节对账兜底，会报 WARN）。

### 真相源 vs 真本体

注意区分：

- **真相源**（PWSI 元数据）：worklines / artifacts / topics / log — 必须 git 追踪
- **真本体**（实物）：docs / code-notes / deploy / ops / 嵌套代码仓 — 视类型决定是否进 git
- **派生视图**（tracker / 周报 / 外部 DB / .index.db）— 可重生成

`artifact.location` 是"真相源指向真本体"的软引用——指向的文件不存在不阻塞 health_check（只 WARN），因为它可能是嵌套 git / 大 dump / 本地未同步等合理情形。

---
## 多 Agent 协作纪律（v4）

> 适用于 Claude Code / Codex CLI / Cursor / 任何在本仓工作的 AI agent。同时使用多个 agent 时，靠**协议**而非**分工**避免冲突。本节优先级与「行为红线」同级。

### 1. 协调元层 `coordination/`

仅顶层 `project-meta` 仓持有；不进周报、不被 tracker 索引、不进派生看板。

| 文件 | 用途 | 改写性 |
|------|------|------|
| `active.md` | 当前在跑 agent 登记表 | 可重写 |
| `handoff/YYYYMMDD-HHmm-<from>-to-<to>[-inquire].md` | agent 间留言（含 inquire 协商类） | 创建后保留；消化后移 `handoff/_archived/`（见下行） |
| `handoff/_archived/` | 已消化 handoff 归档。**消化判据**：ack 已落账 / 决策已执行 / 被后续 handoff 取代 / `to: owner` 且 owner 已在后续会话给出反馈。由动手 agent `git mv` 归档，**原件保留不删** | 只进不出 |
| `dialogues/YYYYMMDD-HHmm-<from>-to-<to>.md` | 同步调用对话留档 | 创建后只追加 |
| `conflicts.md` | 真相源对真相源冲突，由 owner 裁决 | 只追加 |
| `audit.log` | 全部 agent 入场 / 离场 / 写操作流水 | 只追加 |
| `_archived/` | 历史过程文件归档（协议协商全文、raw 原件等） | 只进不出 |

> **为什么要 `handoff/_archived/`**：不归档的话，例行任务每天都会重新扫到同一批旧 handoff
> 并重复 ack。实测先例：一条 handoff 被同一个自动化任务重复 ack 了 12 次。
> 归档不是删除——原件保留，只是移出「待消化」视野。

### 2. 入场协议（按任务分级）

判据：本会话是否会改变文件系统 / git / 外部系统状态。任一会改 → **动手类**；都不改 → **只读类**。

- **只读类**（read / grep / git status / 答疑不动手）：免登记。
- **动手类**：必做——`git status` → 读 `active.md` → 扫 `handoff/` 中点名自己的留言 →
  在 `active.md` 登记自己（schema 见 `coordination/active.md` 模板）→ 追加 `audit.log` `enter` 条目。

### 3. 写操作的分级 fail-stop

| 文件类型 | 冲突应对 |
|---------|---------|
| **只追加层**（worklines 变更日志 / log.md / deploy runbooks & postmortems / 已完成里程碑） | **严格 fail-stop** + 写 handoff 等对方释放 |
| **可重写真相源**（worklines 其他段 / artifacts 摘要段 / topics 全文 / shared/*.md） | **协商续行**（见 §4） |
| **代码 / 配置文件** | 同 §4 + 必须声明 `target_range_planned`（写前粗）+ `target_range_actual`（写后精）；范围交叠 → 停手让 git 3-way merge / 必要时报 owner |
| **本地派生视图**（tracker / `tools/.index.db` / 周报草稿 / 看板 JSON） | 允许覆盖（派生本就可重生成） |

### 4. 协商续行机制

B 想动 A 锁着的可重写真相源 / 代码文件 → **不立即停**：

1. B 在 `coordination/handoff/` 写 `<timestamp>-B-to-A-inquire.md`，说明要改哪段、能否并行
2. A 在以下**四个时点**强制扫自己的 inquire handoff：(a) 入场登记前 /(b) 开始改新文件前 /(c) 每次 commit 前 /(d) 释放锁前
3. A 扫到 → **必须**在 `active.md` 自己的 `replies` 字段追加一行回复，并追加 `audit.log` `handoff_acked` 条目
4. **不得口头回复后继续写**

### 5. 写操作纪律

- `files_locked` 是**协作宣告**，不是事务级互斥锁——同步性最终靠 git
- 写前确认目标段落归属（红线 8 的「可重写 vs 只追加」清单），命中只追加段只能 append
- 写完立即从 `files_locked` 移除目标，追加 `audit.log` `write` 条目
- **commit 颗粒化**：长会话（> 30 分钟 或 > 5 文件改动）必须**频繁小 commit + 释放锁**。
  `health_check.py` 扫到持锁 > 60 分钟未释放 → 警告

#### 5a. 自动 commit / push 授权（建议配置，按你的信任度调整）

**PWSI 文档 / 元层仓**（顶层 `project-meta` + 各 PWSI 项目仓）：
agent 自行判断时机完成 commit + push，**不要反复询问「是否提交 / 推送」**。

**纯代码仓例外**（尤其是绑定了生产 CI/CD 的）：commit / push 前仍须 owner 确认。

自动授权**不豁免任何既有红线**：commit 前 secret 扫描（pre-commit hook + 下方「反复教训」敏感信号段）、
`[claude]/[codex]/[owner]` 前缀归因、只追加纪律照常适用。**扫描命中即停下来问，这不算「反复确认」。**

#### 5b. agent 的自主处置范围（PWSI 内务）

以下四类**不逐次问 owner**，agent 自行判断后执行，但**必须在 commit body 或变更日志写明判定理由**，
owner 事后可推翻：

1. **陈旧 / 失效沉淀可直接删除** —— topics / artifacts / 备份残留等，评估后确认「不再有实用价值
   或已落后于当前状态」即可删，写明判定依据（git 可回溯，删错代价低）
2. **悬空引用 / 断链直接修复** —— 不逐条问
3. **`health_check` WARN 的机械清理** —— 派生视图重生成、格式订正、豁免表收编等自主执行
4. **纯告知类不再写 handoff** —— 「我做完了，告诉你一声」改为会话正文说明 + 必要时 `log.md`
   一条事实性条目。`handoff/` 只留**真正需要对方做事或裁决**的留言

**明确不在自主范围内**（照旧逐次问 owner）：

- 业务 / 战略选择（路线、范围边界、对外交付物结构）
- 生产环境操作与凭据相关
- secret 扫描命中后的语义判断（hook 只降噪，「是不是真凭据」必须人看）
- 真相源对真相源冲突（`conflicts.md`）
- **协议文档的措辞订正与纪律降级** —— 契约措辞的改动必须经 owner

> **为什么必须写在契约里。** owner 口头给过的通用授权若只落在 `audit.log` 一条摘要里、
> `AGENTS.md`/`.skill/`/`shared/` 三处 grep 零命中，读不到那次会话的其他 agent
> **会把同一个问题再问一遍**。对照组是上面的自动 commit 授权：它进了本节，
> 此后数月多方 agent 均遵守、owner 未再被问过。
> **授权进契约 = 永久生效且跨 agent；停在 handoff = 一次性。** 今后通用授权一律回填本节。

### 6. 离场协议

1. 完成或回滚未完写操作
2. 回填 `target_range_actual`（以 `git diff --stat` 为准）
3. 从 `active.md` 撤登记
4. 当 intent 中 `next_agent` 非空时 → **强制写 `handoff/`**；其他情况按需
5. 追加 `audit.log` `exit` 条目

异常中断由下一 agent 标 stale（追加 `discrepancy` audit 条目），
**不清理对方未完成的业务改动**——那是 git working tree 上的真东西，由 owner 处理。

### 7. 能力边界声明 + 待补录

sandbox / 网络 / 权限限制使 agent 无法完成原定 intent → **不得静默降级**（红线 1）。
在本次回复正文末尾追加固定块：

````markdown
---
## 待补录（pending audit）

```
YYYY-MM-DD HH:mm | agent:<self> | type:capability_decline | declined: <动作> | reason: <环境限制> | suggestion: <下一步>
YYYY-MM-DD HH:mm | agent:<self> | type:enter | intent: <本应登记的 intent> | (deferred: read-only)
YYYY-MM-DD HH:mm | agent:<self> | type:exit  | summary: <本应离场摘要>      | (deferred: read-only)
```
````

下一个**可写**的 agent 入场后**必须**先扫上一轮回复尾部的待补录块、原样补录到 `audit.log`
（每条标 `(backfilled-by: <self>)`），然后才进入自己的入场登记。

### 8. `handoff/` 文件 schema

完整模板见 [shared/templates/handoff.md](shared/templates/handoff.md) 与 [shared/templates/inquire.md](shared/templates/inquire.md)。核心字段：

```markdown
---
from: claude            # claude | codex | owner
to: codex               # claude | codex | owner | any
type: handoff           # handoff | inquire
created: 2026-MM-DD HH:mm
session_id: <originating session>
related_files: [path/to/file, ...]
---
```

正文三段：`## 做了什么` / `## 没做完什么` / `## 接手注意`。inquire 类型可简化为单段 `## 询问`。

接手 agent 读后追加 `audit.log` `handoff_acked` 条目，原 handoff 文件**保留**作为历史；
消化后 `git mv` 到 `handoff/_archived/`。

### 9. 归因纪律（三处足够）

业务 frontmatter **不增加任何 agent 归因字段**（保持瘦，便于脚本 grep）。

1. **只追加层条目标题**强制带 `| agent:claude|codex|owner |`
   例：`### 2026-05-14 16:45 | agent:codex | 修复 streaming 死锁`
2. **`audit.log`** 全流水，单行格式：`YYYY-MM-DD HH:mm | agent:X | type:Y | <payload>`
3. **`git commit` 前缀**强制 `[claude]` / `[codex]` / `[owner]`
   - **例外（嵌套子仓 commitlint 兼容）**：当 commit 所在仓自带 husky + commitlint 强制
     conventional commit 格式（`type(scope): subject`）时，上述前缀会触发 `subject-empty` /
     `type-empty` 校验失败。此时**主题严格守 commitlint**，agent 归因**降级到 commit body
     footer 单独一行** `agent: claude|codex|owner`。
     **严禁 `--no-verify` 绕过 hook**——这是协议冲突的务实降级，不是逃逸通道。
     检测方式：本地试 commit 收到 `husky - commit-msg script failed` + commitlint 报
     `subject-empty` 即触发本例外。

#### 📋 agent 名单真相源 —— 增删 agent 的 12 类扩面清单

以上三点是归因**落点**（不变，仍「三处足够」）；这里单独锚定**名单本身**的真相源。

**模板默认名单 = `claude | codex | owner`。** 换成你自己的（例如把 `owner` 改成 `kevin`，
或加入第三个 CLI）时，下面 **12 类**必须逐处改全——**漏一处即卡死或漏检**：

| # | 落点 | 漏改的后果 |
|---|------|-----------|
| 1 | `tools/git-hooks/commit-msg` 前缀白名单 `case` + 报错文案 | 新 agent 的 commit 被拒 |
| 2 | `tools/git-hooks/pre-commit` 只追加层归因正则 `agent:(…)` + 报错文案 | 新 agent 的变更日志条目被拒 |
| 3 | `tools/health_check.py` audit-git 对账正则 `^\[(…)\]` | **该 agent 的 commit 永久漏对账**（静默） |
| 4 | 本文件 §5 / §8 / §9 的身份枚举（自动 commit 段、handoff schema 的 from/to、条目标题与 commit 前缀） | 契约与代码失配 |
| 5 | `coordination/active.md` 登记块模板注释 | 新 agent 不知道自己该写什么 |
| 6 | `shared/templates/` 的 handoff / inquire / workline / README | 模板与实际名单失配 |
| 7 | `tools/draft_session_updates.py` 归因枚举 | 草稿生成漏该 agent |
| 8 | 各项目 / 代码子仓 `AGENTS.md` 的父契约桥接段与归因枚举 | 子仓 agent 用错名字 |
| 9 | `.skill/pwsi-write/SKILL.md` 与 `.skill/pwsi-review/SKILL.md` 的写入示例与自审覆盖面 | 教学层过时 |
| 10 | `shared/agent-sync-call-protocol.md` 与本文件 §14 的调用方 / 被调方名单（**按各 agent CLI 形态单独实测**） | 同步矩阵声称能跑但实际不通 |
| 11 | `tools/session_reflect.py` 与 `tools/health_check.py` 的会话末 hook 注册面 | 该 agent 的会话末反思静默不生效 |
| 12 | agent 各自的私有记忆 / 侧车文件（受控刷新；**以 PWSI 真相源为准**，不把侧车记忆当协议真相源） | 单个 agent 的行为与契约漂移 |

**刻意不抽单一配置源**：名单几个月才变一次，配置化的 ROI 为负（见「关键拒绝」的过度工程原则）。
代价就是这张 12 行的表。缓解办法是**把它固化成可执行回归**——
`tools/tests/test_agent_identity.py` 逐类断言，今后再加 agent，先跑它看哪一类会红。

> **纳入判据**：名单里的 agent 不是「能被调起的问答端点」，而是**完整平权 agent**——
> 判据是它能否加载并执行顶层契约（实测：新 CLI 主动读了 `AGENTS.md` 并正确复述 §2 入场四动作）。
>
> **移除判据**：某个 agent 的 runtime 不在本机了（卸载 / 换机器），但历史 append-only 条目
> 与既有 commit 里还有它的归因 → **保留归因身份不删**，否则历史与白名单失配。
> 代价是它的 hook 检查恒走跳过分支、相关同步边标**「不可测」而非「未验证」**——
> 这两个词不能混：前者是环境事实，后者是待办。

### 10. `audit.log` 条目枚举（6 类）

| type | 含义 |
|------|------|
| `enter` | 动手类入场登记 |
| `exit` | 离场撤登记 |
| `write` | 一次写文件操作 |
| `discrepancy` | 发现派生视图不一致但未升级为 conflict（已重生成派生视图） |
| `capability_decline` | 因 sandbox / 网络 / 权限限制声明做不到某动作 |
| `handoff_acked` | 接手他人 handoff 后的确认 |

### 11. 冲突分级

- **本地派生视图**（tracker.md / 看板 JSON / weekly-reports/* / `tools/.index.db`）不一致
  → 发现 agent 直接重生成，**不进** `conflicts.md`（进 `audit.log` 一条 `discrepancy`）
- **真相源对真相源**不一致 → 进 `conflicts.md` 只追加，由 owner 裁决

`conflicts.md` 是**严格只追加**的：H3 条目不删不移，裁决方式是在其下方追加
`#### … resolved` 段。`pre-push` hook 与 `health_check.py` 都按这个规则识别未裁决条目。

### 12. 真冲突 + race window 兜底

1. **同时入场 race**：A 加锁后 1 分钟内看到 `active.md` 出现他人对**同一文件**的锁
   → **按各自 `started` 时间戳排序，只有最早的一个保留持锁，其余全部主动撤锁**。
   撤回方写 inquire 协商接入时机。

   > 这是礼让原则的 N≥3 推广，**不是** pairwise 的「看到谁就撤」——
   > 三方及以上同时撞同一文件时，pairwise 规则会让两方互撤或全部撤空。
   > 正确语义是**全局收敛到最早的一名**：第 2 / 3 / … 名都撤。

2. **绕过协议的外部写**（owner 手动 / IDE / CI / 定时器 / 其他工具）导致 git merge conflict
   → **停手让 owner 解决，不擅自合并**。
3. **协议是君子约定不是事务** —— Markdown 锁 + git working tree 不提供互斥语义。
   极端并发的最终防线是 git 3-way merge + owner 仲裁。
   **agent 不得误以为协议保证了并发安全。**

### 13. 工程兜底（四层）

| 层 | 说明 |
|----|------|
| **① 软约定 + AGENTS.md 明示**（本节） | 协议主体 |
| **② `tools/git-hooks/`**（pre-commit / commit-msg / pre-push） | 自动校验；`bash tools/install_hooks.sh` 安装。**版本随 `tools/sync_tools.sh` 分发——tools/ 或 git-hooks/ 有更新必须跑一次 sync** |
| **③ `tools/health_check.py`** | 结构组 + 运营组两节输出（见下） |
| **④ 会话末 hook + `tools/session_reflect.py`** | 会话结束时扫 capability_decline 归档、audit 增量、新工作线缺里程碑 |

**③ `health_check.py` 覆盖面**：

- *结构组*：三层一致性 / 时效性 / 孤儿 / 矛盾 / 断引用
- *协作组*：active 僵尸 / 持锁 > 60 分钟 / conflicts 未决 / audit-git 按时间窗对账 /
  待补录块未消化 / audit.log 格式 lint + `enter`·`exit` 缺 session 检测 /
  **子目录 AGENTS.md 桥接段完整性** / 会话末 hook 注册存在性 /
  **各仓 `.git/hooks` 与 `tools/git-hooks/` 逐字节对账**（抓 sync 漂移）
- *运营组*：正式周报新鲜度（**不被 drafts 遮蔽**）/ drafts 堆积 /
  paused·blocked 复核到期（`next_review` 字段）/ 看板数据新鲜度。
  `--structural` 旗标可跳过运营组。

  > **为什么运营组要单独分节**：0 结构 WARN ≠ 管理健康。
  > 三层结构可以完全自洽，同时周报三周没写、两条 blocked 工作线挂了两个月没人复核。
  > 这两类问题的处置方式完全不同，混在一张列表里会互相淹没。

**④ 会话末 hook 的注册面**：各 CLI 机制不同（Claude Code 的 `Stop` hook、
其他 CLI 的 `SessionEnd` / `on_session_end`），但都跑**同一个 agent-agnostic 的
`session_reflect.py`**（ROOT 自定位、session_id 游标分键、拿不到则回退 `_global`）。
hook 配置多在用户目录、**不进 git、换机器会丢** —— 掉线由 ③ 的注册存在性检查兜底。

> ⚠️ **CI 覆盖边界（如实声明）**：`.github/workflows/health-check.yml` 跑在只含元层的
> checkout 上。如果你的项目目录被 `.gitignore` 排除或是独立仓，**远端 CI 只能检查
> `coordination/` + `shared/` + `tools/`**；worklines / tracker 等项目级检查仅本地跑
> `health_check.py` 时有效。别把 CI 的绿灯当成项目层也健康。

#### 13a. 哪些纪律是自动强制的，哪些靠 agent 自律

**自动强制（脚本拦截）**：

- 只追加层条目缺 agent 归因（pre-commit 拦）
- commit message 缺 `[claude]/[codex]/[owner]` 前缀（commit-msg 拦）
- staged diff 命中凭据 / 内网 IP 模式（pre-commit 拦）
- active.md 未撤登记 push（pre-push 拦）
- conflicts.md 有未裁决 H3（pre-push + health_check 拦）
- 派生视图（tracker / 索引）未渲染（pre-commit 自动渲染 + CI `--check` 验）
- 时效性 / 孤儿 / 断引用 / 桥接段缺失 / hooks 分发漂移（health_check WARN / ERROR）

**靠 agent 自律（脚本不强制）**：

- §3 代码 / 配置写 `target_range_planned/actual` —— schema 校验复杂度高，定位为软约定
- §4 inquire handoff 必须被 ack —— 校验未 ack 假阳性多（agent 可能正在多文件操作中）
- §7 deferred 块的下一 agent 补录 —— 主流程是 agent 自己 append 到 audit.log，health_check 已扫
- 只追加层的「改写 / 删除历史条目」—— pre-commit 不检测，靠 code review + git blame 兜底
- 红线 5「路径 ≠ 记录」—— 纯语义，无法机器判定

**为什么不全部脚本强制**：强制更多 = 更多假阳性 = agent 与 owner 都疲劳。
当前选择「高确定性约束 + 关键时点拦截」，把模糊语义留给 agent 自律 + owner 偶尔 code review。
某项软约定反复出问题，再考虑加自动化校验——或者**如实降级它**
（先例：`related_artifacts` 反向回填从强制降为建议，因为它执行率只有 2/3 且没有任何 lint 兜底。
一条没人守也守不住的纪律，不如如实降级）。

### 14. Agent 间反向同步对话

完整规则见 [shared/agent-sync-call-protocol.md](shared/agent-sync-call-protocol.md)。本节定义能力的方向边界。

> **接入第 N 个 agent 时怎么补方向矩阵**（有向边 = N×(N-1)，每条必须单独实测）
> 与**反向调用的两类共性障碍**（sandbox 阻 child outbound network / 凭据在 keychain 子进程读不到）
> 见该文档 §9 与 §10——细节留在那里，本节只定边界。

**模板默认只保证 `claude → codex` 一条边**（`codex exec -C <project> -s <sandbox> --skip-git-repo-check`，多次实测可用）。
反向 `codex → claude` 走 §4 的**异步 inquire handoff**——不是 workaround，
而是协议本身为「撞锁 / 对方不在线 / 环境受限」预设的机制。

#### 同步调用仍不能绕过协作协议

- 撞到对方 `files_locked` 的文件时仍走 §4 的异步 inquire handoff
- 让被调方动手写文件 / 起服务 / 改 git 状态时，被调方必须按动手类 agent 走入场、锁、audit、离场
- 只读问答可直接同步调用，不必登记被调方
- 调用方必须把对话过程落档到 `coordination/dialogues/YYYYMMDD-HHmm-<from>-to-<to>.md`
- **链总深度 ≤ 2 且禁成环**（A→B→C 可；A→B→A、A→B→C→A 不可）——
  三人及以上协作下防互问递归与多元环

---

## 反复发生的教训（业务红线，agent 间共享）

> 所有 agent 必须读到并执行；新教训通过 PWSI 自审或会话末 hook 提议沉淀。
>
> **教训不能只写进某个 agent 的私有记忆**——那样其他 agent 会在同一个坑里重摔。
> 判据：这是「某个 agent 的习惯问题」还是「任何 agent 都会踩的坑」？后者一律提级到本段。
>
> 前三条是**占位示例**，替换成你自己的；第四条**通用**，建议保留。

### 示例 · 周报「本周工作」必须多源交叉核对

生成周报「本周工作」段时不能只扫单一来源，必须**同时核对多源**：

1. 各项目 `worklines/*.md` 与 `log.md` 中本周日期范围内的变更日志条目
2. 各项目 `worklines/*.md`「关键里程碑」表 + `tracker.md`「项目级里程碑」表中日期落在本周的条目（**任何状态** 🔲/✅/⏳）
3. 派生看板 / 外部任务系统中本周窗口的条目（**可选源**，没有就跳过）

只要后两者有命中，就**主动向 owner 确认**「这件事本周是否发生」，不因日志没记就默认没发生。
worklines 状态变为 `done` 时**立刻回查**它是否需要作为一条「本周工作」写入周报。

**Why**：真实事故——某周的重大验收里程碑当天完成、里程碑表里明明写着，
但因为没人往变更日志里记，只扫日志的周报把它整个漏掉了。已知事件却未回补。

### 示例 · 博文产出不反向影响工作线

博文 / 对外分享 / 科普类产出 ≠ 工作线交付物。
**默认不写入 workline 状态、不改「下一步」字段、不在交付总结里给参与人派活。**

- 如确有工作线背景：最多在 tracker 加一条事实性日志，**不带**「建议某某基于此推进」这种动作项
- 派生看板只在 worklines frontmatter 状态 / 进度 / 阻塞真正变化时反映，博文发布本身不构成变化
- 涉及他人（同事、实习生、合作方）的节奏调整必须等 owner 显式安排，**agent 不预设人员动作**

**Why**：真实事故——博文发布后 agent 自作主张在 tracker 加了「建议某某本周按博文某节起手」，
直接违背了 owner 让那位同事独立思考方案的安排。

### 示例 · 测试环境本地 override 不可上生产

测试机为了与本地其他服务共存而做的端口 / 配置改动（端口 remap、debug flag、临时凭据等），
**绝不**复制到生产。任何「对齐配置」/「基于测试机经验调整生产」任务必须**逐项核对**而非整体覆盖。

**How to apply**：在测试环境配置文件里用显眼注释包裹这类改动
（`### TEST-ONLY OVERRIDE — 生产环境严禁应用以下任何配置 ###`），同目录留一份未改动的生产克隆备份。
agent 在「对齐配置」任务里看到这类标记 → **跳过它们**，并提醒 owner 这是 test-only。

### commit 任何配置 / 凭据相邻内容前必须 diff 扫敏感信号

commit 涉及配置文件、环境变量、连接串、audit / handoff 流水的改动前，**必须先 `git diff --cached` 逐行扫**：
内网 / 公网 IP、端口拓扑、`password` / `passwd` / `secret` / `api-key` / `token` 类赋值、
Bearer 头、数据库连接串。**命中即停，向 owner 确认后再提交——即使该次 commit 已被批量授权。**

生产 IP / 端口 / 拓扑细节一律落各项目 `deploy/`（有 deploy 红线护栏），
`coordination/` 层与对外材料只留指针引用。

**Why**：两起真实事故——批量授权下把含内网 IP 与 ApiKey 的配置 commit 上了公司远端（已撤回）；
`audit.log` 流水里出现过明文生产 DB 密码（按 append-only 原样保留，只能堵后续）。

`tools/git-hooks/pre-commit` 带 staged-diff secret 扫描兜底，但**hook 只能拦模式匹配，
语义级判断仍靠本条**。反过来也成立：hook 报警不等于真泄漏，
误报时 `--no-verify` 并在 commit body 注明理由——但那个判断是**人的**，不是 agent 的。

---

## 行为红线

1. **不得静默降级方案。** owner 选了方案 A 就完整执行 A，不得自行简化。认为可简化，先问。
2. **不得擅自删除已有内容。** 改写提示词 / 代码 / 文档时保留所有已有内容。认为冗余应删，先问。
3. **不得遗漏项目。** 周报、规划、状态回答必须覆盖所有活跃项目，不能只看当前子目录。
4. **改动前先验证。** SQL 连数据库跑、YAML 用解析器校验、提示词改完对照源文件。不验证就提交 = 埋雷。
5. **路径 ≠ 记录。** owner 提到目录 / 文件时，必须读取内容理解实质工作成果，不能只登记路径。
6. **部署相关产出必须落到 `<project>/deploy/`。** 测试机 / 生产机上做的任何配置变更、临时修补、
   操作步骤，**当天**反向落到 `<project>/deploy/` 对应文件（`envs/` / `compose/` / `runbooks/` / `postmortems/`）。
   生产部署严禁现场登机改文件——一切差异通过 `deploy/` 模板预制好。
7. **工作线对外引用一律用 slug**（`workline-foo` / `service-bar` 等），不用字母编号 A/B/C。
   历史日志中的旧编号保留不动，新增内容只用 slug。
8. **可重写 vs 只追加纪律**：
   - **可重写**：frontmatter / 工作线「当前状态」段 /「下一步」段 /「阻塞」段 / tracker 索引视图 / artifact 要点段
   - **只追加（禁止改写历史条目）**：worklines 的「变更日志」段 / `log.md` /
     `deploy/runbooks/` / `deploy/postmortems/` / 关键里程碑表中的已完成条目 / `conflicts.md` / `audit.log`
   - 需要订正 → 追加新条目说明，不动旧的
9. **真相源 vs 派生视图**：
   - 真相源：`worklines/<slug>.md` / `artifacts/<slug>.md` / `topics/<slug>.md` / `log.md` /
     `shared/shared-components.md` / `shared/templates/*.md`
   - 派生视图：`tracker.md` / `weekly-reports/*` / 看板 JSON / `tools/.index.db`
   - 视图错了重新生成；真相源出错才需要小心修
10. **不得在多处复述工作线状态。** 状态只在 `worklines/<slug>.md` frontmatter +「当前状态」段写一次。
    tracker 表里的「状态列」是渲染来的，不是手写真相。
11. **顶层 AGENTS.md 与子目录 AGENTS.md 之间不得删改对方约定。**
    子目录 AGENTS.md 只补充本地约定，**不删不改不替换**顶层「多 Agent 协作纪律 / 行为红线 / 反复教训」三段；
    顶层不内嵌项目专属红线（具体机器的端口细节、某项目的部署禁忌等，迁入对应子目录 AGENTS.md）。
    - **顶层显式保留的例外**：§9 的 commitlint footer 例外全文——它是 commit 归因机制**本身**的
      组成部分，子层复述时回链至此，修订时以 §9 为真相源同步两处。
    - 例外要**显式列出来**。模板 v0.1.0 曾出现「顶层声称某段已迁出、实际仍内嵌」的自相矛盾，
      两处各说各话半年没人发现。

---

## 进入工作前的必做动作

涉及具体项目工作时：

1. 先读该项目的 `<project>/AGENTS.md`（项目入口，如果有）和 `<project>/tracker.md`（约 100-150 行索引视图）
2. 按需读对应 `worklines/<slug>.md` 取详细上下文
3. 不确定涉及哪个项目时，先读本目录 `README.md`
4. **代码子仓**有独立 AGENTS.md 的，先读

### 查询优先（query-first）

动文档 / 代码前**先查已编译索引、再 grep**——这是核心原则 2「写入期编译 > 查询期检索」的执行面，
省 token、少 tool call：

- **PWSI 文档**（worklines / artifacts / topics / log）→ 先 `python3 tools/query.py "关键词"`
  （位置参数，**无 `--keyword` 旗标**；或 `--workline <slug>` / `--artifact <slug>` / `--ready` / `--stats`），
  命中不足再 grep。详见 [.skill/pwsi-write/SKILL.md](.skill/pwsi-write/SKILL.md)「查询优先」段。
- **嵌套代码仓**的符号 / 调用关系 / 改动影响 → 用代码图谱类 MCP（codegraph 等），命中不足再 grep/read。
  这类索引是**可随时重建的本地派生视图**，建议进各代码仓的 `.git/info/exclude` 本地忽略
  （比改 tracked `.gitignore` 干净）。
  ⚠️ 单实例 MCP 若把 `--path` 钉死在某一个仓，对**其他仓**的查询会返回错仓的图——
  同业务域的同名符号极易误命中。扩展前先给每个仓各自建索引。

---

## 技术环境速查（占位）

把常用的本地路径 / 服务端口 / 数据库连接方式列在这里，详细索引放
[shared/external-resources.md](shared/external-resources.md)。

> ⚠️ **只放非敏感的定位信息**（「四库 PostgreSQL 在 Docker，容器名 X」这种）。
> 生产 IP / 端口拓扑 / 凭据一律落各项目 `deploy/`，本文件与 `coordination/` 只留指针。

---

## 关键拒绝（架构层面，不再讨论）

把「已评估过、明确不做」的架构选择记在这里。价值不在拒绝本身，而在**省掉每隔几个月的重复提案**。

- ❌ **专用 agent memory framework**（Beads / Letta / Mem0 / Zep 等）——
  对单人 / 小团队场景过度工程。PWSI 的「记忆」就是 git 里的 markdown。
- ❌ **graph-RAG**（NodeRAG / GraphRAG / HippoRAG 等）——在个人知识库的规模下 ROI 为负；
  FTS5 + 写入期编译已经够用。
- ❌ **git submodule 管理嵌套代码仓**——commit pinning 与多远程协作摩擦大，嵌套 + `.gitignore` 更轻。
- ❌ **git-lfs**——除非你真的有大二进制资产。
- ❌ **预先建空 topics**——知识沉淀是实战驱动的，空壳只会变成永远不填的 TODO。
- ❌ **把可复用专家知识（部署 runbook / 操作教学 / 工作流细节）塞进 AGENTS.md**——
  会拖累每次会话的加载量。它们的家是 `.skill/` 和各项目的 `deploy/`。

**过度工程原则**：任何「抽一层配置 / 引一个框架」的提案，先算它多久变一次。
几个月才变一次的东西，配置化的 ROI 通常是负的——宁可写一张清单 + 一个回归测试
（见 §9 的 12 类扩面清单）。

拒绝项**不是永久的**：`.skill/pwsi-review/` 的半年自审第 6 步会逐条复核时效性。
