---
name: <skill-slug>
description: <一行描述：what / when / why。用于 Claude Code / Codex / Cursor 等 agent 识别何时触发本 skill。关键词覆盖要广，对 agent 的 retrieval 准确率影响很大>
---

# <Skill 显示名>

> **本文件是 Skill 定义模板**。
> 用法：把本文件复制到你的 agent skill 目录（Claude Code 的话是 `.skill/<skill-name>/SKILL.md`；Codex 的话是 `~/.codex/skills/<name>.md`；其他 agent 按其规范），然后改 frontmatter + 正文。
>
> Skill 不是 PWSI 必需——只在 owner 用支持 skill 机制的 agent（Claude Code / Codex / Cursor 等）时才有用。AGENTS.md / coordination / 三层结构都可以脱离 skill 单独工作。

## 你是谁、owner 是谁

（按需写一段：owner 的身份、关注点、对 agent 的质量要求；agent 用这段调整沟通方式）

## 何时触发

明确列出 agent 应该在哪些情况下激活本 skill：

- 关键词命中：owner 提到 `<keyword-1>` / `<keyword-2>` / `<keyword-3>` 时
- 上下文命中：当前对话涉及 `<scenario>` 时
- 文件命中：owner 编辑 `<path/pattern>` 类文件时

## 核心动作

1. **第一步**：（描述 agent 应该立即做什么，例如读哪个文件、跑哪个脚本）
2. **第二步**：...
3. **第三步**：...

## 调度到子 skill / 工具

如果本 skill 是入口型（识别意图后分发），明确路由表：

| 意图 | 调度到 |
|------|--------|
| 进展更新 | `<workline-update-skill>` |
| 周报生成 | `<weekly-report-skill>` |
| 二次创作 | `.skill/pwsi-write/SKILL.md` §C + `tools/query.py --workline --full` |
| 外部同步 | `<external-sync-skill>`（如果用） |

## 不要做的事

明确写出 agent 应该**避免**的行为，参照 AGENTS.md 行为红线：

- 不静默降级方案
- 不擅自删除已有内容
- 不跨工作线派发动作项
- ...

## 参考链接

- [AGENTS.md](../../AGENTS.md) — PWSI 主协议
- [coordination/](../../coordination/) — 多 agent 协作元层
- ...
