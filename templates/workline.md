---
slug: workline-foo
display: 工作线 Foo 显示名
project: example-project
status: active           # active | paused | blocked | done | archived
priority: P0             # P0 | P1 | P2 | P3
phase: 当前阶段 → 下一阶段
started: 2026-05-15
updated: 2026-05-15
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

### YYYY-MM-DD HH:mm | agent:owner | <一句话摘要>

正文（业务语言，不是 git diff）。说明做了什么、为什么、对后续工作有什么影响。
