#!/usr/bin/env python3
"""
PWSI 健康检查脚本

扫描各项目的 worklines/ artifacts/ topics/。三组检查，分节输出：

【结构组】5 类：
1. 一致性：worklines frontmatter status ↔ tracker 索引表（如果可解析）
2. 时效性：status 非 done/archived 且 >30 天未更新的工作线
3. 孤儿：artifact 引用的 worklines slug 不存在 / worklines 引用的 artifact slug 不存在
4. 矛盾：同一 slug 的 frontmatter 字段在多处冲突
5. 断引用：artifact location 字段指向的文件不存在

【协作组】10 类多 agent 协作纪律检查（见 check_coordination），仅 meta 模式跑。

【运营组】4 类管理健康检查（见 check_operational）。
    **0 结构 WARN ≠ 管理健康**——三层结构可以完全自洽，同时周报三周没写、
    blocked 工作线挂两个月没人复核。两组分节输出，`--structural` 可跳过运营组。

用法：
  python3 tools/health_check.py                  # 全部三组
  python3 tools/health_check.py --structural     # 只跑结构 + 协作组（CI / pre-commit 用）
  python3 tools/health_check.py example-project  # 只检查指定项目

退出码：0 = 全部健康（无 ERROR）；1 = 发现 ERROR
"""

import re
import sys
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_registry import load_slugs, slug_to_path, load_paths  # noqa: E402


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


# 北京时间 UTC+8（不在东八区就改这里，见 shared/templates/README.md「时间戳约定」）
TZ_BJ = timezone(timedelta(hours=8))
NOW = datetime.now(TZ_BJ)

# ─── agent 名单（AGENTS.md §9 的第 3 类落点） ───────────────────────
# ⚠️ 改这里时必须同步 AGENTS.md §9 的「12 类扩面清单」全部 12 处。
#    `tools/tests/test_agent_identity.py` 会逐类断言——先跑它看哪一类会红。
KNOWN_AGENTS = ("claude", "codex", "owner")

# audit.log 格式 lint 的生效起点：早于此日期的历史条目不追溯
# （只追加层不能改写历史，所以只能向前生效）
AUDIT_LINT_SINCE = "2026-05-15"

# enter/exit 缺 session 字段的豁免表（键 = 条目的 "YYYY-MM-DD HH:mm" 前缀）。
# 用于确实拿不到 session id 的条目（例如从别处 backfill 的历史条目）。
# 加条目前先想清楚：豁免的是「拿不到」，不是「懒得写」。
SESSION_FIELD_EXEMPT = set()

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
        val = re.sub(r"\s+#\s.*$", "", val).strip()  # 剥 YAML 行内注释（4 份解析器同步改）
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
    """多 Agent 协作检查（AGENTS.md §13 第三层兜底）：

    (1) active.md 僵尸登记（last_heartbeat > 15 分钟）
    (2) 持锁 > 60 分钟未释放
    (3) conflicts.md 未裁决 H3 条目（ERROR）
    (4) audit.log 与 git log 对账（[claude]/[codex]/[owner] commit 是否有对应 agent 条目）
    (5) 待补录块未消化（deferred 无对应 backfilled-by）
    (6) audit.log 格式 lint + enter/exit 缺 session 字段
    (7) 子目录 AGENTS.md 「父契约桥接段」完整性（ERROR）
    (8) 各仓 .git/hooks 与 tools/git-hooks/ 逐字节对账（抓 sync_tools.sh 分发漂移）
    (9) 会话末 hook 注册存在性（Claude Code 的 Stop hook；其他 CLI 按需扩展）
    (10) handoff/ 未归档堆积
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

    # (6) audit.log 格式 lint + enter/exit 缺 session 字段
    #     格式：YYYY-MM-DD HH:mm | agent:X | type:Y | <payload>
    #     缺 session 的 enter/exit 此前会让「配对检查」静默跳过——漏检比误报更贵，
    #     所以宁可 WARN；确实无法带 session 的条目收进 SESSION_FIELD_EXEMPT 豁免表。
    if audit_log.is_file():
        bad_format = 0
        missing_session = []
        for ln, line in enumerate(audit_log.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line < AUDIT_LINT_SINCE:      # 早于 lint 生效日的历史条目不追溯
                continue
            m = re.match(
                r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2} \| agent:(\S+) \| type:(\w+)\b", line
            )
            if not m:
                bad_format += 1
                continue
            agent, etype = m.group(1), m.group(2)
            if agent not in KNOWN_AGENTS:
                issues.append(
                    ("WARN", f"[audit] L{ln} 未知 agent 身份 'agent:{agent}'（名单见 AGENTS.md §9）")
                )
            if etype in ("enter", "exit") and "session:" not in line:
                if line[:16] not in SESSION_FIELD_EXEMPT:
                    missing_session.append(ln)
        if bad_format:
            issues.append(
                ("WARN", f"[audit] {bad_format} 行不符合 `YYYY-MM-DD HH:mm | agent:X | type:Y | …` 格式")
            )
        if missing_session:
            shown = ", ".join(f"L{n}" for n in missing_session[:5])
            issues.append(
                ("WARN", f"[audit] {len(missing_session)} 条 enter/exit 缺 session 字段（{shown}）"
                         f"——缺它会让 enter/exit 配对检查静默跳过")
            )

    # (7) 子目录 AGENTS.md 「父契约桥接段」完整性（AGENTS.md 分层导航段）
    #     多数 CLI 不跨 git root 加载上层 AGENTS.md——桥接段没了，那个 agent 就在无契约状态下动手。
    for sub in sorted(ROOT.rglob("AGENTS.md")):
        if sub == ROOT / "AGENTS.md":
            continue
        rel = sub.relative_to(ROOT)
        if any(part in (".git", "node_modules", ".venv") for part in rel.parts):
            continue
        text = sub.read_text(encoding="utf-8", errors="replace")
        missing = [
            name
            for name, kw in (
                ("父契约桥接段", "父契约桥接"),
                ("协作纪律引用", "多 Agent 协作纪律"),
                ("红线引用", "行为红线"),
                ("教训引用", "反复发生的教训"),
            )
            if kw not in text
        ]
        if missing:
            issues.append(
                ("ERROR", f"[bridge] {rel} 缺：{' / '.join(missing)}"
                          f"（子目录 AGENTS.md 必须桥接回顶层契约，样板见顶层 AGENTS.md 分层导航段）")
            )

    # (8) git-hooks 分发漂移：各仓 .git/hooks/<name> 与 tools/git-hooks/<name> 逐字节对账
    #     sync_tools.sh 忘了跑的话，子仓的 hook 会停在旧版本——静默漏检，比没有 hook 更危险。
    hooks_src = ROOT / "tools" / "git-hooks"
    if hooks_src.is_dir():
        repos = [ROOT] + [ROOT / pth for pth in load_paths()]
        for repo in repos:
            gh = repo / ".git" / "hooks"
            if not gh.is_dir():
                continue
            for src in sorted(hooks_src.iterdir()):
                if not src.is_file():
                    continue
                dst = gh / src.name
                if not dst.exists():
                    continue          # 没装就不算漂移（install_hooks.sh 的事）
                try:
                    if dst.resolve() == src.resolve():
                        continue      # symlink 到源文件，永远同步
                    if dst.read_bytes() != src.read_bytes():
                        issues.append(
                            ("WARN", f"[hooks] {repo.name}/.git/hooks/{src.name} 与 tools/git-hooks/ 不一致"
                                     f"——跑 `bash tools/install_hooks.sh` 或 `bash tools/sync_tools.sh`")
                        )
                except OSError:
                    pass

    # (9) 会话末 hook 注册存在性（AGENTS.md §13 第四层兜底）
    #     hook 配置多在用户目录、不进 git、换机器就丢——掉线只能靠这里发现。
    #     模板只查 Claude Code；接入别的 CLI 时按 §9 的第 11 类在这里加分支。
    if (ROOT / "tools" / "session_reflect.py").is_file():
        cc_settings = ROOT / ".claude" / "settings.local.json"
        if cc_settings.is_file():
            try:
                import json as _json
                hooks = _json.loads(cc_settings.read_text(encoding="utf-8")).get("hooks", {})
                blob = _json.dumps(hooks, ensure_ascii=False)
                if "session_reflect.py" not in blob:
                    issues.append(
                        ("WARN", "[hook] Claude Code Stop hook 未注册 session_reflect.py"
                                 "——AGENTS.md §13 第四层兜底已掉线")
                    )
            except Exception as e:
                issues.append(("WARN", f"[hook] .claude/settings.local.json 解析失败：{e}"))
        else:
            print("  (会话末 hook 检查跳过：.claude/settings.local.json 不在本机)")

    # (10) handoff/ 未归档堆积
    #      消化后不 git mv 到 _archived/ 的话，例行任务每天都会重新扫到并重复 ack。
    hd = coord / "handoff"
    if hd.is_dir():
        live = [f for f in hd.glob("*.md") if f.name != "README.md"]
        if len(live) > 8:
            issues.append(
                ("WARN", f"[handoff] {len(live)} 份 handoff 未归档"
                         f"——消化后应 git mv 到 handoff/_archived/（AGENTS.md §1）")
            )

    return issues


def check_operational(targets, mode):
    """运营健康检查组（AGENTS.md §13）。

    **0 结构 WARN ≠ 管理健康。** 三层结构可以完全自洽，同时周报三周没写、
    两条 blocked 工作线挂了两个月没人复核。这两类问题的处置方式完全不同，
    混在一张列表里会互相淹没——所以单独一节输出，`--structural` 可整组跳过。

    (op1) 正式周报新鲜度（**不被 drafts 遮蔽**——有草稿不等于有周报）
    (op2) drafts 堆积（草稿生成了但没人定稿）
    (op3) paused / blocked 工作线复核到期（frontmatter 可选字段 next_review）
    (op4) 派生看板数据新鲜度（没有看板目录就跳过）
    """
    issues = []

    # (op1)(op2) 周报
    wr = ROOT / "weekly-reports"
    if wr.is_dir():
        finals = [f for f in wr.rglob("*.md") if "drafts" not in f.parts and f.name != "README.md"]
        drafts = [f for f in wr.rglob("drafts/*.md")]
        if finals:
            newest = max(f.stat().st_mtime for f in finals)
            age = int((NOW.timestamp() - newest) / 86400)
            if age > 14:
                issues.append(
                    ("WARN", f"[op] 最新正式周报已 {age} 天未更新"
                             f"（{len(drafts)} 份草稿不算数——草稿≠周报）")
                )
        elif drafts:
            issues.append(("WARN", f"[op] 只有 {len(drafts)} 份草稿、无任何正式周报"))
        if len(drafts) > 3:
            issues.append(("WARN", f"[op] weekly-reports/drafts/ 堆积 {len(drafts)} 份未定稿草稿"))

    # (op3) paused / blocked 复核到期
    for project in targets:
        proj_dir = ROOT if mode == "single" else (ROOT / slug_to_path(project))
        wdir = proj_dir / "worklines"
        if not wdir.is_dir():
            continue
        for f in sorted(wdir.glob("*.md")):
            fm = parse_frontmatter(f)[0]
            status = fm.get("status", "")
            if status not in ("paused", "blocked"):
                continue
            slug = fm.get("slug", f.stem)
            nr = fm.get("next_review", "")
            if nr:
                try:
                    due = datetime.strptime(nr, "%Y-%m-%d").replace(tzinfo=TZ_BJ)
                    over = int((NOW - due).total_seconds() / 86400)
                    if over >= 0:
                        issues.append(
                            ("WARN", f"[op] {project}/{slug} ({status}) next_review {nr} 已到期 {over} 天"
                                     f"——复核后三选一：重启 / 转 archived / 推后 next_review")
                        )
                except ValueError:
                    issues.append(("WARN", f"[op] {project}/{slug} next_review 格式错误：'{nr}'"))
            else:
                # 未设 next_review → 回退默认阈值
                upd = fm.get("updated", "")
                limit = 14 if status == "blocked" else 30
                try:
                    d = datetime.strptime(upd, "%Y-%m-%d").replace(tzinfo=TZ_BJ)
                    days = int((NOW - d).total_seconds() / 86400)
                    if days > limit:
                        issues.append(
                            ("WARN", f"[op] {project}/{slug} ({status}) 已 {days} 天未动（阈值 {limit}）"
                                     f"——设个 next_review 或做次复核")
                        )
                except ValueError:
                    pass

    # (op4) 派生看板新鲜度（可选：没有看板就跳过）
    for cand in (ROOT / "dashboard" / "src" / "data" / "dashboard.json",
                 ROOT / "dashboard" / "dashboard.json"):
        if cand.is_file():
            age = int((NOW.timestamp() - cand.stat().st_mtime) / 86400)
            if age > 7:
                issues.append(("WARN", f"[op] 看板派生数据已 {age} 天未重渲：{cand.relative_to(ROOT)}"))
            break

    return issues


# ─── 主入口 ──────────────────────────────────────────────────────


def _emit(title, issues, counters):
    """打印一组检查结果并累加计数。"""
    print(f"\n=== {title} ===")
    if not issues:
        print("  ✅ 健康")
        return
    issues.sort(key=lambda x: 0 if x[0] == "ERROR" else 1)
    for level, msg in issues:
        icon = "❌" if level == "ERROR" else "⚠️ "
        print(f"  {icon} [{level}] {msg}")
        counters["ERROR" if level == "ERROR" else "WARN"] += 1


def main():
    argv = [a for a in sys.argv[1:] if a != "--structural"]
    structural_only = "--structural" in sys.argv[1:]
    mode, default_targets = detect_mode()
    explicit_targets = argv
    targets = explicit_targets if explicit_targets else default_targets
    if mode == "single":
        print(f"  (single 模式：ROOT={ROOT.name} 即项目)")
    c = {"ERROR": 0, "WARN": 0}

    # ── 结构组 ──
    for project in targets:
        _emit(project, check_project(project, mode=mode, explicit=bool(explicit_targets)), c)

    # ── 协作组 —— 仅 meta 模式跑（子项目 single 模式没有 coordination/）──
    if mode == "meta":
        _emit("coordination", check_coordination(), c)

    # ── 运营组 —— 0 结构 WARN ≠ 管理健康，所以单独一节 ──
    if structural_only:
        print("\n=== operational ===\n  (跳过：--structural)")
    else:
        _emit("operational", check_operational(targets, mode), c)

    print(f"\n总计：{c['ERROR']} 个 ERROR + {c['WARN']} 个 WARN")
    sys.exit(1 if c["ERROR"] > 0 else 0)


if __name__ == "__main__":
    main()
