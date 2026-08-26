# <项目显示名> — 索引视图

> **真相源在 `worklines/<slug>.md`、`artifacts/<slug>.md`、`topics/<slug>.md`、`log.md`。本文件是派生视图。**
> 详细约定见根目录 `AGENTS.md`。

## 📌 项目快照

> 最后更新：YYYY-MM-DD（一句话说明最近的关键节点 / 当前阶段）

- **🗂️ 部署中心**：`deploy/`（生产部署唯一入口）— 详见 `deploy/README.md`
- **🗂️ 项目级运维**：`ops/`（所有 secrets / dump / 连接工具）
- **📍 项目阶段**：<阶段名 + 关键日期>

### 当前版本

| 组件 | 生产 | 测试 | 本地 | 备注 |
|------|------|------|------|------|
| <组件 A> | v1.0.0 | v1.0.0 | v1.0.0 | <备注> |

## 活跃工作线

> 下表由 `tools/render_tracker.py` 自动生成。手工修改 marker 之间的内容会被覆盖。
> 下一步要点用各工作线 frontmatter 的 `phase` 字段；阻塞列由 `deps_on` 自动推导。

<!-- AUTOGEN:active-worklines START -->
_（暂无活跃工作线）_
<!-- AUTOGEN:active-worklines END -->

### 已归档

<!-- AUTOGEN:archived-worklines START -->
_（暂无归档工作线）_
<!-- AUTOGEN:archived-worklines END -->

## 项目级里程碑（未完成 + 跨工作线）

| 里程碑 | 目标日期 | 状态 |
|--------|---------|------|

> 已完成的里程碑迁入对应 `worklines/<slug>.md` 的"关键里程碑"段（per-workline 归档）。本表保持 < 10 条常态。

## 工作线依赖图

> 由 `tools/render_tracker.py` 基于 worklines frontmatter `deps_on` 字段自动生成。

<!-- AUTOGEN:dep-graph START -->
```
（暂无活跃工作线依赖关系）
```
<!-- AUTOGEN:dep-graph END -->

## 活跃阻塞项

- 🔴 <阻塞描述>
- 🟢 解除于 YYYY-MM-DD：<已解除的阻塞>

## 入口指南

| 找什么 | 去哪里 |
|--------|--------|
| 工作线详情（状态、下一步、变更日志） | `worklines/<slug>.md` |
| 产出物索引（元数据） | `artifacts/` |
| 知识沉淀（写论文 / 专利时复用） | `topics/` |
| 项目级事件流（跨工作线决策、范式变更） | `log.md` |
| 文档归档（PDF / 规范 / 报告等"产出本体"） | `docs/` |
| 代码笔记 / 工作流导出 / SQL 片段 | `code-notes/` |
| 部署中心（envs / compose / runbooks / postmortems） | `deploy/` |
| 运维（secrets / dump，大部分 .gitignored） | `ops/` |
| 嵌套源码仓 | `<repo-name>/`（按需，可多个） |
| 跨项目共用组件状态 | `../shared/shared-components.md` |

## 工作流

详见根目录 `AGENTS.md`。简版：

- **日常追踪**：完成产出 → 更新 `worklines/<slug>.md`（追加变更日志 + 改 frontmatter status/phase）
- **产出归档**：交付一份产出 → 创建 `artifacts/<slug>.md` 元卡
- **二次创作**：用 query 模式（详见 `.skill/pwsi-write/SKILL.md` §C）
