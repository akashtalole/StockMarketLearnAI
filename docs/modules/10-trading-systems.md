---
title: "10. Trading Systems"
description: "Rules-based trading: pair trading with ratios and regression, calendar spreads and momentum portfolios."
---

# 10. Trading Systems

<span class="vp-badge">Advanced</span><span class="vp-badge">16 chapters</span>

> Rules-based trading: pair trading with ratios and regression, calendar spreads and momentum portfolios.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/trading-systems/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="trading-systems" data-total="16"></div>

<div class="vt-tutor" data-module="trading-systems" data-title="Trading Systems" data-help="../../ai-tutor/"></div>

!!! tip "Interactive explainers"
    [Position sizing simulator](../explainers/position-sizing.md)

## Study notes

### Key ideas

- **What a trading system is:** a set of rules, written before any trade, for *what* to trade, *when* to enter, *how much*, and *when* to exit. A system removes discretion, and with it many emotional mistakes.
- **Pair trading** is a market-neutral strategy. Find two historically related stocks, wait for their relationship to stretch, then bet on it snapping back (long one, short the other).
    - **Method 1:** track the price ratio between the two stocks. Measure how far the current ratio is from its average in standard deviations (the density curve), and trade the extremes.
    - **Method 2:** regress one stock's price on the other's. Check that the residuals are **stationary** using the ADF test, then trade when the residual's **error ratio** (a z-score) reaches an extreme.
- **Trade identification and live examples** show how to set entry, target and stop rules for a pair.
- **Calendar spreads:** trade the price gap between two expiries of the same underlying.
- **Momentum portfolios:** rank a universe of stocks by recent return, hold the top names, and rebalance on a fixed schedule.

### Formulas

$$
Y = \beta X + c + \varepsilon, \qquad \text{Error ratio} = \frac{\varepsilon_t}{\sigma_\varepsilon}
$$

### Backtesting pitfalls

- **Overfitting:** tuning parameters until history looks perfect.
- **Look-ahead bias:** using data you wouldn't have had at the time of the trade.
- **Survivorship bias:** testing only on stocks that still exist today.
- **Ignoring costs:** brokerage, statutory charges, slippage and impact cost.
- **Out-of-sample testing:** keep some data aside that you never use for tuning.

## Quiz

8 questions on this module. Answers and explanations appear when you check; the pass mark is 70%. Your best score is saved in this browser only.

<div class="vq" data-module="trading-systems" data-title="Trading Systems"><script type="application/json">[{"q": "Pair trading is", "options": ["A market-neutral trade, long one stock and short a related one when their relationship stretches", "Buying two stocks from the same sector", "Trading options on two indices", "Buying on NSE and selling on BSE"], "explain": "It bets on the relationship reverting, not on the market's direction."}, {"q": "In pair trading, the ADF test checks whether", "options": ["the regression residuals are stationary", "a stock is overbought", "the stocks are liquid", "brokerage is low"], "explain": "Stationary residuals suggest the spread tends to revert to its mean, which the trade relies on."}, {"q": "The error ratio used to time a pair trade is", "options": ["The current residual ÷ the standard error of the residuals", "Price ÷ earnings per share", "Win rate ÷ loss rate", "Beta ÷ correlation"], "explain": "It's a z-score for how stretched the relationship is now."}, {"q": "Look-ahead bias in a backtest means", "options": ["Using data that wasn't available when the trade would have been placed", "Testing on too little data", "Ignoring brokerage", "Trading only in the morning"], "explain": "It makes backtests look better than any real-time strategy could be."}, {"q": "Survivorship bias comes from", "options": ["Testing only on stocks that still exist today", "Using too many indicators", "Trading too often", "Using stop-losses"], "explain": "Delisted and failed companies drop out, which inflates historical returns."}, {"q": "Overfitting a trading system means", "options": ["Tuning parameters until history looks perfect, so the system fails on new data", "Using too few trades in the backtest", "Keeping position sizes small", "Testing on out-of-sample data"], "explain": "Keep some data aside that you never tune on, and test on it at the end."}, {"q": "A momentum portfolio typically", "options": ["Ranks stocks by recent return, holds the top names and rebalances on a schedule", "Buys the worst performers of the last year", "Holds the same stocks forever", "Trades only options"], "explain": "It bets that recent winners keep outperforming for a while."}, {"q": "A calendar spread trades", "options": ["The price difference between two expiries of the same underlying", "Two different stocks in the same sector", "The same stock on two exchanges", "A stock and its options"], "explain": "It profits when the gap between near and far contracts moves in your favour."}]</script></div>

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [What to expect?](https://zerodha.com/varsity/chapter/what-to-expect/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="what-to-expect" aria-label="Mark chapter 1 as read"> |
| 2 | [Pair Trading logic](https://zerodha.com/varsity/chapter/pair-trading-basics/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="pair-trading-basics" aria-label="Mark chapter 2 as read"> |
| 3 | [Pair Trading, Method 1, Chapter 1 (PTM1, C1) -Tracking Pairs](https://zerodha.com/varsity/chapter/tracking-pairs/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="tracking-pairs" aria-label="Mark chapter 3 as read"> |
| 4 | [PTM1, C2 – Pair stats](https://zerodha.com/varsity/chapter/pair-stats/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="pair-stats" aria-label="Mark chapter 4 as read"> |
| 5 | [PTM1, C3 – Pre trade setup](https://zerodha.com/varsity/chapter/pre-trade-setup/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="pre-trade-setup" aria-label="Mark chapter 5 as read"> |
| 6 | [PTM1, C4 – The Density Curve](https://zerodha.com/varsity/chapter/the-density-curve/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="the-density-curve" aria-label="Mark chapter 6 as read"> |
| 7 | [PTM1,C5 – The Pair Trade](https://zerodha.com/varsity/chapter/the-pair-trade/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="the-pair-trade" aria-label="Mark chapter 7 as read"> |
| 8 | [Pair trade Method 2, Chapter 1 (PTM2, C1) – Straight line Equation](https://zerodha.com/varsity/chapter/straight-line-equation/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="straight-line-equation" aria-label="Mark chapter 8 as read"> |
| 9 | [PTM2, C2 – Linear Regression](https://zerodha.com/varsity/chapter/linear-regression/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="linear-regression" aria-label="Mark chapter 9 as read"> |
| 10 | [PTM2, C3 – The Error Ratio](https://zerodha.com/varsity/chapter/the-error-ratio/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="the-error-ratio" aria-label="Mark chapter 10 as read"> |
| 11 | [PTM2, C4 – The ADF test](https://zerodha.com/varsity/chapter/the-adf-test/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="the-adf-test" aria-label="Mark chapter 11 as read"> |
| 12 | [Trade Identification](https://zerodha.com/varsity/chapter/trade-identification/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="trade-identification" aria-label="Mark chapter 12 as read"> |
| 13 | [Live Example -1](https://zerodha.com/varsity/chapter/live-example/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="live-example" aria-label="Mark chapter 13 as read"> |
| 14 | [Live Example – 2](https://zerodha.com/varsity/chapter/live-example-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="live-example-2" aria-label="Mark chapter 14 as read"> |
| 15 | [Calendar Spreads](https://zerodha.com/varsity/chapter/calendar-spreads/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="calendar-spreads" aria-label="Mark chapter 15 as read"> |
| 16 | [Momentum Portfolios](https://zerodha.com/varsity/chapter/momentum-portfolios/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="trading-systems" data-id="momentum-portfolios" aria-label="Mark chapter 16 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/trading-systems/). The study notes above are an independent summary, not Varsity's text.</small>
