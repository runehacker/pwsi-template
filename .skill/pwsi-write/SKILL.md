---
name: pwsi-write
description: PWSI 写入侧操作教学——新建/更新 worklines / artifacts / topics、产出归档、二次创作 query 模式、日常追踪、健康检查与派生视图同步。当对话涉及「新建工作线 / 归档产出 / 沉淀主题 / 基于已有产出写论文专利报告 / 处理工作线变更日志 / 维护 PWSI 三层一致性」等具体写操作时触发。本 skill 是 AGENTS.md 原「日常工作流 A-F」与「文件模板」两段的下移版本，目的是把只在写入时需要的教学移出 AGENTS.md，避免每次会话都加载。触发关键词：工作线 / workline / artifact / topic / log.md / 沉淀 / 归档 / 变更日志 / 二次创作 / 写论文 / 写专利 / 三向一致 / health_check / query.py / 查询优先。
---

# PWSI Write — 写入侧操作教学

> 本 skill **不重复** AGENTS.md 的协作纪律 / 红线 / 教训——那些是任何 agent 任何时候都必须先读到的契约。
> 本 skill 只展开「实际写工作线 / 产出 / 主题时怎么写」。

## 真相源在哪

**模板**：[shared/templates/](../../shared/templates/)，8 份（workline / artifact / topic / tracker / log / handoff / inquire / skill）。

**写之前 copy 模板**，不要从空文件起。

## 查询优先（先索引后 grep）

PWSI 的索引是**写入期就编译好的派生视图**——查询比扫描省 token、少 tool call
（核心原则 2 的执行面）。**任何检索任务先走索引，命中不足再 grep。**

**PWSI 文档检索** → `tools/query.py`（在仓库根跑）：

```bash
python3 tools/query.py "关键词"                       # 全文检索（位置参数，无 --keyword 旗标）
python3 tools/query.py --workline <slug>              # 取某工作线上下文（定位器）
python3 tools/query.py --workline <slug> --full       # 加「当前状态」「下一步」+ 各 artifact 摘要
python3 tools/query.py --artifact <slug>              # 取某产出元卡 + 「被引用」入边
python3 tools/query.py --ready                        # 依赖已就绪、可立即开工的工作线
python3 tools/query.py --status active --project my-app
python3 tools/query.py --stats                        # 索引统计
```

索引由 `tools/.index.db`（SQLite FTS5 trigram）承载，是**派生视图、可随时删库重建**：

- markdown mtime 变化 → 自动原子重建（tmp + `os.replace`）
- 文件**集合**变化（新增 / 删除 / 改名）也判过期——只看 mtime 的话，
  删掉的文档会永久留在索引里被检索到
- `pre-commit` hook 每次 commit 顺手刷一次（写入期编译）；
  否则长期无人查询时索引会静默陈旧，query-first 就失效了
- 中文查询 < 3 字时 trigram 无效，自动回退 LIKE

**代码仓检索** → 如果你的项目有嵌套代码子仓，用代码图谱类 MCP（codegraph 等）
做符号 / 调用关系 / 改动影响分析，命中不足再 grep/read。它专攻 markdown 做不到的
**代码结构**；PWSI 文档仍走 query.py。代码图谱的本地索引目录建议进
`.git/info/exclude`（本地忽略，不污染 tracked `.gitignore`）。

## 日常工作流（六段）

### A. 日常追踪（更新工作线）

做完一段产出 → 更新 `<project>/worklines/<slug>.md`：

1. frontmatter `status` / `phase` / `updated` 按需改写（**可重写层**）
2. 「当前状态」/「下一步」/「阻塞项」段按需重写（**可重写层**）
3. 「变更日志」段**追加**新条目（**只追加层**，红线 8）：
   - 标题：`### YYYY-MM-DD HH:mm | agent:claude|codex|owner | 一句话摘要`
   - 正文用业务语言，**不是 git diff**
4. 必要时追加项目 `log.md`（**仅当事件跨多条工作线时**）
5. 关键里程碑状态变化 → 同步「关键里程碑」表（已完成的不可改写历史）

> 高频进展更新有专门的细化版：[.skill/workline-update/](../workline-update/SKILL.md)。

### B. 产出归档（artifact）

完成一份产出（报告 / 代码 / 工作流 / 论文 / 媒体 / 系统）→ 建 `<project>/artifacts/<slug>.md` 元卡：

1. `cp shared/templates/artifact.md <project>/artifacts/<slug>.md`
2. frontmatter 必填：`slug` / `type` / `title` / `project` / `location` / `created` / `status` / `related_worklines`
3. **「关键内容（可被二次创作直接引用）」段是元卡的核心价值** ——
   二次创作时只读本段即可，不必反复读 `location` 指向的全文
4. 反向回填 `related_artifacts`（**建议，非强制**）：在相关 `worklines/<slug>.md` 的
   frontmatter `related_artifacts` 追加本 slug
   - **为什么降级为建议**：`query.py` 读侧双向合并——`--workline <slug>` 会把
     artifacts 侧 `related_worklines` 声明的反向边一并列出，漏填**不影响检索**。
     一条没有任何 lint 兜底、实际执行率也上不去的纪律，不如如实降级。
   - **仍建议填的唯一理由**：人**直接打开** workline 文件时能看全关联产出。
   - 单向边**不是错误**，`health_check.py` 不告警——有时正是有意立场
     （例如某份规格早于这条工作线存在）。

> `location` 是**软引用**：可能指向嵌套 git 子仓、被 gitignore 的大文件、甚至外部路径。
> `health_check.py` 对断链只报 WARN 不报 ERROR。

### C. 二次创作 query 模式（核心）

「基于 X 写论文 / 专利 / 报告 Y」这类请求的标准流程：

1. 读 `<project>/tracker.md` → 找相关工作线 slug
2. 读 `<project>/worklines/<slug>.md` 取全貌
3. `python3 tools/query.py --workline <slug> --full` → 关联 artifacts
   （正反向边合并输出，反向独有项标「（反向声明）」）
4. 读 `<project>/topics/*.md` 中 frontmatter `sourced_from` 与上述 artifacts 有交集的主题
5. **按需**读 artifact `location` 指向的本体文件（不默认全读，元卡「关键内容」段往往够用）
6. 合成草稿
7. **沉淀回写**（这一步最容易被跳过，跳过就等于这次创作的知识没进系统）：
   - 新产出 → 新 `artifacts/<slug>.md` 元卡
   - 过程中提炼出的可复用概念 → 新 `topics/<slug>.md`（实战驱动，**禁止预先建空**）
   - 既有 topic 追加 `used_by`
   - 跨工作线的话，`log.md` 记一条创作动作

#### 大颗粒二次创作：先派 explore subagent 摸结构

当请求**跨多个工作线 / 跨项目**（写完整论文、写专利、写月报），主 agent 直接读
N 份 worklines + M 份 artifacts 会把上下文塞满。做法：

先派一个只读 subagent 返回**结构化引用清单**：

```json
{
  "workline_slugs": ["workline-alpha", "workline-beta"],
  "artifacts": [
    { "slug": "artifact-spec-v1", "location": "docs/spec-v1.md", "key_points": ["..."] }
  ],
  "topics": ["topic-patterns-foo"]
}
```

主 agent 拿这份清单做合成，本体文件不占主上下文。这是 explore/edit 分离模式，
对 PWSI 二次创作场景（「先摸再写」）特别契合。

### D. 健康检查

```bash
python3 tools/health_check.py               # 结构 + 运营两组
python3 tools/health_check.py --structural  # 只跑结构组（CI / pre-commit 用）
python3 tools/health_check.py my-app        # 只查指定项目
```

**结构组**（5 类）：

1. **一致性**：worklines frontmatter ↔ tracker 索引
2. **时效性**：> 30 天未更新且非 done 的工作线
3. **孤儿**：artifact 引用的 slug 不存在 / worklines 没在 tracker 列出
4. **矛盾**：同一 slug 状态在多处不一致
5. **断引用**：artifact `location` 指向的文件不存在（WARN）

**运营组**（0 结构 WARN ≠ 管理健康，所以单独分节）：

- 正式周报新鲜度（**不被 drafts 遮蔽**——有草稿不等于有周报）
- drafts 堆积
- paused / blocked 工作线复核到期（看 frontmatter 可选字段 `next_review`）
- 派生看板数据新鲜度（若有）

处置分级（AGENTS.md §11）：

- **派生视图**不一致 → 直接重生成，进 `audit.log` 一条 `discrepancy`
- **真相源对真相源**不一致 → 进 `coordination/conflicts.md` 由 owner 裁决

### E. 派生视图同步

worklines / log 改动后，派生视图由 `pre-commit` hook 自动重渲并 stage 进本次 commit：

| 派生视图 | 由谁渲 | 触发 |
|---------|-------|------|
| `<project>/tracker.md` | `render_tracker.py` | pre-commit |
| `tools/.index.db` | `query.py --stats` | pre-commit（best-effort） |
| 看板 JSON（若有 `dashboard/`） | 你自己的 render 脚本 | pre-commit |
| `weekly-reports/` 草稿 | `generate_weekly_report.py` | 手动 / 定时器 |

**纪律**：唯一真相源在 git（worklines frontmatter）；派生视图自动重生，**不手编**。

### F. 时间规范

- 本地时区（模板默认 UTC+8），精确到分钟
- 阻塞标 `🔴 阻塞于 YYYY-MM-DD`，解除标 `🟢 解除于 YYYY-MM-DD`（**保留旧行不删**）
- 工作线 frontmatter `started` / `updated` 用 `YYYY-MM-DD`
- 变更日志条目标题用 `YYYY-MM-DD HH:mm`

## 红线提示（与 AGENTS.md 一致，此处只给指针）

- **可重写 vs 只追加** → 红线 8。变更日志 / log.md / postmortems / 已完成里程碑 = 只追加
- **不在多处复述状态** → 红线 10。状态只在 worklines frontmatter + 当前状态段写一次
- **不得擅自删除已有内容** → 红线 2

## 与其他 skill 的关系

| skill | 分工 |
|-------|------|
| `work-tracking` | 总入口，识别自然语言 → 项目 / 工作线 slug |
| `workline-update` | 工作线更新的高频细化版（与本 skill §A 重叠，按 work-tracking 调度结果选用） |
| `weekly-report` | 周报生成 |
| `pwsi-review` | 半年度架构自审 |

本 skill 的定位：**写入侧通用教学**——不针对单一工作线 / 单一周期，
而是「PWSI 写入操作怎么写」的常识手册。
