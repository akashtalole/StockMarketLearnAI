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

import yaml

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


PASS_MARK = "70%"


def load_quizzes():
    quizzes = yaml.safe_load((ROOT / "data/quizzes.yml").read_text(encoding="utf-8"))
    for slug, questions in quizzes.items():
        for i, q in enumerate(questions, 1):
            opts = q.get("options", [])
            if len(opts) != 4 or len(set(opts)) != 4 or not q.get("q") or not q.get("explain"):
                sys.exit(f"data/quizzes.yml: {slug} question {i} needs q, explain and 4 distinct options")
    return quizzes


def quiz_block(slug, title, questions):
    if not questions:
        return []
    payload = json.dumps(questions, ensure_ascii=False).replace("</", "<\\/")
    return [
        "## Quiz",
        "",
        f"{len(questions)} questions on this module. Answers and explanations appear when you check; "
        f"the pass mark is {PASS_MARK}. Your best score is saved in this browser only.",
        "",
        f'<div class="vq" data-module="{slug}" data-title="{title}">'
        f'<script type="application/json">{payload}</script></div>',
        "",
    ]


def explainer_block(slug):
    names = MODULE_EXPLAINERS.get(slug, [])
    if not names:
        return []
    links = " · ".join(f"[{EXPLAINERS[n]}](../explainers/{n}.md)" for n in names)
    return [f'!!! tip "Interactive explainers"', f"    {links}", ""]


def module_page(num, slug, title, level, summary, chapters, notes, questions=None):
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
        *quiz_block(slug, title, questions),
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

    quizzes = load_quizzes()
    unknown = set(quizzes) - {m[1] for m in MODULES}
    if unknown:
        sys.exit(f"data/quizzes.yml has unknown modules: {sorted(unknown)}")
    table = [
        "| # | Module | Level | Chapters | Your progress | Quiz best |",
        "|--:|--------|-------|---------:|---------------|-----------|",
    ]
    quiz_rows = []
    for num, slug, title, level, summary in MODULES:
        chapters = data.get(slug, [])
        if not chapters:
            sys.exit(f"No chapters found for {slug}; run scripts/fetch_chapters.py")
        notes_file = ROOT / "data" / "notes" / f"{slug}.md"
        notes = notes_file.read_text() if notes_file.exists() else ""
        name = page_name(num, slug)
        (OUT / f"{name}.md").write_text(
            module_page(num, slug, title, level, summary, chapters, notes, quizzes.get(slug)), encoding="utf-8"
        )
        table.append(
            f"| {num} | [{title}](modules/{name}.md) | {level} | {len(chapters)} | "
            f"<span class=\"vp-count\" data-module=\"{slug}\" data-total=\"{len(chapters)}\"></span> | "
            f"<span class=\"vq-badge\" data-module=\"{slug}\"></span> |"
        )
        if quizzes.get(slug):
            quiz_rows.append(
                f"| {num} | [{title}](modules/{name}.md#quiz) | {len(quizzes[slug])} | "
                f"<span class=\"vq-badge\" data-module=\"{slug}\"></span> |"
            )

    index = DOCS / "index.md"
    text = index.read_text(encoding="utf-8")
    start, end = text.index(MARK_START) + len(MARK_START), text.index(MARK_END)
    index.write_text(text[:start] + "\n" + "\n".join(table) + "\n" + text[end:], encoding="utf-8")
    write_quiz_page(quiz_rows, [m[1] for m in MODULES if quizzes.get(m[1])], sum(map(len, quizzes.values())))
    print(f"Wrote {len(MODULES)} module pages, {sum(len(v) for v in data.values())} chapters.")


def write_quiz_page(rows, slugs, total):
    text = "\n".join([
        "---",
        "title: Quizzes",
        "---",
        "",
        "# Module quizzes",
        "",
        f"Check your understanding with {total} questions across {len(slugs)} modules. Every question has an "
        f"explanation, the order changes each time you retake, and the pass mark is {PASS_MARK}. "
        "Scores are saved in this browser only.",
        "",
        f'<p class="vq-summary" data-modules="{",".join(slugs)}"></p>',
        "",
        "| # | Module | Questions | Your best |",
        "|--:|--------|----------:|-----------|",
        *rows,
        "",
        '<button class="md-button vq-reset" type="button">Reset quiz scores</button>',
        "",
        "!!! tip \"How to use the quizzes\"",
        "    Read the module's study notes and the Varsity chapters first, then take the quiz. If you miss "
        "a question, the explanation points you to the idea to revisit. For questions of your own, ask the "
        "module's AI tutor and use its *Quiz me* button.",
        "",
        "<!-- Generated by scripts/build_pages.py from data/quizzes.yml. -->",
        "",
    ])
    (DOCS / "quizzes.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
