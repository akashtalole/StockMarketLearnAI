---
name: comps
description: Build a comparable company analysis in Excel for a company listed on NSE or BSE, with live formulas, peer statistics and implied value per share. Use when the user asks for comps, peer multiples, relative valuation or "is it cheap against peers" for an Indian stock, including banks and NBFCs.
argument-hint: "[company] [optional peers]"
---

# Comps for Indian companies

Follow the `market-data` skill for sources and conventions.

## 1. Choose the peers

Pick four to eight. Say why each one belongs, and name one obvious company you left out and why. In order of importance: same business and customers, similar economics (margin, capital needs), similar size, listed in India.

- Look inside "diversified" companies. A segment can be the real peer while the group isn't.
- Subsidiaries of multinationals often trade at a premium for their parentage. Flag them.
- Holding companies trade at a discount to what they own. Value them on their parts, not with this skill.
- Never mix banks, NBFCs or insurers with other companies. The script refuses to.
- If the best peers are unlisted or foreign, say so. It limits what the table can tell you.

Offer the list to the user if they're around. Otherwise go ahead and state it.

## 2. Build the workbook

Target first, then peers:

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" comps TCS INFY HCLTECH WIPRO TECHM --out TCS_comps.xlsx
```

It picks the measures: EV/EBITDA, EV/Sales, P/E and P/B for most companies; P/E and P/B for lenders. Profits cover the last twelve months where four unbroken quarters exist, otherwise the last financial year. The `Period` column shows which.

## 3. Check it before you interpret it

- `errors` must be empty. If `calculated` is false, tell the user to open the file in Excel so it calculates.
- Read `warnings`. Correct the blue cells on the Data sheet from filings where you can, and note the source in a comment. Formulas update by themselves.
- Tie the target's revenue and net profit to its latest filing. If you can't, say it's unverified.
- Look at each outlier. A very low P/E is often a one-off gain or a demerger, not a bargain. Remove distorted peers from the statistics and say so.
- If periods differ across peers, say so next to the result.

## 4. Say what it means

Lead with one sentence: where the target trades against the peer median, and whether its growth, margins and return on equity justify the gap. Then give:

- the implied value range at the lower quartile, median and upper quartile
- the two or three reasons for the premium or discount
- what would have to change for the gap to close
- what you couldn't verify

A discount isn't a reason to buy. Peers can all be expensive together, so mention where the group stands against its own history if you know it from a source.
