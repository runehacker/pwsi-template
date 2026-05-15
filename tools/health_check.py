#!/usr/bin/env python3
"""
PWSI 健康检查脚本

扫描各项目的 worklines/ artifacts/ topics/，做 5 类检查：
1. 一致性：worklines frontmatter status ↔ tracker 索引表（如果可解析）
2. 时效性：status 非 done/archived 且 >30 天未更新的工作线
3. 孤儿：artifact 引用的 worklines slug 不存在 / worklines 引用的 artifact slug 不存在
4. 矛盾：同一 slug 的 frontmatter 字段在多处冲突
5. 断引用：artifact location 字段指向的文件不存在

外加 coordination 元层 5 类多 agent 协作纪律检查（见 check_coordination）。

用法：
  python3 tools/health_check.py                 # 检查所有项目（按 project-registry.json 过滤）
  python3 tools/health_check.py example-project # 只检查指定项目

退出码：0 = 全部健康；1 = 发现问题
"""

import re
import sys
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_registry import load_slugs, slug_to_path  # noqa: E402


def detect_mode():
    """
    自动检测运行模式：
    - 'meta' 模式：ROOT 下有项目子目录（顶层 project-meta 仓库 / 单机本地用）
    - 'single' 模式：ROOT 自己就是一个项目（worklines/ 直接在 ROOT 下，
      用于子项目 GitHub 仓库 CI 跑健康检查时）

    项目清单：meta 模式从 shared/project-registry.json `include_in_health=True` 过滤读取。

    返回：(mode, default_targets)
    """
    if (ROOT / "worklines").is_dir():
        return "single", [ROOT.name]
    return "meta", load_slugs("health")


# 北京时间 UTC+8
TZ_BJ = timezone(timedelta(hours=8))
NOW = datetime.now(TZ_BJ)

# ─── frontmatter 解析（不依赖 PyYAML，单文件可跑） ──────────────────────


def parse_frontmatter(path: Path):
    """返回 (frontmatter dict, body str)。frontmatter 解析失败返回 ({}, body)。"""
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
        m = re.match(r"^([\w_-]+):\s*(.*)$", line)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        # 列表 [a, b, c]
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            fm[key] = (
                [x.strip() for x in inner.split(",") if x.strip()] if inner else []
            )
        # 引号包裹
        elif (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            fm[key] = val[1:-1]
        else:
            fm[key] = val
    return fm, body


# ─── 各类检查 ────────────────────────────────────────────────────


def check_project(project: str, mode: str = "meta", explicit: bool = False):
    """对单个项目做全部 5 类检查，返回问题清单。

    explicit=True 表示这是用户在命令行显式传入的 target；不存在时报 ERROR。
    explicit=False（meta 模式默认遍历）时：
      - registry 里 include_in_health=true 但目录不在 → WARN（一致性提醒）
      - 这个 WARN 不阻塞 CI，因为 monorepo 局部 clone / 部分项目尚未落地等场景合法
    """
    issues = []
    if mode == "single":
        # single 模式：ROOT 自己就是项目目录
        proj_dir = ROOT
    else:
        # meta 模式：通过 registry 把 slug 解析到实际 path（不直接 ROOT/slug）
        proj_dir = ROOT / slug_to_path(project)
    if not proj_dir.is_dir():
        if explicit:
            return [("ERROR", f"显式传入的项目 '{project}' 目录不存在：{proj_dir}")]
        return [
            (
                "WARN",
                f"[{project}] registry 启用了此项目但目录不存在：{proj_dir.relative_to(ROOT) if proj_dir.is_relative_to(ROOT) else proj_dir}"
                "（若是 monorepo 局部 clone 可忽略；否则检查 project-registry.json 与目录是否一致）",
            )
        ]

    worklines_dir = proj_dir / "worklines"
    artifacts_dir = proj_dir / "artifacts"
    topics_dir = proj_dir / "topics"

    # 收集所有 frontmatter
    worklines = {}  # slug -> (path, fm)
    artifacts = {}
    topics = {}

    for d, store, layer in [
        (worklines_dir, worklines, "worklines"),
        (artifacts_dir, artifacts, "artifacts"),
        (topics_dir, topics, "topics"),
    ]:
        if not d.is_dir():
            continue
        for p in d.rglob("*.md"):
            if "_archived" in p.parts:
                # 已归档不做时效性检查，但仍登记到 store 以避免被判孤儿
                pass
            fm, _ = parse_frontmatter(p)
            slug = fm.get("slug")
            if not slug:
                issues.append(
                    ("ERROR", f"[{layer}] {p.relative_to(ROOT)}: frontmatter 缺 slug")
                )
                continue
            if slug in store:
                issues.append(
                    (
                        "ERROR",
                        f"[{layer}] slug 重复：{slug} → {p.relative_to(ROOT)} & {store[slug][0].relative_to(ROOT)}",
                    )
                )
                continue
            store[slug] = (p, fm)

    # 检查 1+4：状态与一致性（frontmatter 自洽）
    # 当前简化版：检查 status 是否在合法值列表中
    valid_workline_status = {"active", "paused", "blocked", "done", "archived"}
    for slug, (p, fm) in worklines.items():
        st = fm.get("status")
        if st and st not in valid_workline_status:
            issues.append(
                (
                    "WARN",
                    f"[worklines/{slug}] status='{st}' 非法值（应 ∈ {valid_workline_status}）",
                )
            )

    # 检查 2：时效性
    for slug, (p, fm) in worklines.items():
        if "_archived" in p.parts:
            continue
        st = fm.get("status", "")
        if st in ("done", "archived"):
            continue
        updated = fm.get("updated", "")
        try:
            up_dt = datetime.fromisoformat(updated).replace(tzinfo=TZ_BJ)
            stale_days = (NOW - up_dt).days
            if stale_days > 30:
                issues.append(
                    (
                        "WARN",
                        f"[worklines/{slug}] {stale_days} 天未更新（status={st}, updated={updated}）",
                    )
                )
        except Exception:
            issues.append(
                (
                    "WARN",
                    f"[worklines/{slug}] frontmatter updated 字段缺失或格式错误：'{updated}'",
                )
            )

    # 检查 3：孤儿（双向引用断链）
    for slug, (p, fm) in worklines.items():
        for ref in fm.get("related_artifacts", []) or []:
            if ref not in artifacts:
                issues.append(
                    (
                        "ERROR",
                        f"[worklines/{slug}] 引用了不存在的 artifact: {ref}",
                    )
                )
        for ref in fm.get("related_topics", []) or []:
            if ref not in topics:
                issues.append(
                    (
                        "ERROR",
                        f"[worklines/{slug}] 引用了不存在的 topic: {ref}",
                    )
                )
        for ref in fm.get("deps_on", []) or []:
            if ref not in worklines:
                issues.append(
                    (
                        "ERROR",
                        f"[worklines/{slug}] 依赖了不存在的 workline: {ref}",
                    )
                )

    for slug, (p, fm) in artifacts.items():
        for ref in fm.get("related_worklines", []) or []:
            if ref not in worklines:
                issues.append(
                    (
                        "ERROR",
                        f"[artifacts/{slug}] 关联的 workline 不存在: {ref}",
                    )
                )
        for ref in fm.get("related_artifacts", []) or []:
            if ref not in artifacts:
                issues.append(
                    (
                        "ERROR",
                        f"[artifacts/{slug}] 关联的 artifact 不存在: {ref}",
                    )
                )

    for slug, (p, fm) in topics.items():
        for ref in fm.get("sourced_from", []) or []:
            if ref not in artifacts:
                issues.append(
                    (
                        "WARN",
                        f"[topics/{slug}] sourced_from 引用了不存在的 artifact: {ref}",
                    )
                )

    # 检查 5：断引用（artifact location 指向的文件）
    # 注意：location 是软引用——可能是嵌套 git、大数据 dump 等被 .gitignore
    # 排除的路径，CI checkout 看不到。因此即使不存在也只报 WARN（提醒本地用户），不阻塞 CI。
    for slug, (p, fm) in artifacts.items():
        loc = fm.get("location", "")
        if not loc:
            continue
        target = proj_dir / loc
        if not target.exists():
            target_abs = Path(loc)
            if not target_abs.is_absolute() or not target_abs.exists():
                issues.append(
                    (
                        "WARN",
                        f"[artifacts/{slug}] location 指向的文件不存在: {loc}（可能是 .gitignored 路径或本地未同步）",
                    )
                )

    return issues


# ─── 协调元层检查（多 Agent 协作，AGENTS.md §13 工程兜底第 c 项） ──────


def parse_active_md(path: Path):
    """从 active.md 抓「## 当前在跑」段下的所有 agent 登记块。
    返回 [(agent_name, fields_dict), ...]
    """
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    m = re.search(r"## 当前在跑\s*\n(.*?)(?=\n## |\n---|\Z)", text, re.DOTALL)
    if not m:
        return []
    section = m.group(1)
    blocks = re.split(r"(?=^- agent:)", section, flags=re.MULTILINE)
    registered = []
    for block in blocks:
        block = block.strip()
        if not block.startswith("- agent:"):
            continue
        fields = {}
        for line in block.splitlines():
            mm = re.match(r"^\s*(?:- )?([\w_-]+):\s*(.*)$", line)
            if mm:
                fields[mm.group(1)] = mm.group(2).strip().strip('"')
        registered.append((fields.get("agent", "?"), fields))
    return registered


def check_coordination():
    """5 类多 Agent 协作检查：
    (1) active.md 僵尸登记（last_heartbeat > 15 分钟）
    (2) 持锁 > 60 分钟未释放
    (3) conflicts.md 待裁决段有 H3 条目（ERROR）
    (4) audit.log 与 git log 对账（[claude]/[codex] commit 是否有对应 agent 条目）
    (5) 待补录块未消化（deferred 无对应 backfilled-by）
    """
    issues = []
    coord = ROOT / "coordination"
    if not coord.is_dir():
        return issues

    active_md = coord / "active.md"
    conflicts_md = coord / "conflicts.md"
    audit_log = coord / "audit.log"

    # (1)(2) active.md 僵尸 + 持锁过久
    for agent, fields in parse_active_md(active_md):
        hb = fields.get("last_heartbeat", "")
        try:
            hb_dt = datetime.strptime(hb, "%Y-%m-%d %H:%M").replace(tzinfo=TZ_BJ)
            stale_min = int((NOW - hb_dt).total_seconds() / 60)
            if stale_min > 15:
                issues.append(
                    (
                        "WARN",
                        f"[active] {agent} session last_heartbeat 已 {stale_min} 分钟未刷新（疑似僵尸登记，AGENTS.md §6）",
                    )
                )
        except Exception:
            if hb:
                issues.append(
                    (
                        "WARN",
                        f"[active] {agent} session last_heartbeat 格式错误：'{hb}'",
                    )
                )

        started = fields.get("started", "")
        files_locked = fields.get("files_locked", "")
        has_lock = bool(files_locked) and files_locked not in ("[]", "")
        try:
            st_dt = datetime.strptime(started, "%Y-%m-%d %H:%M").replace(tzinfo=TZ_BJ)
            lock_min = int((NOW - st_dt).total_seconds() / 60)
            if lock_min > 60 and has_lock:
                issues.append(
                    (
                        "WARN",
                        f"[active] {agent} session 持锁 {lock_min} 分钟未释放（建议小 commit 释放，AGENTS.md §5）",
                    )
                )
        except Exception:
            pass

    # (3) conflicts.md 未裁决条目（严格只追加：扫每个 H3，看下方有无 H4 resolved 跟随段）
    if conflicts_md.is_file():
        text = conflicts_md.read_text(encoding="utf-8")
        # 只扫"## 所有冲突"段（避开"## 条目格式"等说明段里的示例 H3）
        m = re.search(
            r"^## 所有冲突[^\n]*\n(.*?)(?=^## |\Z)", text, re.DOTALL | re.MULTILINE
        )
        section = m.group(1) if m else ""
        h3_blocks = re.split(r"(?m)^### ", section)
        for block in h3_blocks[1:]:  # h3_blocks[0] 是 H3 前的内容
            header_line = block.split("\n", 1)[0]
            has_resolved = re.search(
                r"^####\s+.+resolved", block, re.MULTILINE
            )
            if not has_resolved:
                issues.append(
                    (
                        "ERROR",
                        f"[conflicts] 未裁决真相源冲突：### {header_line.strip()}（H3 下方需追加 H4 resolved 段后才能 push）",
                    )
                )

    # (4) audit.log 与 git log 对账（最近 30 个 [claude]/[codex]/[owner] commit）
    if audit_log.is_file():
        try:
            import subprocess

            audit_text = audit_log.read_text(encoding="utf-8")
            out = subprocess.run(
                ["git", "log", "--format=%H %s", "-n", "30"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                timeout=5,
            )
            agents_seen = set()
            for line in out.stdout.splitlines():
                mm = re.match(r"^([0-9a-f]+) +\[(claude|codex|owner)\] +", line)
                if not mm:
                    continue
                sha, agent = mm.group(1), mm.group(2)
                if agent in agents_seen:
                    continue
                agents_seen.add(agent)
                if f"agent:{agent}" not in audit_text:
                    issues.append(
                        (
                            "WARN",
                            f"[audit] commit {sha[:7]} 标 [{agent}] 但 audit.log 无任何 agent:{agent} 条目",
                        )
                    )
        except Exception:
            pass

    # (5) 待补录未消化
    if audit_log.is_file():
        audit_text = audit_log.read_text(encoding="utf-8")
        for line in audit_text.splitlines():
            if "(deferred:" in line and "(backfilled-by:" not in line:
                # 简化：只报一次提醒
                issues.append(
                    (
                        "WARN",
                        f"[audit] 发现未消化的待补录条目：{line.strip()[:80]}（下一可写 agent 入场应补录，AGENTS.md §7）",
                    )
                )
                break

    return issues


# ─── 主入口 ──────────────────────────────────────────────────────


def main():
    mode, default_targets = detect_mode()
    explicit_targets = sys.argv[1:]
    targets = explicit_targets if explicit_targets else default_targets
    if mode == "single":
        print(f"  (single 模式：ROOT={ROOT.name} 即项目)")
    total_errors = 0
    total_warns = 0
    for project in targets:
        issues = check_project(project, mode=mode, explicit=bool(explicit_targets))
        print(f"\n=== {project} ===")
        if not issues:
            print("  ✅ 健康")
        else:
            issues.sort(key=lambda x: 0 if x[0] == "ERROR" else 1)
            for level, msg in issues:
                icon = "❌" if level == "ERROR" else "⚠️ "
                print(f"  {icon} [{level}] {msg}")
                if level == "ERROR":
                    total_errors += 1
                else:
                    total_warns += 1

    # 协调元层检查 —— 仅 meta 模式跑（子项目 single 模式没有 coordination/）
    if mode == "meta":
        coord_issues = check_coordination()
        print(f"\n=== coordination ===")
        if not coord_issues:
            print("  ✅ 协作纪律健康")
        else:
            coord_issues.sort(key=lambda x: 0 if x[0] == "ERROR" else 1)
            for level, msg in coord_issues:
                icon = "❌" if level == "ERROR" else "⚠️ "
                print(f"  {icon} [{level}] {msg}")
                if level == "ERROR":
                    total_errors += 1
                else:
                    total_warns += 1

    print(f"\n总计：{total_errors} 个 ERROR + {total_warns} 个 WARN")
    sys.exit(1 if total_errors > 0 else 0)


if __name__ == "__main__":
    main()
