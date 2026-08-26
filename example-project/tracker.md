# example-project — 索引视图

> **真相源在 `worklines/<slug>.md`、`artifacts/<slug>.md`、`topics/<slug>.md`、`log.md`。本文件是派生视图。**
> 详细约定见根目录 `AGENTS.md`。

## 📌 项目快照

> 最后更新：2026-05-15（PWSI 模板示范项目，所有内容为虚构占位）

- **🗂️ 部署中心**：`deploy/`（生产部署唯一入口）— 见 [deploy/README.md](deploy/README.md)，示范项目只含说明 README、无真实部署文件
- **📍 项目阶段**：示范阶段（用于展示 PWSI 三层 + 辅助目录结构）

### 当前版本

| 组件 | 生产 | 测试 | 本地 | 备注 |
|------|------|------|------|------|
| 示范组件 A | v1.0.0 | v1.0.1 | dev | 占位条目 |

## 活跃工作线

> 下表由 `tools/render_tracker.py` 自动生成。手工修改 marker 之间的内容会被覆盖。
> 下一步要点用各工作线 frontmatter 的 `phase` 字段；阻塞列由 `deps_on` 自动推导。

<!-- AUTOGEN:active-worklines START -->
| slug | 状态 | 阶段/下一步要点（phase） | 阻塞 |
|------|------|-------------------------|------|
| [workline-alpha](worklines/workline-alpha.md) | active | 规范评审完成 → 原型开发中 | — |
| [workline-beta](worklines/workline-beta.md) | active | 等待 Alpha API 稳定 → UI 框架搭建 | 🔴 workline-alpha |
| [workline-gamma](worklines/workline-gamma.md) | blocked | 等外部条件 Z 解除（外部资源 / 合同 / 数据访问等） | 🔴 (blocked) |
<!-- AUTOGEN:active-worklines END -->

### 已归档

<!-- AUTOGEN:archived-worklines START -->
- [workline-omega](worklines/_archived/workline-omega.md) — 工作线 Omega（前期研究，已归档）（2026-04-05）
<!-- AUTOGEN:archived-worklines END -->

## 项目级里程碑（未完成 + 跨工作线）

| 里程碑 | 目标日期 | 状态 |
|--------|---------|------|
| 示范里程碑 X | 2026-06-30 | 🔲 未启动 |
| 示范里程碑 Y | 2026-05-31 | ⏳ 进行中 |

> 已完成的里程碑迁入对应 `worklines/<slug>.md` 的"关键里程碑"段（per-workline 归档）。本表保持 < 10 条常态。

## 工作线依赖图

> 由 `tools/render_tracker.py` 基于 worklines frontmatter `deps_on` 字段自动生成。

<!-- AUTOGEN:dep-graph START -->
```
workline-alpha ── workline-beta
```
<!-- AUTOGEN:dep-graph END -->

## 活跃阻塞项

- 🔴 workline-gamma 阻塞于 2026-05-10：示范用阻塞，等待外部条件 Z 解除
- 🟢 解除于 2026-05-08：示范用历史阻塞条目（保留观察）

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
| 跨项目共用组件状态 | `../shared/shared-components.md` |

## 工作流

详见根目录 `AGENTS.md`。简版：

- **日常追踪**：完成产出 → 更新 `worklines/<slug>.md`（追加变更日志 + 改 frontmatter status/phase）
- **产出归档**：交付一份产出 → 创建 `artifacts/<slug>.md` 元卡
- **二次创作**：用 query 模式（详见 `.skill/pwsi-write/SKILL.md` §C）
