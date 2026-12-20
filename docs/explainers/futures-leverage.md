---
title: Futures leverage and M2M
---

# Futures leverage and mark-to-market

A futures contract lets you take exposure to the full contract value while depositing only a **margin**, a fraction of it. Profits and losses aren't settled at the end: they're settled **every day** through mark-to-market (M2M), credited to or debited from your margin account at the day's settlement price. If losses push the balance too low, you must top it up.

<div class="vx" data-widget="futures-leverage"></div>

## What to notice

- **Leverage cuts both ways.** A 2% move in the price can be a 15–20% gain or loss on the margin you put up.
- **Short positions mirror long ones.** Switch to **Short** on the *Sharp fall* path: the same price moves now add to your account.
- **Margin calls come from the path, not just the endpoint.** Take a long position on the *Sharp fall* path: the balance crosses the maintenance level partway through, and you'd have to add money to keep the position open.
- **Lower margin means higher leverage.** Drag the margin down and watch the swings in your account grow.

!!! warning "Illustrative only"
    The price paths are made up, and the 75% maintenance level is a teaching simplification. Exchanges and brokers set the actual margin requirements (SPAN plus exposure margins) and lot sizes, and both change over time.

## Related

- Module: [Futures Trading](../modules/04-futures-trading.md)
- Varsity: [Leverage & Payoff](https://zerodha.com/varsity/chapter/leverage-payoff/){ target=_blank } · [Margin & M2M](https://zerodha.com/varsity/chapter/margin-m2m/){ target=_blank } · [Margin Calculator (Part 1)](https://zerodha.com/varsity/chapter/margin-calculator-part-1/){ target=_blank }
