---
slug: artifact-postmortem-2026-05
type: postmortem
title: 2026-05 集成中断复盘
project: example-project
location: deploy/runbooks/postmortems/2026-05-10-integration-outage.md
created: 2026-05-10
updated: 2026-05-10
status: final
related_worklines: [workline-beta]
related_artifacts: []
tags: [postmortem, ops, integration]
---

<!--
★ 本卡是模板里**故意留的单向边示范**。

它声明了 related_worklines: [workline-beta]，但 workline-beta 的 frontmatter
**没有**回填 related_artifacts: [artifact-postmortem-2026-05]。

这演示两件事：
  1. 反向回填是「建议非强制」（见 shared/templates/README.md）——
     query.py 读侧双向合并，漏填不影响检索：
       python3 tools/query.py --workline workline-beta   → 本卡会以「（反向声明）」出现
       python3 tools/query.py --artifact artifact-postmortem-2026-05  → 会说明入边缺失
  2. 单向边**不是错误**，health_check.py 不告警——有时正是有意立场：
     这份复盘是运维侧写的，工作线负责人没必要把它列进自己的产出清单。
-->

## 摘要

2026-05-10 上游依赖变更导致集成链路中断 3 小时。根因是对方在无通知的情况下调整了
响应体结构，本侧解析器没有做兼容处理即直接抛错，且重试策略把错误放大成了雪崩。

## 关键内容（可被二次创作直接引用）

- **根因**：上游契约变更无通知 + 本侧解析器强 schema 假设，两者叠加
- **放大因素**：指数退避上限设得过高，失败请求在窗口内堆积
- **止血**：回滚到上一版解析器 + 临时下调重试上限
- **预防 1**：解析器对未知字段宽容（只校验必需字段），已落 workline-beta 下一步
- **预防 2**：与上游约定契约变更知会机制 —— **未落实**，需要跨团队协调（见工作线阻塞项）

## 关联

- 相关工作线：[workline-beta](../worklines/workline-beta.md)（本卡单向指向它，见文件头注释）
- 本体：`deploy/runbooks/postmortems/2026-05-10-integration-outage.md`
