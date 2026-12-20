---
title: Option payoff builder
---

# Option payoff builder

A payoff diagram shows your profit or loss **at expiry** for every possible price of the underlying. Pick a strategy and the builder chooses strikes around the current price, estimates each leg's premium, and draws the combined payoff. Green shading is profit and red is loss; the dots mark the breakevens.

<div class="vx" data-widget="option-payoff" data-strategy="bull-call"></div>

## What to notice

- **Buyers have limited loss, sellers have limited profit.** Compare *Long call* with *Short call*: one is the mirror image of the other.
- **Spreads trade upside for a lower cost.** A *Bull call spread* costs less than a *Long call*, but its profit is capped at the strike gap minus the net premium.
- **Straddles and strangles are bets on volatility, not direction.** Long ones need a big move either way; short ones profit when the price stays put, and carry unlimited risk.
- **Iron condors define the risk** of a short strangle by buying protective wings further out.
- **Volatility changes the premiums,** and with them the breakevens. Raise volatility for a long straddle and see the breakevens move apart.

## Related

- Modules: [Options Theory](../modules/05-option-theory.md) · [Option Strategies](../modules/06-option-strategies.md)
- Varsity: [Summarizing Call & Put Options](https://zerodha.com/varsity/chapter/summarizing-call-put-options/){ target=_blank } · [Bull Call Spread](https://zerodha.com/varsity/chapter/bull-call-spread/){ target=_blank } · [Bear Put Spread](https://zerodha.com/varsity/chapter/bear-put-spread/){ target=_blank } · [The Long Straddle](https://zerodha.com/varsity/chapter/the-long-straddle/){ target=_blank } · [The Long & Short Strangle](https://zerodha.com/varsity/chapter/the-long-short-strangle/){ target=_blank } · [Iron Condor](https://zerodha.com/varsity/chapter/iron-condor/){ target=_blank }
