#!/usr/bin/env python3
"""
PWSI 查询入口 — SQLite FTS5 索引 + 结构化查询。

索引位置：tools/.index.db（gitignored）
索引内容：所有项目 worklines/ artifacts/ topics/ + log.md 的 frontmatter + 正文
分词器：trigram（对中文 substring 友好，无需额外依赖）

每次跑前自动检查索引是否过期（任意 markdown mtime > 索引 mtime → 重建）。

用法：
  query.py "搜索词"                              # 全文检索
  query.py "搜索词" --project example-project    # 限定项目
  query.py --workline workline-foo               # 取工作线完整上下文（worklines + 关联 artifacts + topics）
  query.py --artifact artifact-foo
  query.py --ready                               # 列出无阻塞、可立即开工的活跃工作线
  query.py --status active                       # 按 status 过滤
  query.py --priority P0
  query.py --layer artifacts                     # 限定层级
  query.py --rebuild                             # 强制重建索引
  query.py --stats                               # 索引统计

退出码：0 = 有结果或正常；1 = 无结果
"""

import argparse
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_registry import load_slugs, slug_to_path  # noqa: E402

DB_PATH = ROOT / "tools" / ".index.db"
LAYERS = ["worklines", "artifacts", "topics"]


def detect_mode_and_projects():
    """meta 模式：ROOT 下有项目子目录；single 模式：ROOT 自己就是项目。

    项目清单从 shared/project-registry.json `include_in_query=True` 读取。
    """
    if (ROOT / "worklines").is_dir():
        return "single", [ROOT.name]
    return "meta", load_slugs("query")


_MODE, PROJECTS = detect_mode_and_projects()

# ─── frontmatter 解析 ────────────────────────────────────────────────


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


# ─── 索引管理 ───────────────────────────────────────────────────────


def collect_all_markdown():
    """遍历所有项目的 worklines/artifacts/topics + log.md，返回 (path, proj, layer, fm, body, mtime) 列表"""
    out = []
    for proj in PROJECTS:
        proj_dir = ROOT if _MODE == "single" else (ROOT / slug_to_path(proj))
        if not proj_dir.is_dir():
            continue
        # 三层
        for layer in LAYERS:
            ldir = proj_dir / layer
            if not ldir.is_dir():
                continue
            for p in ldir.rglob("*.md"):
                fm, body = parse_frontmatter(p)
                out.append((p, proj, layer, fm, body, p.stat().st_mtime))
        # log.md 单文件作为特殊层
        log_p = proj_dir / "log.md"
        if log_p.is_file():
            fm, body = parse_frontmatter(log_p)
            out.append((log_p, proj, "log", fm, body, log_p.stat().st_mtime))
        # tracker.md 也索引（虽然是派生视图，但是入口快照值得检索）
        tracker_p = proj_dir / "tracker.md"
        if tracker_p.is_file():
            fm, body = parse_frontmatter(tracker_p)
            out.append((tracker_p, proj, "tracker", fm, body, tracker_p.stat().st_mtime))
    return out


def collect_markdown_paths():
    """与 collect_all_markdown 同一份文件清单，但**只收路径不读内容**——供 stale 检测用。

    旧实现的 stale 检测直接调 collect_all_markdown()，于是每次查询都要全量 read_text +
    解析 frontmatter（I/O 成本约等于重建一次索引），把「查询比 grep 便宜」这个前提抵消掉了。
    """
    out = []
    for proj in PROJECTS:
        proj_dir = ROOT if _MODE == "single" else (ROOT / slug_to_path(proj))
        if not proj_dir.is_dir():
            continue
        for layer in LAYERS:
            ldir = proj_dir / layer
            if ldir.is_dir():
                out.extend(ldir.rglob("*.md"))
        for name in ("log.md", "tracker.md"):
            f = proj_dir / name
            if f.is_file():
                out.append(f)
    return out


def index_is_stale():
    """过期判定三条：

    1. `.index.db` 不存在 → 过期
    2. 任何 markdown mtime > 索引 mtime → 过期
    3. **文件集合与索引内 meta.path 集合不一致（新增 / 删除 / 改名）→ 过期**
       —— 只看 mtime 的话，删除与改名不会改变任何存量文件的 mtime，
          被删掉的文档会永久留在索引里继续被检索到。
    """
    if not DB_PATH.exists():
        return True
    db_mtime = DB_PATH.stat().st_mtime
    paths = collect_markdown_paths()
    for p in paths:
        if p.stat().st_mtime > db_mtime:
            return True
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        indexed = {row[0] for row in conn.execute("SELECT path FROM meta")}
        conn.close()
    except sqlite3.Error:
        return True  # 索引损坏 → 重建
    current = {str(p.relative_to(ROOT)) for p in paths}
    return indexed != current


def build_index(verbose=True):
    """全量重建索引（原子化：build 到 tmp 文件后 os.replace 切换，避免并发崩库）

    现象历史：原版 `DB_PATH.unlink() + connect` 原地建库，两个进程并发跑 query.py
    会出现一个删库 + 另一个 connect 已建好 → `sqlite3.OperationalError: table docs
    already exists`。tmp + atomic rename 后，多进程并发 build 各自落自己的 tmp，
    最后 os.replace 是 POSIX 原子操作，至少一个完整版会被保留。
    """
    tmp_path = DB_PATH.parent / f".index.db.tmp.{os.getpid()}"
    if tmp_path.exists():
        tmp_path.unlink()
    conn = sqlite3.connect(tmp_path)
    conn.executescript(
        """
        CREATE VIRTUAL TABLE docs USING fts5(
            slug,
            layer,
            project,
            status,
            priority,
            phase,
            title,
            tags,
            related,
            body,
            tokenize = 'trigram'
        );
        CREATE TABLE meta (
            slug TEXT,
            layer TEXT,
            project TEXT,
            path TEXT,
            status TEXT,
            priority TEXT,
            deps_on TEXT,
            related_worklines TEXT,
            related_artifacts TEXT,
            related_topics TEXT,
            sourced_from TEXT,
            updated TEXT,
            PRIMARY KEY (slug, layer, project)
        );
        """
    )
    docs = collect_all_markdown()
    for p, proj, layer, fm, body, _mtime in docs:
        slug = fm.get("slug", p.stem)
        title = fm.get("display") or fm.get("title", "")
        tags = " ".join(fm.get("tags", []) or [])
        related = " ".join(
            (fm.get("related_worklines", []) or [])
            + (fm.get("related_artifacts", []) or [])
            + (fm.get("related_topics", []) or [])
            + (fm.get("sourced_from", []) or [])
            + (fm.get("deps_on", []) or [])
        )
        conn.execute(
            "INSERT INTO docs(slug, layer, project, status, priority, phase, title, tags, related, body) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                slug,
                layer,
                proj,
                fm.get("status", ""),
                fm.get("priority", ""),
                fm.get("phase", ""),
                title,
                tags,
                related,
                body,
            ),
        )
        if layer in LAYERS:  # tracker / log 不进 meta 表
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    slug,
                    layer,
                    proj,
                    str(p.relative_to(ROOT)),
                    fm.get("status", ""),
                    fm.get("priority", ""),
                    ",".join(fm.get("deps_on", []) or []),
                    ",".join(fm.get("related_worklines", []) or []),
                    ",".join(fm.get("related_artifacts", []) or []),
                    ",".join(fm.get("related_topics", []) or []),
                    ",".join(fm.get("sourced_from", []) or []),
                    fm.get("updated", ""),
                ),
            )
    conn.commit()
    n = conn.execute("SELECT count(*) FROM docs").fetchone()[0]
    conn.close()
    os.replace(tmp_path, DB_PATH)  # POSIX 原子切换
    if verbose:
        print(f"  ✓ 索引重建完成（{n} 个文档）")


def ensure_fresh_index(verbose=False):
    if index_is_stale():
        if verbose:
            print("  (索引过期，重建中…)")
        build_index(verbose=verbose)


# ─── 查询命令 ───────────────────────────────────────────────────────


def cmd_search(keyword, project=None, layer=None, limit=20):
    ensure_fresh_index()
    conn = sqlite3.connect(DB_PATH)
    where = ["docs MATCH ?"]
    params = [keyword]
    if project:
        where.append("project = ?")
        params.append(project)
    if layer:
        where.append("layer = ?")
        params.append(layer)
    sql = f"""
        SELECT slug, layer, project, status,
               snippet(docs, 9, '〚', '〛', '…', 30) AS sn,
               rank
        FROM docs
        WHERE {' AND '.join(where)}
        ORDER BY rank
        LIMIT ?
    """
    params.append(limit)
    fallback_used = False
    try:
        rows = list(conn.execute(sql, params))
    except sqlite3.OperationalError:
        rows = []  # FTS5 语法错（如查询包含特殊字符）
    # FTS5 trigram 对 < 3 字符的中文查询无效。fallback 到 LIKE %k%
    if not rows and len(keyword) < 3:
        fallback_used = True
        like_where = ["body LIKE ? OR title LIKE ? OR slug LIKE ?"]
        like_params = [f"%{keyword}%"] * 3
        if project:
            like_where.append("project = ?")
            like_params.append(project)
        if layer:
            like_where.append("layer = ?")
            like_params.append(layer)
        like_sql = f"""
            SELECT slug, layer, project, status, substr(body, 1, 80), 0
            FROM docs WHERE {' AND '.join(like_where)} LIMIT ?
        """
        like_params.append(limit)
        rows = list(conn.execute(like_sql, like_params))

    if not rows:
        print(f"  （无结果：'{keyword}'）")
        if len(keyword) < 3:
            print(f"  💡 提示：trigram 索引对 < 3 字符的中文查询有限。试试更具体的词。")
        return 1
    tag = " (LIKE 兜底)" if fallback_used else ""
    print(f"  找到 {len(rows)} 条匹配{tag}：\n")
    for slug, layer, project, status, sn, _rank in rows:
        st = f"[{status}]" if status else ""
        print(f"  ▸ {project}/{layer}/{slug} {st}")
        print(f"      {sn}\n")
    return 0


def _extract_section(body, heading):
    """从 markdown body 抓 `## heading` 段（到下一个 `## ` 或文档结束）。"""
    m = re.search(
        rf"^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)",
        body,
        re.DOTALL | re.MULTILINE,
    )
    return m.group(1).strip() if m else ""


def cmd_workline(slug, full=False):
    """取工作线上下文：自身 + 关联 artifacts + 关联 topics。

    默认输出"定位器"信息（路径 + 关联 slug）。
    --full 加上工作线"当前状态"+"下一步"段、各 artifact 标题与摘要——
    适合 agent 做二次创作 query 时一次性拿全可读上下文。
    """
    ensure_fresh_index()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT project, path, related_artifacts, related_topics, deps_on, status, priority, updated "
        "FROM meta WHERE slug = ? AND layer = 'worklines'",
        (slug,),
    ).fetchone()
    if not row:
        print(f"  ⚠️  未找到工作线：{slug}")
        return 1
    project, path, rel_arts, rel_tops, deps, status, priority, updated = row
    print(f"  📍 工作线：{slug}（{project}）")
    print(f"     status={status} priority={priority} updated={updated}")
    print(f"     文件：{path}")
    if deps:
        print(f"     依赖：{deps}")
    print()

    # --full：从 docs 表取工作线正文，抽"当前状态"+"下一步"段
    if full:
        wl_body_row = conn.execute(
            "SELECT body FROM docs WHERE slug = ? AND layer = 'worklines' AND project = ?",
            (slug, project),
        ).fetchone()
        if wl_body_row and wl_body_row[0]:
            body = wl_body_row[0]
            cur = _extract_section(body, "当前状态")
            nxt = _extract_section(body, "下一步")
            if cur:
                print("  ── 当前状态 ─────────────────")
                for line in cur.splitlines():
                    print(f"    {line}")
                print()
            if nxt:
                print("  ── 下一步 ───────────────────")
                for line in nxt.splitlines():
                    print(f"    {line}")
                print()

    # 读侧双向合并：worklines 侧的正向边 ∪ artifacts 侧 related_worklines 声明的反向边。
    # 反向回填是「建议非强制」（见 shared/templates/README.md），漏填就不该影响检索——
    # 否则 `--workline X` 与 `grep related_worklines` 会给出两个不同的答案。
    forward = [a.strip() for a in (rel_arts or "").split(",") if a.strip()]
    backward = [
        r[0]
        for r in conn.execute(
            "SELECT slug FROM meta WHERE layer = 'artifacts' "
            "AND (',' || REPLACE(related_worklines, ' ', '') || ',') LIKE ?",
            (f"%,{slug},%",),
        )
    ]
    merged_arts = forward + [b for b in backward if b not in forward]
    reverse_only = {b for b in backward if b not in forward}

    if merged_arts:
        print(f"  📦 关联产出（artifacts）：")
        for a in merged_arts:
            mark = "  （反向声明）" if a in reverse_only else ""
            r = conn.execute(
                "SELECT path, status FROM meta WHERE slug = ? AND layer = 'artifacts'",
                (a,),
            ).fetchone()
            if r:
                print(f"     • {a} [{r[1]}]  ({r[0]}){mark}")
                if full:
                    # 取 artifact 的 title + 摘要段
                    a_row = conn.execute(
                        "SELECT title, body FROM docs WHERE slug = ? AND layer = 'artifacts'",
                        (a,),
                    ).fetchone()
                    if a_row:
                        title, a_body = a_row
                        if title:
                            print(f"         title: {title}")
                        summary = _extract_section(a_body or "", "摘要")
                        if summary:
                            for line in summary.splitlines()[:5]:
                                print(f"         {line}")
            else:
                print(f"     • {a}  ⚠️  (未找到，可能引用断)")
        if reverse_only:
            print(f"     （其中 {len(reverse_only)} 条是 artifacts 侧反向声明的，"
                  f"worklines frontmatter 未回填——不是错误，见 shared/templates/README.md）")
        print()
    if rel_tops:
        print(f"  💡 关联知识（topics）：")
        for t in rel_tops.split(","):
            t = t.strip()
            r = conn.execute(
                "SELECT path FROM meta WHERE slug = ? AND layer = 'topics'",
                (t,),
            ).fetchone()
            print(f"     • {t}  ({r[0] if r else '⚠️ 未找到'})")
    if not full:
        print()
        print("  💡 加 --full 输出工作线「当前状态」+「下一步」段 + artifact 标题/摘要")
    return 0


def cmd_artifact(slug):
    ensure_fresh_index()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT project, path, related_worklines, related_artifacts, status, updated "
        "FROM meta WHERE slug = ? AND layer = 'artifacts'",
        (slug,),
    ).fetchone()
    if not row:
        print(f"  ⚠️  未找到产出：{slug}")
        return 1
    project, path, rel_wls, rel_arts, status, updated = row
    print(f"  📦 产出：{slug}（{project}）  status={status} updated={updated}")
    print(f"     文件：{path}")
    if rel_wls:
        print(f"     来源工作线：{rel_wls}")
    if rel_arts:
        print(f"     关联产出：{rel_arts}")

    # 🔗 入边：哪些 worklines 的 related_artifacts 声明了本 slug（反向的另一半）
    inbound = [
        r[0]
        for r in conn.execute(
            "SELECT slug FROM meta WHERE layer = 'worklines' "
            "AND (',' || REPLACE(related_artifacts, ' ', '') || ',') LIKE ?",
            (f"%,{slug},%",),
        )
    ]
    declared = {w.strip() for w in (rel_wls or "").split(",") if w.strip()}
    if inbound:
        print(f"     🔗 被引用（worklines 侧声明）：{', '.join(inbound)}")
        missing = declared - set(inbound)
        if missing:
            print(f"        （本卡声明了 {', '.join(sorted(missing))} 但对方未回填——单向边，不是错误）")
    elif declared:
        print(f"        （本卡声明的来源工作线均未回填 related_artifacts——单向边，不是错误）")
    return 0


def cmd_ready():
    """列出无阻塞、可立即开工的活跃工作线"""
    ensure_fresh_index()
    conn = sqlite3.connect(DB_PATH)
    actives = list(
        conn.execute(
            "SELECT slug, project, deps_on, priority, updated "
            "FROM meta WHERE layer = 'worklines' AND status = 'active'"
        )
    )
    # 收集所有非 done/archived 的 worklines slug 集合
    blocking_slugs = set(
        r[0]
        for r in conn.execute(
            "SELECT slug FROM meta WHERE layer = 'worklines' AND status NOT IN ('done','archived')"
        )
    )
    ready = []
    for slug, project, deps, priority, updated in actives:
        deps_list = [d.strip() for d in (deps or "").split(",") if d.strip()]
        active_deps = [d for d in deps_list if d in blocking_slugs]
        if not active_deps:
            ready.append((priority or "P3", slug, project, updated))
    if not ready:
        print("  （暂无无阻塞且 status=active 的工作线 — 所有活跃工作线都有依赖未完成）")
        return 1
    ready.sort()
    print(f"  🟢 可立即开工的工作线（{len(ready)} 条）：\n")
    for priority, slug, project, updated in ready:
        print(f"  ▸ [{priority}] {project}/{slug}  (updated: {updated})")
    return 0


def cmd_filter(status=None, priority=None, layer=None, project=None):
    ensure_fresh_index()
    conn = sqlite3.connect(DB_PATH)
    where = []
    params = []
    if status:
        where.append("status = ?")
        params.append(status)
    if priority:
        where.append("priority = ?")
        params.append(priority)
    if layer:
        where.append("layer = ?")
        params.append(layer)
    if project:
        where.append("project = ?")
        params.append(project)
    if not where:
        print("  ⚠️  --status / --priority / --layer / --project 至少一个")
        return 1
    sql = f"SELECT slug, layer, project, status, priority, updated FROM meta WHERE {' AND '.join(where)} ORDER BY priority, slug"
    rows = list(conn.execute(sql, params))
    if not rows:
        print("  （无匹配）")
        return 1
    print(f"  匹配 {len(rows)} 条：\n")
    for slug, layer, project, status, priority, updated in rows:
        print(f"  ▸ [{priority or '—'}] {project}/{layer}/{slug}  [{status}]  updated={updated}")
    return 0


def cmd_stats():
    ensure_fresh_index()
    conn = sqlite3.connect(DB_PATH)
    total = conn.execute("SELECT count(*) FROM docs").fetchone()[0]
    by_layer = conn.execute(
        "SELECT layer, count(*) FROM docs GROUP BY layer ORDER BY 2 DESC"
    ).fetchall()
    by_proj = conn.execute(
        "SELECT project, count(*) FROM docs GROUP BY project ORDER BY 2 DESC"
    ).fetchall()
    by_status = conn.execute(
        "SELECT status, count(*) FROM meta WHERE layer='worklines' GROUP BY status"
    ).fetchall()
    print(f"  索引：{DB_PATH}")
    print(f"  总文档：{total}")
    print(f"  分层：{dict(by_layer)}")
    print(f"  分项目：{dict(by_proj)}")
    print(f"  worklines status 分布：{dict(by_status)}")
    print(f"  索引大小：{DB_PATH.stat().st_size / 1024:.1f} KB")
    return 0


# ─── 主入口 ──────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="PWSI query 工具")
    parser.add_argument("keyword", nargs="?", help="全文检索关键词")
    parser.add_argument("--workline", metavar="SLUG", help="取工作线上下文（默认定位器；加 --full 输出正文段）")
    parser.add_argument("--full", action="store_true", help="--workline 时一并输出当前状态 + 下一步段 + artifact 摘要")
    parser.add_argument("--artifact", metavar="SLUG", help="取产出元卡")
    parser.add_argument("--ready", action="store_true", help="列出可立即开工的工作线")
    parser.add_argument("--status", help="按 status 过滤（active/paused/blocked/done/archived）")
    parser.add_argument("--priority", help="按 priority 过滤（P0/P1/P2）")
    parser.add_argument("--layer", help="按 layer 过滤（worklines/artifacts/topics）")
    parser.add_argument("--project", help="按 project 过滤（按 project-registry.json 的 slug）")
    parser.add_argument("--rebuild", action="store_true", help="强制重建索引")
    parser.add_argument("--stats", action="store_true", help="索引统计信息")
    parser.add_argument("--limit", type=int, default=20, help="检索返回数量上限")
    args = parser.parse_args()

    if args.rebuild:
        print("  强制重建索引…")
        build_index(verbose=True)

    print(f"=== query.py ===")

    if args.stats:
        sys.exit(cmd_stats())
    if args.workline:
        sys.exit(cmd_workline(args.workline, full=args.full))
    if args.artifact:
        sys.exit(cmd_artifact(args.artifact))
    if args.ready:
        sys.exit(cmd_ready())
    # 结构化过滤
    if args.status or args.priority or (args.layer and not args.keyword):
        sys.exit(cmd_filter(status=args.status, priority=args.priority, layer=args.layer, project=args.project))
    # 全文检索
    if args.keyword:
        sys.exit(cmd_search(args.keyword, project=args.project, layer=args.layer, limit=args.limit))
    parser.print_help()
    sys.exit(0)


if __name__ == "__main__":
    main()
