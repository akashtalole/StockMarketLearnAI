---
title: "9. Risk Management and Trading Psychology"
description: "Variance and correlation, portfolio optimisation, VaR, position sizing, Kelly and trading biases."
---

# 9. Risk Management and Trading Psychology

<span class="vp-badge">Advanced</span><span class="vp-badge">16 chapters</span>

> Variance and correlation, portfolio optimisation, VaR, position sizing, Kelly and trading biases.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/risk-management/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="risk-management" data-total="16"></div>

<div class="vt-tutor" data-module="risk-management" data-title="Risk Management and Trading Psychology" data-help="../../ai-tutor/"></div>

!!! tip "Interactive explainers"
    [Diversification](../explainers/diversification.md) · [Position sizing simulator](../explainers/position-sizing.md)

## Study notes

### Key ideas

- **Two kinds of risk:** *unsystematic* risk is specific to a company and can be diversified away. *Systematic* risk is market-wide and cannot.
- **Measuring risk:** variance and standard deviation for a single asset. For a portfolio, covariance and correlation decide how much diversification actually helps.
- **The portfolio variance matrix:** build it from weights, standard deviations and the correlation matrix. Spreadsheet skills pay off here.
- **Equity curve:** a chart of account value over time. Its drawdowns tell you more about a strategy than its average return.
- **Expected returns and portfolio optimisation:** the Markowitz efficient frontier is the set of portfolios with the highest return for each level of risk.
- **Value at Risk (VaR):** the loss you should not exceed with a given confidence over a given period, for example "95% one-day VaR". It says nothing about how bad the worst 5% gets.
- **Position sizing:** decide how much to put into each trade so that a run of losses can't knock you out. Common methods are a fixed fraction of capital, a fixed unit size and percent volatility.
- **Kelly's criterion:** the growth-optimal fraction of capital to bet. In practice traders use a fraction of Kelly, because inputs are uncertain and full Kelly brings brutal drawdowns.
- **Trading biases:** loss aversion, the disposition effect (selling winners early, holding losers), anchoring, confirmation bias, overconfidence, recency and herd behaviour.

### Formulas

$$
\sigma_p^2 = w_1^2\sigma_1^2 + w_2^2\sigma_2^2 + 2 w_1 w_2 \rho_{12}\sigma_1\sigma_2
$$

$$
\text{Kelly } f^* = W - \frac{1 - W}{R}
$$

where $W$ is the win rate and $R$ is the average win divided by the average loss.

!!! tip "A practical rule"
    Risking a small, fixed share of capital per trade (often quoted as 1–2%) means you survive a losing streak. Survival comes before returns.

## Quiz

8 questions on this module. Answers and explanations appear when you check; the pass mark is 70%. Your best score is saved in this browser only.

<div class="vq" data-module="risk-management" data-title="Risk Management and Trading Psychology"><script type="application/json">[{"q": "Diversification can remove", "options": ["unsystematic (company-specific) risk", "systematic (market) risk", "all risk", "interest-rate risk entirely"], "explain": "Company-specific risks cancel out across holdings. Market-wide risk remains."}, {"q": "A correlation of −1 between two stocks means they", "options": ["move in exactly opposite directions", "move exactly together", "are unrelated", "have the same volatility"], "explain": "Perfect negative correlation lets you combine them into a portfolio with much lower volatility."}, {"q": "A 95% one-day Value at Risk of ₹1 lakh means", "options": ["On 95% of days, the loss shouldn't exceed ₹1 lakh", "The maximum possible loss is ₹1 lakh", "You lose ₹1 lakh on 95% of days", "There's a 5% chance of a ₹1 lakh profit"], "explain": "VaR says nothing about how bad the other 5% of days can get."}, {"q": "With a 50% win rate and an average win twice the average loss, what is the Kelly fraction?", "options": ["25%", "50%", "10%", "2%"], "explain": "Kelly = W − (1 − W) / R = 0.5 − 0.5 / 2 = 0.25."}, {"q": "Why do traders often bet only a fraction of the Kelly amount?", "options": ["The inputs are uncertain, and full Kelly brings severe drawdowns", "Kelly sizing is not allowed by exchanges", "Kelly sizing always loses money", "Kelly ignores the win rate"], "explain": "Overestimating your edge with full Kelly can be ruinous, and half or quarter Kelly is much smoother."}, {"q": "The disposition effect is the tendency to", "options": ["Sell winners too early and hold losers too long", "Buy only after losses", "Trade too rarely", "Ignore all news"], "explain": "It comes from loss aversion. Pre-set exits counter it."}, {"q": "A strategy's equity curve drawdowns tell you most about", "options": ["how painful the strategy is to stick with", "its exact future returns", "the brokerage you'll pay", "nothing useful"], "explain": "Deep drawdowns test discipline and capital, whatever the average return."}, {"q": "The efficient frontier is the set of portfolios that", "options": ["Give the highest expected return for each level of risk", "Contain only index stocks", "Have equal weights", "Have zero volatility"], "explain": "Portfolios below the frontier take on risk without being paid for it."}]</script></div>

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [Orientation note](https://zerodha.com/varsity/chapter/orientation-note/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="orientation-note" aria-label="Mark chapter 1 as read"> |
| 2 | [Risk (Part 1)](https://zerodha.com/varsity/chapter/risk-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="risk-part-1" aria-label="Mark chapter 2 as read"> |
| 3 | [Risk (Part 2) – Variance & Covariance](https://zerodha.com/varsity/chapter/risk-part-2-variance-covariance/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="risk-part-2-variance-covariance" aria-label="Mark chapter 3 as read"> |
| 4 | [Risk (Part 3) – Variance & Covariance Matrix](https://zerodha.com/varsity/chapter/risk-part-3-_variance-covariance-matrix/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="risk-part-3-_variance-covariance-matrix" aria-label="Mark chapter 4 as read"> |
| 5 | [Risk (Part 4) – Correlation Matrix & Portfolio Variance](https://zerodha.com/varsity/chapter/risk-part-4-correlation-matrix-portfolio-variance/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="risk-part-4-correlation-matrix-portfolio-variance" aria-label="Mark chapter 5 as read"> |
| 6 | [Equity Curve](https://zerodha.com/varsity/chapter/equity-curve/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="equity-curve" aria-label="Mark chapter 6 as read"> |
| 7 | [Expected Returns](https://zerodha.com/varsity/chapter/expected-returns/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="expected-returns" aria-label="Mark chapter 7 as read"> |
| 8 | [Portfolio Optimization (Part 1)](https://zerodha.com/varsity/chapter/port-opt/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="port-opt" aria-label="Mark chapter 8 as read"> |
| 9 | [Portfolio Optimization (Part 2)](https://zerodha.com/varsity/chapter/po2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="po2" aria-label="Mark chapter 9 as read"> |
| 10 | [Value at Risk](https://zerodha.com/varsity/chapter/var/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="var" aria-label="Mark chapter 10 as read"> |
| 11 | [Position Sizing for active trader](https://zerodha.com/varsity/chapter/position-sizing/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="position-sizing" aria-label="Mark chapter 11 as read"> |
| 12 | [Position Sizing for active traders (Part 2)](https://zerodha.com/varsity/chapter/position-sizing-active-traders-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="position-sizing-active-traders-part-2" aria-label="Mark chapter 12 as read"> |
| 13 | [Position Sizing for active traders (Part 3)](https://zerodha.com/varsity/chapter/position-sizing-active-traders-part-3/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="position-sizing-active-traders-part-3" aria-label="Mark chapter 13 as read"> |
| 14 | [Kelly’s Criterion](https://zerodha.com/varsity/chapter/kellys-criterion/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="kellys-criterion" aria-label="Mark chapter 14 as read"> |
| 15 | [Trading Biases](https://zerodha.com/varsity/chapter/trading-biases/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="trading-biases" aria-label="Mark chapter 15 as read"> |
| 16 | [Trading Biases (Part 2)](https://zerodha.com/varsity/chapter/tradingbiases-p2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="risk-management" data-id="tradingbiases-p2" aria-label="Mark chapter 16 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/risk-management/). The study notes above are an independent summary, not Varsity's text.</small>
