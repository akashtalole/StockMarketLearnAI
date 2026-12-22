---
name: one-pager
description: Create a one-page or two-page profile of a company listed on NSE or BSE, for a pitch book, meeting or watchlist. Use when the user asks for a company profile, tearsheet, one-pager, strip profile or business overview of an Indian company.
argument-hint: "[company]"
---

# Company profile

Follow the `market-data` skill for sources and conventions.

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" snapshot TITAN
```

Use the annual report, investor presentation and latest shareholding pattern for everything the snapshot lacks. Ask what the page is for if it isn't clear: a buyer, a lender and an investor each need a different emphasis. Default to an investor.

## The page

| Part | Contents |
|---|---|
| Header | Name, NSE symbol and BSE code, sector, price and date, market value in ₹ crore |
| Business | Two or three sentences: what it sells, to whom, and how it makes money |
| Mix | Revenue by segment and region, latest year |
| Financials | Three to five years of revenue, operating profit, margin, net profit, return on equity and net debt |
| Valuation | P/E, P/B, EV/EBITDA, against two or three peers if there's room |
| Ownership | Promoters, foreign and domestic institutions, public; share pledged |
| People | Promoter or parent, chairperson, chief executive, chief financial officer |
| Recent events | Three at most, dated |
| Strengths and risks | Three of each, each one specific and backed by a figure |

For lenders, replace operating profit, net debt and EV/EBITDA with net interest income, loan growth, NPA and capital ratio.

## Make it good

- Everything fits without shrinking the text below 9 points. Cut words, not type size.
- One chart at most, only if it shows something the table doesn't.
- "Market leader" needs a share and a source. Otherwise leave it out.
- Label the period and unit of every figure. Mark any figure you couldn't verify.
- Default to PowerPoint, or use the format the user asks for. Render it to an image and look at it before you hand it over.
