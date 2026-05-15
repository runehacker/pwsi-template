---
slug: topic-patterns-foo
type: topic
title: 核心系统设计可复用模式（示范）
project: example-project
status: living
sourced_from: [artifact-spec-v1, artifact-research-report]
used_by: []
last_synthesized: 2026-05-15
---

> 这是一个示范主题，演示如何把跨多份 artifact 的可复用知识沉淀到 topic。
> 当你写论文 / 专利 / 报告时，先 grep topics → 拿到主张 + 证据来源，避免每次从原始 artifact 重新提炼。

## 主张 1：API 层与展示层解耦

**主张**：核心系统的 API 层应与具体的展示层（Web UI / Mobile / CLI）完全解耦，所有 endpoint 接受/返回 JSON，不内嵌任何渲染逻辑。

**证据**：
- [artifact-spec-v1](../artifacts/artifact-spec-v1.md) §"API 设计原则"
- [artifact-research-report](../artifacts/artifact-research-report.md) §"3 条工程化建议" 第 2 条

**适用场景**：论文（系统架构章节）/ 工程文档 / 培训材料

## 主张 2：错误处理走统一序列化器

**主张**：所有 4xx/5xx 错误必须走统一的 problem+json 序列化器（参考 RFC 7807），避免散落的临时错误格式。

**证据**：
- [artifact-spec-v1](../artifacts/artifact-spec-v1.md) §"错误码规范"

**适用场景**：技术规范 / 代码评审 checklist / 培训材料

## 主张 3：阻塞期不浪费

**主张**：当工作线被外部条件阻塞时（资源 / 合同 / 权限等），可在阻塞期做不依赖外部条件的预研（文档调研 / 选型评估 / 设计原型），平均可为后续节省 1-2 周时间。

**证据**：
- [workline-gamma](../worklines/workline-gamma.md) 2026-05-10 复盘条目
- [artifact-research-report](../artifacts/artifact-research-report.md)

**适用场景**：项目管理 / 团队培训 / 自我反思
