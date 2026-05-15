#!/usr/bin/env python3
"""PWSI 项目注册表读取工具。

统一 tools/ 脚本 + sync_tools.sh 的项目清单源，禁止硬编码 PROJECTS = [...]。
所有脚本（health / weekly / query / sync）都从 shared/project-registry.json 读。

用法（Python）：
    from project_registry import load_projects, load_slugs
    for p in load_projects("health"):        # filter by include_in_health=True
        ...
    slugs = load_slugs("weekly")             # ["example-project", ...]

用法（Shell）：
    # 取启用 sync 的项目 slug，每行一个
    mapfile -t PROJECTS < <(python3 tools/project_registry.py --include sync)

    # 取启用 health 的项目 path
    python3 tools/project_registry.py --include health --field path

退出码：0 = 成功；非 0 = registry 不存在或 JSON 不合法
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = ROOT / "shared" / "project-registry.json"

VALID_INCLUDES = {"health", "weekly", "query", "sync"}


def load_registry():
    """读取 registry 文件，返回 dict。失败 sys.exit(1)。"""
    if not REGISTRY_PATH.is_file():
        print(f"[project_registry] registry 不存在: {REGISTRY_PATH}", file=sys.stderr)
        sys.exit(1)
    try:
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"[project_registry] registry JSON 解析失败: {e}", file=sys.stderr)
        sys.exit(1)


def load_projects(include_in=None):
    """返回 [project_dict, ...]。

    include_in: None / "health" / "weekly" / "query" / "sync"
        None  → 全部项目
        其他  → 按 include_in_<x>=True 过滤
    """
    data = load_registry()
    projects = data.get("projects", [])
    if include_in is None:
        return projects
    if include_in not in VALID_INCLUDES:
        raise ValueError(f"include_in must be in {VALID_INCLUDES}, got {include_in!r}")
    key = f"include_in_{include_in}"
    return [p for p in projects if p.get(key, False)]


def load_slugs(include_in=None):
    """快捷方法：返回 [slug, ...]。"""
    return [p["slug"] for p in load_projects(include_in)]


def slug_to_path(slug):
    """slug → 文件系统路径（registry `path` 字段；缺省 fall back 到 slug）。

    registry 中 slug 与 path 解耦：slug 是稳定 ID，path 是当前目录位置。
    脚本要遍历项目目录时**必须**用 path，不能直接用 slug 拼路径。
    """
    for p in load_projects():
        if p.get("slug") == slug:
            return p.get("path") or slug
    return slug  # 未注册的 slug fallback


def load_paths(include_in=None):
    """快捷方法：返回 [path, ...]（按 include_in 过滤；与 load_slugs 一一对应）。"""
    return [p.get("path") or p["slug"] for p in load_projects(include_in)]


def main():
    parser = argparse.ArgumentParser(description="PWSI 项目注册表 CLI 读取")
    parser.add_argument("--include", choices=sorted(VALID_INCLUDES), default=None,
                        help="按 include_in_<x> 字段过滤；不指定则输出全部项目")
    parser.add_argument("--field", default="slug",
                        help="输出字段（默认 slug；可选 path / display / status / external_project_id 等）")
    args = parser.parse_args()
    for p in load_projects(args.include):
        print(p.get(args.field, ""))


if __name__ == "__main__":
    main()
