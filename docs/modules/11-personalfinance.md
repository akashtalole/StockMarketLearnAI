---
title: "11. Personal Finance – Mutual Funds"
description: "Personal finance maths, retirement planning, mutual fund types, evaluation metrics, ETFs and asset allocation."
---

# 11. Personal Finance – Mutual Funds

<span class="vp-badge">Beginner</span><span class="vp-badge">33 chapters</span>

> Personal finance maths, retirement planning, mutual fund types, evaluation metrics, ETFs and asset allocation.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/personalfinance/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="personalfinance" data-total="33"></div>

<div class="vt-tutor" data-module="personalfinance" data-title="Personal Finance – Mutual Funds" data-help="../../ai-tutor/"></div>

!!! tip "Interactive explainers"
    [Compounding and SIPs](../explainers/compounding.md) · [Bond prices and yields](../explainers/bond-yield.md)

## Study notes

### Personal finance maths

- **Time value of money:** future value, present value, CAGR and the effect of inflation. These few formulas answer most "how much do I need?" questions.
- **The retirement problem:** estimate today's expenses, inflate them to your retirement year, then work out the corpus that funds those expenses for your retirement years, and the monthly investment (SIP) that builds it.

$$
FV = PV(1+r)^n, \qquad CAGR = \left(\frac{\text{End}}{\text{Start}}\right)^{1/n} - 1
$$

$$
\text{SIP for target } FV:\quad P = \frac{FV \cdot i}{\left[(1+i)^n - 1\right](1+i)}
$$

where $i$ is the monthly rate and $n$ is the number of months (assuming you invest at the start of each month).

### Mutual funds

- **Structure:** an AMC manages the money, a trustee oversees it, a custodian holds the assets, and SEBI regulates the whole arrangement. **NAV** is the per-unit value of the fund.
- **Fact sheets** list a fund's holdings, portfolio stats, expense ratio, benchmark and fund manager.
- **Equity schemes** (by SEBI categorisation): large cap, mid cap, small cap, multi cap, flexi cap, ELSS, sectoral or thematic, and others.
- **Debt funds:** overnight, liquid, short duration, corporate bond, gilt, credit risk and others. The risks are **interest-rate** (duration) risk and **credit** risk.
- **Index funds and ETFs** are low-cost, passive and judged by **tracking error**. **Smart-beta** funds follow rules-based factor tilts.
- **Arbitrage funds** capture the cash–futures spread and are low-risk.
- **Costs:** the expense ratio is charged daily. **Direct** plans cost less than **regular** plans because they pay no distributor commission.

### Evaluating a fund

| Metric | What it tells you |
|--------|-------------------|
| Rolling returns | How consistent returns have been across many start dates (better than point-to-point) |
| XIRR | The true return on irregular cash flows such as SIPs |
| Standard deviation | Total volatility |
| Beta | Sensitivity to the benchmark |
| Sharpe ratio | Return per unit of total risk |
| Sortino ratio | Return per unit of downside risk |
| Up/down capture | How much of the benchmark's rises and falls the fund captures |

$$
\text{Sharpe} = \frac{R_p - R_f}{\sigma_p}
$$

### Building a portfolio

- Start from **asset allocation**: the equity, debt and gold mix set by your goals and horizon. Then pick a few funds per bucket. More funds add overlap, not diversification.
- **Macroeconomics** (interest rates, inflation, growth) explains how each asset class behaves.

## Quiz

8 questions on this module. Answers and explanations appear when you check; the pass mark is 70%. Your best score is saved in this browser only.

<div class="vq" data-module="personalfinance" data-title="Personal Finance – Mutual Funds"><script type="application/json">[{"q": "A mutual fund's NAV is", "options": ["The per-unit value of the fund's net assets", "The fund's annual profit", "The minimum SIP amount", "The fund's expense ratio"], "explain": "NAV = (assets − liabilities) ÷ units outstanding, calculated daily."}, {"q": "Why does a direct plan cost less than a regular plan of the same fund?", "options": ["It pays no distributor commission, so its expense ratio is lower", "It holds different stocks", "Regular plans are tax-free", "Direct plans have no fund manager"], "explain": "Same portfolio, lower costs, so direct plans earn more over time."}, {"q": "₹1 lakh grows to ₹2 lakh in 6 years. What is the CAGR, roughly?", "options": ["About 12.2%", "About 16.7%", "About 100%", "About 6%"], "explain": "CAGR = (2 / 1)^(1/6) − 1 ≈ 12.2%. Simple division (100% ÷ 6) overstates it."}, {"q": "Rolling returns are more informative than a single point-to-point return because they", "options": ["Show how consistent returns were across many start dates", "Always look higher", "Ignore bad years", "Include dividends twice"], "explain": "A single period can flatter or punish a fund depending on the start and end dates."}, {"q": "The Sharpe ratio measures", "options": ["Excess return per unit of total risk", "Return per unit of downside risk only", "How closely a fund tracks its index", "The fund's expense ratio"], "explain": "Sharpe = (fund return − risk-free rate) ÷ standard deviation. The Sortino ratio uses downside risk only."}, {"q": "The two main risks in debt funds are", "options": ["Interest-rate (duration) risk and credit risk", "Equity market risk only", "No risk at all", "Currency risk only"], "explain": "Longer duration means bigger NAV swings when rates move, and lower-rated bonds carry default risk."}, {"q": "An index fund should mainly be judged on", "options": ["tracking error and cost", "beating its index", "its manager's stock picks", "its number of holdings"], "explain": "Its job is to match the index cheaply."}, {"q": "XIRR is the right measure of return for", "options": ["Investments with irregular cash flows, such as SIPs", "A single lump sum held for exactly one year", "Comparing expense ratios", "Measuring volatility"], "explain": "XIRR accounts for the timing of every cash flow in and out."}]</script></div>

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [Background and Orientation](https://zerodha.com/varsity/chapter/background-and-orientation/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="background-and-orientation" aria-label="Mark chapter 1 as read"> |
| 2 | [Personal Finance Math (Part 1)](https://zerodha.com/varsity/chapter/personal-finance-math-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="personal-finance-math-part-1" aria-label="Mark chapter 2 as read"> |
| 3 | [Personal Finance Math (Part 2)](https://zerodha.com/varsity/chapter/personal-finance-math-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="personal-finance-math-part-2" aria-label="Mark chapter 3 as read"> |
| 4 | [The retirement problem (Part 1)](https://zerodha.com/varsity/chapter/the-retirement-problem-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-retirement-problem-part-1" aria-label="Mark chapter 4 as read"> |
| 5 | [The retirement problem (Part 2)](https://zerodha.com/varsity/chapter/the-retirement-problem-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-retirement-problem-part-2" aria-label="Mark chapter 5 as read"> |
| 6 | [Introduction to Mutual Funds](https://zerodha.com/varsity/chapter/introduction-to-mutual-funds/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="introduction-to-mutual-funds" aria-label="Mark chapter 6 as read"> |
| 7 | [Concept of fund & NAV](https://zerodha.com/varsity/chapter/concept-of-fund-nav/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="concept-of-fund-nav" aria-label="Mark chapter 7 as read"> |
| 8 | [The mutual fund fact-sheet](https://zerodha.com/varsity/chapter/the-mutual-fund-fact-sheet/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-mutual-fund-fact-sheet" aria-label="Mark chapter 8 as read"> |
| 9 | [The Equity scheme (Part 1)](https://zerodha.com/varsity/chapter/the-equity-scheme-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-equity-scheme-part-1" aria-label="Mark chapter 9 as read"> |
| 10 | [Equity Scheme (Part 2)](https://zerodha.com/varsity/chapter/equity-scheme-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="equity-scheme-part-2" aria-label="Mark chapter 10 as read"> |
| 11 | [The Debt funds (Part 1)](https://zerodha.com/varsity/chapter/the-debt-funds-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-debt-funds-part-1" aria-label="Mark chapter 11 as read"> |
| 12 | [The Debt funds (Part 2)](https://zerodha.com/varsity/chapter/the-debt-funds-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-debt-funds-part-2" aria-label="Mark chapter 12 as read"> |
| 13 | [The Debt funds (Part 3)](https://zerodha.com/varsity/chapter/the-debt-funds-part-3/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-debt-funds-part-3" aria-label="Mark chapter 13 as read"> |
| 14 | [The Debt Funds (Part 4)](https://zerodha.com/varsity/chapter/the-debt-funds-part-4/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-debt-funds-part-4" aria-label="Mark chapter 14 as read"> |
| 15 | [Investing in Bonds](https://zerodha.com/varsity/chapter/investing-in-bonds/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="investing-in-bonds" aria-label="Mark chapter 15 as read"> |
| 16 | [Index Funds](https://zerodha.com/varsity/chapter/introduction-to-index-funds/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="introduction-to-index-funds" aria-label="Mark chapter 16 as read"> |
| 17 | [Arbitrage Funds](https://zerodha.com/varsity/chapter/arbitrage-funds/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="arbitrage-funds" aria-label="Mark chapter 17 as read"> |
| 18 | [Measuring Mutual fund Returns](https://zerodha.com/varsity/chapter/measuring-mutual-fund-returns/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="measuring-mutual-fund-returns" aria-label="Mark chapter 18 as read"> |
| 19 | [Rolling Returns](https://zerodha.com/varsity/chapter/rolling-returns/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="rolling-returns" aria-label="Mark chapter 19 as read"> |
| 20 | [Mutual fund Expense Ratio, Direct, and Regular plans](https://zerodha.com/varsity/chapter/mutual-fund-expense-ratio-direct-and-regular-plans/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="mutual-fund-expense-ratio-direct-and-regular-plans" aria-label="Mark chapter 20 as read"> |
| 21 | [Mutual Benchmarking](https://zerodha.com/varsity/chapter/mutual-benchmarking/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="mutual-benchmarking" aria-label="Mark chapter 21 as read"> |
| 22 | [Mutual Fund Beta, SD, and Sharpe Ratio](https://zerodha.com/varsity/chapter/mutual-fund-risk-metrics/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="mutual-fund-risk-metrics" aria-label="Mark chapter 22 as read"> |
| 23 | [Sortino and the Capture Ratios](https://zerodha.com/varsity/chapter/sortino-and-the-capture-ratios/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="sortino-and-the-capture-ratios" aria-label="Mark chapter 23 as read"> |
| 24 | [How to analyse an Equity Mutual fund?](https://zerodha.com/varsity/chapter/how-to-analyse-an-equity-mutual-fund/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="how-to-analyse-an-equity-mutual-fund" aria-label="Mark chapter 24 as read"> |
| 25 | [How to analyze a debt mutual fund?](https://zerodha.com/varsity/chapter/how-to-analyze-a-debt-mutual-fund/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="how-to-analyze-a-debt-mutual-fund" aria-label="Mark chapter 25 as read"> |
| 26 | [The Mutual Fund Portfolio](https://zerodha.com/varsity/chapter/the-mutual-fund-portfolio/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="the-mutual-fund-portfolio" aria-label="Mark chapter 26 as read"> |
| 27 | [Smart-beta funds](https://zerodha.com/varsity/chapter/smart-beta-funds/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="smart-beta-funds" aria-label="Mark chapter 27 as read"> |
| 28 | [Asset Allocation, An Introduction](https://zerodha.com/varsity/chapter/asset-allocation-an-introduction/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="asset-allocation-an-introduction" aria-label="Mark chapter 28 as read"> |
| 29 | [Exchange-traded funds (ETF)](https://zerodha.com/varsity/chapter/exchange-traded-funds-etf/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="exchange-traded-funds-etf" aria-label="Mark chapter 29 as read"> |
| 30 | [Basics of Macro Economics](https://zerodha.com/varsity/chapter/basics-of-macro-economics/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="basics-of-macro-economics" aria-label="Mark chapter 30 as read"> |
| 31 | [Personal finance review (Part 1)](https://zerodha.com/varsity/chapter/personal-finance-review-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="personal-finance-review-part-1" aria-label="Mark chapter 31 as read"> |
| 32 | [Personal finance review (Part 2)](https://zerodha.com/varsity/chapter/personal-finance-review-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="personal-finance-review-part-2" aria-label="Mark chapter 32 as read"> |
| 33 | [Know your fund](https://zerodha.com/varsity/chapter/know-your-fund/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="personalfinance" data-id="know-your-fund" aria-label="Mark chapter 33 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/personalfinance/). The study notes above are an independent summary, not Varsity's text.</small>
