# `.skill/` — PWSI 操作教学层（progressive disclosure）

> 这一层是 **AGENTS.md 的下游**。AGENTS.md 是「每次会话都加载」的契约（纪律 / 红线 / 教训）；
> `.skill/` 是「按需加载」的教学（具体怎么写、怎么查、怎么审）。
> 把操作教学从 AGENTS.md 移出来，是为了让每次会话的固定加载量保持在几百行而不是几千行。

## 为什么要分层

模板 v0.1.0 时 AGENTS.md 是 562 行的单体文件：协作协议、红线、日常工作流 A-F、五份文件模板全在里面。
每开一个会话，agent 都得先读完 562 行——其中「怎么写 artifact 的关键内容段」这类教学，
90% 的会话根本用不到。

v0.2.0 起拆成三层：

| 层 | 位置 | 加载时机 |
|----|------|---------|
| **契约** | `AGENTS.md` | 每次会话必读（协作纪律 / 红线 / 反复教训） |
| **教学** | `.skill/*/SKILL.md`（本层） | 按需——对话命中 skill 的 description 才加载 |
| **模板** | `shared/templates/*.md` | 真要新建文件时才 copy |

## 五个 skill

| skill | 频次 | 职责 |
|-------|:----:|------|
| [work-tracking](work-tracking/SKILL.md) | 入口 | **调度中枢**：自然语言 → 项目/工作线 slug 识别，分发到下面四个 |
| [workline-update](workline-update/SKILL.md) | 最高 | 把进展精准追加到 `worklines/<slug>.md` 变更日志 |
| [weekly-report](weekly-report/SKILL.md) | 每周 | 三源交叉核对生成周报 |
| [pwsi-write](pwsi-write/SKILL.md) | 中 | 写入侧通用教学：新建/归档/沉淀/二次创作/健康检查 |
| [pwsi-review](pwsi-review/SKILL.md) | 半年 | PWSI 架构自审，输出删/改/留决策清单 |

不确定用哪个 → 先读 `work-tracking`。

## 各 agent CLI 怎么加载

`.skill/` 是**格式约定**而非某个 CLI 的私有目录。不同 agent 的接法：

- **Claude Code** — 把 `.skill/<name>/SKILL.md` 软链或复制到 `.claude/skills/<name>/SKILL.md`，
  或直接在 AGENTS.md 的分层导航表里指路（agent 会按需 Read）
- **其他 CLI（Codex / Cursor / Aider / opencode / Gemini CLI …）** — 多数没有 skill 机制，
  靠 AGENTS.md 分层导航表的指针 + agent 自己 Read 加载

**最低要求**：AGENTS.md「分层导航」表必须列全所有 skill，否则不支持 skill 机制的 agent 找不到它们。

## 写新 skill

copy [shared/templates/skill.md](../shared/templates/skill.md)。要点：

- `description` 是**唯一的触发面**——写全关键词（动词 + 名词 + 别名），写不全就不会被自动触发
- SKILL.md 正文**不重复 AGENTS.md 的纪律 / 红线**，只写「怎么做」
- 每个 skill 末尾维护一张「与其他 skill 的关系」表，避免分发到不存在的 skill
- 分发表里引用的 skill **必须真实存在**（模板 v0.1.0 曾出现指向不存在 skill 的死分发）

## 归档

6 个月内触发 < 2 次的 skill → 候选归档到 `.skill/_archived/<name>/`（见 pwsi-review §3）。
归档时同步删除所有分发表里指向它的行，否则 agent 会走进死路。
