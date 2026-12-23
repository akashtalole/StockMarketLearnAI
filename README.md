# StockMarketLearnAI: Varsity Study Companion

An [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) site, published on GitHub Pages, that works as a study guide to the free [Zerodha Varsity modules](https://zerodha.com/varsity/modules/).

**Live site:** https://akashtalole.github.io/StockMarketLearnAI/

The site has:

- A page for each of the 17 Varsity modules, with original study notes (key ideas, formulas, self-check questions).
- A checklist of every chapter, linking to the original lesson on zerodha.com, with progress saved in the browser.
- **Module quizzes:** 131 original multiple-choice questions across all 17 modules (`data/quizzes.yml`). Each has an explanation, the order shuffles on every attempt, there's a 70% pass mark, and best scores are kept in the browser. See the Quizzes page and the quiz section of each module page.
- **Nine interactive visual explainers** (`docs/explainers/`): SIP compounding, candlestick anatomy, futures leverage and M2M, volatility ranges, option Greeks, an option payoff builder, bond prices and yields, diversification and a position sizing simulator. Vanilla JS and SVG in `docs/javascripts/explainers.js`, no external libraries.
- Learning paths, a glossary, search, and dark mode.
- **An AI tutor on every module page.** It's backed by 17 [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents), one per module, and offers free-form Q&A plus one-click *Explain simply*, *Quiz me*, *Flashcards* and *Worked example* (calculations run in Python). See [docs/ai-tutor.md](docs/ai-tutor.md).

> Varsity's lessons are © Zerodha, and reproducing them is not permitted. This project collects **chapter titles and links only**. It does not copy lesson text or images. It is unofficial and is not investment advice.

## Analyst Studio

[`analyst-studio/`](analyst-studio/) is a separate Python app with advanced technical and fundamental analysis tools: a market screener and watchlist, a scored technical view, backtesting, forensic accounting scores, DCF valuation, pairs and portfolio analysis. See its README to run it.

## Claude plugin for NSE and BSE

[`plugins/india-equities/`](plugins/india-equities/) gives Claude skills for Indian equity research: screening, comps, DCF, quarterly results, initiation reports, company profiles and data packs, plus four agents that research a company, read filings, check figures and challenge a view. This repository is also the marketplace that serves it:

```bash
claude plugin marketplace add akashtalole/StockMarketLearnAI
```

```bash
claude plugin install india-equities@stockmarketlearn
```

[`plugins/kite-portfolio/`](plugins/kite-portfolio/) reviews a Zerodha portfolio through Zerodha's official Kite MCP. It's read-only by design: orders, GTTs and alerts are blocked.

```bash
claude plugin install kite-portfolio@stockmarketlearn
```

## Repository layout

```
data/chapters.json        chapter titles and URLs for every module
data/notes/<slug>.md      original study notes, one file per module (edit these)
data/quizzes.yml          quiz questions per module (first option is the correct one)
scripts/modules.py        module catalogue: order, titles, levels, summaries
scripts/build_pages.py    generates docs/modules/*.md and the home page table
scripts/fetch_chapters.py refreshes data/chapters.json from Varsity
scripts/build_agents.py   generates agents/varsity-<module>.md (one tutor agent per module)
agents/, environments/    Managed Agents definitions, synced with `ant apply`
tutor-api/                FastAPI service between the site and Managed Agents (holds the API key)
overrides/                MkDocs theme override that passes the tutor API URL to the page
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

## AI tutor

The chat panel only appears when the site is built with `TUTOR_API_URL` set. To run the tutor:

```bash
ant auth login   # or set ANTHROPIC_API_KEY
```

```bash
python scripts/build_agents.py
```

```bash
ant apply --dry-run agents environments
```

```bash
ant apply agents environments
```

Commit the `claude-lock.json` that `ant apply` writes, deploy `tutor-api/` (see its Dockerfile), and set the `TUTOR_API_URL` repository variable. The full guide is in [docs/ai-tutor.md](docs/ai-tutor.md).

## Deploy

`.github/workflows/deploy.yml` builds the site with `mkdocs build --strict` on every push to `main` and publishes it to GitHub Pages. One-time setup: in **Settings → Pages**, set **Source** to **GitHub Actions**.
