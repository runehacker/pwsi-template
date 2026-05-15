---
from: claude
to: codex
created: 2026-05-15 10:10
session_id: pwsi-template-init-2026-05-15
purpose: 评审 pwsi-template 开源发布前的修改清单
---

## Round 1

**问（claude）**：

完整 prompt 见 `2026-05-15-1010-claude-to-codex-raw.txt`。摘要：

> 这是一个**全新开源项目** `pwsi-template`（PWSI = Project Wiki with Structured Index），刚从我现有的私有项目协议（runehacker/project-meta）抽离出来做脱敏开源版。
>
> 任务：对 pwsi-template 做**批判性代码 / 文档评审**，目标是把它打磨成可对外发布的开源模板。重点关注 8 项：协议自洽性 / 脱敏完整性 / 入门可用性 / example-project 信号质量 / tools/ 脚本健壮性 / 被开源的成本 / README ↔ AGENTS.md 口径冲突 / 缺失但应该有的东西。
>
> 输出要求：① 整体印象 ② 必修问题（P0/P1 + 文件路径 + 改法）③ 可选改进 ④ 不建议改的点。批判性优先于赞美。

**答（codex）**：

## ① 整体印象
架构主线清楚，但还像"私有协议抽离版"，不是完全可发布模板。发布前要先修协议硬矛盾、脚本口径不一致、quick-start 首跑摩擦；否则陌生用户会很快失去信任。

## ② 必修问题
- **P0** — `coordination/conflicts.md:1-42`：文件声明"只追加"，但又要求把已裁决条目移动到"已关闭"，这会改写历史且和 pre-push 的"待裁决 H3 拦截"耦合；改成条目原地追加 `resolved`，hook 识别 resolved 后放行，或把"待裁决/已关闭"改成派生视图。
- **P0** — `shared/agent-sync-call-protocol.md:18` vs `:104-114`：标题写"双向对称"，后文和 AGENTS.md 又定义 claude→codex 同步、codex→claude 异步；把 §2 改为"命令形态示例"，并在开头明确当前模板只保证非对称路径。
- **P0** — `tools/project_registry.py:63-65` + `tools/health_check.py:99` + `tools/query.py:48` + `tools/render_tracker.py:49`：registry 有 `path` 字段，但多个脚本用 slug 当目录；统一让脚本读取 `load_projects()`，文件系统用 `path`，展示/ID 用 `slug`。
- **P0** — `tools/generate_weekly_report.py:132-135`：weekly 脚本没有 single 模式，和 tools 文档里"meta/single 双模式"口径冲突；检测 `ROOT/worklines` 后合成单项目配置，避免子项目仓运行时依赖 `shared/project-registry.json`。
- **P0** — `tools/generate_weekly_report.py:47`：注释里的"生产 Dify 升级至 1.13.3"像私有项目残留；换成完全中性的示例里程碑。
- **P1** — `README.md:136-140`：quick-start 用 macOS 专属 `sed -i ''`，且漏改 `_archived/`、`log.md`、`tracker.md` 等内容；改成跨平台 `python3 -c`/小脚本，或明确 macOS/GNU sed 两套命令。
- **P1** — `README.md:167-171`：首次验证会看到 health_check 的 3 个断引用 WARN，但 README 没说这是预期；要么补齐示例 location 文件让首跑全绿，要么在验证段写明预期 WARN。
- **P1** — `tools/health_check.py:100-102`：显式传不存在项目会显示"健康"；显式 target 不存在应返回 ERROR，只有 registry 中缺目录才可按配置跳过。
- **P1** — `.github/workflows/weekly-report-draft.yml:15-22`：CI 生成周报后没有 commit、PR、upload artifact，产物随 job 消失；加 artifact 上传，或删除该 workflow 只保留手动命令。
- **P1** — `shared/external-sync-map.md.template:46-50`：可选外部同步模板写"每次更新 tracker 后立即同步"，且以 tracker 为状态源，和 AGENTS.md"真相源是 worklines/log、外部同步可选"冲突；改为"更新真相源后，按需手动同步"。
- **P1** — `example-project/tracker.md:10`：写"模板项目未含 deploy/"，但目录已存在；改成"见 deploy/README.md，示范项目无真实部署文件"。

## ③ 可选改进
- **P2** — `tools/* parse_frontmatter`：当前只支持很窄的 YAML 子集，模板却出现多行 `external_refs`；要么文档声明"仅支持 inline list"，要么补最小多行 list 解析。
- **P2** — `tools/render_tracker.py:49`：render 默认复用 `include_in_health`，语义不准；registry 增加 `include_in_tracker`，或文档明确二者绑定。
- **P2** — `AGENTS.md` / `README.md`：增加 "PWSI Lite：不用多 agent 协作" 路径，告诉用户可跳过 `coordination/`、hooks 归因、sync protocol，只用三层 + tracker + health。
- **P2** — 根目录：补一个短 `CONTRIBUTING.md` 和 `CHANGELOG.md`，但保持轻量，不要引入完整项目治理负担。

## ④ 你不建议改的点
- 不建议删掉多 agent 协作协议；它是差异化价值，但应标成可选高级层。
- 不建议引入 Notion/Linear/Jira 默认依赖；现在"外部系统可选"的方向是对的。
- 不建议改成 submodule 管理嵌套仓库；嵌套 git + `.gitignore` 更符合这个模板定位。
- 不建议上来引入 PyYAML 或复杂测试框架；先把 stdlib 工具口径、首跑体验和协议矛盾修干净。
