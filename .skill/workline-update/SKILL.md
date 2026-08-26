---
name: workline-update
description: 当 owner 报告项目工作进展、完成里程碑、修复 bug、跑通测试、commit 代码、做演练、有任何新事件需要追加到工作线变更日志时使用。识别动词触发：做了 / 做完 / 完成 / 跑通 / 跑完 / 修复 / 修了 / 修好 / 解决 / 演练 / 部署 / 验证 / 通过 / 失败 / 卡住 / 阻塞 / 起来了 / 改了 / 加了 / 上线 / 接入 / commit / push / merge / PR / 发布 / 灰度 / 回滚 / postmortem / 复盘 / 决定 / 调整 / 切换。当 owner 提供录音转写、会议记录、口述变化时也触发。本 skill 假设 work-tracking 已经识别出 slug；负责把进展精准追加到 worklines/<slug>.md 的变更日志，并按需更新 frontmatter / 「下一步」/「阻塞项」段。
---

# Workline Update — 进展更新工作流（最高频）

## 前置假设

- `work-tracking` skill 已识别出 `(project, slug)`
- 你在仓库根目录工作

## 核心步骤（10 步）

### 1. 读取当前工作线状态

```bash
python3 tools/query.py --workline <slug>        # 查询优先
```

看 frontmatter 的 `status` / `phase` / `updated`，看最近几条变更日志。

### 2. ⚠️ 路径必读纪律（红线 5）

owner 提到任何**目录 / 文件 / 附件** → **必须先读内容理解工作成果**。
「路径登记」≠「工作记录」。理解后再写。

### 3. 决定 frontmatter 更新（可重写层）

| 字段 | 何时更新 |
|------|---------|
| `status` | 状态变化（active / paused / blocked / done / archived） |
| `priority` | 优先级变化（极少） |
| `phase` | 一句话当前阶段（每次进展都可能要改） |
| `updated` | **每次必更新**为今天（`YYYY-MM-DD`） |
| `next_review` | 转 paused / blocked 时设一个复核日；恢复 active 时删掉 |
| `deps_on` / `deps_blocks` | 依赖关系变化 |
| `related_artifacts` / `related_topics` | 新建 artifact / topic 时追加（建议非强制，见 pwsi-write §B） |

### 4. 重写「当前状态」段

3-5 行说明现在到哪了。读者只读这段就能判断当前情况。

### 5. 更新「下一步」段

- 已完成项 → 删除（或转为变更日志条目）
- 新发现的工作 → 追加 `- [ ]`

### 6. 更新「阻塞项」段

- 阻塞解除 → 追加 `🟢 解除于 YYYY-MM-DD：<解除方式>`，**保留原 🔴 行不删**
- 新阻塞 → 追加 `🔴 阻塞于 YYYY-MM-DD：<原因> + 谁在解`

### 7. 在「变更日志」段顶部追加新条目（**不可改写历史**，红线 8）

```markdown
### YYYY-MM-DD HH:mm | agent:claude | 摘要标题（业务语言，≤25 字）

**来源：** 录音转写 / 会议记录 / owner 口述 / agent 会话

**改了什么**：业务语言描述（不是 git diff），含具体模块 / 文件 / 功能点
**为什么改**：对应哪个工作线目标 / 触发原因
**当前状态**：改完后完成度 / 下一步阻塞
```

> 标题里的 `| agent:<name> |` 是**强制**的（AGENTS.md §9.1）——
> `pre-commit` hook 会扫新增的日期条目标题，缺归因直接阻止 commit。

### 8. 阶段性里程碑同步

某步从未完成 → 已完成，追加到「关键里程碑」表（也是只追加，不改历史）：

```markdown
| <里程碑名> | YYYY-MM-DD | ✅ |
```

### 9. 项目级事件判断

如果是**跨工作线决策 / 对外协调里程碑 / 范式变更** → 除了 worklines，还要追加到
`<project>/log.md` 顶部。判据：这件事只影响一条工作线吗？影响多条 → 进 log.md。

### 10. 共用组件检查

涉及跨项目共用组件（版本升级、接口变更）→ 检查 `shared/shared-components.md`
是否要同步更新，并评估其他项目是否受影响。

## 不同入口的处理

### 有文件系统（Claude Code / Codex CLI / Cursor / Cowork）

直接执行 §1-§10，然后：

```bash
git add <project>/worklines/<slug>.md && git commit -m "[claude] <摘要>"
```

pre-commit hook 自动跑 `render_tracker.py`（更新 tracker.md 并 stage 进本次 commit）
+ `health_check.py`（ERROR 阻止 commit）+ secret 扫描 + 归因校验。

### 无文件系统（纯聊天入口）

1. 把整理好的变更日志条目以 markdown 代码块输出
2. 明确告诉 owner：「请粘贴到 `<project>/worklines/<slug>.md` 的『变更日志』段**最顶部**，
   并按 §3-§6 同步更新 frontmatter / 当前状态 / 下一步 / 阻塞项」
3. 或建议 owner 切到有文件系统的入口

## 多 agent 场景的额外动作

本 skill 属**动手类**任务，按 AGENTS.md §2 必须先入场登记：

1. `git status` → 读 `coordination/active.md` → 扫 `coordination/handoff/` 里点名自己的留言
2. 在 `active.md` 登记（含 `files_locked: [<project>/worklines/<slug>.md]`）
3. `coordination/audit.log` 追加 `enter` 条目
4. 写完立即从 `files_locked` 移除 + 追加 `write` 条目
5. 离场：撤登记 + 追加 `exit` 条目

单人单 agent（PWSI Lite）可跳过整段。

## 实战案例

**owner**：「今天我把 alpha 的第 2 条端到端用例跑完了，数据范围那个，确认 1995-2017 显示正常。」

执行：

1. work-tracking 识别 slug = `workline-alpha`
2. `python3 tools/query.py --workline workline-alpha`
3. frontmatter：`updated: 2026-05-20`、`phase: E2E #2 通过 → 剩 3 条`
4. 「下一步」段勾掉 `E2E #2 数据范围`
5. 变更日志追加：

   ```markdown
   ### 2026-05-20 18:30 | agent:claude | E2E #2 数据范围验证通过

   **来源：** owner 口述
   **改了什么**：跑通数据范围测试用例（已知边界 1995-2017）
   **为什么改**：workline-alpha 的验收前置条件第 2 条
   **当前状态**：E2E 5 条完成 2 条，剩 #3 多源 JOIN / #4 时间维度 / #5 反馈闭环
   ```

6. `git commit && git push` —— hook 自动重渲 tracker

## 与其他 skill 的关系

- 上游：`work-tracking`（识别 slug 后分发到本 skill）
- 平行：`pwsi-write` §A 是本 skill 的通用版；本 skill 是高频专用版，步骤更细
- 下游：进展导致新产出 → `pwsi-write` §B 建 artifact
