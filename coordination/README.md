# coordination/

> 多 agent 协作元层。**仅顶层 `project-meta` 仓持有**；不进周报、不被 tracker 索引。

## 文件清单

| 文件 / 目录 | 用途 | 改写性 |
|------------|------|------|
| `active.md` | 当前在跑 agent 登记表 | 可重写 |
| `audit.log` | 全部 agent 入场 / 离场 / 写操作流水 | 只追加 |
| `conflicts.md` | 真相源对真相源冲突，由 owner 裁决 | 只追加 |
| `handoff/YYYYMMDD-HHmm-<from>-to-<to>[-inquire].md` | agent 间留言（含 inquire 协商类） | 创建后保留 |
| `dialogues/YYYYMMDD-HHmm-<from>-to-<to>.md` | 同步调用的对话留档 | 创建后保留 |

完整规则见根目录 [AGENTS.md](../AGENTS.md) 「多 Agent 协作纪律」段。

## 入场流程速查（动手类 agent）

1. 跑 `git status` 看仓库状态
2. 读 `active.md` 看是否有 agent 在跑（冲突文件？时间戳过期？）
3. 扫 `handoff/` 找点名给自己的 `*-to-<self>-*.md`
4. 在 `active.md` 「当前在跑」段追加自己的登记 YAML 块
5. 追加 `audit.log` 一条 `enter` 条目

## 离场流程速查

1. 完成或回滚未完写操作
2. 回填 `target_range_actual`（以 `git diff --stat` 为准）
3. 从 `active.md` 撤登记
4. 当 intent 中 `next_agent` 非空时 → **强制写 `handoff/`**
5. 追加 `audit.log` 一条 `exit` 条目

## 自动化校验

- `tools/health_check.py` 的 `check_coordination()` 函数扫 5 类问题：僵尸登记 / 持锁 > 60 分钟 / 真相源冲突未决 / commit-audit 对账 / 待补录未消化
- `tools/git-hooks/pre-push` 拦截：`active.md` 未撤登记 / `conflicts.md` 有未关闭冲突
- 应急绕过：`--no-verify`（不建议常态化）
