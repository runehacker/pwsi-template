# Active Agent Registry

> 实时登记表，**可重写**。所有动手类 agent 入场后必须登记自己；离场必须撤销自己的登记块。
> 规则详见 `AGENTS.md`「多 Agent 协作纪律」段。

## 当前在跑

（无 agent 在跑）

---

## 登记块模板

每个 agent 入场后追加一个 `- agent: ...` 开头的 YAML 块到「当前在跑」段。离场时整块删除。

```yaml
- agent: claude              # claude | codex | owner
  session_id: <uuid 或 codex session id>
  started: 2026-05-15 09:30  # 按脚本时区，默认 UTC+8，精确到分钟
  last_heartbeat: 2026-05-15 09:30
  cwd: /path/to/project
  intent: "本会话要做什么（业务语言，到文件级；不只是项目名）"
  files_locked: [path/to/file]
  target_range_planned: "path/to/file:L40-L120 approx"  # 代码/配置文件强制；可加 approx 后缀
  target_range_actual: ""                                # 离场前回填，以 git diff --stat 为准
  next_agent: codex                                      # 可选；指向下游 agent
  expected_handoff: "用 computer-use 测加载动画在慢网下表现"  # next_agent 非空时强制
  replies: []                                            # 协商续行的回复落点，每条一行
```

## 协商续行的 `replies` 字段示例

```yaml
  replies:
    - to: codex
      at: 2026-05-15 10:02
      message: "我改 §3，你改 §1 OK，预计 10:30 commit 释放 foo.vue"
```

## 僵尸登记处理

`last_heartbeat` 超过 15 分钟未刷新视为僵尸。下一个入场的 agent 应在 `audit.log` 追加一条 `discrepancy` 条目标 stale，**但不擅自清理对方未完成的业务改动**——那是 git working tree 上的真东西，由 owner 处理。
