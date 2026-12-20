---
title: Volatility and price ranges
---

# Volatility and price ranges

Volatility is the standard deviation (SD) of returns, usually quoted per year. Scale it to the number of days you care about, assume returns are normally distributed, and you get likely price ranges: about **68%** of outcomes within ±1 SD and about **95%** within ±2 SD. Option traders use these ranges to pick strikes and judge risk.

<div class="vx" data-widget="volatility-ranges"></div>

## What to notice

- **Volatility grows with the square root of time.** Four times as many days gives only twice the expected range.
- **Higher volatility flattens and widens the curve.** The same price level becomes much more reachable.
- **Use "Price level to test" like a strike.** For example, it shows the chance that the price ends above an out-of-the-money call's strike.
- **Fat tails are real.** Big market moves happen more often than the bell curve suggests, so treat the 2 SD range as a guide, not a guarantee.

## Related

- Module: [Options Theory for Professional Trading](../modules/05-option-theory.md)
- Varsity: [Volatility & Normal Distribution](https://zerodha.com/varsity/chapter/volatility-normal-distribution/){ target=_blank } · [Volatility Applications](https://zerodha.com/varsity/chapter/volatility-applications/){ target=_blank }
