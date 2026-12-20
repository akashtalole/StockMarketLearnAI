#!/usr/bin/env python3
"""Generate docs/modules/*.md and the module table on the home page.

Inputs:
  data/chapters.json   chapter titles and links (from scripts/fetch_chapters.py)
  data/notes/<slug>.md original study notes for each module

Run from the repository root:  python scripts/build_pages.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from modules import EXPLAINERS, MODULE_EXPLAINERS, MODULES, VARSITY_MODULE_URL, page_name  # noqa: E402

DOCS = ROOT / "docs"
OUT = DOCS / "modules"
MARK_START = "<!-- MODULE-TABLE:START -->"
MARK_END = "<!-- MODULE-TABLE:END -->"


def chapter_id(url: str) -> str:
    return url.rstrip("/").rsplit("/", 1)[-1]


def esc(text: str) -> str:
    return text.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")


def explainer_block(slug):
    names = MODULE_EXPLAINERS.get(slug, [])
    if not names:
        return []
    links = " · ".join(f"[{EXPLAINERS[n]}](../explainers/{n}.md)" for n in names)
    return [f'!!! tip "Interactive explainers"', f"    {links}", ""]


def module_page(num, slug, title, level, summary, chapters, notes):
    url = VARSITY_MODULE_URL.format(slug=slug)
    lines = [
        "---",
        f"title: \"{num}. {title}\"",
        f"description: \"{summary}\"",
        "---",
        "",
        f"# {num}. {title}",
        "",
        f"<span class=\"vp-badge\">{level}</span>"
        f"<span class=\"vp-badge\">{len(chapters)} chapters</span>",
        "",
        f"> {summary}",
        "",
        f"[:octicons-link-external-16: Open this module on Zerodha Varsity]({url})"
        "{ .md-button .md-button--primary target=_blank rel=noopener }",
        "",
        f"<div class=\"vp-summary\" data-module=\"{slug}\" data-total=\"{len(chapters)}\"></div>",
        "",
        f"<div class=\"vt-tutor\" data-module=\"{slug}\" data-title=\"{title}\" data-help=\"../../ai-tutor/\"></div>",
        "",
        *explainer_block(slug),
        notes.strip(),
        "",
        "## Chapters",
        "",
        "Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.",
        "",
        "| # | Chapter | Done |",
        "|--:|---------|:----:|",
    ]
    for i, ch in enumerate(chapters, 1):
        cid = chapter_id(ch["url"])
        lines.append(
            f"| {i} | [{esc(ch['title'])}]({ch['url']}){{ target=_blank rel=noopener }} | "
            f"<input type=\"checkbox\" class=\"vp-check\" data-module=\"{slug}\" "
            f"data-id=\"{cid}\" aria-label=\"Mark chapter {i} as read\"> |"
        )
    lines += [
        "",
        "---",
        "",
        f"<small>Chapter titles link to the original lessons on [Zerodha Varsity]({url}). "
        "The study notes above are an independent summary, not Varsity's text.</small>",
        "",
    ]
    return "\n".join(lines)


def main():
    data = {m["slug"]: m["chapters"] for m in json.loads((ROOT / "data/chapters.json").read_text())}
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("[0-9][0-9]-*.md"):
        old.unlink()

    table = [
        "| # | Module | Level | Chapters | Your progress |",
        "|--:|--------|-------|---------:|---------------|",
    ]
    for num, slug, title, level, summary in MODULES:
        chapters = data.get(slug, [])
        if not chapters:
            sys.exit(f"No chapters found for {slug}; run scripts/fetch_chapters.py")
        notes_file = ROOT / "data" / "notes" / f"{slug}.md"
        notes = notes_file.read_text() if notes_file.exists() else ""
        name = page_name(num, slug)
        (OUT / f"{name}.md").write_text(
            module_page(num, slug, title, level, summary, chapters, notes), encoding="utf-8"
        )
        table.append(
            f"| {num} | [{title}](modules/{name}.md) | {level} | {len(chapters)} | "
            f"<span class=\"vp-count\" data-module=\"{slug}\" data-total=\"{len(chapters)}\"></span> |"
        )

    index = DOCS / "index.md"
    text = index.read_text(encoding="utf-8")
    start, end = text.index(MARK_START) + len(MARK_START), text.index(MARK_END)
    index.write_text(text[:start] + "\n" + "\n".join(table) + "\n" + text[end:], encoding="utf-8")
    print(f"Wrote {len(MODULES)} module pages, {sum(len(v) for v in data.values())} chapters.")


if __name__ == "__main__":
    main()
