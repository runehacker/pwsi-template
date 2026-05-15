# example-project — 项目级事件流

> 不可变、只追加。记录跨工作线的决策、项目级事件、对外协调里程碑、范式变更。
> 与 worklines/*.md 的"变更日志"互不重复（前者项目级，后者工作线内部）。
> 时间倒序。

---

## 2026-05-15 09:00 | agent:owner | 模板示范项目落地

PWSI 模板包含的示范项目正式落地。本项目所有内容（worklines / artifacts / topics / log 条目）均为虚构占位，目的：

- 演示 PWSI 三层 + 一流 + 一索引如何组织
- 演示跨层 frontmatter 引用（workline ↔ artifact ↔ topic）
- 让 `tools/render_tracker.py` / `tools/health_check.py` / `tools/query.py` 等脚本有真实可处理的数据，便于用户第一次跑通

下一步：用户拷贝本目录改名、改 frontmatter `project` 字段、注册到 `shared/project-registry.json`，即可起手第一个真实项目。

---

## 2026-05-10 14:30 | agent:owner | 范式选型：采用 PWSI 而非 Confluence 中央 wiki

经过对几个方案的比较（中央 wiki / 项目散点 README / 任务管理工具的 wiki 模块），决定采用 PWSI：

- **真相源在 markdown**：避免厂商锁定，git diff 即审计
- **写入期编译**：知识在创作过程中沉淀回写 artifacts/topics，不靠运行时拼接
- **AI agent 友好**：所有结构都是 plain text + frontmatter，agent 不需要专门 connector

未采纳的方案与原因记录在 AGENTS.md「关键拒绝」段。

---
