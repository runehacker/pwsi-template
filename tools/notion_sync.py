#!/usr/bin/env python3
"""
外部系统同步脚本（占位）。

PWSI 真相源在本地 markdown；外部系统（Notion / Linear / Jira / Trello 等）是派生层。
本占位脚本演示同步的入口位置，具体实现按需对接对应平台的 MCP / API。

建议实现路径：
- 读 shared/external-sync-map.md 获取 slug → 外部 ID 映射
- 把 worklines/*.md frontmatter 的 status/phase/updated 同步到外部系统的工作线 DB
- 把 worklines 的"下一步"段（标记为 milestone-derived 的）同步到外部任务 DB
- 同步失败标注 ⚠️ 不阻塞本地

推荐做法是通过 agent 的 MCP 工具手动调用（Claude Code 自带 Notion / Linear / Asana MCP 等），
而不是写脚本去 API，理由：① OAuth 凭据管理简单 ② agent 在执行时可现场判断映射歧义。
"""

import sys

print("⚠️  notion_sync.py 是占位脚本。建议通过 agent 的 MCP 工具手动同步外部系统。")
sys.exit(0)
