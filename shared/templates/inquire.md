<!--
PWSI inquire 协商 handoff 模板 — 真相源
路径：coordination/handoff/YYYYMMDD-HHmm-<from>-to-<to>-inquire.md
使用：想动对方 active.md 里锁着的可重写真相源 / 代码文件，又不想 fail-stop（AGENTS.md §4）
枚举值：
  from / to: claude | codex | owner
  type: inquire（固定）
回复机制：对方扫到本 inquire 后必须在 active.md 自己的 replies 字段追加回复，
         并追加 audit.log handoff_acked 条目。**不得口头回复后继续写**（§4.4）。
-->
---
from: codex
to: claude
type: inquire
created: 2026-MM-DD HH:mm
session_id: <originating session id>
related_files:
  - path/to/file/conflict
---

## 询问

- **想动**：path/to/file 第 N-M 行（具体段落）
- **不想动**：path/to/file 的其他段，由你继续持有
- **能否并行**：我和你的改动是否会冲突？基于以下判断（自填）：
  - 改动重叠风险：[低 / 中 / 高]
  - 预计 commit 时间：MM-DD HH:mm
  - 替代方案：如不能并行，我可改先做 X 再回来 / 等到 HH:mm 释放
- **回复期望**：[只需 ack 即可继续 / 必须先回复才能并行 / 任何冲突点请直接 @ 我]
