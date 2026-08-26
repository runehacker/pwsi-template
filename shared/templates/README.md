# shared/templates/ — PWSI 模板真相源

> 本目录是**所有合规 agent 共用的 PWSI 文件模板真相源**。
> AGENTS.md 只保留指针，不内嵌模板全文——这是 progressive disclosure 设计（见 AGENTS.md「分层导航」）。
> 任何 agent 新建 workline / artifact / topic / handoff / inquire 时，**copy 对应文件**作为起点，不要从空文件起。

> **v0.2.0 起本目录从 `templates/` 移到 `shared/templates/`**，与元资源同层。旧路径的引用请一并更新。

## 模板清单

| 模板 | 拷到哪 | 触发时机 |
|------|--------|---------|
| [workline.md](workline.md) | `<project>/worklines/<slug>.md` | 启动一条新工作线 |
| [artifact.md](artifact.md) | `<project>/artifacts/<slug>.md` | 归档一份新产出 |
| [topic.md](topic.md) | `<project>/topics/<slug>.md` 或 `shared/topics/<slug>.md` | 沉淀跨产出的可复用主题（实战驱动，**不预先建空**） |
| [tracker.md](tracker.md) | `<project>/tracker.md` | 新建项目 |
| [log.md](log.md) | `<project>/log.md` | 新建项目 |
| [handoff.md](handoff.md) | `coordination/handoff/YYYYMMDD-HHmm-<from>-to-<to>.md` | 离场前点名下一个 agent（AGENTS.md §6） |
| [inquire.md](inquire.md) | `coordination/handoff/YYYYMMDD-HHmm-<from>-to-<to>-inquire.md` | 想动对方锁着的文件时协商（AGENTS.md §4） |
| [skill.md](skill.md) | `.skill/<name>/SKILL.md` | 新建 agent skill（可选） |

## 使用纪律

- **不要修改 frontmatter 字段名** —— 这些字段被 `tools/render_tracker.py` / `tools/query.py` /
  `tools/generate_weekly_report.py` / `tools/health_check.py` 四份解析器直接 grep。
- **`status` / `type` / `priority` 枚举值固定** —— 见各模板顶部注释。
- **占位文本（`<slug>` / `YYYY-MM-DD HH:mm` / `workline-foo`）必须替换**，提交前 grep 自检。
- **YAML 行内注释可用**（`status: active   # 说明`）—— 四份解析器自 v0.2.0 起统一剥 `\s+#\s` 后缀。
- **agent 归因枚举固定为 `claude | codex | owner`**（模板默认名单，见 AGENTS.md §9）。
  handoff / inquire 的 `from`·`to` 字段与 workline 变更日志条目标题都用这一份名单；
  改名单要走 §9 的 12 类扩面清单，改完跑 `python3 tools/tests/test_agent_identity.py` 验收。

## 新建工作线（最常用）

```bash
cp shared/templates/workline.md my-project/worklines/my-slug.md
# 改 frontmatter 的 slug / display / project / status / started / updated，写「当前状态」段
python3 tools/render_tracker.py       # 让 tracker 表包含新工作线
```

## 新建产出

通常在交付完一份产出（PDF / 代码仓 / 工作流导出 / 数据集）之后：

```bash
cp shared/templates/artifact.md my-project/artifacts/my-output.md
# 关键字段：type / location / related_worklines
```

**反向回填 `related_artifacts` 是建议、不是强制**：`query.py --workline <slug>` 自 v0.2.0 起
读侧双向合并（worklines 正向边 + artifacts 侧 `related_worklines` 反向边一并输出），
漏填不影响检索。仍建议填的唯一理由是——人**直接打开** workline 文件时能看全关联产出。
单向边不是错误，`health_check.py` 不告警。

## 新建主题（按需）

**不要预先建空 topic**。只有当一个可复用知识点跨多份 artifact 出现、又被二次创作引用时，
才从 artifacts 析出沉淀。

## 时间戳约定

默认按 UTC+8。不在东八区的话二选一：

1. 改 `tools/health_check.py` / `tools/generate_weekly_report.py` 里的 `TZ_BJ = timezone(timedelta(hours=8))`
2. 手动写本地时间，把约定写进自己的 AGENTS.md 顶部

阻塞 / 解除标志：`🔴 阻塞于 YYYY-MM-DD：<原因>` / `🟢 解除于 YYYY-MM-DD：<解除条件>`

## 模板演进时要同步改哪些地方

1. 本目录对应模板文件
2. `tools/render_tracker.py` / `tools/query.py` / `tools/generate_weekly_report.py` / `tools/health_check.py` 的解析代码
3. 任何已使用旧 schema 的现存文件（按需迁移）
4. `CHANGELOG.md` 记一条

字段级变更进 `coordination/audit.log` 留痕；破坏性变更同时进 `CHANGELOG.md`。
