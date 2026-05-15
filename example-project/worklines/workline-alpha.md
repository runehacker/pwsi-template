---
slug: workline-alpha
display: 工作线 Alpha（核心系统 v1）
project: example-project
status: active
priority: P0
phase: 规范评审完成 → 原型开发中
started: 2026-04-10
updated: 2026-05-15
deps_on: []
deps_blocks: [workline-beta]
related_artifacts: [artifact-spec-v1, artifact-prototype]
related_topics: [topic-patterns-foo]
---

## 当前状态

核心系统 v1 的规范文档（artifact-spec-v1）已通过内部评审，正在开发原型（artifact-prototype）。原型预计本周完成第一个跑通的 end-to-end demo，下周进入对内试用阶段。

依赖路径上，workline-beta（前端整合）等待本工作线交付稳定 API 后启动。

## 下一步

- [ ] 完成原型的 API 层（含 3 个核心 endpoint）— 本周内
- [ ] 写第一份 e2e 测试用例集（覆盖快乐路径 + 2 个边界情况）
- [ ] 对内 demo 演示，收集反馈
- [ ] 启动 workline-beta（解除其阻塞）

## 阻塞项

- 🟢 解除于 2026-04-25：规范文档评审完成

## 关键里程碑

| 里程碑 | 目标日期 | 状态 |
|--------|---------|------|
| 规范文档 v1 评审通过 | 2026-04-25 | ✅ 完成 |
| 原型 end-to-end demo | 2026-05-20 | ⏳ 进行中 |
| 对内试用启动 | 2026-05-31 | 🔲 未启动 |

## 变更日志（倒序，只追加）

### 2026-05-15 09:30 | agent:owner | 原型 API 层骨架搭好

完成 3 个核心 endpoint 的骨架（GET /items / POST /items / GET /items/:id），路由层与 Service 层分离。下一步补 e2e 测试用例。

### 2026-04-25 16:00 | agent:owner | 规范文档 v1 评审通过

内部评审会议（参与人 A / B / C）通过规范文档 v1。两项修改意见已落实到 artifact-spec-v1：① 鉴权使用 OAuth2 而非自研 token；② 错误码统一用 RFC 7807 problem+json。

### 2026-04-10 10:00 | agent:owner | 工作线启动

启动核心系统 v1 工作线。范围：基础数据模型 + REST API + 内部管理面（不含外部 UI，UI 由 workline-beta 负责）。
