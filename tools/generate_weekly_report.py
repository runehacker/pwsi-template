#!/usr/bin/env python3
"""PWSI 周报草稿生成器。

**只产本地草稿**，最终定稿由 owner 按 `.skill/weekly-report/SKILL.md` 的「三源交叉核对纪律」编辑。

三源：
  源 1：worklines/*.md 和 log.md 中本周时间范围内的"变更日志"H2/H3 条目  ← 本脚本扫
  源 2：worklines/*.md 关键里程碑表中日期落在本周的条目                   ← 本脚本扫
  源 3（**可选**）：外部任务 DB（Notion / Linear / Jira / 任意你用的工具）  ← 本脚本不接 API，
                                                                          仅输出"需 owner 核查"段；
                                                                          不用外部工具的话整段可忽略

项目清单来自 `shared/project-registry.json` 中 `include_in_weekly=True`。

用法：
  python3 tools/generate_weekly_report.py                # 当前周
  python3 tools/generate_weekly_report.py --week 2026-W19   # ISO 周编号
  python3 tools/generate_weekly_report.py --from 2026-05-11 --to 2026-05-17
  python3 tools/generate_weekly_report.py --stdout       # 不写文件，输出到 stdout
  python3 tools/generate_weekly_report.py --out path.md  # 指定输出路径

退出码：0 = 成功（含 0 条变更也算成功）；1 = 参数错或 registry 异常
"""

import argparse
import os
import re
import sys
from datetime import datetime, timedelta, timezone, date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_registry import load_projects  # noqa: E402

TZ_BJ = timezone(timedelta(hours=8))

# H2 / H3 日期条目（兼容 pre-commit 双匹配规则）
# 例：## 2026-05-08 17:30 | agent:claude | 摘要
#     ### 2026-05-08 17:30 | 摘要（历史无归因条目）
ENTRY_RE = re.compile(
    r"^(?P<level>#{2,3})\s+(?P<date>\d{4}-\d{2}-\d{2})(?P<rest>.*?)$",
    re.MULTILINE,
)

# 关键里程碑表行
# 例：| 示范里程碑 X | 2026-05-08 | ✅ 完成 |
MILESTONE_RE = re.compile(
    r"^\|\s*(?P<name>[^|]+?)\s*\|\s*(?P<date>\d{4}-\d{2}-\d{2})\s*\|\s*(?P<status>[^|]+?)\s*\|\s*$",
    re.MULTILINE,
)


def parse_frontmatter(text: str):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not m:
        return {}, text
    fm_text, body = m.group(1), m.group(2)
    fm = {}
    for line in fm_text.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        mm = re.match(r"^([\w_-]+):\s*(.*)$", line)
        if not mm:
            continue
        key, val = mm.group(1), mm.group(2).strip()
        val = re.sub(r"\s+#\s.*$", "", val).strip()  # 剥 YAML 行内注释（4 份解析器同步改）
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            fm[key] = [x.strip() for x in inner.split(",") if x.strip()] if inner else []
        else:
            fm[key] = val
    return fm, body


def in_week(d_str: str, monday: date, sunday: date) -> bool:
    try:
        d = datetime.strptime(d_str, "%Y-%m-%d").date()
        return monday <= d <= sunday
    except ValueError:
        return False


def extract_entries(text: str, monday: date, sunday: date):
    """从 worklines/log.md 正文里抓本周 H2/H3 日期条目。返回 [(date_str, title), ...]"""
    out = []
    for m in ENTRY_RE.finditer(text):
        d_str = m.group("date")
        if in_week(d_str, monday, sunday):
            rest = m.group("rest").strip()
            # 标题格式可能是：
            #   18:30 | agent:claude | 摘要
            #   18:00 - 2026-05-15 07:50 | agent:claude | 摘要
            #   （深夜）| 摘要
            # 统一取最后一个 pipe 后的业务摘要；历史无 pipe 时退化为去掉开头时间。
            if "|" in rest:
                title = rest.split("|")[-1].strip()
            else:
                title = re.sub(r"^\d{1,2}:\d{2}\s*", "", rest).strip()
            out.append((d_str, title))
    return out


def extract_milestones(text: str, monday: date, sunday: date):
    """从 worklines 正文里抓本周里程碑表行。返回 [(date_str, name, status), ...]"""
    out = []
    for m in MILESTONE_RE.finditer(text):
        d_str = m.group("date")
        if in_week(d_str, monday, sunday):
            name = m.group("name").strip()
            status = m.group("status").strip()
            # 跳过表头分隔行（虽然 regex 已限定，但防御）
            if not name or name in ("里程碑", "--------"):
                continue
            out.append((d_str, name, status))
    return out


def extract_next_steps(text: str):
    """抓 worklines 正文中 "## 下一步" 段下的 `- [ ] ...` 行。返回 [str, ...]"""
    m = re.search(r"^## 下一步\s*\n(.*?)(?=\n## |\Z)", text, re.DOTALL | re.MULTILINE)
    if not m:
        return []
    body = m.group(1)
    out = []
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("- [ ]") or line.startswith("- [x]"):
            out.append(line)
    return out


def detect_mode():
    """meta 模式：ROOT 下有项目子目录；single 模式：ROOT 自己就是项目（无 registry 也能跑）。"""
    if (ROOT / "worklines").is_dir():
        return "single"
    return "meta"


def collect_project(proj: dict, monday: date, sunday: date):
    """收集单个项目的本周三类数据。返回 dict 或 None。

    proj dict 至少含 slug / path / display；single 模式下由 main() 合成。

    返回 None 时调用方应警告——意味着 registry 启用了此项目但目录不存在，
    周报草稿会漏掉这个项目的本周变更。
    """
    proj_dir = ROOT / proj["path"]
    if not proj_dir.is_dir():
        print(
            f"  ⚠️  跳过 [{proj['slug']}]：registry 启用了此项目但目录不存在 ({proj_dir.relative_to(ROOT) if proj_dir.is_relative_to(ROOT) else proj_dir})",
            file=sys.stderr,
        )
        return None

    entries = []        # [(date, source_file, workline_slug, title), ...]
    milestones = []     # [(date, workline_slug, name, status), ...]
    next_steps = []     # [(workline_slug, display, [items]), ...]

    # 扫 worklines/*.md
    wl_dir = proj_dir / "worklines"
    if wl_dir.is_dir():
        for p in wl_dir.rglob("*.md"):
            if "_archived" in p.parts:
                continue
            text = p.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(text)
            slug = fm.get("slug", p.stem)
            display = fm.get("display", slug)
            status = fm.get("status", "")
            for d, title in extract_entries(body, monday, sunday):
                entries.append((d, p.relative_to(ROOT), slug, title))
            for d, name, ms_status in extract_milestones(body, monday, sunday):
                milestones.append((d, slug, name, ms_status))
            # 下一步只采集活跃工作线
            if status in ("active", "blocked"):
                items = extract_next_steps(body)
                if items:
                    next_steps.append((slug, display, items))

    # 扫 log.md
    log_p = proj_dir / "log.md"
    if log_p.is_file():
        text = log_p.read_text(encoding="utf-8")
        _, body = parse_frontmatter(text)
        for d, title in extract_entries(body, monday, sunday):
            entries.append((d, log_p.relative_to(ROOT), "log", title))

    # 扫 tracker.md「项目级里程碑」表（跨工作线的里程碑，三源核对的源 2 之一）
    tracker_p = proj_dir / "tracker.md"
    if tracker_p.is_file():
        text = tracker_p.read_text(encoding="utf-8")
        # 抓「项目级里程碑」段（到下一个 ## 段为止）
        tm = re.search(
            r"^## 项目级里程碑[^\n]*\n(.*?)(?=^## |\Z)",
            text,
            re.DOTALL | re.MULTILINE,
        )
        if tm:
            for d, name, ms_status in extract_milestones(tm.group(1), monday, sunday):
                milestones.append((d, "tracker:项目级", name, ms_status))

    entries.sort(key=lambda x: (x[0], x[2]))
    milestones.sort(key=lambda x: (x[0], x[1]))
    return {
        "slug": proj["slug"],
        "display": proj["display"],
        "entries": entries,
        "milestones": milestones,
        "next_steps": next_steps,
    }


def render_report(monday: date, sunday: date, projects_data: list, root_link_prefix: str = ""):
    """渲染三段式周报草稿 markdown。"""
    week_num = monday.isocalendar()[1]
    # 手动格式化避免 strftime %-m / %-d 在 Windows Python 不兼容
    title = (
        f"# 工作周报草稿（第{week_num}周："
        f"{monday.year}.{monday.month}.{monday.day} — "
        f"{sunday.year}.{sunday.month}.{sunday.day}）"
    )
    lines = [
        title,
        "",
        f"> 由 `tools/generate_weekly_report.py` 自动生成于 {datetime.now(TZ_BJ).strftime('%Y-%m-%d %H:%M')}。",
        f"> **这是草稿**，需 owner 按 `.skill/weekly-report/SKILL.md` 的三源交叉核对纪律编辑：",
        "> 源 1（worklines 变更日志 + log.md）和源 2（关键里程碑）已自动聚合；**源 3（外部任务 DB）必须 owner 手动核查**。",
        "",
        "## 一、本周工作（草稿）",
        "",
    ]
    total_entries = sum(len(p["entries"]) + len(p["milestones"]) for p in projects_data)
    if total_entries == 0:
        lines.append("_（本周无 worklines 变更日志条目 + 无里程碑命中。可能是假期周；或所有进展未落 PWSI；如有用外部任务 DB 务必核查是否有遗漏）_")
        lines.append("")
    else:
        for p in projects_data:
            if not p["entries"] and not p["milestones"]:
                continue
            lines.append(f"### {p['display']}（{p['slug']}）")
            lines.append("")
            if p["entries"]:
                lines.append("**变更日志条目（源 1）**：")
                for d, src, wl, title in p["entries"]:
                    lines.append(f"- `{d}` [{wl}]({root_link_prefix}{src}) — {title}")
                lines.append("")
            if p["milestones"]:
                lines.append("**里程碑命中（源 2）**：")
                for d, wl, name, status in p["milestones"]:
                    lines.append(f"- `{d}` [{wl}] — {name} · **{status}**")
                lines.append("")

    lines.append("## 二、下周计划（草稿）")
    lines.append("")
    lines.append("> 聚合各活跃 / 阻塞工作线的「## 下一步」段。owner 编辑时请按优先级合并 + 加截止日期。")
    lines.append("")
    any_next = False
    for p in projects_data:
        if not p["next_steps"]:
            continue
        any_next = True
        lines.append(f"### {p['display']}（{p['slug']}）")
        lines.append("")
        for wl, display, items in p["next_steps"]:
            lines.append(f"**{display}（{wl}）**")
            for it in items:
                lines.append(f"  {it}")
            lines.append("")
    if not any_next:
        lines.append("_（所有 include_in_weekly 项目均无活跃 worklines 或下一步段为空）_")
        lines.append("")

    lines.append("## 三、需要协调与帮助")
    lines.append("")
    lines.append("_（草稿不自动生成此段。owner 编辑时按当前阻塞清单 + 跨部门协调需求人工填）_")
    lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## 自动生成附录（owner 编辑时请删）")
    lines.append("")
    lines.append("### 必须人工核查的三源对账")
    lines.append("")
    lines.append(f"- [ ] **源 3 外部任务 DB**（**可选**，如果你用 Notion / Linear / Jira / 其他工具的话；不用的话本段可整段删除）。ID 映射建议见 `shared/external-sync-map.md`：")
    lines.append("  - [ ] 上周遗留任务（status ≠ 已完成）→ 必须纳入下周计划考量")
    lines.append("  - [ ] 本周新建任务")
    lines.append("  - [ ] 本周完成任务（completion_date 在本周）")
    lines.append('- [ ] **三源对账**：任务 DB 中本周有任务但本草稿「本周工作」段无对应条目 → 提醒 owner 是否漏记')
    lines.append("- [ ] **任务联动**：本草稿里程碑命中段中标 ✅ 完成的，确认外部任务 DB 已同步标完成")
    lines.append("")
    lines.append("### 时间范围")
    lines.append(f"- 周一：{monday.isoformat()} 00:00（按脚本时区，默认 UTC+8）")
    lines.append(f"- 周日：{sunday.isoformat()} 23:59（按脚本时区，默认 UTC+8）")
    lines.append("")
    lines.append("### 已扫的项目")
    for p in projects_data:
        lines.append(f"- `{p['slug']}` — {p['display']}（{len(p['entries'])} 条变更 + {len(p['milestones'])} 条里程碑命中）")
    lines.append("")

    return "\n".join(lines)


def parse_week_arg(week_str: str) -> date:
    """ISO week 2026-W19 → 该周周一日期"""
    m = re.match(r"^(\d{4})-W(\d{1,2})$", week_str)
    if not m:
        raise ValueError(f"--week 格式应为 YYYY-Www，例如 2026-W19；得到 {week_str!r}")
    year, week = int(m.group(1)), int(m.group(2))
    return date.fromisocalendar(year, week, 1)


def main():
    parser = argparse.ArgumentParser(description="PWSI 周报草稿生成器")
    parser.add_argument("--week", help="ISO 周编号，例如 2026-W19")
    parser.add_argument("--from", dest="d_from", help="起始日期 YYYY-MM-DD（与 --to 配对）")
    parser.add_argument("--to", dest="d_to", help="结束日期 YYYY-MM-DD（与 --from 配对）")
    parser.add_argument("--stdout", action="store_true", help="输出到 stdout，不写文件")
    parser.add_argument("--out", help="指定输出路径（默认 weekly-reports/<年份>/drafts/weekXX_<MMDD>-<MMDD>.md）")
    args = parser.parse_args()

    # 决定时间范围
    if args.d_from and args.d_to:
        monday = datetime.strptime(args.d_from, "%Y-%m-%d").date()
        sunday = datetime.strptime(args.d_to, "%Y-%m-%d").date()
    elif args.week:
        monday = parse_week_arg(args.week)
        sunday = monday + timedelta(days=6)
    else:
        today = datetime.now(TZ_BJ).date()
        monday = today - timedelta(days=today.weekday())
        sunday = monday + timedelta(days=6)

    # 决定输出路径后再渲染，这样 markdown 链接能按草稿文件位置生成相对路径。
    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = ROOT / out_path
    elif args.stdout:
        out_path = None
    else:
        week_num = monday.isocalendar()[1]
        fname = f"week{week_num:02d}_{monday.strftime('%m%d')}-{sunday.strftime('%m%d')}.md"
        out_path = ROOT / "weekly-reports" / str(monday.year) / "drafts" / fname

    # 收集（meta 模式从 registry 读；single 模式合成单项目配置，不依赖 registry）
    mode = detect_mode()
    if mode == "single":
        print(f"  (single 模式：ROOT={ROOT.name} 即项目，不读 project-registry.json)")
        projects = [{
            "slug": ROOT.name,
            "path": ".",
            "display": ROOT.name,
        }]
    else:
        projects = load_projects("weekly")
    projects_data = []
    for p in projects:
        d = collect_project(p, monday, sunday)
        if d is not None:
            projects_data.append(d)

    if out_path is None:
        root_link_prefix = ""
    else:
        rel_root = os.path.relpath(ROOT, out_path.parent)
        root_link_prefix = "" if rel_root == "." else f"{rel_root}/"

    report = render_report(monday, sunday, projects_data, root_link_prefix=root_link_prefix)

    if args.stdout:
        print(report)
        return

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")
    print(f"✓ 周报草稿已生成：{out_path.relative_to(ROOT)}")
    print(f"  时间范围：{monday.isoformat()} — {sunday.isoformat()}")
    total = sum(len(p['entries']) + len(p['milestones']) for p in projects_data)
    print(f"  自动聚合：{total} 条本周条目（变更日志 + 里程碑）")
    print(f"  下一步：owner 按 .skill/weekly-report/SKILL.md 编辑（源 3 可选，没有就跳过）")


if __name__ == "__main__":
    main()
