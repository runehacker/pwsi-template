# Project Agent 协议（PWSI 架构）

> 本文件遵循 [agents.md](https://agents.md/) 协议，对 Claude Code / Codex / Cursor / Aider / opencode / Gemini CLI 等所有 AI agent 通用。
> `CLAUDE.md` 是本文件的 symlink，向后兼容。
>
> 这是 **PWSI 模板**。用本文件前，请先把"你是谁"和"项目全景"两段改成你自己的内容。

## 你是谁（占位）

> 这里填一段关于你（owner）的简介：身份、专业方向、对 agent 的核心要求（例如"会逐行审查产出"）。
> Agent 会用这段来调整沟通方式与质量门槛。

示例：
> 张三，全栈工程师，并行管理多个业务系统与 AI 项目。技术功底扎实，会逐行审查产出，不容许偷工减料。

## 项目全景（占位）

所有项目平级独立 git 仓库，建议托管 GitHub（公开 / 私有按需）。

| 目录 | 项目 | GitHub 仓库 | 状态 |
|------|------|------------|------|
| `example-project/` | 示范项目（来自本模板） | `example-project` | active |
| 顶层（本目录） | 跨项目元层 | `project-meta` | — |

其他目录：`weekly-reports/` 周报、`shared/` 跨项目共享、`tools/` 自动化脚本。

---

## PWSI 架构（Project Wiki with Structured Index）

每个项目按"三层 + 一流 + 一索引"组织：

| 层 | 文件 | 真相源 | 解决的问题 |
|----|------|:----:|----------|
| **过程**（worklines） | `worklines/<slug>.md` | ✓ | 工作线现在做到哪、阻塞、下一步 |
| **产出**（artifacts） | `artifacts/<slug>.md` | ✓ | 交付物在哪、要点是什么、关联谁 |
| **知识**（topics） | `topics/<slug>.md` | ✓ | 跨产出的可复用主题、二次创作素材 |
| **事件流**（log） | `log.md` | ✓ | 项目级决策、跨工作线事件 |
| **索引**（tracker） | `tracker.md` | ✗ 视图 | 入口；可由脚本从 frontmatter 渲染 |

### 五条核心原则

1. **Markdown 是真相源** — frontmatter 提供结构、正文提供叙事
2. **写入期编译 > 查询期检索** — artifacts/topics 是已编译资产
3. **派生层只服务快查询** — tracker / `tools/.index.db` / 周报都是视图
4. **复用现有协议** — AGENTS.md / Skills / GitHub Actions，不发明（外部协作平台按需选用）
5. **垂直分工** — 每层只解决一个问题

---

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

PWSI 支持两种部署模式，**取决于"各项目是否独立 GitHub 托管"**：

**模式 A · Monorepo**：所有项目在 PWSI 顶层一个 git 仓里。tools/ 只在顶层一份就够，子项目目录不需要自带 tools/。
**模式 B · Multi-repo**：各项目（example-project / my-app / …）是**独立 GitHub 仓**，嵌套在 PWSI 顶层仓里（参考"嵌套 git 子仓库"段）。每个子项目仓内必须**自带 tools/ 副本**，否则子项目自己的 CI checkout 时看不到顶层 tools/。

模式 B 的同步链：

```
pwsi-template/tools/  (SOT)
       │
       │  sync_tools.sh  单向，include_in_sync=true 的项目才同步
       ▼
example-project/tools/  (副本，由 sync_tools.sh 维护)
my-app/tools/           (同上)
```

**双层 `.index.db`**：

- **顶层 `tools/.index.db`**：owner 跨项目检索（query.py meta 模式扫所有项目，需要顶层 tools/ + 各项目目录都可见）
- **子项目 `<proj>/tools/.index.db`**：子项目内开发者 cd 进去后本地检索（query.py single 模式只扫自己），CI 在子项目独立仓内跑 health_check 时也不需要 index 但有 tools/ 副本
- 两份都 `.gitignored`，query.py 每次跑前自动检查 mtime 重建

同步范围（`sync_tools.sh` 推这些到子项目，刻意不推 git-hooks / weekly_report / external_sync / install_hooks / sync_tools 本身——这些只在顶层用）：

- `health_check.py` / `render_tracker.py` / `query.py` / `project_registry.py` / `README.md`
- `.github/workflows/health-check.yml`

**如何选模式**：

- 1 个项目 + 个人用 → monorepo（简单）
- 多个项目 + 私有仓 + 公司 CI/CD → multi-repo（各项目独立 commit 历史 + 独立访问权限 + 独立 CI）
- 混合（部分公开部分私有）→ multi-repo

example-project 在模板里**默认演示 multi-repo 布局**（自带 tools/ + 自带 workflows）。如果你用 monorepo 模式，把 example-project 的 tools/ 和 .github/ 删掉、改 registry 的 `include_in_sync: false` 即可。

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

仅顶层 `project-meta` 仓持有；不进周报、不被 tracker 索引。

| 文件 | 用途 | 改写性 |
|------|------|------|
| `active.md` | 当前在跑 agent 登记表 | 可重写 |
| `handoff/YYYYMMDD-HHmm-<from>-to-<to>[-inquire].md` | agent 间留言（含 inquire 协商类） | 创建后保留 |
| `conflicts.md` | 真相源对真相源冲突，由 owner 裁决 | 只追加 |
| `audit.log` | 全部 agent 入场/离场/写操作流水 | 只追加 |

### 2. 入场协议（按任务分级）

判据：本会话是否会改变文件系统 / git / 外部系统状态。任一会改 → **动手类**；都不改 → **只读类**。

- **只读类**（read/grep/git status/答疑不动手）：免登记。
- **动手类**：必做——`git status` → 读 `active.md` → 扫 `handoff/` 中点名自己的留言 → 在 `active.md` 登记自己（schema 见 `coordination/active.md` 模板）→ 追加 `audit.log` `enter` 条目。

### 3. 写操作的分级 fail-stop

| 文件类型 | 冲突应对 |
|---------|---------|
| **只追加层**（worklines 变更日志 / log.md / deploy runbooks & postmortems / 已完成里程碑） | **严格 fail-stop** + 写 handoff 等对方释放 |
| **可重写真相源**（worklines 其他段 / artifacts 摘要段 / topics 全文 / shared/*.md） | **协商续行**（见 §4） |
| **代码 / 配置文件** | 同 §4 + 必须声明 `target_range_planned`（写前粗）+ `target_range_actual`（写后精）；范围交叠 → 停手让 git 3-way merge / 必要时报 owner |
| **本地派生视图**（tracker / `tools/.index.db` / 周报草稿） | 允许覆盖（派生本就可重生成） |

### 4. 协商续行机制

B 想动 A 锁着的可重写真相源 / 代码文件 → **不立即停**：

1. B 在 `coordination/handoff/` 写 `<timestamp>-B-to-A-inquire.md`，说明要改哪段、能否并行
2. A 在以下**四个时点**强制扫自己的 inquire handoff：(a) 入场登记前 / (b) 开始改新文件前 / (c) 每次 commit 前 / (d) 释放锁前
3. A 扫到 → **必须**在 `active.md` 自己的 `replies` 字段追加一行回复，并追加 `audit.log` `handoff_acked` 条目
4. **不得口头回复后继续写**

### 5. 写操作纪律

- `files_locked` 是**协作宣告**，不是事务级互斥锁——同步性最终靠 git
- 写前确认目标段落归属（红线 8 的「可重写 vs 只追加」清单），命中只追加段只能 append
- 写完立即从 `files_locked` 移除目标，追加 `audit.log` `write` 条目
- **commit 颗粒化**：长会话（>30 分钟 或 >5 文件改动）必须**频繁小 commit + 释放锁**。`health_check.py` 扫到持锁 >60 分钟未释放 → 警告

### 6. 离场协议

1. 完成或回滚未完写操作
2. 回填 `target_range_actual`（以 `git diff --stat` 为准）
3. 从 `active.md` 撤登记
4. 当 intent 中 `next_agent` 非空时 → **强制写 `handoff/`**；其他情况按需
5. 追加 `audit.log` `exit` 条目

异常中断由下一 agent 标 stale（追加 `discrepancy` audit 条目），**不清理对方未完成的业务改动**——那是 git working tree 上的真东西，由 owner 处理。

### 7. 能力边界声明 + 待补录

sandbox / 网络 / 权限限制使 agent 无法完成原定 intent → **不得静默降级**（红线 1）。在本次回复正文末尾追加固定块：

````markdown
---
## 待补录（pending audit）

```
YYYY-MM-DD HH:mm | agent:<self> | type:capability_decline | declined: <动作> | reason: <环境限制> | suggestion: <下一步>
YYYY-MM-DD HH:mm | agent:<self> | type:enter | intent: <本应登记的 intent> | (deferred: read-only)
YYYY-MM-DD HH:mm | agent:<self> | type:exit  | summary: <本应离场摘要>      | (deferred: read-only)
```
````

下一个**可写**的 agent 入场后**必须**先扫上一轮回复尾部的待补录块、原样补录到 `audit.log`（每条标 `(backfilled-by: <self>)`），然后才进入自己的入场登记。

### 8. `handoff/` 文件 schema

```markdown
---
from: claude            # claude | codex | owner
to: codex               # claude | codex | owner | any
type: handoff           # handoff | inquire
created: 2026-05-14 16:45
session_id: <originating session>
related_files: [path/to/file, ...]
---

## 做了什么 / ## 没做完什么 / ## 接手注意
```

inquire 类型可简化为单段 `## 询问`。接手 agent 读后追加 `audit.log` `handoff_acked` 条目，原 handoff 文件**保留**作为历史。

### 9. 归因纪律（三处足够）

业务 frontmatter **不增加任何 agent 归因字段**（保持瘦，便于脚本 grep）。

1. **只追加层条目标题**强制带 `| agent:claude|codex|owner |`
   例：`### 2026-05-14 16:45 | agent:codex | 修复 streaming 死锁`
2. **`audit.log`** 全流水，单行格式：`YYYY-MM-DD HH:mm | agent:X | type:Y | <payload>`
3. **`git commit` 前缀**强制 `[claude]` / `[codex]` / `[owner]`

> 注：本模板默认 owner 名为 `owner`，可在自己的实例里改为真实身份（例如 `kevin`）。git-hooks 的 commit-msg 校验白名单和 audit 解析都按 owner 这条线走，改名时三处对齐即可。

### 10. `audit.log` 条目枚举（6 类）

| type | 含义 |
|------|------|
| `enter` | 动手类入场登记 |
| `exit` | 离场撤登记 |
| `write` | 一次写文件操作 |
| `discrepancy` | 发现派生视图不一致但未升级为 conflict（已重生成派生视图） |
| `capability_decline` | 因 sandbox/网络/权限限制声明做不到某动作 |
| `handoff_acked` | 接手他人 handoff 后的确认 |

### 11. 冲突分级

- **本地派生视图**不一致 → 发现 agent 直接重生成，不进 `conflicts.md`
- **外部派生**（Notion / Linear / Jira 等同步面）不一致 → 按「日常工作流 E」段「合法来源」核查后再同步；权限/来源不足 → `capability_decline` + 标 `⚠️ 同步失败` + owner 裁决
- **真相源对真相源**不一致 → 进 `conflicts.md` 严格只追加，由 owner 裁决：每条新冲突一个 H3 段；裁决后**在原 H3 下方追加 H4 `#### ... resolved` 段**（H3 本身不动）。`pre-push` hook 扫每个 H3，若下方没有 H4 resolved → 拦截 push。**任何 H3 永远不删不移**。

### 12. 真冲突 + race window 兜底

1. **同时入场 race**：A 加锁后 1 分钟内看到 `active.md` 出现 B 的同文件锁 → **时间戳后者主动撤锁**（礼让原则），撤回后写 inquire
2. **绕过协议的外部写**（owner 手动 / IDE / 外部 CI / 其他工具）导致 git merge conflict → **停手让 owner 解决，不擅自合并**
3. **协议是君子约定不是事务**——Markdown 锁 + git working tree 不提供互斥语义。极端并发的最终防线是 git 3-way merge + owner 仲裁。agent 不得误以为协议保证了并发安全

### 13. 工程兜底（三层）

| 层 | 说明 |
|----|------|
| 软约定 + AGENTS.md 明示（本节） | 协议主体 |
| `tools/git-hooks/`（pre-commit / commit-msg / pre-push） | 自动校验；用 `bash tools/install_hooks.sh` 安装到顶层 `project-meta` 仓 |
| `tools/health_check.py` 扩展（active 僵尸 / 持锁>60 分钟 / conflicts 未决 / audit 与 git log 对账 / 待补录块未消化） | `check_coordination()` 函数 + 集成到 main，meta 模式跑 |

#### 13a. 哪些纪律是自动强制的，哪些靠 agent 自律

**自动强制（脚本拦截）**：

- 只追加层条目缺 agent 归因（pre-commit 拦）
- commit message 缺 `[claude]/[codex]/[owner]` 前缀（commit-msg 拦）
- active.md 未撤登记 push（pre-push 拦）
- conflicts.md 有未裁决 H3（pre-push + health_check 拦）
- 派生视图（tracker）未渲染（pre-commit 自动渲染 + CI --check 验）
- 时效性 / 孤儿 / 断引用（health_check WARN / ERROR）

**靠 agent 自律（脚本不强制）**：

- §3 代码 / 配置写 `target_range_planned/actual`——schema 校验复杂度高，定位为软约定
- §4 inquire handoff 必须被 ack——校验未 ack 假阳性多（agent 可能正在多文件操作中），定位为 agent 主动遵守
- §7 deferred 块的下一 agent 补录——主流程是 agent 自己 append `(deferred:)` 到 audit.log，health_check 已扫；如果 agent 把 deferred 写到 chat / dialogue 而不是 audit.log，那本来就是协议外用法
- 只追加层的"改写/删除历史条目"——pre-commit 不检测，靠 code review + git history blame 兜底（假阳性场景：reformat / 重命名）

**为什么不全部脚本强制**：

强制更多 = 更多假阳性 = agent 与 owner 都疲劳。当前选择"高确定性约束 + 关键时点拦截"，把模糊语义留给 agent 自律 + owner 偶尔 code review。如果某项软约定反复出问题，再考虑加自动化校验。

### 14. Agent 间反向同步对话（v1.1，**非对称**）

完整规则见 [shared/agent-sync-call-protocol.md](shared/agent-sync-call-protocol.md)。本节定义同步对话能力的方向边界。

**核心非对称（实测决定）**：

| 方向 | 调用方式 | 状态 |
|------|---------|------|
| **claude → codex** | **同步**（`codex exec -C <project> -s <sandbox> --skip-git-repo-check`） | ✓ 已验证可用 |
| **codex → claude** | **异步**：codex 写 `coordination/handoff/YYYYMMDD-HHmm-codex-to-claude-inquire.md`（§4 inquire handoff），主 claude session 下次入场扫到并 `handoff_acked` 后回应 | 同步路径**不可用**（双层障碍，见下） |

**为什么非对称（双层障碍）**：

1. **Codex sandbox 阻 child outbound network**：`codex exec` spawn 的 child shell 在 `read-only` 和 `workspace-write` 模式下均拒绝 outbound network connections（实测 child `claude -p` 返 `API Error: Unable to connect to API (FailedToOpenSocket)`，超时约 175s）。唯一绕开 = `--dangerously-bypass-approvals-and-sandbox`（Codex 自标 "EXTREMELY DANGEROUS"），不采用——放弃 Codex spawn-time isolation 不值。
2. **Anthropic OAuth 合规灰色地带**：subscription OAuth token 通过 Codex spawn 给 Claude Code child 调用 Anthropic API，是 third-party harness routing 灰色区。**异步路径零合规风险**——token 不离开主 shell，Codex 进程从不接触凭证。

**协议设计对齐**：异步路径完全用 §4 协商续行机制（inquire handoff），不是 workaround——这是协议本身为"撞锁/对方不在线/环境受限"场景预设的机制，非对称是协议设计的自然延伸。

---

## 反复发生的教训（业务红线，agent 间共享）

> 本段示范如何把反复踩坑的教训迁到 agent 协议层。各占位需要替换为你自己的真实教训。

### 示例 · 周报"本周工作"必须多源交叉核对

生成周报"本周工作"段时不能只扫单一来源，必须**同时核对多源**：

1. 各项目 `tracker.md` 中本周日期范围内的日志条目
2. 各项目 `tracker.md` 「📅 关键里程碑」表中目标日期落在本周的条目（任何状态 🔲/✅/⏳）
3. 外部任务 DB（Notion / Linear / Jira）中截止日期落在本周的任务（任何状态）

只要后两者有命中，就**主动向 owner 确认**「这件事本周是否发生」，不因日志没记就默认没发生。

### 示例 · 博文产出不反向影响工作线

博文 / 对外分享 / 科普类产出 ≠ 工作线交付物。**默认不写入 workline 状态、不改"下一步"字段、不在交付总结里给参与人派活**。

- 如确有工作线背景：最多在 tracker 加一条事实性日志，**不带**"建议某某基于此推进"这种动作项
- 涉及他人的节奏调整必须等 owner 显式安排，agent 不预设人员动作

### 示例 · 测试机本地 override 不可上生产

测试机为了与本地其他服务共存而做的端口 / 配置改动（端口 remap、debug flag、临时凭据等），**绝不**复制到生产。任何"对齐配置"任务必须**逐项核对**而非整体覆盖。

---

## 行为红线

1. **不得静默降级方案。** owner 选了方案 A 就完整执行 A，不得自行简化。认为可简化，先问。
2. **不得擅自删除已有内容。** 改写提示词/代码/文档时保留所有已有内容。认为冗余应删，先问。
3. **不得遗漏项目。** 周报、规划、状态回答必须覆盖所有活跃项目，不能只看当前子目录。
4. **改动前先验证。** SQL 连数据库跑、YAML 用解析器校验、提示词改完对照源文件。不验证就提交 = 埋雷。
5. **路径 ≠ 记录。** owner 提到目录/文件时，必须读取内容理解实质工作成果，不能只登记路径。
6. **部署相关产出必须落到 `<project>/deploy/`。** 测试机/生产机上做的任何配置变更、临时修补、操作步骤，**当天**反向落到 `<project>/deploy/` 对应文件（envs/ / compose/ / runbooks/ / postmortems/）。生产部署严禁现场登机改文件——一切差异通过 `deploy/` 模板预制好。
7. **工作线对外引用一律用 slug**（`workline-foo` / `service-bar` 等），不用字母编号 A/B/C。
8. **可重写 vs 只追加纪律**：
   - **可重写**：frontmatter / 工作线"当前状态"段 / "下一步"段 / "阻塞"段 / tracker 索引视图 / artifact 要点段
   - **只追加（禁止改写历史条目）**：worklines 的"变更日志"段 / `log.md` / `deploy/runbooks/postmortems/` / 关键里程碑表中的已完成条目
   - 需要订正 → 追加新条目说明，不动旧的
9. **真相源 vs 派生视图**：
   - 真相源：`worklines/<slug>.md` / `artifacts/<slug>.md` / `topics/<slug>.md` / `log.md` / `shared/shared-components.md`
   - 派生视图：`tracker.md` / `weekly-reports/*` / 外部 DB / `tools/.index.db`
   - 视图错了重新生成；真相源出错才需要小心修
10. **不得在多处复述工作线状态**。状态只在 worklines/<slug>.md frontmatter + "当前状态"段写一次。tracker 表里的"状态列"是渲染来的，不是手写真相。

---

## 进入工作前的必做动作

涉及具体项目工作时：

1. 先读该项目的 `<project>/tracker.md`（约 100-150 行索引视图）
2. 按需读对应 `worklines/<slug>.md` 取详细上下文
3. 不确定涉及哪个项目时，先读本目录 `README.md`

---

## 日常工作流（PWSI 版）

### A. 日常追踪
做完产出 → 更新 `worklines/<slug>.md`：
- frontmatter 的 `status` / `phase` / `updated` 按需改写
- "当前状态" / "下一步" / "阻塞" 段按需重写
- "变更日志" 段**追加**新条目（标题 `### YYYY-MM-DD HH:mm | agent:X | 摘要`，正文用业务语言不是 git diff）
- 必要时追加 `log.md`（如果是跨工作线决策）

### B. 产出归档
完成一份产出 → 在 `artifacts/` 下创建 `<slug>.md` 元卡：
- frontmatter 含 `type` / `location` / `created` / `related_worklines` / `related_artifacts`
- "摘要" 段（3-5 行）+ "关键内容"段（可被二次创作引用的要点）+ "关联"段
- 在相关 worklines 的 frontmatter `related_artifacts` 列表中追加该 slug

### C. 二次创作 query 模式（核心）
"基于 X 写论文/专利/报告 Y" 这类请求：

1. 读 `tracker.md` → 找相关工作线 slug
2. 读 `worklines/<slug>.md` 取工作线全貌
3. grep `artifacts/*.md` frontmatter `related_worklines` 含相关 slug → 拿到关联 artifacts
4. 读 `topics/*.md` frontmatter `sourced_from` 与 artifacts 有交集的主题
5. **按需**读 artifact `location` 字段指向的本体文件（不默认全读）
6. 合成草稿
7. **沉淀回写**：新产出 → 新 `artifacts/<slug>.md`；过程提炼的可复用概念 → 新 `topics/<slug>.md`；既有 topic 追加 `used_by`；`log.md` 记录创作动作

### D. 健康检查
定期跑 `tools/health_check.py`，检查 5 类问题：
- 一致性（worklines frontmatter ↔ 外部 DB ↔ tracker 索引）
- 时效性（>30 天未更新且非完成的工作线）
- 孤儿（artifact 引用的 slug 不存在 / worklines 没在 tracker 列出）
- 矛盾（同一 slug 状态在多处不一致）
- 断引用（artifact `location` 指向的文件不存在）

### E. 外部同步（可选，跳过即可）

> **本段完全可选**。PWSI 自闭环跑得通；如果你不用任何外部协作平台（Notion / Linear / Jira / Asana / ClickUp / Trello / Monday 等），直接跳过本段。
> 真相源永远在本地 markdown + git，外部系统只是派生层。

如果你**确实**需要把 PWSI 状态推到某个外部平台：

- 更新完 worklines/log 后，通过对应 MCP 同步推送
- ID 映射建议放在 `shared/external-sync-map.md`（按需创建；具体平台可命名为 `notion-sync-map.md` / `linear-sync-map.md` 等）
- 推荐通过 agent 的 MCP 工具手动调用，而不是写自动化脚本——OAuth 凭据管理简单 + 映射歧义现场判断

**外部任务 DB 管理规则（如果你启用了外部同步，建议严格遵守）**：
- **合法来源（仅限以下两种）**：① 周报"下周计划"中的条目 ② tracker 关键里程碑中有明确日期的事件。worklines 中的"下一步"是 agent 工作备忘，不得直接作为创建任务的依据
- **一致性约束**：任务 DB、周报下周计划、tracker 里程碑（已实质上等价于 worklines 里程碑聚合）三处必须互相一致
- **状态联动**：当工作线状态变为 `done` 时，必须同步将该工作线下所有关联任务标记为"已完成"并填写完成日期
- **生成周报时的校验**：必须检查任务 DB，将上周未完成的任务纳入下周计划考量
- 外部同步失败不影响本地更新，标注 `⚠️ 同步失败` 待下次重试

### F. 时间规范
建议固定一个时区（例如北京时间 UTC+8 / 美东时间 America/New_York），精确到分钟。阻塞标 `🔴 阻塞于 YYYY-MM-DD`，解除标 `🟢 解除于 YYYY-MM-DD`。

---

## 文件模板

参见 `templates/` 目录的可直接拷贝模板。下面只列简化版用于速查。

> **frontmatter 解析限制**：tools/ 内的脚本用纯 stdlib 实现，仅支持 YAML 子集——
> 字符串 / 数字 / 布尔 / **inline list**（`[a, b, c]`）。
> **不支持**多行 list 块（`-` 起手）、嵌套 dict、`|` `>` block scalar。
> 写 frontmatter 时坚持 inline list 即可避免被脚本忽略。

### worklines/<slug>.md
```markdown
---
slug: workline-foo
display: 工作线 Foo 显示名
project: example-project
status: active           # active | paused | blocked | done | archived
priority: P0
phase: 当前阶段 → 下一阶段
started: 2026-05-15
updated: 2026-05-15
deps_on: []
deps_blocks: []
related_artifacts: []
related_topics: []
---

## 当前状态
（一段话，3-5 行）

## 下一步
- [ ] ...

## 阻塞项
- 🔴 ...

## 关键里程碑
| 里程碑 | 日期 | 状态 |
|--------|------|------|

## 变更日志（倒序，不可变）
### YYYY-MM-DD HH:mm | agent:owner | 摘要
正文（业务语言）
```

### artifacts/<slug>.md
```markdown
---
slug: artifact-foo
type: report          # report|code|workflow|spec|dataset|doc|paper|media|system
title: 产出标题
project: example-project
location: docs/path/to/file.pdf
created: 2026-05-15
status: final
related_worklines: [workline-foo]
related_artifacts: []
tags: []
---

## 摘要
（3-5 行）

## 关键内容（可被二次创作直接引用）
- ...

## 关联
- 来源工作线：...
- 后续衍生：...
```

### topics/<slug>.md（实战驱动创建，不预先建空）
```markdown
---
slug: topic-foo
type: topic
title: 主题标题
project: example-project
status: living        # living | stable | archived
sourced_from: [artifact-foo]
used_by: []
last_synthesized: 2026-05-15
---

## 主张 1：...
**主张**：...
**证据**：（引用 artifact slug + location 路径）
**适用场景**：...
```

---

## Agent Skills（可选）

如果你用的 agent CLI 支持 skill 机制（Claude Code 的 `.skill/` / Codex 的 `~/.codex/skills/` / Cursor 的 rules 等），可以把 PWSI 的常用工作流封装成 skill 让 agent 自动触发。

模板提供 `templates/skill.md` 作为起手模板。常见 skill 拆分（按你需要建）：

- **work-tracking**：识别 "进展" / "工作线" / "下一步" 类 owner 输入 → 调度到 worklines/<slug>.md 更新
- **weekly-report**：识别 "周报" / "本周" / "上周" → 跑 `generate_weekly_report.py` + 三源核对
- **二次创作 query**：识别 "基于 X 写论文 / 报告 Y" → 跑 `tools/query.py --workline <slug> --full` 拿全上下文
- **external-sync**：识别 "同步到 Notion / Linear / Jira" → 通过对应 MCP 工具手动同步

skill 不是 PWSI 必需——AGENTS.md / coordination / 三层结构都可以脱离 skill 单独工作。

## 周报及其他低频操作

周报由 `tools/generate_weekly_report.py` 生成草稿，owner 编辑后定稿。

**周报生成时（PWSI 版）**：
- "本周工作"段 = 各项目 worklines/*.md 中本周时间范围的"变更日志"条目按项目分组
- "下周计划"段 = 各 worklines/*.md 的"下一步"段聚合
- 必须与任务 DB 多向一致（详见日常工作流 E）

---

## 技术环境速查（占位）

| 资源 | 位置 |
|------|------|
| <数据库 / 工具 / 平台> | <路径或 URL> |

完整路径索引可建 `shared/external-resources.md`。

---

## 关键拒绝（架构层面）

这一段记录"被明确不采用"的架构选项，避免反复讨论。占位示例：

- ❌ Agent memory framework（对单人 / 小团队场景过度工程）
- ❌ Graph-RAG（当前规模 ROI 为负）
- ❌ Git submodule 管理嵌套仓库（嵌套 git + .gitignore 已够）
- ❌ Topics 预先建空（实战驱动）
