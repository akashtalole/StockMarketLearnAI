---
title: "5. Options Theory for Professional Trading"
description: "Calls and puts, moneyness, the Greeks, volatility and the normal distribution, physical settlement."
---

# 5. Options Theory for Professional Trading

<span class="vp-badge">Intermediate</span><span class="vp-badge">25 chapters</span>

> Calls and puts, moneyness, the Greeks, volatility and the normal distribution, physical settlement.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/option-theory/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="option-theory" data-total="25"></div>

<div class="vt-tutor" data-module="option-theory" data-title="Options Theory for Professional Trading" data-help="../../ai-tutor/"></div>

!!! tip "Interactive explainers"
    [Option Greeks](../explainers/option-greeks.md) · [Volatility and price ranges](../explainers/volatility-ranges.md) · [Option payoff builder](../explainers/option-payoff.md)

## Study notes

### Key ideas

- **Call option:** the buyer has the *right* to buy at the strike price and pays a premium for it. The seller (writer) collects the premium and takes on the *obligation*.
- **Put option:** the buyer has the right to sell at the strike price. A put works like insurance against a fall.
- **Payoffs:** option buyers have limited loss (the premium) and open-ended profit. Option sellers have limited profit (the premium) and large potential loss, which is why sellers post margin.
- **Moneyness:** in-the-money (ITM), at-the-money (ATM) and out-of-the-money (OTM).
- **Premium = intrinsic value + time value.** Time value decays to zero by expiry.
- **The Greeks:**
    - **Delta:** how much the premium changes for a ₹1 move in the underlying. It ranges from 0 to 1 for calls and from 0 to −1 for puts, and also approximates the probability of expiring ITM.
    - **Gamma:** how fast delta changes. It is highest for ATM options close to expiry.
    - **Theta:** time decay per day. Option buyers lose it; option sellers earn it.
    - **Vega:** sensitivity to a 1% change in volatility.
- **Volatility:** historical volatility (calculated from past prices) vs implied volatility (backed out of option prices). India VIX measures the market's expected volatility.
- **Normal distribution:** under a normal model, about 68% of outcomes fall within ±1 standard deviation and about 95% within ±2. Use this to estimate likely price ranges.
- **Physical settlement:** ITM stock options held to expiry settle by delivery of shares.

### Formulas

$$
\text{Call breakeven} = K + \text{premium}, \qquad \text{Put breakeven} = K - \text{premium}
$$

$$
\sigma_{\text{annual}} = \sigma_{\text{daily}} \times \sqrt{252}, \qquad \sigma_{\text{n days}} = \sigma_{\text{annual}} \times \sqrt{n/365}
$$

Put–call parity (European options):

$$
C - P = S - K e^{-rT}
$$

### Check yourself

??? question "You buy a deep OTM call with two days to expiry. Which Greek works hardest against you?"
    Theta. Time decay accelerates close to expiry, and a deep OTM option is almost entirely time value, so it can lose most of its premium even if the underlying barely moves.

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [Call Option Basics](https://zerodha.com/varsity/chapter/call-option-basics/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="call-option-basics" aria-label="Mark chapter 1 as read"> |
| 2 | [Basic Option Jargons](https://zerodha.com/varsity/chapter/basic-option-jargons/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="basic-option-jargons" aria-label="Mark chapter 2 as read"> |
| 3 | [Buying a Call Option](https://zerodha.com/varsity/chapter/buying-a-call-option/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="buying-a-call-option" aria-label="Mark chapter 3 as read"> |
| 4 | [Selling/Writing a Call Option](https://zerodha.com/varsity/chapter/sellingwriting-a-call-option/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="sellingwriting-a-call-option" aria-label="Mark chapter 4 as read"> |
| 5 | [The Put Option Buying](https://zerodha.com/varsity/chapter/the-put-option-buying/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="the-put-option-buying" aria-label="Mark chapter 5 as read"> |
| 6 | [The Put Option selling](https://zerodha.com/varsity/chapter/the-put-option-selling/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="the-put-option-selling" aria-label="Mark chapter 6 as read"> |
| 7 | [Summarizing Call & Put Options](https://zerodha.com/varsity/chapter/summarizing-call-put-options/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="summarizing-call-put-options" aria-label="Mark chapter 7 as read"> |
| 8 | [Moneyness of an Option Contract](https://zerodha.com/varsity/chapter/moneyness-of-an-option-contract/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="moneyness-of-an-option-contract" aria-label="Mark chapter 8 as read"> |
| 9 | [The Option Greeks (Delta) Part 1](https://zerodha.com/varsity/chapter/the-option-greeks-delta-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="the-option-greeks-delta-part-1" aria-label="Mark chapter 9 as read"> |
| 10 | [Delta (Part 2)](https://zerodha.com/varsity/chapter/delta-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="delta-part-2" aria-label="Mark chapter 10 as read"> |
| 11 | [Delta (Part 3)](https://zerodha.com/varsity/chapter/delta-part-3/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="delta-part-3" aria-label="Mark chapter 11 as read"> |
| 12 | [Gamma (Part 1)](https://zerodha.com/varsity/chapter/gamma-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="gamma-part-1" aria-label="Mark chapter 12 as read"> |
| 13 | [Gamma (Part 2)](https://zerodha.com/varsity/chapter/gamma-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="gamma-part-2" aria-label="Mark chapter 13 as read"> |
| 14 | [Theta](https://zerodha.com/varsity/chapter/theta/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="theta" aria-label="Mark chapter 14 as read"> |
| 15 | [Volatility Basics](https://zerodha.com/varsity/chapter/understanding-volatility-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="understanding-volatility-part-1" aria-label="Mark chapter 15 as read"> |
| 16 | [Volatility Calculation (Historical)](https://zerodha.com/varsity/chapter/volatility-calculation-historical/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="volatility-calculation-historical" aria-label="Mark chapter 16 as read"> |
| 17 | [Volatility & Normal Distribution](https://zerodha.com/varsity/chapter/volatility-normal-distribution/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="volatility-normal-distribution" aria-label="Mark chapter 17 as read"> |
| 18 | [Volatility Applications](https://zerodha.com/varsity/chapter/volatility-applications/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="volatility-applications" aria-label="Mark chapter 18 as read"> |
| 19 | [Vega](https://zerodha.com/varsity/chapter/vega/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="vega" aria-label="Mark chapter 19 as read"> |
| 20 | [Greek Interactions](https://zerodha.com/varsity/chapter/greek-interactions/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="greek-interactions" aria-label="Mark chapter 20 as read"> |
| 21 | [Greek Calculator](https://zerodha.com/varsity/chapter/greek-calculator/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="greek-calculator" aria-label="Mark chapter 21 as read"> |
| 22 | [Re-introducing Call & Put Options](https://zerodha.com/varsity/chapter/re-introducing-call-put-options/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="re-introducing-call-put-options" aria-label="Mark chapter 22 as read"> |
| 23 | [Case studies – wrapping it all up!](https://zerodha.com/varsity/chapter/case-studies-wrapping-it-all-up/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="case-studies-wrapping-it-all-up" aria-label="Mark chapter 23 as read"> |
| 24 | [Quick note on Physical Settlement](https://zerodha.com/varsity/chapter/quick-note-on-physical-settlement-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="quick-note-on-physical-settlement-2" aria-label="Mark chapter 24 as read"> |
| 25 | [Options M2M and P&L calculation](https://zerodha.com/varsity/chapter/options-m2m-and-pl/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-theory" data-id="options-m2m-and-pl" aria-label="Mark chapter 25 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/option-theory/). The study notes above are an independent summary, not Varsity's text.</small>
