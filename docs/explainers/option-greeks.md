---
title: Option Greeks
---

# Option Greeks

An option's premium depends on five things: the spot price, the strike, the time left, volatility and interest rates. The **Greeks** measure how the premium responds when one of them changes:

- **Delta:** change in premium for a ₹1 move in the underlying.
- **Gamma:** how quickly delta itself changes.
- **Theta:** how much premium is lost each day from time decay.
- **Vega:** change in premium for a 1% change in volatility.

<div class="vx" data-widget="option-greeks"></div>

## What to notice

- **Time value is the gap between the two lines.** It is widest at the strike and disappears at expiry.
- **Theta speeds up near expiry.** Set the strike equal to spot, then drag the days from 60 down to 2 and watch theta grow.
- **Delta behaves like a probability.** Deep in the money it approaches 1 (or −1 for puts); far out of the money it approaches 0.
- **Volatility lifts every option.** Raise it and both calls and puts get more expensive: that's vega at work.

## Related

- Module: [Options Theory for Professional Trading](../modules/05-option-theory.md)
- Varsity: [Moneyness of an Option Contract](https://zerodha.com/varsity/chapter/moneyness-of-an-option-contract/){ target=_blank } · [Delta (Part 2)](https://zerodha.com/varsity/chapter/delta-part-2/){ target=_blank } · [Theta](https://zerodha.com/varsity/chapter/theta/){ target=_blank } · [Vega](https://zerodha.com/varsity/chapter/vega/){ target=_blank } · [Greek Calculator](https://zerodha.com/varsity/chapter/greek-calculator/){ target=_blank }
