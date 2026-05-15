---
slug: artifact-spec-v1
type: spec
title: 核心系统 v1 规范文档
project: example-project
location: docs/spec-v1.md
created: 2026-04-25
updated: 2026-04-25
status: final
related_worklines: [workline-alpha]
related_artifacts: [artifact-prototype]
tags: [spec, core-system, v1]
---

## 摘要

核心系统 v1 的规范文档。涵盖数据模型、REST API 契约、鉴权方案、错误码规范。经内部评审通过（2026-04-25），落实两项修改意见：① 鉴权改为 OAuth2；② 错误码统一用 RFC 7807 problem+json。

## 关键内容（可被二次创作直接引用）

- **数据模型**：3 个核心实体（Item / User / Workspace），关系采用规范化设计，避免冗余
- **API 设计原则**：RESTful + JSON，所有 endpoint 必须支持分页 + 过滤 + 排序
- **鉴权**：OAuth2 Authorization Code Flow + JWT 短期 token + Refresh token 长期续期
- **错误码规范**：RFC 7807 problem+json，所有 4xx/5xx 必须返回结构化错误体
- **版本策略**：URL 路径版本化（/v1/items），废弃 API 至少保留两个 major 版本

## 关联

- 来源工作线：[workline-alpha](../worklines/workline-alpha.md)
- 下游产出：[artifact-prototype](artifact-prototype.md)（基于本规范实现）
- 被知识沉淀引用：[topic-patterns-foo](../topics/topic-patterns-foo.md) §1（API 设计模式）
