# example-project — 项目本地约定

> **父契约桥接**（★ 这一段是**强制**的，`tools/health_check.py` 会检查它存在）
>
> 本文件只补充**本项目**的本地约定。动手前必须先读顶层 [`../AGENTS.md`](../AGENTS.md) 的三段：
> 「**多 Agent 协作纪律**」「**行为红线**」「**反复发生的教训**」。
>
> **为什么要有这一段**：多数 CLI agent 从 cwd 的 git root 向上就停，**不会跨 git root 加载上层
> AGENTS.md**。如果本项目是嵌套的独立 git 仓，agent 在这里启动时**只读得到这一份文件**——
> 顶层契约对它完全不存在。这段桥接是它知道「上面还有一份契约必须先读」的唯一途径。
>
> 本地 CLI 若不会自动加载上层文件，请**手动 Read** `../AGENTS.md`。
> **读不到就停手**，按顶层 §7 输出 `capability_decline`，不得静默继续。
>
> 本文件**不删不改不替换**顶层那三段（顶层红线 11）——只补充，不覆盖。

---

## 本项目是什么

示范项目，用来演示 PWSI 三层结构 + 多 agent 协作协议。**不承载真实业务**——
把它 copy 成你自己的项目目录后，本文件也一并改写。

## 本地目录约定

| 目录 | 用途 | 备注 |
|------|------|------|
| `worklines/` | 过程层（含 `_archived/`） | 真相源 |
| `artifacts/` | 产出层 | 真相源 |
| `topics/` | 知识层 | 真相源，实战驱动创建 |
| `docs/` | 交付文档本体 | `artifact.location` 常指向这里 |
| `code-notes/` | 代码笔记 / 工作流导出 / SQL 片段 | 可读笔记，不是源码仓 |
| `deploy/` | 部署中心（envs / compose / runbooks / postmortems） | 顶层红线 6：部署产出**当天**落这里 |
| `ops/` | 运维（secrets / dump） | 大部分 `.gitignored` |
| `tools/` | 顶层 `tools/` 的副本（multi-repo 模式） | 由 `sync_tools.sh` 单向同步，**不要在这里改** |

## 本地红线（示例，替换成你自己的）

1. **`tools/` 是同步来的副本，不在本目录修改。** 要改脚本改顶层的，再跑 `bash ../tools/sync_tools.sh`。
   在这里改会被下次同步无声覆盖。
2. **`ops/` 下的任何内容不进 git**，即使看起来无害。
3. **`deploy/` 里的生产配置改动，当天反向落账**（顶层红线 6）。

## 本地 slug 命名

工作线 slug 用 `workline-<name>`，产出 slug 用 `artifact-<name>`，主题用 `topic-<name>`。
（真实项目里更推荐直接用业务名，例如 `text2sql` / `kb-pipeline`——
模板用前缀是为了在示例里一眼看出层级。）

## 与顶层的分工

- 跨项目共用组件 → 顶层 `shared/shared-components.md`
- 本项目专属的外部路径 / 端口 / 环境 → 本项目 `deploy/` 与 `.skill/work-tracking/references/proj-example-project.md`
- 协作纪律 / 红线 / 教训 → **只在顶层**，本文件不复述（红线 11）
