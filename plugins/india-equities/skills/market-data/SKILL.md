---
name: market-data
description: Get prices, financials, ratios and recent quarters for a company listed on NSE or BSE, and handle Indian reporting conventions correctly. Use before any analysis of an Indian listed company, or when the user asks for figures on an NSE or BSE stock, mentions crore or lakh, an April to March year, consolidated against standalone results, promoter holding, or where to find an Indian filing.
argument-hint: "[NSE symbol]"
---

# Indian market data

The other skills in this plugin rely on this one for data and conventions.

## Get the data

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" snapshot TCS
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" results TCS
```

- `snapshot`: price, market value, up to five years of accounts, ratios, multiples and accounting-quality scores.
- `results`: the latest quarter against a year ago and the previous quarter.
- Use the NSE symbol, such as `M&M` or `HDFCBANK`. Add `--market BSE` for a BSE-only company, and use its BSE symbol, not the six-digit scrip code. `DEMO` is an invented company for trying things offline.
- If a package is missing, install `${CLAUDE_PLUGIN_ROOT}/requirements.txt` and run it again.

**When there's no data.** The scripts read Yahoo Finance, so they need network access to it. If that's blocked, or a small company isn't covered, say so and ask for the annual report and latest results as files. Don't fill gaps from memory.

## Which source wins

1. Filings the user gives you.
2. The company's own filings on the exchange websites, its investor relations page, or SEBI's site for offer documents.
3. A connected data provider, if the user has one.
4. These scripts. Yahoo is unofficial and sometimes wrong.

Open filings through web search or the browser, as a person would. Don't write code to pull data from the exchanges' internal website endpoints; ask the user to download a file if you can't open it.

## Read the warnings

Both commands return `warnings`. Pass on each one that affects the answer, in plain words. They cover foreign-currency reporting, missing share counts, accounts distorted by a demerger, and book values that don't agree. If a warning says to check something, check it against a filing before you build on it, or tell the user it's unchecked.

## Conventions

- **Year:** April to March. FY26 ended on 31 March 2026. The June quarter is Q1. A few companies use another year end, so check.
- **Units:** 1 lakh = 1,00,000. 1 crore = 1,00,00,000 = 10 million. Report in ₹ crore with Indian digit grouping, and state the unit once per table.
- **Consolidated or standalone:** use consolidated for valuation, and say which you used. Never mix them in one comparison. A large gap between the two means subsidiaries matter.
- **Accounts:** most companies follow Ind AS. Banks follow RBI formats, with interest earned instead of revenue, and have no EBITDA.
- **Exceptional items** are shown on their own line in quarterly results. Give growth with and without them.
- **Per-share history** changes with bonus issues and splits, which are common. Compare only adjusted figures.
- **Leases** sit in debt under Ind AS 116. That matters for retail, airlines and hotels.

## What to look for in an Indian company

- Promoter holding, its trend, and the share **pledged**
- Related-party transactions, and loans or guarantees to group companies
- Auditor changes, qualifications and resignations
- Contingent liabilities, especially tax disputes
- Warrants and preferential issues to promoters
- Credit rating reports, which are free and often more candid than the annual report
- Whether the stock is under exchange surveillance, or trades too thinly for its price to mean much

These need filings; the scripts don't have them. Rules on disclosure deadlines, tax rates and margins change, so look up the current one instead of quoting it from memory.

## Advice

This is research support. Don't tell the user to buy or sell. In India, publishing research recommendations generally needs SEBI registration as a research analyst; say so if the user plans to share a rating or price target publicly. Don't use information the user says is confidential and price-sensitive.
