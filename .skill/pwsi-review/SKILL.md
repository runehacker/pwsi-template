---
name: pwsi-review
description: PWSI 架构半年度 / 主模型升级期自审。当 owner 提到「PWSI 自审 / PWSI 审计 / 架构 review / 升级模型后回顾 / agent 协议 review / AGENTS.md 健康检查 / skill 触发率 / 反复教训段清理 / 半年回顾」等关键词时触发；也可由 owner 每 6 个月或主版本升级后手动触发。输出一份 reviews/YYYY-MM-DD-pwsi-review.md 报告，给出删 / 改 / 留三向决策清单交 owner 审阅。
---

# PWSI Self-Review — 半年度自审

> 节奏灵感来自 Anthropic「Large-Codebase Best Practices」的建议：
> 每三到六个月做一次有意义的配置回顾，主模型发布后感觉表现进入平台期时也值得做一次。
>
> 更实际的理由：**约束会单向膨胀。** 每次踩坑都想加一条红线，但没有任何机制去删。
> 不定期清理，AGENTS.md 会长到没人（包括 agent）读得完，届时所有约束一起失效。

## 触发条件（任一命中即跑）

1. **节奏**：上次 review 距今 ≥ 6 个月（看 `reviews/` 目录最新文件日期）
2. **主版本升级**：任何已接入 CLI agent 的主版本号变化
3. **性能瓶颈**：owner 主观感觉 agent 表现退化、约束过严、上下文压力大
4. **结构性变化**：新增 / 砍除项目、大规模协议变更（v4 → v5）后 1 个月内

## 自审清单

### 1. AGENTS.md 行数 / 加载量审计

```bash
find . -name AGENTS.md -not -path './.git/*' | xargs wc -l | sort -n
```

**判据**：

- 顶层 AGENTS.md > 400 行 → 警告，看哪些段值得迁到 `.skill/` 或 `shared/templates/`
  - **模板自带的 AGENTS.md 故意超标**（v0.2.0 是 610 行）：其中约 45 行是 `> **Why**` /
    `> 实战观察` 类教学注释、约 63 行是「推荐项目目录布局」这种一次性 setup 读物、
    还有两处 `（占位）`。**第一次跑本 skill 时，第一条候选删除项就是它们。**
  - 删这些**不违反红线 2**——那条针对的是实质内容，不是模板给的脚手架
- 任一子目录 AGENTS.md > 200 行 → 警告，看本地约定是否塞了不该塞的
- 任一子目录 AGENTS.md 缺「父契约桥接段」→ **ERROR，立即修**

### 2. 子目录 AGENTS.md 桥接段完整性

```bash
python3 tools/health_check.py 2>&1 | grep bridge
```

`health_check.py` 已内置这项检查（扫所有子目录 AGENTS.md 是否引用了顶层的
「多 Agent 协作纪律 / 行为红线 / 反复发生的教训」三段）。任何 MISSING → 立即补齐。

> 为什么这条是 ERROR 级：**Codex 类 CLI 从 cwd 的 git root 向上就停，不会跨 git root
> 加载上层 AGENTS.md**。子仓里启动的 agent 只读得到子仓那份——桥接段是它知道
> 「上面还有一份契约必须先读」的唯一途径。桥接段没了，那个 agent 就在无契约状态下动手。

### 3. Skill 触发率（人工回顾）

跟 owner 一起回顾过去 6 个月，逐个 skill 数触发次数。

**判据**：

- 6 个月内触发 < 2 次 → 候选「归档到 `.skill/_archived/`」
- 触发频繁但**没被自动识别**（每次都要 owner 点名）→ 候选「补 description 关键词」
  —— description 是唯一触发面，八成问题出在这
- 归档 skill 时**同步删掉所有分发表里指向它的行**

### 4. Hook 有效性回顾

```bash
ls -l tools/git-hooks/ .git/hooks/
python3 tools/health_check.py 2>&1 | grep -E 'hook|drift'
```

逐个回顾 pre-commit / commit-msg / pre-push / 会话末 hook：

- 本期真阻断过坏 commit 吗？阻断的是误报还是真问题？
- 误报率 > 60% → 候选「调整启发式」或「下线」
- **6 个月 0 触发 → 先查是不是注册失败，而不是假定真没事**
  （hook 是本地文件、不进 git，换机器就丢；`health_check.py` 有注册存在性检查兜底）

### 5. 红线 / 反复教训段清理

逐条 review 红线与「反复教训」段，每条问 4 个问题：

1. **过期了吗**？（外部环境变化使它不再相关）
2. **现在的模型还需要这条约束吗**？（新模型可能已默认正确，约束反而拖累）
3. **本期触碰过吗**？
4. **触碰时确实有用吗**？（如果触碰了但人最终绕开了，说明红线写得不对）

**判据**：

- 6 个月零触碰 + 不是兜底性质 → 候选「降级到 `.skill/` 教学层」
- 触碰多次但人都绕开 → 候选「重写为可执行性更强的形式」
- 「反复教训」段 > 5 条 → 考虑把最老的归档到 `_archived/lessons-pre-YYYY.md`

### 6. 「关键拒绝」段时效性

- 当时拒绝的工具是否已演化到可用？
- 当时的判断是否仍成立？
- 有没有新的「应拒绝」项要追加？

### 7. 协作纪律实战回顾

- 协商续行（§4 inquire）：6 个月触发几次？
- handoff 平均接手时延：从写 handoff 到 ack 多久？
- `handoff/` 未归档堆积多少？（消化后应 `git mv` 到 `_archived/`）
- 同步调用（§14）：各有向边各几次？不可测 / 未验证的边是否仍清楚标注？
- 待补录块：6 个月有几次需要 backfill？

**某机制完全没用过 → 警告：可能设计过度，或它不在实际工作流的路径上。**

### 8. PWSI 三层一致性

```bash
python3 tools/health_check.py
```

历史告警在收敛还是越积越多？后者说明检查项本身可能不合理（人已经学会无视它了）。

### 9. 自动强制 vs 靠自律的边界复核

列出当前哪些纪律是**机器强制**的、哪些**只靠 agent 自律**：

| 纪律 | 强制方式 |
|------|---------|
| commit 前缀归因 | ✅ commit-msg hook |
| 只追加层条目带 agent 归因 | ✅ pre-commit hook |
| tracker 与 frontmatter 一致 | ✅ pre-commit 自动重渲 |
| secret 不入库 | ✅ pre-commit 模式扫描（语义判断仍靠人） |
| conflicts 未裁决不许 push | ✅ pre-push hook |
| 入场登记 / 离场撤销 | ⚠️ 自律（health_check 只能事后发现僵尸） |
| 协商续行不口头回复 | ⚠️ 纯自律 |
| 「路径 ≠ 记录」 | ⚠️ 纯自律 |
| 三源交叉核对 | ⚠️ 半自律（脚本聚合，判断靠人） |

**自律项在本期被违反过几次？** 违反多的项 → 要么想办法机器化，要么承认它守不住并如实降级。
（「一条没人守也守不住的纪律，不如如实降级」——这是 PWSI 的既有先例，
`related_artifacts` 反向回填就是这么从强制降为建议的。）

## 输出格式

写到 `.skill/pwsi-review/reviews/YYYY-MM-DD-pwsi-review.md`：

```markdown
# PWSI 自审报告 — YYYY-MM-DD

## 触发
节奏 / 升级 / 性能 / 结构性，选一

## 量化数据
- 顶层 AGENTS.md 行数：A → B（Δ）
- 子目录 AGENTS.md 行数表
- 6 个月 audit.log 条目数 / commit 数 + agent 分布
- skill 触发频率表
- 自律项违反次数

## 删 / 改 / 留 决策清单

### 候选删除
- [ ] 红线 X：理由

### 候选改写
- [ ] 红线 W：现写法 → 建议新写法 + 理由

### 候选追加
- [ ] 新红线 / 新教训 / 新 skill：内容 + 触发它的本期事件

## 给 owner 的提问
- 哪条决策需要拍板？
```

写完**等 owner 审阅**，不擅自 commit 改动。owner 标 ✅ 的项才落地，其他存档。

> ⚠️ **协议文档的措辞订正与纪律降级不在 agent 自主处置范围内**（AGENTS.md §5）——
> 契约措辞的改动必须经 owner。本 skill 只提案，不落地。

## 与其他机制的关系

| 机制 | 节奏 | 性质 |
|------|------|------|
| `tools/health_check.py` | 每次 commit | 结构性 / 即时 |
| `tools/session_reflect.py` | 每次会话末 | 微观 / 单会话 |
| **本 skill** | 每 6 个月 | 宏观 / 跨会话累积 |

跑本 skill 前应先确认 `coordination/conflicts.md` 已清空，否则先解 conflicts。

## 历史

| 日期 | 触发原因 | 报告 |
|------|---------|------|
| — | _尚未跑首次 review_ | — |
