---
title: Position sizing simulator
---

# Position sizing simulator

Even a trading strategy with an edge goes through losing streaks. **How much you risk per trade** decides whether a losing streak is a dent or a knockout. This simulator runs 400 random sequences of trades, with your win rate and reward-to-risk, each trade risking a fixed share of current capital. It then shows the range of outcomes.

<div class="vx" data-widget="position-sizing"></div>

## What to notice

- **Edge comes first.** With a negative edge per trade, every sizing rule loses in the end; bigger sizes just lose faster.
- **More risk per trade isn't more profit.** Raise the risk from 2% towards 20% with the same edge: the median outcome peaks, then falls, while drawdowns keep growing.
- **The Kelly fraction is the growth-optimal size,** but betting full Kelly brings brutal drawdowns. Many traders use a half or a quarter of it.
- **Unlucky runs happen to good systems.** The bottom line (10th percentile) shows what a normal bad stretch looks like. Plan for it before it happens.

## Related

- Module: [Risk Management and Trading Psychology](../modules/09-risk-management.md)
- Varsity: [Equity Curve](https://zerodha.com/varsity/chapter/equity-curve/){ target=_blank } · [Expected Returns](https://zerodha.com/varsity/chapter/expected-returns/){ target=_blank } · [Position Sizing for active trader](https://zerodha.com/varsity/chapter/position-sizing/){ target=_blank } · [Kelly's Criterion](https://zerodha.com/varsity/chapter/kellys-criterion/){ target=_blank }
