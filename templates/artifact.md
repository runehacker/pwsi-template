---
slug: artifact-foo
type: report          # report | code | workflow | spec | dataset | doc | paper | media | system
title: 产出标题
project: example-project
location: docs/path/to/file.pdf   # 软引用：文件实际位置（可能 .gitignored）
external_refs: [https://example.com/...]   # 可选；用 inline list 语法（tools/ 的 parser 不支持多行 list）
created: 2026-05-15
updated: 2026-05-15
status: final          # draft | review | final | living | superseded
related_worklines: [workline-foo]
related_artifacts: []
tags: []
---

## 摘要

（3-5 行）说明这份产出是什么、用途、关键结论。

## 关键内容（可被二次创作直接引用）

- 要点 1：...
- 要点 2：...
- 要点 3：...

## 关联

- 来源工作线：[workline-foo](../worklines/workline-foo.md)
- 关联产出：...
- 后续衍生：...（被论文 / 专利 / 报告引用的话回填这里）
