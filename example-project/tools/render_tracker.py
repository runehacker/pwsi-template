#!/usr/bin/env python3
"""
从 worklines/*.md 的 frontmatter 渲染 tracker.md 中的自动生成段。

设计原则：
- tracker.md 既有"手工维护段"（项目快照、版本表、入口指南、依赖图等），
  也有"自动生成段"（活跃工作线表、归档列表）。
- 用 HTML 注释做 marker，脚本只替换 marker 之间的内容，保护手工段。

Marker 格式：
    <!-- AUTOGEN:active-worklines START -->
    （脚本生成的内容）
    <!-- AUTOGEN:active-worklines END -->

支持的 AUTOGEN 段：
  - active-worklines     活跃工作线表
  - archived-worklines   归档工作线列表
  - dep-graph            工作线依赖图（基于 frontmatter deps_on）

用法：
  python3 tools/render_tracker.py                  # 渲染所有项目
  python3 tools/render_tracker.py example-project  # 只渲染指定项目
  python3 tools/render_tracker.py --check          # 只检查是否有未渲染的差异（不写入），适合 CI

退出码：0 = 成功；1 = --check 模式下发现差异
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_registry import load_slugs, slug_to_path  # noqa: E402


def detect_mode():
    """meta 模式：ROOT 下有项目子目录；single 模式：ROOT 自己就是项目"""
    if (ROOT / "worklines").is_dir():
        return "single"
    return "meta"


def get_default_projects():
    """meta 模式下默认渲染的项目清单。

    render 与 health_check 当前共用同一项目子集（include_in_health=True）——
    rationale：tracker 是 health 的入口视图，需要 health 的项目才有意义渲染。
    若需要解耦（极少见场景），在 registry 加 include_in_tracker 字段即可。
    """
    return load_slugs("health")

# ─── frontmatter 解析（与 health_check.py 保持一致） ─────────────────


def parse_frontmatter(path: Path):
    try:
        text = path.read_text(encoding="utf-8")
    except Exception:
        return {}, ""
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not m:
        return {}, text
    fm_text, body = m.group(1), m.group(2)
    fm = {}
    for line in fm_text.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        m2 = re.match(r"^([\w_-]+):\s*(.*)$", line)
        if not m2:
            continue
        key, val = m2.group(1), m2.group(2).strip()
        val = re.sub(r"\s+#\s.*$", "", val).strip()  # 剥 YAML 行内注释（4 份解析器同步改）
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            fm[key] = (
                [x.strip() for x in inner.split(",") if x.strip()] if inner else []
            )
        elif (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            fm[key] = val[1:-1]
        else:
            fm[key] = val
    return fm, body


# ─── 收集工作线 ──────────────────────────────────────────────────────


def collect_worklines(project_dir: Path):
    """返回 {slug: (path, fm, is_archived)}"""
    result = {}
    wl_dir = project_dir / "worklines"
    if not wl_dir.is_dir():
        return result
    for p in wl_dir.rglob("*.md"):
        fm, _ = parse_frontmatter(p)
        slug = fm.get("slug")
        if not slug:
            continue
        is_archived = "_archived" in p.parts
        result[slug] = (p, fm, is_archived)
    return result


# ─── 渲染：活跃工作线表 ───────────────────────────────────────────


def render_active_worklines(worklines: dict) -> str:
    """渲染活跃工作线表。"""
    priority_order = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
    actives = [
        (slug, fm)
        for slug, (_, fm, archived) in worklines.items()
        if not archived and fm.get("status") not in ("done", "archived")
    ]
    actives.sort(key=lambda x: (priority_order.get(x[1].get("priority", "P3"), 9), x[0]))

    if not actives:
        return "_（暂无活跃工作线）_"

    lines = [
        "| slug | 状态 | 阶段/下一步要点（phase） | 阻塞 |",
        "|------|------|-------------------------|------|",
    ]
    for slug, fm in actives:
        status = fm.get("status", "?")
        phase = fm.get("phase", "—")
        # 推导阻塞列：deps_on 中第一个非 done/archived 的工作线
        block = "—"
        for dep in fm.get("deps_on", []) or []:
            dep_info = worklines.get(dep)
            if dep_info and dep_info[1].get("status") not in ("done", "archived"):
                block = f"🔴 {dep}"
                break
        # 如果 status 本身就是 blocked / paused，附加标注
        if block == "—" and status in ("blocked", "paused"):
            block = f"🔴 ({status})"
        lines.append(
            f"| [{slug}](worklines/{slug}.md) | {status} | {phase} | {block} |"
        )
    return "\n".join(lines)


# ─── 渲染：归档工作线列表 ─────────────────────────────────────────


def render_archived_worklines(worklines: dict) -> str:
    archives = [
        (slug, fm, archived_flag)
        for slug, (_, fm, archived_flag) in worklines.items()
        if archived_flag or fm.get("status") in ("done", "archived")
    ]
    archives.sort(
        key=lambda x: x[1].get("closed", x[1].get("updated", "")), reverse=True
    )

    if not archives:
        return "_（暂无归档工作线）_"

    lines = []
    for slug, fm, archived_flag in archives:
        display = fm.get("display", slug)
        closed = fm.get("closed", fm.get("updated", "未知日期"))
        rel = (
            f"worklines/_archived/{slug}.md"
            if archived_flag
            else f"worklines/{slug}.md"
        )
        lines.append(f"- [{slug}]({rel}) — {display}（{closed}）")
    return "\n".join(lines)


# ─── 渲染：依赖图 ──────────────────────────────────────────────────


def render_dep_graph(worklines: dict) -> str:
    """生成 ascii 依赖图：A → B 表示 B.deps_on 包含 A（A 阻塞 B）"""
    edges_by_source = {}
    for slug, (_, fm, archived) in worklines.items():
        if archived or fm.get("status") in ("done", "archived"):
            continue
        for dep in fm.get("deps_on", []) or []:
            if dep in worklines:
                edges_by_source.setdefault(dep, []).append(slug)
    if not edges_by_source:
        return "```\n（暂无活跃工作线依赖关系）\n```"
    lines = ["```"]
    for src in sorted(edges_by_source):
        downstream = sorted(edges_by_source[src])
        if len(downstream) == 1:
            lines.append(f"{src} ── {downstream[0]}")
        else:
            indent = " " * len(src)
            lines.append(f"{src} ──┬── {downstream[0]}")
            for x in downstream[1:-1]:
                lines.append(f"{indent}   ├── {x}")
            lines.append(f"{indent}   └── {downstream[-1]}")
    lines.append("```")
    return "\n".join(lines)


# ─── 替换 marker 之间的内容 ───────────────────────────────────────


MARKER_RE = re.compile(
    r"(<!-- AUTOGEN:(\w[\w-]*) START -->)(.*?)(<!-- AUTOGEN:\2 END -->)",
    re.DOTALL,
)


def render_tracker(project_dir: Path, check_only: bool = False):
    """渲染单个项目的 tracker.md。返回 (是否有变化, 信息)"""
    tracker_path = project_dir / "tracker.md"
    if not tracker_path.is_file():
        return False, f"tracker.md 不存在：{tracker_path}"

    worklines = collect_worklines(project_dir)
    renderers = {
        "active-worklines": lambda: render_active_worklines(worklines),
        "archived-worklines": lambda: render_archived_worklines(worklines),
        "dep-graph": lambda: render_dep_graph(worklines),
    }

    text = tracker_path.read_text(encoding="utf-8")
    sections_found = []

    def replace(m):
        full_start, name, _old_body, full_end = (
            m.group(1),
            m.group(2),
            m.group(3),
            m.group(4),
        )
        sections_found.append(name)
        if name not in renderers:
            return m.group(0)  # 未识别的 marker 保留原样
        new_body = renderers[name]()
        return f"{full_start}\n{new_body}\n{full_end}"

    new_text = MARKER_RE.sub(replace, text)
    changed = new_text != text

    if not sections_found:
        return (
            False,
            f"⚠️  {tracker_path.name} 未找到任何 AUTOGEN marker（请加 marker 后重跑）",
        )

    if check_only:
        if changed:
            return (
                True,
                f"⚠️  {project_dir.name}/tracker.md 有未渲染的差异（sections: {sections_found}）",
            )
        else:
            return (
                False,
                f"✅ {project_dir.name}/tracker.md 已是最新（sections: {sections_found}）",
            )

    if changed:
        tracker_path.write_text(new_text, encoding="utf-8")
        return (
            True,
            f"✏️  {project_dir.name}/tracker.md 已更新（sections: {sections_found}）",
        )
    else:
        return (
            False,
            f"✅ {project_dir.name}/tracker.md 无变化（sections: {sections_found}）",
        )


# ─── 主入口 ──────────────────────────────────────────────────────


def main():
    args = sys.argv[1:]
    check_only = "--check" in args
    args = [a for a in args if a != "--check"]
    mode = detect_mode()
    if mode == "single":
        # single 模式：ROOT 就是项目目录，忽略 args 中的 project 名
        targets_dirs = [(ROOT.name, ROOT)]
    else:
        target_names = args if args else get_default_projects()
        # 通过 registry 解析 slug → 实际目录（path 字段；缺省 fallback 到 slug）
        targets_dirs = [(name, ROOT / slug_to_path(name)) for name in target_names]

    print(
        f"=== render_tracker.py ({'check' if check_only else 'write'} mode, {mode}) ==="
    )
    diff_count = 0
    for name, project_dir in targets_dirs:
        if not project_dir.is_dir():
            print(f"  ⚠️  跳过：{project_dir} 不存在")
            continue
        changed, msg = render_tracker(project_dir, check_only=check_only)
        print(f"  {msg}")
        if check_only and changed:
            diff_count += 1
    if check_only:
        sys.exit(1 if diff_count > 0 else 0)


if __name__ == "__main__":
    main()
