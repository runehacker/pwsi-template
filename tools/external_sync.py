#!/usr/bin/env python3
"""
外部系统同步脚本（占位，**完全可选**）。

PWSI 真相源在本地 markdown + git，**外部同步不是必需的**。
如果你不用 Notion / Linear / Jira / Asana / ClickUp / Trello / Monday 等任何外部工具，
可以**完全忽略这个脚本和 shared/external-sync-map.md.template**——PWSI 自闭环跑得通。

如果你需要把本地状态推到某个外部系统：
- 推荐做法：通过 agent 的 MCP 工具手动调用（Claude Code 自带 Notion / Linear / Asana MCP 等）
- 理由：① OAuth 凭据管理简单 ② agent 在执行时可现场判断映射歧义 ③ 不需要在脚本里硬绑某一家

要写成全自动脚本，建议实现路径：
- 复制本文件按你的目标平台改名（例如 linear_sync.py / jira_sync.py）
- 读 shared/external-sync-map.md 获取 slug → 外部 ID 映射
- 把 worklines/*.md frontmatter 的 status/phase/updated 同步到外部系统的工作线 DB
- 把 worklines 的"下一步"段（标记为 milestone-derived 的）同步到外部任务 DB
- 同步失败标注 ⚠️ 不阻塞本地
"""

import sys

print("⚠️  external_sync.py 是占位脚本，外部同步对 PWSI 完全可选。")
print("    如需同步外部系统，建议通过 agent 的 MCP 工具手动调用，而不是用本脚本。")
sys.exit(0)
