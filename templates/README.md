# templates/

PWSI 文件空白模板。直接拷贝到对应位置后改 frontmatter。

| 模板 | 拷到哪 | 描述 |
|------|--------|------|
| `workline.md` | `<project>/worklines/<slug>.md` | 工作线追踪（过程层） |
| `artifact.md` | `<project>/artifacts/<slug>.md` | 产出索引卡（产出层） |
| `topic.md` | `<project>/topics/<slug>.md` | 知识沉淀（按需创建，实战驱动） |
| `tracker.md` | `<project>/tracker.md` | 项目入口视图 |
| `log.md` | `<project>/log.md` | 项目级事件流 |
| `skill.md` | `.skill/<name>/SKILL.md`（Claude Code）等 | Agent skill 定义（可选） |

## 新建工作线（最常用）

```bash
cp templates/workline.md my-project/worklines/my-slug.md
# 改 frontmatter 的 slug / display / project / status / started / updated
# 写"当前状态"段
```

跑一次 render_tracker 让 tracker 表自动包含新工作线：

```bash
python3 tools/render_tracker.py
```

## 新建产出

通常在交付完一份产出（PDF / 代码仓库 / Dify 工作流 / 数据集 ...）后：

```bash
cp templates/artifact.md my-project/artifacts/my-output.md
# 改 frontmatter，关键是 type / location / related_worklines
# 在相关 workline 的 frontmatter related_artifacts 列表中追加该 slug
```

## 新建主题（按需）

**不要预先建空 topic**。只有当一个可复用的知识点跨多份 artifact 出现、又被你二次创作引用时，才从 artifacts 析出沉淀。

## 时间戳约定

时间戳默认按脚本时区（UTC+8）。如果你不在东八区，可：

1. 改 `tools/health_check.py` 和 `tools/generate_weekly_report.py` 中的 `TZ_BJ = timezone(timedelta(hours=8))` 到你的时区
2. 或在使用模板时手动写本地时间，配套约定写在自己的 AGENTS.md 顶部

阻塞 / 解除标志：
- `🔴 阻塞于 YYYY-MM-DD：<原因>`
- `🟢 解除于 YYYY-MM-DD：<解除条件>`
