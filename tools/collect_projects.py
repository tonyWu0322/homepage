#!/usr/bin/env python3
"""扫描本机与服务器上的 git 仓库，汇总成 data/projects.json。

用法：
    python3 tools/collect_projects.py [--sources tools/sources.json] [--out data/projects.json]

做三件事：
  1. 在配置的目录（本机 ~/Projects、各台服务器的对应目录）里找出所有 git 仓库；
  2. 从 README / git 信息里取项目简介、最后提交时间、主要语言；
  3. 用 GitHub API 补上 star 数、topics、license 等（离线时自动跳过，不影响其余字段）。

仓库简介以 README 的第一段为准——那段通常就是作者自己写的介绍，
比任何自动摘要都更像人话。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 卡片的强调色：从这组颜色里按名字散列取一个，保证同一个项目永远是同一个颜色
PALETTE = ["#8b5cf6", "#06b6d4", "#f59e0b", "#22c55e", "#ef4444", "#3b82f6", "#ec4899", "#14b8a6"]

LANG_EXT = {
    ".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript",
    ".jsx": "JavaScript", ".kt": "Kotlin", ".kts": "Kotlin", ".java": "Java",
    ".go": "Go", ".rs": "Rust", ".c": "C", ".cpp": "C++", ".cs": "C#",
    ".rb": "Ruby", ".php": "PHP", ".swift": "Swift", ".dart": "Dart",
    ".sh": "Shell", ".html": "HTML", ".css": "CSS", ".vue": "Vue", ".svelte": "Svelte",
}
SKIP_DIRS = {
    ".git", "node_modules", "build", "dist", "out", "target", ".gradle", ".idea",
    ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache", "vendor",
    ".next", ".cache", "buildSrc", ".kotlin",
}


@dataclass
class Repo:
    name: str
    path: str
    origin: str = ""
    branch: str = ""
    last_commit: str = ""
    readme: str = ""
    languages: list[str] = field(default_factory=list)
    source: str = "local"
    host: str = ""

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]", "", self.name.replace(" ", "-"))


# --------------------------------------------------------------------------- #
# 本地扫描
# --------------------------------------------------------------------------- #

def run(cmd: list[str], cwd: str | None = None, timeout: int = 30) -> str:
    try:
        out = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False
        )
        return out.stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        return ""


def git_info(path: str) -> tuple[str, str, str]:
    origin = run(["git", "config", "--get", "remote.origin.url"], cwd=path)
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=path)
    date = run(["git", "log", "-1", "--format=%cI"], cwd=path)
    return origin, branch, date


def read_first_paragraph(path: Path) -> str:
    """取 README 的第一段自然语言，滤掉徽章、标题、代码块和 HTML。"""
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    buf: list[str] = []
    in_code = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not stripped:
            if buf:
                break
            continue
        if stripped.startswith("#") or stripped.startswith("!["):
            continue
        if stripped.startswith("<") or stripped.startswith("|"):
            continue
        if re.match(r"^[-*_]{3,}$", stripped):
            continue
        buf.append(stripped)
    para = " ".join(buf).strip()
    para = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", para)      # [文字](链接) → 文字
    para = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", para)           # 图片
    para = re.sub(r"<[^>]+>", "", para)                        # 残留 HTML
    para = re.sub(r"[*_`]{1,3}", "", para)                     # 强调符号
    return re.sub(r"\s+", " ", para).strip()


def detect_languages(path: Path, limit: int = 6) -> list[str]:
    counts: dict[str, int] = {}
    for file in path.rglob("*"):
        if len(counts) > 40:
            break
        if not file.is_file():
            continue
        if any(part in SKIP_DIRS for part in file.parts):
            continue
        lang = LANG_EXT.get(file.suffix.lower())
        if lang:
            counts[lang] = counts.get(lang, 0) + 1
    return [lang for lang, _ in sorted(counts.items(), key=lambda kv: -kv[1])[:limit]]


def find_repos(root: Path) -> list[Path]:
    repos: list[Path] = []
    if not root.exists():
        return repos
    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if (child / ".git").exists():
            repos.append(child)
            continue
        # 有些目录只装了一个仓库（例如 out-of-tree 的工作目录）
        inner = [d for d in child.iterdir() if d.is_dir() and (d / ".git").exists()]
        if len(inner) == 1:
            repos.append(inner[0])
    return repos


def scan_local(root: Path) -> list[Repo]:
    repos: list[Repo] = []
    for path in find_repos(root):
        origin, branch, date = git_info(str(path))
        readme = ""
        for name in ("README.md", "readme.md", "README.rst", "README", "README.txt"):
            candidate = path / name
            if candidate.exists():
                readme = read_first_paragraph(candidate)
                if readme:
                    break
        repos.append(
            Repo(
                name=path.name,
                path=str(path),
                origin=origin,
                branch=branch,
                last_commit=date,
                readme=readme,
                languages=detect_languages(path),
                source="local",
            )
        )
    return repos


# --------------------------------------------------------------------------- #
# 远程扫描（通过 ssh 在服务器上跑同一套逻辑）
# --------------------------------------------------------------------------- #

REMOTE_SCRIPT = r"""
import json, os, re, subprocess, sys

roots = json.loads(sys.argv[1])

def run(cmd, cwd):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                              timeout=30, check=False).stdout.strip()
    except Exception:
        return ""

def first_paragraph(path):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return ""
    buf, in_code = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not s:
            if buf:
                break
            continue
        if s.startswith("#") or s.startswith("!") or s.startswith("<") or s.startswith("|"):
            continue
        if re.match(r"^[-*_]{3,}$", s):
            continue
        buf.append(s)
    para = " ".join(buf).strip()
    para = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", para)
    para = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", para)
    para = re.sub(r"<[^>]+>", "", para)
    para = re.sub(r"[*_`]{1,3}", "", para)
    return re.sub(r"\s+", " ", para).strip()

out = []
for root in roots:
    if not os.path.isdir(root):
        continue
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path) or name.startswith("."):
            continue
        if not os.path.isdir(os.path.join(path, ".git")):
            continue
        origin = run(["git", "config", "--get", "remote.origin.url"], path)
        branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], path)
        date = run(["git", "log", "-1", "--format=%cI"], path)
        readme = ""
        for candidate in ("README.md", "readme.md", "README.rst", "README"):
            full = os.path.join(path, candidate)
            if os.path.isfile(full):
                readme = first_paragraph(full)
                if readme:
                    break
        out.append({
            "name": name, "path": path, "origin": origin, "branch": branch,
            "last_commit": date, "readme": readme,
        })
print(json.dumps(out))
"""


def scan_remote(host: str, root: str, timeout: int = 90) -> list[Repo]:
    script = "python3 -c %s %s" % (
        subprocess.list2cmdline([REMOTE_SCRIPT]),
        subprocess.list2cmdline([json.dumps([root])]),
    )
    out = run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", host, script], timeout=timeout)
    if not out:
        return []
    try:
        raw = json.loads(out)
    except json.JSONDecodeError:
        print(f"  ! {host}: 返回内容无法解析，跳过", file=sys.stderr)
        return []
    return [
        Repo(
            name=item["name"],
            path=item["path"],
            origin=item.get("origin", ""),
            branch=item.get("branch", ""),
            last_commit=item.get("last_commit", ""),
            readme=item.get("readme", ""),
            source="server",
            host=host,
        )
        for item in raw
    ]


# --------------------------------------------------------------------------- #
# GitHub API
# --------------------------------------------------------------------------- #

def github_repo(owner: str, repo: str, cache: dict) -> dict | None:
    """查 GitHub 上的仓库信息；404 说明不是公开仓库或已不存在。"""
    key = f"{owner}/{repo}"
    url = f"https://api.github.com/repos/{owner}/{repo}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "homepage-project-collector",
    }
    cached = cache.get(key)
    if cached and cached.get("etag"):
        headers["If-None-Match"] = cached["etag"]
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            cache[key] = {"etag": resp.headers.get("ETag", ""), "data": data}
            return data
    except urllib.error.HTTPError as err:
        if err.code == 304 and cached:
            return cached["data"]
        if err.code == 404:
            cache.pop(key, None)
            return None
        return None
    except (urllib.error.URLError, TimeoutError, OSError):
        return cached.get("data") if cached else None


def parse_github_url(url: str) -> tuple[str, str] | None:
    url = (url or "").strip()
    match = re.search(r"github\.com[:/]([^/]+)/([^/\s]+?)(?:\.git)?/?$", url)
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    if owner in ("", ".") or repo in ("", "."):
        return None
    return owner, repo


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #

def accent_for(name: str) -> str:
    return PALETTE[sum(ord(c) for c in name) % len(PALETTE)]


def glyph_for(name: str) -> str:
    for ch in name:
        if ch.isalnum():
            return ch.upper()
    return name[:1]


def main() -> int:
    parser = argparse.ArgumentParser(description="汇总本机与服务器上的开源项目")
    parser.add_argument("--sources", default=str(ROOT / "tools" / "sources.json"))
    parser.add_argument("--out", default=str(ROOT / "data" / "projects.json"))
    parser.add_argument("--cache", default=str(ROOT / "data" / ".github-cache.json"))
    args = parser.parse_args()

    conf = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    exclude = {name.lower() for name in conf.get("exclude", [])}
    include = {name.lower() for name in conf.get("include", [])}
    gh_conf = conf.get("github", {})
    owner_default = gh_conf.get("owner", "")

    repos: list[Repo] = []

    for entry in conf.get("local", []):
        root = Path(os.path.expanduser(entry["path"]))
        print(f"扫描本地 {root}")
        repos.extend(scan_local(root))

    for entry in conf.get("remote", []):
        host = entry["host"]
        root = entry.get("path", "~/Projects")
        print(f"扫描远程 {host}:{root}")
        repos.extend(scan_remote(host, root))

    # 按路径去重
    unique: dict[str, Repo] = {}
    for repo in repos:
        unique[repo.path] = repo
    repos = list(unique.values())

    cache_path = Path(args.cache)
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    projects = []
    for repo in repos:
        if repo.name.lower() in exclude:
            continue
        owner_repo = parse_github_url(repo.origin)
        info = None
        if owner_repo:
            owner, name = owner_repo
            info = github_repo(owner, name, cache)
        published = info is not None and not info.get("private")
        if info is not None and info.get("private"):
            continue
        if not published and repo.name.lower() not in include:
            # 没有公开的 GitHub 仓库 → 默认不上主页（需要的话写进 sources.json 的 include）
            continue

        stats = {
            "stars": info.get("stargazers_count") if info else None,
            "forks": info.get("forks_count") if info else None,
            "language": info.get("language") if info else None,
            "topics": info.get("topics", []) if info else [],
            "license": (info.get("license") or {}).get("spdx_id") if info else None,
            "updated": info.get("pushed_at") if info else None,
            "homepage": info.get("homepage") if info else None,
        }

        desc = (info.get("description") if info else "") or repo.readme
        desc = re.sub(r"\s+", " ", (desc or "")).strip()
        if len(desc) > 220:
            desc = desc[:217].rstrip() + "…"

        tags = list(stats["topics"])[:4]
        if stats["language"] and stats["language"] not in tags:
            tags.append(stats["language"])
        for lang in repo.languages:
            if lang not in tags and len(tags) < 6:
                tags.append(lang)

        links = {}
        if owner_repo:
            links["github"] = f"https://github.com/{owner_repo[0]}/{owner_repo[1]}"
        if stats["homepage"]:
            links["site"] = stats["homepage"]

        projects.append(
            {
                "slug": repo.slug,
                "name": repo.name,
                "desc": desc,
                "tags": tags,
                "status": "开源",
                "accent": accent_for(repo.name),
                "glyph": glyph_for(repo.name),
                "links": links,
                "stats": stats,
                "source": repo.source,
                "host": repo.host,
                "path": repo.path,
                "published": published,
                "lastCommit": repo.last_commit,
            }
        )

    # 同一个 GitHub 仓库可能在本机有多份拷贝（备份目录等），只留一份
    deduped: dict[str, dict] = {}
    for project in projects:
        key = project["links"].get("github") or f"path:{project['path']}"
        if key in deduped:
            if len(project["path"]) < len(deduped[key]["path"]):
                deduped[key] = project
            continue
        deduped[key] = project
    projects = list(deduped.values())

    projects.sort(key=lambda p: (p["source"] != "local", p["name"].lower()))
    out = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "count": len(projects),
        "projects": projects,
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"共 {len(projects)} 个项目 → {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
