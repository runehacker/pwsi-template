---
slug: cross-project-pattern-foo
type: topic
title: 跨项目可复用主题示例
project: shared
status: living
sourced_from: []
used_by: []
last_synthesized: 2026-05-15
---

> **这是 shared/topics/ 的演示文件**。
>
> 与 `<project>/topics/` 不同，本目录的 topic 是**跨多个项目复用**的——例如在两个不同项目里都出现同样的设计模式 / 同样的踩坑 / 同样的方法论时，可以从各项目 topic 上提一层放这里。
>
> 真实使用时把本文件改名为你的实际跨项目主题，或者删掉这份示例，按需新建。

## 主张 1：异步触发的写操作必须有可观测的回执

**主张**：任何"提交后异步处理"的链路（队列消费 / webhook 重投 / cron 补偿等），写入侧必须能拿到至少 `accepted` / `processing` / `done` 三个可观测状态，不能"提交完就忘"。

**证据**（跨多个项目印证）：
- project-a 的 `artifact-async-pipeline-v2`：消息丢失没有写入侧回执，造成 3 小时排查
- project-b 的 `artifact-webhook-retry`：重投状态丢失，下游误以为已成功

**适用场景**：API 设计文档 / 架构评审 / 系统集成方案 / 故障复盘

## 主张 2：跨项目复用知识的"提级"判断

**主张**：单个项目的 topic 升级到 shared/topics/ 的判据——至少 2 个项目都印证 + 主张本身不绑特定业务概念。如果只是"某个数据库用法被复用"，留在原项目 topic 即可；要升级到 shared 必须是"无业务依赖的方法论 / 模式 / 失败模式"。

**证据**：本模板自己——`example-project/topics/topic-patterns-foo.md` 当前只在 example-project 用，未升级；如果未来 my-app 也踩同样的坑，再考虑升级到 shared/topics/。

**适用场景**：知识沉淀流程培训 / 团队规范

---

## 怎么用 shared/topics/

1. **不预先建空**——只有当你确认某个主题真的跨项目复用时才创建文件
2. **frontmatter `project: shared`** 区别于单项目 topic
3. **正文用"主张-证据-适用场景"三段式**（与单项目 topic 一致）
4. **证据段必须列出至少 2 个项目的来源 artifact**——这是"为什么放 shared 而非单项目"的硬约束

```yaml
sourced_from:
  - project-a/artifact-foo    # 完整路径，跨项目
  - project-b/artifact-bar
```

注：当前 `tools/query.py` FTS5 索引只扫各项目目录下的 topics/，**不扫 shared/topics/**。如果你想让 shared topics 也被检索，在 query.py `collect_all_markdown()` 里加 `ROOT/shared/topics/` 扫描——这是个 1 行改动。
