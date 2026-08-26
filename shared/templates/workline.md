---
slug: workline-foo
display: 工作线 Foo 显示名
project: example-project
status: active           # active | paused | blocked | done | archived
priority: P0             # P0 | P1 | P2 | P3
phase: 当前阶段 → 下一阶段
started: 2026-05-15
updated: 2026-05-15
# next_review: 2026-06-15  # 可选，仅 paused / blocked 时用：复核提醒日。
                           # health_check.py 运营检查组到期 WARN；复核后三选一——
                           # 重启 / 转 archived / 继续挂起（推后此日期消音）。
                           # 不设则回退默认阈值：blocked > 14 天、paused > 30 天（按 updated 计）
deps_on: []              # 依赖的其他 workline slug
deps_blocks: []          # 阻塞下游的 workline slug
related_artifacts: []
related_topics: []
---

## 当前状态

（一段话，3-5 行，说明这条工作线现在在哪、做完了什么、未来要去哪。）

## 下一步

- [ ] 待办 1
- [ ] 待办 2

## 阻塞项

- 🔴 阻塞于 YYYY-MM-DD：<阻塞原因>
- 🟢 解除于 YYYY-MM-DD：<已解除的旧阻塞>

## 关键里程碑

| 里程碑 | 日期 | 状态 |
|--------|------|------|
| <里程碑名> | YYYY-MM-DD | 🔲 未启动 / ⏳ 进行中 / ✅ 完成 |

## 变更日志（倒序，只追加）

<!--
红线 8：本段是「只追加层」，禁止改写历史条目。需要订正请追加新条目说明。
标题格式：### YYYY-MM-DD HH:mm | agent:claude|codex|owner | 摘要
  —— agent 归因是**强制**的，pre-commit hook 会扫新增日期条目标题，缺归因直接阻止 commit（AGENTS.md §9.1）。
  —— 名单改动须走 AGENTS.md §9 的 12 类扩面清单，并跑 tools/tests/test_agent_identity.py。
正文用业务语言，不是 git diff。
-->

### YYYY-MM-DD HH:mm | agent:claude | <一句话摘要>

正文（业务语言，不是 git diff）。说明做了什么、为什么、对后续工作有什么影响。
