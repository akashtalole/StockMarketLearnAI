#!/usr/bin/env python3
"""Refresh data/chapters.json with chapter titles and links from Zerodha Varsity.

Only titles and URLs are collected. Lesson text is not copied, because Varsity
does not permit reproduction of its material.

Run from the repository root:  python scripts/fetch_chapters.py
"""
import html
import json
import pathlib
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from modules import MODULES, VARSITY_MODULE_URL  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (compatible; varsity-study-companion)"}
# Regular modules list chapters as <h3 class="title"><a class="inv" href=...>;
# Innerworth uses a paginated table of <td><a href=...>.
PATTERNS = [
    re.compile(r'<h3 class="title">\s*<a\s+class="inv" href="(https://zerodha\.com/varsity/chapter/[^"]+)">\s*(.*?)</a>', re.S),
    re.compile(r'<td>\s*<a href="(https://zerodha\.com/varsity/chapter/[^"]+)">(.*?)</a>', re.S),
]


def get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def clean(title: str) -> str:
    title = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", title))).strip()
    return re.sub(r"^\d+\.\s*", "", title)


def fetch_module(slug: str):
    base = VARSITY_MODULE_URL.format(slug=slug)
    chapters, seen, page = [], set(), 1
    while True:
        page_html = get(base if page == 1 else f"{base}page/{page}/")
        new = 0
        for pattern in PATTERNS:
            for href, title in pattern.findall(page_html):
                if href not in seen:
                    seen.add(href)
                    chapters.append({"title": clean(title), "url": href})
                    new += 1
        if new == 0 or f"{slug}/page/{page + 1}/" not in page_html:
            return chapters
        page += 1
        time.sleep(1)


def main():
    result = []
    for _, slug, *_ in MODULES:
        chapters = fetch_module(slug)
        print(f"{slug}: {len(chapters)} chapters")
        result.append({"slug": slug, "url": VARSITY_MODULE_URL.format(slug=slug), "chapters": chapters})
        time.sleep(1)
    (ROOT / "data/chapters.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
