# StockMarketLearnAI: Varsity Study Companion

An [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) site, published on GitHub Pages, that works as a study guide to the free [Zerodha Varsity modules](https://zerodha.com/varsity/modules/).

**Live site:** https://akashtalole.github.io/StockMarketLearnAI/

The site has:

- A page for each of the 17 Varsity modules, with original study notes (key ideas, formulas, self-check questions).
- A checklist of every chapter, linking to the original lesson on zerodha.com, with progress saved in the browser.
- Learning paths, a glossary, search, and dark mode.

> Varsity's lessons are © Zerodha, and reproducing them is not permitted. This project collects **chapter titles and links only**. It does not copy lesson text or images. It is unofficial and is not investment advice.

## Repository layout

```
data/chapters.json        chapter titles and URLs for every module
data/notes/<slug>.md      original study notes, one file per module (edit these)
scripts/modules.py        module catalogue: order, titles, levels, summaries
scripts/build_pages.py    generates docs/modules/*.md and the home page table
scripts/fetch_chapters.py refreshes data/chapters.json from Varsity
docs/                     MkDocs sources (generated module pages live in docs/modules/)
mkdocs.yml                site configuration and navigation
```

## Run locally

```bash
pip install -r requirements.txt
```

```bash
python scripts/build_pages.py
```

```bash
mkdocs serve
```

Then open http://127.0.0.1:8000.

To pick up chapters that Varsity has added since, run `python scripts/fetch_chapters.py` and then `python scripts/build_pages.py`.

## Deploy

`.github/workflows/deploy.yml` builds the site with `mkdocs build --strict` on every push to `main` and publishes it to GitHub Pages. One-time setup: in **Settings → Pages**, set **Source** to **GitHub Actions**.
