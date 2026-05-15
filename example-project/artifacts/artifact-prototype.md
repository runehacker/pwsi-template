---
slug: artifact-prototype
type: code
title: 核心系统 v1 原型（API + 内部管理面）
project: example-project
location: src/prototype/
created: 2026-05-15
updated: 2026-05-15
status: living
related_worklines: [workline-alpha, workline-beta]
related_artifacts: [artifact-spec-v1]
tags: [code, prototype, mvp]
---

## 摘要

按 artifact-spec-v1 实现的核心系统 v1 原型。当前状态：API 层骨架已成型（3 个核心 endpoint），内部管理面待开发。预计 2026-05-20 完成 end-to-end demo。

## 关键内容（可被二次创作直接引用）

- **3 个核心 endpoint**：
  - `GET /v1/items` — 列表（支持分页 / 过滤 / 排序）
  - `POST /v1/items` — 创建
  - `GET /v1/items/:id` — 详情
- **路由层 / Service 层 / Repository 层** 三层分离
- **OAuth2 中间件**：所有 endpoint 需要 Bearer token
- **错误处理**：所有 4xx/5xx 走统一 problem+json 序列化器

## 关联

- 来源工作线：[workline-alpha](../worklines/workline-alpha.md)（主）+ [workline-beta](../worklines/workline-beta.md)（前端整合后会消费）
- 来源产出：[artifact-spec-v1](artifact-spec-v1.md)
- 后续衍生：（待原型完成后回填）
