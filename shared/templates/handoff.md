<!--
PWSI 离场 handoff 模板 — 真相源
路径：coordination/handoff/YYYYMMDD-HHmm-<from>-to-<to>.md
使用：离场前点名下一个 agent；active.md 的 next_agent 字段非空时强制创建（AGENTS.md §6）
枚举值：
  from / to: claude | codex | owner | any（to=any 表示「谁先看到谁接」）
             ↑ 名单是模板默认值；增删 agent 须按 AGENTS.md §9「12 类扩面清单」逐处改全
  type: handoff（本模板） | inquire（用 inquire.md 模板）
敏感信息纪律：
  生产 IP / 端口 / 拓扑 / 连接串一律落各项目 deploy/ 对应文件（envs/ runbooks/），
  handoff 正文只留指针引用——coordination 层会进 git 远端，泄漏面大于 deploy/。
-->
---
from: claude
to: codex
type: handoff
created: 2026-MM-DD HH:mm                       # 本地时区，精确到分钟
session_id: <originating session id>
related_files:
  - path/to/file1
  - path/to/file2
---

## 做了什么

3-5 句话总结本会话推进了什么。**业务语言**，不是 git diff。

## 没做完什么

- [ ] 具体未完成项 1（含原因）
- [ ] 具体未完成项 2

## 接手注意

- 关键文件锁状态：哪些已释放、哪些 next_agent 接手后需要继续锁
- 已知坑：本会话中踩过的环境 / 权限 / 接口问题
- 验证步骤：next_agent 接手时应先跑哪些命令确认状态对得上
- 触发条件：本 handoff 是否依赖某个外部事件（部署窗口、owner 显式批准）才能动手

<!--
本文件创建后**保留作为历史**，不删不改（AGENTS.md §8）。
接手 agent 读后追加 audit.log handoff_acked 条目即可。
消化后由动手 agent `git mv` 到 handoff/_archived/（判据见 AGENTS.md §1）。
-->
