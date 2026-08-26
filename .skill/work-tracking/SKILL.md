---
name: work-tracking
description: PWSI 工作跟踪系统的总入口与调度中枢。当 owner 提到自己的工作项目、工作线、产出物、知识沉淀时自动触发，负责「自然语言 → 项目/工作线 slug」的识别与映射，并把详细操作分发给专门的子 skill。关键词覆盖三类，任一命中即激活：【项目类】把你自己的项目名 / 目录名 / 客户名 / 内部代号全部列在这里（例：example-project / 示范项目 / my-app）。【业务系统类】把你项目里被反复提及的系统 / 模块 / 组件名列在这里（例：数据管道 / 检索服务 / 报表生成）。【架构类】PWSI / worklines / artifacts / topics / log.md / tracker.md / health_check / render_tracker / query / dashboard。本 skill 不直接执行复杂工作流，而是识别意图后调度到专门子 skill：进展更新 → workline-update；周报生成 → weekly-report；写入侧操作与二次创作 → pwsi-write；架构自审 → pwsi-review。即使 owner 没明确提 skill 名，只要对话涉及工程项目工作，都应自动触发。
---

# Work Tracking — 总入口与调度

> ⚠️ **本文件是模板**。`description` 里的三类关键词、下面的「项目清单」段，
> 都必须换成你自己的真实项目 / 系统 / 别名，否则 skill 永远不会被自动触发。
> description 是**唯一的触发面**——它写得有多全，skill 就有多灵。

## owner 是谁

（一句话：身份、专业方向、并行管理哪几类项目。Agent 用这段调整沟通方式与质量门槛。）

示例：
> 张三，全栈工程师，并行管理多个业务系统与 AI 项目。技术功底扎实，会逐行审查产出。

## 系统全景（PWSI 架构）

所有项目在 `~/Project/`（或你的仓库根），按 PWSI 三层组织：

| 层 | 文件 | 性质 |
|----|------|------|
| 过程追踪 | `<project>/worklines/<slug>.md` | 真相源 |
| 产出索引 | `<project>/artifacts/<slug>.md` | 真相源 |
| 知识沉淀 | `<project>/topics/<slug>.md` | 真相源（按需建） |
| 项目级事件流 | `<project>/log.md` | 真相源（只追加） |
| 索引视图 | `<project>/tracker.md` | 派生视图（脚本渲染） |

完整规范见顶层 `AGENTS.md`。

## 项目清单与自然语言 → slug 映射

> 这张表是本 skill 的核心资产。**每新建一条工作线就来加一行**，否则 agent 认不出 owner 的口语说法。

### 项目一：示范项目（example-project）— `~/Project/example-project/`

详细业务上下文见 [references/proj-example-project.md](references/proj-example-project.md)

| slug | owner 可能怎么说 |
|------|----------------|
| `workline-alpha` | 工作线 Alpha / 那个主线 / 第一条 |
| `workline-beta` | 工作线 Beta / 被卡住那个 |
| `workline-gamma` | 工作线 Gamma / 新起的那条 |

**已归档：** `workline-omega`

### 项目二：（照上面格式追加你的第二个项目）

### 跨项目共用资源

- `shared/shared-components.md`（跨项目共用组件与版本）
- `shared/external-resources.md`（外部路径索引）
- `shared/project-registry.json`（项目注册表 —— health / render / query / sync / weekly 五类自动化的统一清单）
- `shared/topics/`（跨项目知识沉淀）

## 触发后必做的判断

### 第一步：识别 slug

扫上面的「自然语言别名」映射表找 slug。

> ⚠️ **路径 ≠ 记录（红线 5）**：owner 提到任何目录 / 文件 / 附件 → **必须先读内容理解工作成果**，
> 不能只登记路径。这是 PWSI 里最容易被偷懒跳过的一步。

模糊处理：

- 多条都可能 → 优先选最近 30 天有变更日志的
- 仍模糊 → 反问 owner「是 X 还是 Y？」
- 先跑 `python3 tools/query.py "<关键词>"`——查询优先于 grep（AGENTS.md「查询优先」段）

### 第二步：识别意图，调度到专门 skill

| owner 在干什么 | 分发到哪 |
|---------------|---------|
| 报告进展（「我做了 X」/「X 跑通了」/「X 修了」） | **workline-update** |
| 生成周报（「生成本周周报」/「上周做了什么」） | **weekly-report** |
| 二次创作（「基于 X 写论文 / 专利 / 报告」） | **pwsi-write §C** |
| 新建 / 归档 / 沉淀（artifact / topic） | **pwsi-write §B / §E** |
| 架构自审（「PWSI review」/ 主模型升级后回顾） | **pwsi-review** |
| 状态查询（「X 现在到哪了」/「今天该做什么」） | 直接 `python3 tools/query.py --workline <slug>` + 读 `tracker.md` |
| 新建项目 / 工作线 | 见下方 §D |
| 归档工作线 | 见下方 §E |

## §D 新建项目 / 工作线（频次低，写在总入口）

### 新建工作线（已有项目内）

1. 与 owner 确认 slug（短、稳定、英文小写连字符）
2. `cp shared/templates/workline.md <project>/worklines/<slug>.md`，改 frontmatter
3. `python3 tools/render_tracker.py <project>` 更新 tracker
4. **在本 SKILL.md「项目清单」表加一行新 slug + 口语别名**（漏了这步，下次 owner 说口语你就认不出）
5. commit 时 pre-commit hook 自动重渲派生视图

### 新建项目

1. 与 owner 确认显示名 + 目录 slug
2. 建 PWSI 标准结构：`worklines/_archived/` + `artifacts/` + `topics/` + `tracker.md` + `log.md` + `README.md` + `.gitignore`
   （从 `example-project/` copy 最快）
3. 独立仓的话：`git init && git add . && git commit`，再建远端仓
4. 装 hook：`bash tools/install_hooks.sh`
5. 顶层 `README.md` 项目索引表加一行
6. 本 SKILL.md「项目清单」加新项目段
7. **`shared/project-registry.json` 加新项目条目**（slug / path / display / status / include_in_*）
   —— 这一步做完，health / render / query / sync / weekly 五类自动化全自动跟上
8. 若新项目是独立 git 仓且 `include_in_sync: true` → 跑一次 `bash tools/sync_tools.sh`

## §E 归档工作线（频次低）

1. frontmatter 改 `status: archived` + 加 `closed: YYYY-MM-DD`
2. 文件顶部加「## 归档说明」段
3. `git mv <project>/worklines/<slug>.md <project>/worklines/_archived/<slug>.md`
4. `python3 tools/render_tracker.py` 让 tracker 自动迁到「已归档」段
5. 本 SKILL.md 项目清单表把该 slug 移到「已归档」行

## 重要纪律（教训索引）

这里只放**索引**，正文在 AGENTS.md「反复发生的教训」段——教训是跨 agent 共享的契约，
不能只存在于某一个 agent 的私有 memory 里（否则其他 agent 会在同一个坑里重摔）。

- 路径 ≠ 记录 → 提到文件必须读内容
- 周报必须三源交叉核对 → 详见 weekly-report skill
- 博文 / 对外分享产出不反向影响工作线状态
- 测试环境的本地 override 不可上生产

## 时间规范

本地时区（模板默认 UTC+8），格式 `YYYY-MM-DD HH:mm`。详见 AGENTS.md。

## 与其他 skill 的关系

| skill | 何时由本 skill 调度过去 |
|-------|---------------------|
| `workline-update` | 识别到「进展更新」意图后 |
| `weekly-report` | 识别到「周报生成」意图后 |
| `pwsi-write` | 识别到「新建 / 归档 / 沉淀 / 二次创作 / 健康检查」意图后 |
| `pwsi-review` | 识别到「架构自审 / 半年回顾 / 主模型升级后回顾」意图后 |

每个 sub-skill 都假设 work-tracking 已识别出 slug。本 skill 是「识别与调度」，
**不重复执行子 skill 的工作流细节**。

> **分发表纪律**：本表里出现的每个 skill 名都必须在 `.skill/` 下真实存在。
> 归档某个 skill 时同步删掉它在这里的行——模板 v0.1.0 曾有一条指向不存在 skill 的分发，
> agent 照着走进死路。

## SKILL.md 变更日志

| 日期 | 修改内容 |
|------|---------|
| （你的第一次修改） | 从模板起手，替换 description 关键词 + 项目清单 |
