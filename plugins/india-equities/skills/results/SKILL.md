---
name: results
description: Analyse the quarterly results of a company listed on NSE or BSE and write a results note. Use when the user asks about quarterly results, Q1, Q2, Q3 or Q4 FY numbers, a results update, beat or miss, or what changed after results for an Indian company.
argument-hint: "[company] [quarter, e.g. Q2 FY27]"
---

# Quarterly results note

Follow the `market-data` skill for sources and conventions.

## 1. Get the right quarter

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" results TCS
```

Check `quarter` against what the user asked for. Yahoo can lag. If a newer quarter should be out, find the results filing, and use its numbers.

You need the **results filing** for exceptional items, segments and notes, plus the investor presentation and call transcript for guidance. If you can't open them, ask the user for the PDF. With only the script's data, write a short numbers-only note and label it that way.

## 2. Work out what happened

- **Compare with a year ago first.** Indian businesses are seasonal: festivals in Q3, monsoon in Q2, government spending in Q4. The previous quarter comes second.
- Use consolidated figures. Mention standalone only if the story differs.
- Strip out exceptional items, and show profit both ways.
- Split growth into volume, price, currency and acquisitions where disclosed.
- Explain a margin change by its cause: input costs, mix, wages, operating leverage.
- Check that profit growth isn't just other income or a lower tax rate.
- September and March quarters include a balance sheet and cash flow. Check receivables, inventory and debt.

Sector measures matter more than the headline. Look for: net interest margin, slippages, gross and net NPA, credit cost, CASA and capital ratio (banks); constant-currency growth, deal wins and attrition (IT); volume growth (consumer); EBITDA per tonne (steel, cement); same-store sales (retail); US sales and plant inspections (pharma); order inflow and book (capital goods).

## 3. Beat or miss

Only claim a beat or miss against an estimate you can cite, with its source and date. If you have none, compare with management's guidance and the recent trend, and say that no consensus was available. Never invent a consensus figure.

## 4. Write the note

One to two pages, as a Word document if the user wants a file:

1. **Headline:** the one thing that matters, in a sentence
2. **Table:** this quarter, a year ago, the previous quarter and both changes, for revenue, operating profit and margin, profit before exceptional items, and net profit
3. **What drove it:** three or four points, each with a number
4. **What management said:** guidance, attributed to the call or release
5. **What it changes:** which assumptions move, and by how much
6. **What to watch next**
7. **Sources**, with dates and links, and anything unverified

Leave cells blank where data is missing. Don't estimate a missing quarter.
