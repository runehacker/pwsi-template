# Agent 间反向同步对话协议（v1.2）

> 定义 agent 之间通过 CLI 互相同步调用的合规模式。
> 异步协商见 [AGENTS.md §4 协商续行机制](../AGENTS.md)；本文档是**同步对话**补充。
> 适用：Claude Code（`claude -p`）⇄ Codex CLI（`codex exec`）⇄ 其他 CLI agent（Cursor / Aider / opencode / Gemini CLI 等）。

> ⚠️ **当前模板只保证非对称方向（claude → codex 同步可用，codex → claude 走异步 handoff）**。
> §7 详述双层障碍（Codex sandbox 阻 child outbound network + OAuth 合规灰色区）。其他 CLI 组合（Cursor / Aider 等）按其各自 sandbox 与鉴权约束推测，需各自验证。

## 1. 何时用同步调用 vs 异步协商

**判据两轴**：(a) 是否需要即时回复 (b) 是否撞已有锁。**撞锁永远走异步 inquire**（不能强行同步抢占）；非撞锁场景按即时性分流。

| 场景 | 撞锁? | 即时回复? | 用什么 |
|------|:----:|:--------:|-------|
| 想问对方一个简短意见 / 判断 | 否 | 是 | **同步调用**（本协议） |
| 改完一段想让对方立刻接力（pipeline：A 改前端 → B 用 computer-use 测） | 否 | 是 | **同步调用** + handoff |
| 离场前点名下一个 agent，但不催何时上 | 否 | 否 | **异步 handoff** + `active.md.next_agent`（AGENTS.md §6） |
| 撞到对方锁着的文件，想协商能否分段并行 | **是** | 任意 | **异步 inquire handoff**（AGENTS.md §4） |

## 2. 接口（命令形态示例）

> 下面给两个方向的命令模板，但**实际可用方向以 §7 实测为准**——claude→codex 同步已验证，codex→claude 同步因 sandbox + 凭据约束**不可用**，必须走异步 handoff。

**调用 Codex**：
```bash
codex exec -C /path/to/project -s read-only --skip-git-repo-check - <<'PROMPT'
<prompt body>
PROMPT
```

**调用 Claude Code**：
```bash
claude -p --add-dir /path/to/project --permission-mode default <<'PROMPT'
<prompt body>
PROMPT
```

可选参数：
- `--output-format json`（Claude）或 `--output-schema <file>`（Codex）拿结构化结果
- `-s read-only`（Codex）/ `--permission-mode plan`（Claude）确保被调方只读
- 想让被调方动手 → 不加只读限制，但被调方必须按 AGENTS.md §2 入场协议升级为动手类 agent

## 3. prompt 模板（合规必带四段）

每次调用 prompt 必须包含：

```
你正在被 <调用方 agent> 通过同步对话协议调用，工作目录 /path/to/project。

【调用元信息】
- 调用方 agent: <claude|codex|owner>
- 调用方 session_id: <主 session id，方便被调方扫 active.md 校验在跑>
- 是否允许被调方动手: 否（默认，只回复落档）| 是（被调方按 AGENTS.md §2 入场协议升级为动手类，独立闭环）
- 嵌套深度: 0（本调用即顶层；被调方在同一会话内不得反向调用主 session）

【背景】
1. 完整阅读 AGENTS.md「多 Agent 协作纪律」段，理解 v4 协议
2. 阅读 coordination/active.md 当前状态，按上方 session_id 校验调用方在跑
3. 本协议见 shared/agent-sync-call-protocol.md

【任务】
<具体任务描述，业务语言；与"是否允许动手"一致>

【输出要求】
- 直接输出 Markdown 正文，不寒暄
- 控制 <N 字
- 你的回复将被调用方原样落档到 coordination/dialogues/YYYYMMDD-HHmm-<from>-to-<to>.md
- 如有产出建议，写在回复正文里由调用方决定是否落实
```

## 4. 留档要求（强制）

**调用方必须**把对话过程落档：

- **文件位置**：`coordination/dialogues/YYYYMMDD-HHmm-<from>-to-<to>.md`
- **结构**：单 Q&A 用「问 → 答」两段；多轮协商类用 Round-style 结构
- **只追加纪律**：dialogue 文件一旦创建不改写，仅追加新轮次
- **元信息**：文件头部加 frontmatter（from / to / created / session_id / purpose），便于后续 grep

`coordination/dialogues/` 目录归属顶层 `project-meta` 仓，与 `handoff/` `conflicts.md` `audit.log` 同级。

## 5. audit.log 记录

调用方在自己的 session audit 流里加：

```
YYYY-MM-DD HH:mm | agent:<self> | type:write | files: coordination/dialogues/<file>.md | summary: 同步调用 <target> agent — <purpose>
```

`type:write` 而非新增类型——保持 AGENTS.md §10 的 6 类条目枚举不膨胀。

## 6. 被调方的角色与边界

**默认（只读对话）**：被调方是**临时被调起的 session**，**只读且不改变任何外部状态**（不动文件 / 不写外部系统 / 不 commit / 不 push）→ **不**在调用方仓的 `active.md` 登记自己，**不**持有锁，生效边界 = 单次对话回复。被调方读 AGENTS.md 是为了理解协议背景，**不**作为入场登记的依据。

**例外（允许动手）**：如果对话明确要求被调方写文件 / commit，则被调方**必须**按 AGENTS.md §2 入场协议在 `active.md` 登记自己——此时它**升级为正常动手类 agent**，按完整协议闭环走（enter / write / exit / 撤登记）。这种情况下原调用方应在 prompt 里显式说明"允许你按动手类协议入场"。

## 7. 边界与防滥用

1. **调用层级不嵌套超过 1**：A 调 B 时，B 在同一会话内不应再调 A。简单的"互问"会无限递归
2. **单次调用预算**：建议 prompt <2000 字、期望回复 <1500 字（协商类任务可放宽）
3. **环境受限不调用**：调用方必须能写 dialogues + audit；被调方所在 CLI 必须有有效鉴权（OAuth / API key / 长期 token）+ 网络可达。下列任一情况 → 放弃同步调用、改用异步 handoff，按 AGENTS.md §7 待补录机制：
   - sandbox read-only / write 受限
   - 被调方 CLI 未登录（如 `Not logged in · Please run /login`）
   - 被调方进程无法继承主用户的 keychain / token
   - 网络受限导致被调方 API 不可达

   **实战经验（claude ↔ codex 非对称）**：

   - **方向 1**：`claude → codex` 通过 `codex exec` **同步可用**（实测稳定）。
   - **方向 2**：`codex → claude` 同步**不可用**，双层障碍：
     - **第一层**：`codex exec` 的 child process 调 `claude -p` 命中 "Not logged in"。原因：Claude Code 的 OAuth 凭证存 macOS keychain，Codex spawn 的 child 进程不能跨进程读 keychain。可绕开（`claude setup-token` 生成长期 OAuth token，注入环境变量）。
     - **第二层（无法绕过）**：token 注入后 child claude 改返 `API Error: FailedToOpenSocket`。原因：**Codex sandbox 默认禁用 child process 的 outbound network**（`read-only` 和 `workspace-write` 模式均如此）。唯一绕过 = `--dangerously-bypass-approvals-and-sandbox`（Codex 自标 "EXTREMELY DANGEROUS"），不采用。

   - **决定**：**非对称同步**——见 AGENTS.md §14。
     - `claude → codex`：**同步**可用（`codex exec` 主 session 调，无 sandbox 限制 spawning 进程）
     - `codex → claude`：**异步**，走 AGENTS.md §4 inquire handoff（codex 写 `coordination/handoff/*-codex-to-claude-inquire.md`，主 claude session 下次入场扫到并 ack 后回应）
     - 副效果：异步路径下 token 完全不离开主 shell，Codex 进程**从不接触** OAuth 凭证，零合规风险

4. **协议优先级**：AGENTS.md 主协议 > 本协议。同步调用不能用来绕过协议红线（如：不能通过同步调用让被调方"代我"违反只追加纪律）

## 8. 落档示例（dialogues/）

最小 Q&A 例：

````markdown
---
from: claude
to: codex
created: 2026-05-14 17:20
session_id: <主 session id>
purpose: 让 codex 评审 PWSI v4 协议草稿
---

## Round 1

**问（claude）**：

请评审以下 v4 协议草稿，重点关注 §4 协商续行机制是否能覆盖"双方都想写同一段"的真冲突场景。

<草稿内容...>

**答（codex）**：

§4 覆盖了 inquire handoff 场景，但漏了一个 race window：A 写完 handoff 还没 ack，B 看了 handoff 之前 30 秒内 A 已经决定继续写。建议加 §12 礼让原则……

<具体建议...>
````

多轮协商沿用 `## Round 2` / `## Round 3` 追加，**不改写已有 Round**。

---

## 9. 接入第 N 个 agent 时怎么补方向矩阵

有向边数量是 N×(N-1)，**每条边必须单独实测**，不能从「A→B 通」推出「B→A 通」。
建议按下表逐边落档：

| 方向 | 调用方式 | 状态 |
|------|---------|------|
| claude → codex | `codex exec -C <dir> -s <sandbox> --skip-git-repo-check` | ✓ 已验证 |
| codex → claude | 见下「反向调用的两类共性障碍」 | 走异步 handoff |
| …（每接入一个新 CLI，补 2×N 行） | | |

状态只用三个词，**不能混**：

- **✓ 已验证** —— 实跑过，有 dialogue 落档
- **未验证** —— 待办，应该去测
- **不可测** —— 环境事实（对方 runtime 不在本机），**不是待办**，别在自审里当缺口

## 10. 反向调用的两类共性障碍（实测总结）

1. **Sandbox 阻 child outbound network**：某些 CLI（Codex 实测如此）spawn 的 child shell
   在 `read-only` / `workspace-write` 模式下拒绝 outbound 网络连接，child 里的另一个 CLI
   会连不上自己的 API。**唯一绕开是彻底关沙箱**——为一次反向调用放弃 spawn-time isolation
   不值。可行的中间态是被调方明确需要写自己 home 目录时用 `danger-full-access`，
   并且**只在那一次调用上用**。
2. **凭据在 keychain，子进程读不到**：OAuth token 存系统 keychain 时子进程拿不到，
   要回退环境变量。**只由可信外层在调用前临时注入，一次性、不落盘**；
   被调 prompt 不读取、不定位、不打印凭据；非该方向不继承该环境值。
   这是合规灰色区，**能走异步 handoff 就别走同步反向调用**。

**权限用最小放行**：`--allow 'Bash(<被调 CLI>*)'` 之类的精确放行即够，
不要为了省事上 `--always-approve` / `bypassPermissions`。
