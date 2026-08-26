# 参考 · example-project 业务上下文

> **这是 references/ 目录的用法示范。**
> `work-tracking/SKILL.md` 只放「slug ↔ 口语别名」的映射表（要短，要每次都加载）；
> 每个项目的**业务背景 / 干系人 / 术语表 / 历史决策**放到这里，按需读，不占 skill 的常驻预算。
>
> 每个真实项目建一份 `references/proj-<slug>.md`。

## 一句话定位

（这个项目是给谁解决什么问题的、当前处在什么阶段。）

示例：示范项目，用来演示 PWSI 三层结构 + 多 agent 协作协议，不承载真实业务。

## 干系人

| 角色 | 谁 | 关心什么 |
|------|----|---------|
| 需求方 | — | — |
| 交付方 | owner | — |
| 评审 | — | — |

## 术语表（agent 常读错的那些）

| 术语 | 含义 | 容易混淆的 |
|------|------|-----------|
| — | — | — |

## 关键历史决策

| 日期 | 决策 | 为什么 |
|------|------|-------|
| 2026-05-15 | 采用 PWSI 三层结构 | 元数据与真本体分离，便于二次创作 |

## 当前活跃工作线速查

| slug | 状态 | 一句话 |
|------|------|-------|
| `workline-alpha` | active | 主线示例 |
| `workline-beta` | blocked | 阻塞示例 |
| `workline-gamma` | active | 新起示例 |

> 这张表**是派生的**——真相源在 `worklines/*.md` frontmatter。
> 别在这里手工维护状态（红线 10：不在多处复述状态）；要看实时状态跑
> `python3 tools/query.py --status active --project example-project`。
> 这里只留「一句话」这种 frontmatter 里没有的补充语境。

## 环境 / 路径速查

| 资源 | 位置 | 备注 |
|------|------|------|
| 交付文档 | `example-project/docs/` | — |
| 代码笔记 | `example-project/code-notes/` | — |
| 部署中心 | `example-project/deploy/` | 生产 IP / 端口 / 凭据只落这里 |

> ⚠️ 生产 IP / 端口 / 连接串 / 凭据**一律落各项目 `deploy/`**，
> 本文件与 `coordination/` 只留指针引用（AGENTS.md「反复教训」段）。
