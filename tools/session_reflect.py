#!/usr/bin/env python3
"""
session_reflect.py — 会话末后置反思脚本（**agent-agnostic**）

定位（AGENTS.md §13 第四层兜底）：
    在 context 还新鲜的时候，回顾这次会话发生了什么，把「值得人确认一下」的事顶到眼前。
    它**不写任何真相源**——只提示。人始终留在 curation 环里。

行为：
    扫描本会话期间追加到 coordination/audit.log 的条目（按行号游标 + 时间戳增量），
    三种情况下输出提示：

    1. 出现 capability_decline 条目 → 提示是否归档到 AGENTS.md「反复发生的教训」段
    2. write 条目触碰只追加段但摘要里带「覆盖 / 重写 / rewrite / overwrite」→ 警告（红线 8）
    3. 本轮新出现的 worklines/<slug>.md 缺「关键里程碑」表 → 提示补

    无事 → **静默退出**（不打扰）。

退出码：
    始终 0（hook 不阻断会话），通过 stdout 输出。

怎么注册（各 CLI 机制不同，跑的是同一个脚本）：
    - Claude Code   → .claude/settings.local.json 的 `Stop` hook
    - 其他 CLI      → 各自的 SessionEnd / on_session_end 机制（command / shell 类型）

    agent-agnostic 的实现要点：ROOT 由 __file__ 自定位（不依赖 cwd）；
    session_id 游标**分键**存储——payload 拿不到 session_id 时回退 `_global`。
    游标不分键的话，并发多会话中先结束的那个会把后一个的新增行标记为已消费。

    ⚠️ hook 配置多在用户目录、**不进 git、换机器会丢**。
       掉线由 health_check.py 的「会话末 hook 注册存在性」检查兜底。

性能约束：
    必须在 200ms 内完成，避免拖慢会话结束。它**不替代** health_check.py
    （后者广度大、耗时秒级）——校验器与提醒器是两件事，不要混。
"""
import sys
import re
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIT_LOG = ROOT / "coordination" / "audit.log"
STATE_FILE = ROOT / ".claude" / ".session_reflect_state.json"   # git-ignored 本地状态


def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_state(state):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def get_session_id():
    """hook 经 stdin 收到 JSON（含 session_id）；拿不到就回退全局键。"""
    try:
        if not sys.stdin.isatty():
            payload = json.load(sys.stdin)
            return payload.get("session_id") or "_global"
    except Exception:
        pass
    return "_global"


def get_new_audit_lines(session_id="_global"):
    """返回自上次反思以来 audit.log 新增的行。游标按 session_id 分键。"""
    if not AUDIT_LOG.exists():
        return []
    lines = AUDIT_LOG.read_text(encoding="utf-8").splitlines()
    state = load_state()
    cursors = state.get("audit_cursors", {})
    last_seen = cursors.get(session_id, state.get("last_audit_lines", 0))
    new_lines = lines[last_seen:]
    cursors[session_id] = len(lines)
    # 只保留最近 20 个会话的游标，防 state 文件膨胀
    if len(cursors) > 20:
        for k in list(cursors)[: len(cursors) - 20]:
            del cursors[k]
    state["audit_cursors"] = cursors
    state["last_audit_lines"] = len(lines)
    save_state(state)
    return new_lines


def check_capability_decline(new_lines):
    """capability_decline 与自带「教训」字样的 discrepancy → 提示提级到 AGENTS.md。"""
    declines = [l for l in new_lines if "type:capability_decline" in l]
    lessons = [l for l in new_lines if "type:discrepancy" in l and "教训" in l]
    if not declines and not lessons:
        return None
    msg = ""
    if declines:
        msg += (
            f"⚠️  本会话产生 {len(declines)} 条 capability_decline。\n"
            f"    考虑：是否值得归档到 AGENTS.md「反复发生的教训」段？\n"
            f"    最后一条：{declines[-1][:160]}...\n"
        )
    if lessons:
        msg += (
            f"📚  本会话有 {len(lessons)} 条 discrepancy 自带「教训」字样。\n"
            f"    提醒：教训写进某个 agent 的私有记忆的同时，必须评估是否提级到\n"
            f"    AGENTS.md——否则其他 agent 永远看不到，同类事故会在它们那边重演。"
        )
    return msg.rstrip()


def check_appendonly_violations(new_lines):
    """红线 8：只追加层不得改写历史。启发式判断，宁可误报让人复核。"""
    suspects = []
    for line in new_lines:
        if "type:write" not in line:
            continue
        if not any(p in line for p in ["log.md", "postmortems/", "变更日志", "conflicts.md"]):
            continue
        if any(kw in line for kw in ["覆盖", "重写", "rewrite", "overwrite"]):
            suspects.append(line)
    if not suspects:
        return None
    msg = "🚨  疑似触碰「只追加层」（红线 8）：\n"
    for s in suspects[:3]:
        msg += f"    - {s[:180]}\n"
    msg += "    请确认改动是「追加」而非「改写历史」。"
    return msg


def check_new_worklines_missing_milestones():
    """扫各项目仓本轮新出现的 worklines/*.md，看是否缺「关键里程碑」表。

    逐项目仓扫三路，缺一路就会漏：
      ① 已暂存 / 工作区里的新增文件
      ② untracked 新文件
      ③ 上次会话末以来进入 HEAD 的新文件（state 记各仓 HEAD 基线）

    第 ③ 路是必需的：AGENTS.md §5 要求「频繁小 commit」，
    所以主流场景下新工作线在会话结束前**早就进 HEAD 了**，只扫 ①② 会一无所获。
    """
    import subprocess

    def _git(repo, *args):
        return subprocess.check_output(
            ["git", *args], cwd=repo, stderr=subprocess.DEVNULL, timeout=2
        ).decode().splitlines()

    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from project_registry import load_paths
        projects = load_paths("health")
    except Exception as e:
        print(f"[session_reflect] project_registry 加载失败: {e}", file=sys.stderr)
        return None

    state = load_state()
    head_baselines = state.get("workline_head_baselines", {})
    suspects = []
    for proj in projects:
        repo = ROOT / proj
        if not (repo / "worklines").is_dir():
            continue
        # monorepo 模式下子项目不是独立 git 仓 → 回退到顶层仓
        git_repo = repo if (repo / ".git").exists() else ROOT
        prefix = "" if git_repo == repo else f"{proj}/"
        try:
            head = _git(git_repo, "rev-parse", "HEAD")[0]
            new_files = set()
            new_files |= {
                l for l in _git(git_repo, "diff", "--name-only", "--diff-filter=A", "HEAD", "--", f"{prefix}worklines/")
                if l.endswith(".md")
            }
            new_files |= {
                l for l in _git(git_repo, "ls-files", "--others", "--exclude-standard", "--", f"{prefix}worklines/")
                if l.endswith(".md")
            }
            base = head_baselines.get(proj)
            if base and base != head:
                try:
                    new_files |= {
                        l for l in _git(git_repo, "diff", "--name-only", "--diff-filter=A",
                                        f"{base}..HEAD", "--", f"{prefix}worklines/")
                        if l.endswith(".md")
                    }
                except subprocess.CalledProcessError:
                    pass  # 基线 SHA 已被 rebase / gc 掉，跳过这一路
            head_baselines[proj] = head
            for w in new_files:
                f = git_repo / w
                if "_archived" in w or not f.exists():
                    continue
                if "关键里程碑" not in f.read_text(encoding="utf-8", errors="replace"):
                    suspects.append(w)
        except Exception as e:
            print(f"[session_reflect] {proj} 工作线扫描失败: {e}", file=sys.stderr)
            continue
    state["workline_head_baselines"] = head_baselines
    save_state(state)
    if not suspects:
        return None
    return (
        "📋  本轮新出现的工作线缺「关键里程碑」表：\n"
        + "\n".join(f"    - {s}" for s in sorted(suspects)[:5])
        + "\n    建议补一条——周报三源核对的源 2 靠它，dashboard 也靠它。"
    )


def main():
    session_id = get_session_id()
    new_lines = get_new_audit_lines(session_id)
    messages = [
        check_capability_decline(new_lines) if new_lines else None,
        check_appendonly_violations(new_lines) if new_lines else None,
        # 工作线检查不依赖 audit 增量（HEAD 基线自己推进），无新 audit 行也要跑
        check_new_worklines_missing_milestones(),
    ]
    messages = [m for m in messages if m]
    if not messages:
        return 0
    print("─" * 50)
    print("🪞 PWSI Session Reflect")
    print("─" * 50)
    for m in messages:
        print(m)
        print()
    print("（本提示由 tools/session_reflect.py 输出，详见 AGENTS.md §13 第四层兜底。）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
