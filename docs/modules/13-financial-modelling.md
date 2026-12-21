---
title: "13. Integrated Financial Modelling"
description: "Build a three-statement model in Excel, with schedules and a DCF valuation."
---

# 13. Integrated Financial Modelling

<span class="vp-badge">Advanced</span><span class="vp-badge">18 chapters</span>

> Build a three-statement model in Excel, with schedules and a DCF valuation.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/financial-modelling/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="financial-modelling" data-total="18"></div>

<div class="vt-tutor" data-module="financial-modelling" data-title="Integrated Financial Modelling" data-help="../../ai-tutor/"></div>

## Study notes

### Key ideas

An **integrated financial model** links the P&L, balance sheet and cash flow statement so that changing one assumption flows through all three, and on to the valuation.

1. **Workbook setup:** consistent formatting, inputs kept separate from calculations, one sheet per schedule.
2. **Historical data:** usually 5 or more years of financials, cleaned and standardised.
3. **Assumptions:** growth rates, margins, working-capital days, capex and tax rate. Ground each one in history and in industry context.
4. **Revenue model:** break revenue into its drivers (volume × price, or segments).
5. **Asset schedule:** opening gross block + capex − disposals; depreciation; net block.
6. **Debt schedule:** opening debt + borrowings − repayments, and the interest cost.
7. **Reserves schedule:** opening reserves + PAT − dividends.
8. **Projections:** a P&L and balance sheet for the forecast years.
9. **Cash flow statement:** derived from changes in the balance sheet. The model *balances* when assets equal liabilities plus equity.
10. **Valuation:** FCFF or FCFE, cost of equity (risk-free rate + β × equity risk premium), WACC with the debt tax shield, terminal growth, and DCF.

### Formulas

$$
FCFF = EBIT(1-t) + D\&A - \text{Capex} - \Delta NWC
$$

$$
WACC = \frac{E}{V}R_e + \frac{D}{V}R_d(1-t), \qquad R_e = R_f + \beta(R_m - R_f)
$$

!!! tip "Sanity checks"
    The terminal value is often more than half of the DCF value. Run a sensitivity table (WACC against terminal growth) and be suspicious when terminal growth comes close to the discount rate.

## Quiz

8 questions on this module. Answers and explanations appear when you check; the pass mark is 70%. Your best score is saved in this browser only.

<div class="vq" data-module="financial-modelling" data-title="Integrated Financial Modelling"><script type="application/json">[{"q": "An integrated financial model links", "options": ["The P&L, balance sheet and cash flow statement, so changes in assumptions flow through all three", "Only the P&L to the share price", "The share price to the dividend", "Only the cash flow statement to the valuation"], "explain": "A change in any assumption should update all three statements and the valuation."}, {"q": "Net block equals", "options": ["Gross block − accumulated depreciation", "Gross block + capex", "Revenue − depreciation", "Total assets − total liabilities"], "explain": "The asset schedule tracks gross block, depreciation and net block over time."}, {"q": "In the reserves schedule, closing reserves equal", "options": ["Opening reserves + profit after tax − dividends", "Opening reserves + revenue", "Profit after tax − capex", "Opening reserves − debt"], "explain": "Profit that isn't paid out as dividends adds to reserves."}, {"q": "Free cash flow to the firm (FCFF) is", "options": ["EBIT × (1 − tax rate) + depreciation and amortisation − capex − change in working capital", "Net profit + dividends", "Revenue − EBITDA", "EBITDA + capex"], "explain": "It's the cash available to all capital providers, both debt and equity."}, {"q": "WACC uses the after-tax cost of debt because", "options": ["Interest is tax-deductible, which creates a tax shield", "Debt is always cheaper than equity", "Lenders pay the company's taxes", "Equity is tax-free"], "explain": "Each ₹1 of interest reduces taxable profit, so debt effectively costs less."}, {"q": "Using CAPM, the cost of equity is", "options": ["Risk-free rate + beta × equity risk premium", "Dividend ÷ price", "Interest rate × (1 − tax rate)", "Earnings growth + inflation"], "explain": "Investors expect the risk-free rate plus compensation for market risk, scaled by beta."}, {"q": "If the terminal growth rate is set close to the discount rate, the DCF value", "options": ["Balloons, so the result should be treated with suspicion", "Becomes more accurate", "Doesn't change", "Becomes negative"], "explain": "The terminal value formula divides by (r − g), so as g approaches r the value explodes."}, {"q": "A three-statement model \"balances\" when", "options": ["Total assets equal total liabilities plus equity in every year", "Revenue equals expenses", "Cash equals profit", "Debt equals equity"], "explain": "If it doesn't balance, a link between the statements is broken."}]</script></div>

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [Introduction to Financial Modelling](https://zerodha.com/varsity/chapter/introduction-to-financial-modelling/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="introduction-to-financial-modelling" aria-label="Mark chapter 1 as read"> |
| 2 | [Excel workbook setup](https://zerodha.com/varsity/chapter/excel-workbook-setup/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="excel-workbook-setup" aria-label="Mark chapter 2 as read"> |
| 3 | [Historical Data](https://zerodha.com/varsity/chapter/historical-data/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="historical-data" aria-label="Mark chapter 3 as read"> |
| 4 | [Assumptions (Part 1)](https://zerodha.com/varsity/chapter/assumptions-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="assumptions-part-1" aria-label="Mark chapter 4 as read"> |
| 5 | [Assumptions (Part 2)](https://zerodha.com/varsity/chapter/financial-model-assumptions-part-2-pl-inventory-ratios/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="financial-model-assumptions-part-2-pl-inventory-ratios" aria-label="Mark chapter 5 as read"> |
| 6 | [Revenue model](https://zerodha.com/varsity/chapter/revenue-model/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="revenue-model" aria-label="Mark chapter 6 as read"> |
| 7 | [Asset Schedule (Part 1)](https://zerodha.com/varsity/chapter/asset-schedule/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="asset-schedule" aria-label="Mark chapter 7 as read"> |
| 8 | [Asset Schedule (Part 2)](https://zerodha.com/varsity/chapter/asset-schedule-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="asset-schedule-part-2" aria-label="Mark chapter 8 as read"> |
| 9 | [Debt Schedule](https://zerodha.com/varsity/chapter/debt-schedule/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="debt-schedule" aria-label="Mark chapter 9 as read"> |
| 10 | [Reserves Schedule (Part 1)](https://zerodha.com/varsity/chapter/reserves-schedule-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="reserves-schedule-part-1" aria-label="Mark chapter 10 as read"> |
| 11 | [Reserves Schedule (Part 2)](https://zerodha.com/varsity/chapter/reserves-schedule-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="reserves-schedule-part-2" aria-label="Mark chapter 11 as read"> |
| 12 | [Projections](https://zerodha.com/varsity/chapter/projections/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="projections" aria-label="Mark chapter 12 as read"> |
| 13 | [Cash flow statement](https://zerodha.com/varsity/chapter/cash-flow-statement-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="cash-flow-statement-2" aria-label="Mark chapter 13 as read"> |
| 14 | [Valuation (Part 1) – Overview](https://zerodha.com/varsity/chapter/valuation-part-1-overview/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="valuation-part-1-overview" aria-label="Mark chapter 14 as read"> |
| 15 | [Valuation (Part 2) – FCFF & FCFE](https://zerodha.com/varsity/chapter/fcff-fcfe/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="fcff-fcfe" aria-label="Mark chapter 15 as read"> |
| 16 | [Valuation (Part 3) – Risk Premium & Tax Shield](https://zerodha.com/varsity/chapter/valuation-part-3-risk-premium-tax-shield/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="valuation-part-3-risk-premium-tax-shield" aria-label="Mark chapter 16 as read"> |
| 17 | [Weighted average cost of capital and Terminal Growth](https://zerodha.com/varsity/chapter/weighted-average-cost-of-capital-and-terminal-growth/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="weighted-average-cost-of-capital-and-terminal-growth" aria-label="Mark chapter 17 as read"> |
| 18 | [Discounted Cash Flow Analysis (DCF)](https://zerodha.com/varsity/chapter/discounted-cash-flow-analysis-dcf/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="financial-modelling" data-id="discounted-cash-flow-analysis-dcf" aria-label="Mark chapter 18 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/financial-modelling/). The study notes above are an independent summary, not Varsity's text.</small>
