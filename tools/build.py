#!/usr/bin/env python3
"""把 content/ 下的 Markdown 编译成静态站点（输出到 public/）。

    .venv/bin/python tools/build.py

内容来源：
    content/meta.md            站点标题、描述
    content/hero.md            首页顶部
    content/<section>.md       各个板块（按 front-matter 的 order 排序）
    content/projects/*.md      单个项目的详情页（可选）

数据来源（自动生成，通常不用手改）：
    data/projects.json         本机 + 服务器上的开源项目清单
    data/savings.json          pi 会话日志统计出的「省下的钱」

正文里可以写两个占位符，构建时会被替换成对应组件：
    {{project_cards}}    项目卡片网格
    {{savings_widget}}   省钱小票
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import markdown
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("缺少依赖：请用 .venv/bin/python tools/build.py 运行（见 README）")

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DATA = ROOT / "data"
SRC = ROOT / "src"
PUBLIC = ROOT / "public"

MD_EXTENSIONS = ["extra", "sane_lists", "toc", "admonition"]


# --------------------------------------------------------------------------- #
# 读取
# --------------------------------------------------------------------------- #

def parse_doc(path: Path) -> tuple[dict, str]:
    """拆出 front-matter 与正文。"""
    raw = path.read_text(encoding="utf-8")
    meta: dict = {}
    body = raw
    if raw.startswith("---\n"):
        end = raw.find("\n---", 4)
        if end != -1:
            header = raw[4:end]
            body = raw[end + 4 :].lstrip("\n")
            meta = yaml.safe_load(header) or {}
    if not isinstance(meta, dict):
        meta = {}
    return meta, body


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"  ! {path.name} 解析失败，跳过", file=sys.stderr)
        return default


# --------------------------------------------------------------------------- #
# 渲染
# --------------------------------------------------------------------------- #

def render_markdown(text: str) -> str:
    md = markdown.Markdown(extensions=MD_EXTENSIONS, output_format="html")
    return md.convert(text or "")


def strip_wrapper(html_text: str, token: str) -> str:
    """markdown 会把独占一行的占位符包进 <p>，这里把外壳去掉。"""
    pattern = re.compile(r"<p>\s*" + re.escape(token) + r"\s*</p>")
    return pattern.sub(token, html_text)


# --------------------------------------------------------------------------- #
# 项目
# --------------------------------------------------------------------------- #

def collect_projects() -> list[dict]:
    """自动收集的项目 + 手工写的内容页，按「有详情页的优先」排序。"""
    collected = load_json(DATA / "projects.json", {"projects": []}).get("projects", [])

    pages: dict[str, dict] = {}
    page_dir = CONTENT / "projects"
    if page_dir.is_dir():
        for path in sorted(page_dir.glob("*.md")):
            meta, body = parse_doc(path)
            slug = path.stem
            meta["slug"] = slug
            meta["body"] = body
            meta["hasPage"] = True
            pages[slug.lower()] = meta

    projects: list[dict] = []
    seen: set[str] = set()

    def merge(base: dict, page: dict | None) -> dict:
        merged = dict(base)
        if page:
            for key in ("name", "desc", "tags", "accent", "glyph", "status", "links", "order", "link_labels"):
                if key in page and page[key] is not None:
                    merged[key] = page[key]
            merged["slug"] = page["slug"]
            merged["hasPage"] = True
            merged["body"] = page.get("body", "")
        return merged

    # 有内容页的先来（顺序由 front-matter 的 order 决定）
    for slug, page in pages.items():
        base = next((p for p in collected if p["slug"].lower() == slug), {})
        project = merge(base, page)
        project.setdefault("slug", slug)
        project.setdefault("name", page.get("name", slug))
        project.setdefault("desc", "")
        project.setdefault("tags", [])
        project.setdefault("links", {})
        project.setdefault("accent", "#7c9cff")
        project.setdefault("glyph", project["name"][:1])
        project.setdefault("stats", {})
        projects.append(project)
        seen.add(slug.lower())

    # 其余自动收集到的
    for base in collected:
        slug = base.get("slug", "").lower()
        if slug in seen:
            continue
        project = merge(base, None)
        project.setdefault("hasPage", False)
        project.setdefault("body", "")
        projects.append(project)
        seen.add(slug)

    projects.sort(key=lambda p: (0 if p.get("hasPage") else 1, p.get("order", 999), p["name"].lower()))
    return projects


def render_cards(projects: list[dict]) -> str:
    cards = []
    for project in projects:
        tags = "".join(f"<span>{html.escape(str(t))}</span>" for t in project.get("tags", [])[:6])
        links = []
        link_map = project.get("links", {}) or {}
        labels = project.get("link_labels", {}) or {}
        if project.get("hasPage"):
            links.append(f'<a href="projects/{project["slug"]}/">详情 →</a>')
        if link_map.get("github"):
            links.append(
                f'<a href="{html.escape(link_map["github"])}" target="_blank" rel="noopener">'
                f'{html.escape(str(labels.get("github", "GitHub ↗")))}</a>'
            )
        if link_map.get("site"):
            links.append(
                f'<a href="{html.escape(link_map["site"])}" target="_blank" rel="noopener">'
                f'{html.escape(str(labels.get("site", "在线 ↗")))}</a>'
            )

        stats = project.get("stats", {}) or {}
        meta_bits = []
        if stats.get("stars") is not None:
            meta_bits.append(f'<span class="pm">★ {stats["stars"]}</span>')
        if stats.get("language"):
            meta_bits.append(f'<span class="pm">{html.escape(str(stats["language"]))}</span>')
        if project.get("source") == "server":
            meta_bits.append('<span class="pm pm-server">服务器</span>')
        meta = f'<div class="card-meta">{"".join(meta_bits)}</div>' if meta_bits else ""

        accent = html.escape(str(project.get("accent", "#7c9cff")))
        glyph = html.escape(str(project.get("glyph", project["name"][:1])))
        cards.append(
            f"""      <article class="card" style="--pc:{accent}">
        <div class="card-head">
          <div class="glyph">{glyph}</div>
          <div>
            <h3>{html.escape(str(project["name"]))}</h3>
            <span class="status">{html.escape(str(project.get("status", "开源")))}</span>
          </div>
        </div>
        <p class="desc">{html.escape(str(project.get("desc", "")))}</p>
        {meta}
        <div class="tags">{tags}</div>
        <div class="card-links">{"".join(links)}</div>
      </article>"""
        )
    return '<div class="grid">\n' + "\n".join(cards) + "\n    </div>"


# --------------------------------------------------------------------------- #
# 省钱小票
# --------------------------------------------------------------------------- #

def money(value: float, currency: str = "¥") -> str:
    if abs(value - round(value)) < 0.005:
        return f"{currency}{round(value):,}"
    return f"{currency}{value:,.2f}"


def render_savings(data: dict) -> str:
    months = data.get("months", [])
    if not months:
        return '<p class="muted">（还没有统计数据，先在本地跑一次 <code>tools/refresh.sh</code>）</p>'

    currency = data.get("currency", "¥")
    latest = months[-1]
    totals = data.get("totals", {})

    # 近 6 个月的柱状图（纯 SVG，构建期生成，不依赖 JS）
    recent = months[-6:]
    values = [max(m["saved"], 0) for m in recent]
    peak = max(values) or 1
    width, height, gap = 320, 84, 18
    bar_w = (width - gap * (len(recent) - 1)) / max(len(recent), 1)
    bars = []
    for index, (month, value) in enumerate(zip(recent, values)):
        bar_h = max((value / peak) * (height - 26), 3)
        x = index * (bar_w + gap)
        y = height - 22 - bar_h
        label = month["month"][2:]          # 2026-07 -> 26-07
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="4" '
            f'class="bar{" bar-now" if index == len(recent) - 1 else ""}"/>'
            f'<text x="{x + bar_w / 2:.1f}" y="{height - 4}" class="blabel">{label}</text>'
        )
    chart = (
        f'<svg class="ticket-chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="近 {len(recent)} 个月每月省下的钱">'
        f'{"".join(bars)}</svg>'
    )

    source_lines = []
    for source in latest.get("sources", []):
        source_lines.append(
            f'<li><span>{html.escape(str(source["name"]))}'
            f'<em>{html.escape(str(source.get("actualCostLabel", "")))}</em></span>'
            f'<b>{money(source["saved"], currency)}</b></li>'
        )

    updated = data.get("generatedAt", "")[:10]
    month_label = latest["month"]

    return f"""    <div class="ticket">
      <div class="ticket-head">
        <span class="ticket-title">API 支出对照</span>
        <span class="ticket-period">{month_label}</span>
      </div>
      <div class="ticket-amount"><i>{currency}</i>{latest["saved"]:,.2f}</div>
      <p class="ticket-note">这个月到目前为止：直接买 API 约 {money(latest["directCost"], currency)}，
        实际只花了 {money(latest["actualCost"], currency)}。</p>
      {chart}
      <ul class="ticket-lines">
        <li><span>直接买 API（等效）<em>按官方价目表折算</em></span><b>{money(latest["directCost"], currency)}</b></li>
        <li><span>实际支出<em>订阅月费 / 免费额度</em></span><b>{money(latest["actualCost"], currency)}</b></li>
        <li class="ticket-saved"><span>省下</span><b>{money(latest["saved"], currency)}</b></li>
      </ul>
      {('<ul class="ticket-sources">' + "".join(source_lines) + '</ul>') if source_lines else ''}
      <p class="ticket-foot">
        共 {totals.get("months", len(months))} 个月、累计省下 {money(totals.get("saved", 0), currency)}；
        数据来自本机 pi 会话日志{('，更新于 ' + updated) if updated else ''}。
      </p>
    </div>"""


# --------------------------------------------------------------------------- #
# 装配
# --------------------------------------------------------------------------- #

def build_page(template: str, context: dict) -> str:
    out = template
    for key, value in context.items():
        out = out.replace("{{" + key + "}}", value)
    return out


def main() -> int:
    PUBLIC.mkdir(parents=True, exist_ok=True)

    meta, _ = parse_doc(CONTENT / "meta.md")
    hero_meta, hero_body = parse_doc(CONTENT / "hero.md")
    projects = collect_projects()
    savings = load_json(DATA / "savings.json", {})

    # ---- 顶部导航 ----
    nav_items = []
    nav_docs = []
    for path in sorted(CONTENT.glob("*.md")):
        if path.name in ("meta.md", "hero.md"):
            continue
        section_meta, _ = parse_doc(path)
        if not section_meta.get("nav"):
            continue
        nav_docs.append((section_meta.get("order", 999), path.name, section_meta))
    nav_docs.sort()
    for _, _, section_meta in nav_docs:
        nav_items.append(
            f'<a href="#{section_meta.get("id", "")}">'
            f'{html.escape(str(section_meta.get("nav_title", section_meta.get("title", ""))))}</a>'
        )
    nav = "".join(nav_items)

    # ---- 板块 ----
    sections = []
    section_docs = []
    for path in sorted(CONTENT.glob("*.md")):
        if path.name in ("meta.md", "hero.md"):
            continue
        section_meta, body = parse_doc(path)
        section_docs.append((section_meta, body, path))
    section_docs.sort(key=lambda item: (item[0].get("order", 999), item[2].name))

    for section_meta, body, path in section_docs:
        body_html = render_markdown(body)
        if "{{project_cards}}" in body_html:
            body_html = strip_wrapper(body_html, "{{project_cards}}")
            body_html = body_html.replace("{{project_cards}}", render_cards(projects))
        if "{{savings_widget}}" in body_html:
            body_html = strip_wrapper(body_html, "{{savings_widget}}")
            body_html = body_html.replace("{{savings_widget}}", render_savings(savings))

        subtitle = section_meta.get("subtitle", "")
        sub_html = f'<p class="section-sub">{html.escape(str(subtitle))}</p>' if subtitle else ""
        sections.append(
            f"""  <section id="{html.escape(str(section_meta.get("id", path.stem)))}" class="section">
    <div class="section-head">
      <h2>{html.escape(str(section_meta.get("title", path.stem)))}</h2>
      {sub_html}
    </div>
    <div class="prose">
      {body_html}
    </div>
  </section>"""
        )

    # ---- Hero ----
    hero_links = []
    for link in hero_meta.get("links", []) or []:
        style = "btn" if link.get("style", "solid") == "solid" else "btn-ghost"
        url = str(link.get("url", "#"))
        external = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        hero_links.append(
            f'<a class="{style}" href="{html.escape(url)}"{external}>'
            f'{html.escape(str(link.get("label", "")))}</a>'
        )
    hero = f"""  <section class="hero">
    <p class="eyebrow">{html.escape(str(hero_meta.get("eyebrow", "")))}</p>
    <h1>{html.escape(str(hero_meta.get("name", "")))}</h1>
    <p class="tagline">{html.escape(str(hero_meta.get("tagline", "")))}</p>
    <div class="prose hero-bio">
      {render_markdown(hero_body)}
    </div>
    <div class="hero-actions">
      {"".join(hero_links)}
    </div>
  </section>"""

    # ---- 首页 ----
    layout = (SRC / "layout.html").read_text(encoding="utf-8")
    index_html = build_page(
        layout,
        {
            "TITLE": html.escape(str(meta.get("title", "个人主页"))),
            "DESCRIPTION": html.escape(str(meta.get("description", ""))),
            "NAV": nav,
            "HERO": hero,
            "SECTIONS": "\n".join(sections),
            "YEAR": str(datetime.now().year),
            "GENERATED": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        },
    )
    (PUBLIC / "index.html").write_text(index_html, encoding="utf-8")

    # ---- 项目详情页 ----
    project_template = (SRC / "project.html").read_text(encoding="utf-8")
    for project in projects:
        if not project.get("hasPage"):
            continue
        body_html = render_markdown(project.get("body", ""))
        links = []
        link_map = project.get("links", {}) or {}
        if link_map.get("github"):
            links.append(
                f'<a class="btn-ghost" href="{html.escape(link_map["github"])}" target="_blank" rel="noopener">GitHub ↗</a>'
            )
        if link_map.get("site"):
            links.append(
                f'<a class="btn-ghost" href="{html.escape(link_map["site"])}" target="_blank" rel="noopener">在线 ↗</a>'
            )
        tags = "".join(f"<span>{html.escape(str(t))}</span>" for t in project.get("tags", [])[:6])
        page_html = build_page(
            project_template,
            {
                "TITLE": f'{html.escape(str(project["name"]))} · {html.escape(str(meta.get("title", "个人主页")))}',
                "DESCRIPTION": html.escape(str(project.get("desc", ""))),
                "NAME": html.escape(str(project["name"])),
                "DESC": html.escape(str(project.get("desc", ""))),
                "TAGS": tags,
                "BODY": body_html,
                "LINKS": "".join(links),
                "ACCENT": html.escape(str(project.get("accent", "#7c9cff"))),
                "GLYPH": html.escape(str(project.get("glyph", project["name"][:1]))),
                "YEAR": str(datetime.now().year),
            },
        )
        out_dir = PUBLIC / "projects" / project["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(page_html, encoding="utf-8")

    # ---- 静态资源 ----
    assets_out = PUBLIC / "assets"
    if assets_out.exists():
        shutil.rmtree(assets_out)
    shutil.copytree(SRC / "assets", assets_out)
    shutil.copy(SRC / "robots.txt", PUBLIC / "robots.txt")

    print(f"构建完成 → {PUBLIC}")
    print(f"  板块 {len(section_docs)} 个 · 项目 {len(projects)} 个 · 详情页 "
          f"{sum(1 for p in projects if p.get('hasPage'))} 个")
    return 0


if __name__ == "__main__":
    sys.exit(main())
