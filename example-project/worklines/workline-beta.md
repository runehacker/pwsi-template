---
slug: workline-beta
display: 工作线 Beta（前端整合）
project: example-project
status: active
priority: P1
phase: 等待 Alpha API 稳定 → UI 框架搭建
started: 2026-05-01
updated: 2026-05-15
deps_on: [workline-alpha]
deps_blocks: []
related_artifacts: [artifact-prototype]
related_topics: []
---

## 当前状态

前端整合工作线，依赖 workline-alpha 的 API 稳定。当前在做 UI 框架预研（选型 + 设计系统对齐），等 alpha 原型 demo 完成后即可启动真正的接口对接。

## 下一步

- [ ] 完成 UI 框架选型（React + Tailwind vs Vue + Element Plus）— 本周
- [ ] 出 3 个核心页面的 Figma 原型（与 alpha 对应的 API 一致）
- [ ] 等 alpha API 稳定后启动接口对接

## 阻塞项

- 🔴 阻塞于 2026-05-01：等待 workline-alpha 原型 API 稳定（预计 2026-05-20 解除）

## 关键里程碑

| 里程碑 | 目标日期 | 状态 |
|--------|---------|------|
| UI 框架选型 | 2026-05-22 | ⏳ 进行中 |
| Figma 原型 | 2026-05-31 | 🔲 未启动 |
| 接口对接 MVP | 2026-06-15 | 🔲 未启动 |

## 变更日志（倒序，只追加）

### 2026-05-15 11:00 | agent:owner | 启动框架预研

启动 UI 框架预研工作，重点对比 React + Tailwind 和 Vue + Element Plus 两套技术栈。预计本周完成选型 RFC。

### 2026-05-01 09:00 | agent:owner | 工作线启动（阻塞中）

工作线注册，但因 alpha API 未稳定，进入阻塞态。利用阻塞期做框架选型与设计原型，不浪费。
