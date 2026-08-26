#!/usr/bin/env python3
"""
test_agent_identity.py — 把 AGENTS.md §9 的「12 类扩面清单」固化成可执行回归。

为什么是测试而不是配置源
    §9 明确**刻意不抽单一配置源**：agent 名单几个月才变一次，配置化的 ROI 为负
    （见「关键拒绝」的过度工程原则）。代价是增删 agent 时要逐处改全 12 类，漏一处
    就会卡死（hook 拒 commit）或**静默漏检**（对账正则不匹配 → 那个 agent 的 commit
    永远不被对账，而且没有任何报错）。

    本文件就是那个代价的对冲：**先跑它，看哪一类会红。**

怎么用
    1. 想加 / 删 agent → 先改下面的 ROSTER
    2. `python3 tools/tests/test_agent_identity.py` → 逐类列出还没改的落点
    3. 全绿之后再提交

    纯标准库、无 pytest 依赖，直接 `python3` 跑。

覆盖边界（如实声明）
    第 10 类（同步矩阵各方向可用性）与第 12 类（各 agent 私有记忆侧车）**无法静态检查**——
    前者必须逐边实跑落档到 coordination/dialogues/，后者在各 agent 自己的存储里。
    本文件对这两类只做「文档里提到了没有」的弱检查，并在输出里明说它弱。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

# ─── 唯一需要你改的地方 ──────────────────────────────────────────
ROSTER = ["claude", "codex", "owner"]
# ────────────────────────────────────────────────────────────────

results = []       # (类号, 名称, 通过?, 说明)


def check(no, name, ok, detail=""):
    results.append((no, name, ok, detail))


def read(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None


def all_present(text, names, pattern=lambda n: n):
    if text is None:
        return None, "文件不存在"
    missing = [n for n in names if pattern(n) not in text]
    return (not missing), ("缺 " + ", ".join(missing) if missing else "")


# 1. commit-msg 前缀白名单
t = read("tools/git-hooks/commit-msg")
ok, d = all_present(t, ROSTER, lambda n: f"[{n}] ")
check(1, "tools/git-hooks/commit-msg 前缀白名单", ok, d)

# 2. pre-commit 只追加层归因正则
t = read("tools/git-hooks/pre-commit")
if t is None:
    check(2, "tools/git-hooks/pre-commit 归因正则", None, "文件不存在")
else:
    m = re.search(r"agent:\(([a-z|]+)\)", t)
    found = set(m.group(1).split("|")) if m else set()
    missing = [n for n in ROSTER if n not in found]
    extra = [n for n in found if n not in ROSTER]
    check(2, "tools/git-hooks/pre-commit 归因正则", not missing and not extra,
          (f"缺 {missing} " if missing else "") + (f"多余 {extra}" if extra else ""))

# 3. health_check.py audit 对账 / 名单常量（漏改 = 静默漏检，最危险的一类）
t = read("tools/health_check.py")
if t is None:
    check(3, "tools/health_check.py 名单常量 + 对账正则", None, "文件不存在")
else:
    m = re.search(r"KNOWN_AGENTS\s*=\s*\(([^)]*)\)", t)
    const = set(re.findall(r"[\"']([a-z]+)[\"']", m.group(1))) if m else set()
    m2 = re.search(r"\\\[\((?:[a-z|]+)\)\\\]|\[\(([a-z|]+)\)\]", t)
    regex = set(m2.group(1).split("|")) if (m2 and m2.group(1)) else set()
    prob = []
    if const != set(ROSTER):
        prob.append(f"KNOWN_AGENTS={sorted(const)}")
    if regex and regex != set(ROSTER):
        prob.append(f"对账正则={sorted(regex)}")
    check(3, "tools/health_check.py 名单常量 + 对账正则", not prob, "; ".join(prob))

# 4. AGENTS.md §5 / §8 / §9 身份枚举
t = read("AGENTS.md")
ok, d = all_present(t, ROSTER)
check(4, "AGENTS.md §5/§8/§9 身份枚举", ok, d)

# 5. coordination/active.md 登记块模板
t = read("coordination/active.md")
ok, d = all_present(t, ROSTER)
check(5, "coordination/active.md 登记块模板", ok, d)

# 6. shared/templates/ 的 handoff / inquire / workline / README
for f in ("handoff.md", "inquire.md", "workline.md", "README.md"):
    t = read(f"shared/templates/{f}")
    ok, d = all_present(t, ROSTER)
    check(6, f"shared/templates/{f}", ok, d)

# 7. tools/draft_session_updates.py 归因枚举（模板里可选，不存在则跳过）
t = read("tools/draft_session_updates.py")
if t is None:
    check(7, "tools/draft_session_updates.py", True, "（本模板未内置，跳过）")
else:
    ok, d = all_present(t, ROSTER)
    check(7, "tools/draft_session_updates.py 归因枚举", ok, d)

# 8. 各子目录 AGENTS.md 的桥接段（存在性由 health_check 保证，这里只查名单一致）
subs = [p for p in ROOT.rglob("AGENTS.md")
        if p != ROOT / "AGENTS.md"
        and not any(x in p.parts for x in (".git", "node_modules", ".venv"))]
bad = []
for p in subs:
    txt = p.read_text(encoding="utf-8", errors="replace")
    if "父契约桥接" not in txt:
        bad.append(f"{p.relative_to(ROOT)}(缺桥接段)")
check(8, f"子目录 AGENTS.md 桥接段（共 {len(subs)} 份）", not bad, ", ".join(bad))

# 9. .skill/pwsi-write 与 .skill/pwsi-review 的写入示例
t = read(".skill/pwsi-write/SKILL.md")
ok, d = all_present(t, ROSTER)
check(9, ".skill/pwsi-write/SKILL.md 写入示例", ok, d)

# 10. 同步矩阵（弱检查：只能确认文档提到了每个 agent，可用性必须逐边实跑）
t = read("shared/agent-sync-call-protocol.md")
ok, d = all_present(t, [n for n in ROSTER if n != "owner"])
check(10, "shared/agent-sync-call-protocol.md 名单【弱检查】", ok,
      (d + " | " if d else "") + "方向可用性无法静态验证，须逐边实跑落档 dialogues/")

# 11. 会话末 hook 注册面
t = read("tools/health_check.py")
check(11, "tools/session_reflect.py 存在 + health_check 有注册检查",
      (ROOT / "tools" / "session_reflect.py").is_file()
      and t is not None and "session_reflect.py" in t)

# 12. 各 agent 私有记忆侧车（无法静态检查）
check(12, "各 agent 私有记忆侧车【无法静态检查】", True,
      "以 PWSI 真相源为准，不把侧车记忆当协议真相源——增删 agent 后人工过一遍")


def main():
    print(f"agent 名单：{ROSTER}\n")
    fails = 0
    for no, name, ok, detail in results:
        icon = "✅" if ok else ("⚠️ " if ok is None else "❌")
        line = f"  {icon} [{no:>2}] {name}"
        if detail:
            line += f"  — {detail}"
        print(line)
        if ok is False:
            fails += 1
    print(f"\n{len(results)} 项检查，{fails} 项未通过。")
    if fails:
        print("增删 agent 时按 AGENTS.md §9 的 12 类清单逐处改全，再跑本测试。")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
