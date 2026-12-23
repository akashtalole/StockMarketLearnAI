---
name: initiate
description: Write an in-depth first research report on a company listed on NSE or BSE, covering business, industry, governance, financials, valuation and risks, with Excel models. Use when the user asks for initiating coverage, a deep dive, a full research report or an investment thesis on an Indian company.
argument-hint: "[company]"
---

# Initiation report

Follow the `market-data` skill for sources and conventions. This is a long job, so agree the scope first: who will read it, how long it should be, and whether the user has filings or a view already.

## 1. Gather

Collect at least two annual reports, the last four quarterly results, the latest investor presentation and call transcript, the shareholding pattern, a credit rating report, and for a recent listing the offer document (RHP). Then:

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" snapshot TITAN
```

List what's missing before you start writing. If there are no filings at all, offer a shorter report and say what it can't cover.

## 2. Form a view

Write these down before drafting. The report follows from them:

- What does the market believe, judging by the price? Use the reverse DCF from the `dcf` skill.
- Where do you differ, and what's your evidence?
- What would prove you wrong, and when would you know?

If you don't differ from the market, say so. That's a finding.

## 3. Value it

Use the `dcf` skill and the `comps` skill. Reconcile the two: if they disagree, explain which assumption causes it. For groups with separate businesses or listed subsidiaries, add a sum of the parts.

## 4. Write

1. **Summary, one page:** the view, three reasons, valuation range, main risks
2. **Business:** products, customers, how a rupee of revenue turns into profit
3. **Industry:** size and growth with sources, structure, pricing power, regulation
4. **Competitive position:** what protects returns, tested against the return on capital record
5. **Governance:** promoter record, pledges, related parties, capital allocation, auditor, board, pay. Give this real space; it's where Indian investors have lost the most
6. **Financials:** growth, margins, cash conversion, returns, balance sheet. Explain the turning points
7. **Forecast:** each driver with its evidence
8. **Valuation:** both methods, sensitivity, what the price implies
9. **Risks:** ranked, each with an early warning sign
10. **Sources**

The snapshot's Piotroski, Altman and Beneish scores are screens. Mention a weak one along with what you found when you looked into it. Don't present it as an accusation.

## 5. Ratings and targets

Give a valuation range and the reasoning. Add a rating or a price target only if the user asks for one, mark the document "Draft, for internal use", and tell them that publishing research recommendations in India generally requires SEBI registration and set disclosures.

## 6. Check

- Every number in the text matches the workbook, and every workbook input has a source.
- Facts, management's claims and your judgement are clearly separated.
- Charts have titles, units and sources.
- Read it as someone who owns the stock, then as someone who has sold it. Fix what each would object to.

Then get a second opinion. Run `numbers-checker` and `thesis-challenger` on the finished draft, at the same time. Fix what's wrong, answer the challenges in the risks section, and tell the user what's still open. For long filings, use a `filings-reader` for each document while you gather.
