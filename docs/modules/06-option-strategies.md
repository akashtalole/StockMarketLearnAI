---
title: "6. Option Strategies"
description: "Spreads, ratio back spreads, straddles, strangles and iron condors for directional and volatility views."
---

# 6. Option Strategies

<span class="vp-badge">Advanced</span><span class="vp-badge">14 chapters</span>

> Spreads, ratio back spreads, straddles, strangles and iron condors for directional and volatility views.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/option-strategies/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="option-strategies" data-total="14"></div>

<div class="vt-tutor" data-module="option-strategies" data-title="Option Strategies" data-help="../../ai-tutor/"></div>

!!! tip "Interactive explainers"
    [Option payoff builder](../explainers/option-payoff.md) · [Option Greeks](../explainers/option-greeks.md)

## Study notes

Pick a strategy by answering three questions: **which direction** do you expect, what will **volatility** do, and **how much time** is left?

| Strategy | View | Max profit | Max loss |
|----------|------|------------|----------|
| Bull call spread | Moderately bullish | Limited | Limited (net debit) |
| Bull put spread | Moderately bullish | Limited (net credit) | Limited |
| Call ratio back spread | Very bullish | Unlimited on the upside | Limited |
| Bear call ladder | Very bullish (despite the name) | Unlimited on the upside | Limited |
| Synthetic long | Bullish (behaves like owning futures) | Unlimited | Large |
| Bear put spread | Moderately bearish | Limited | Limited (net debit) |
| Bear call spread | Moderately bearish | Limited (net credit) | Limited |
| Put ratio back spread | Very bearish | Large on the downside | Limited |
| Long straddle | Big move, either direction; volatility rising | Unlimited | Premium paid |
| Short straddle | Range-bound; volatility falling | Premium received | Unlimited |
| Long strangle | Very big move, cheaper than a straddle | Unlimited | Premium paid |
| Short strangle | Wide range; volatility falling | Premium received | Unlimited |
| Iron condor | Range-bound, with defined risk | Net credit | Limited |

### Other tools

- **Max pain:** the strike at which option buyers as a group would lose the most at expiry. Some traders watch it as a magnet for expiry prices, but treat it as a loose idea, not a rule.
- **Put–call ratio (PCR):** open interest in puts divided by open interest in calls. Extreme readings are often read as contrarian sentiment signals.
- **Arbitrage:** a synthetic position (for example, long call plus short put) that drifts away from the matching futures price creates a near risk-free trade. These gaps close fast.

!!! tip "Rule of thumb"
    Spreads give up some profit potential in exchange for lower cost and defined risk. If you can't state the maximum loss before you place a trade, don't place it.

## Quiz

8 questions on this module. Answers and explanations appear when you check; the pass mark is 70%. Your best score is saved in this browser only.

<div class="vq" data-module="option-strategies" data-title="Option Strategies"><script type="application/json">[{"q": "A bull call spread is built by", "options": ["Buying a lower-strike call and selling a higher-strike call", "Buying an at-the-money call and an at-the-money put", "Selling an out-of-the-money call and an out-of-the-money put", "Buying a higher-strike call and selling a lower-strike call"], "explain": "The sold call lowers the cost and caps the profit."}, {"q": "A long straddle makes money when", "options": ["the price moves sharply in either direction", "the price stays still", "volatility falls", "time passes quietly"], "explain": "You own both a call and a put, so you need a move big enough to cover both premiums."}, {"q": "The maximum loss on a short strangle is", "options": ["unlimited", "the premium received", "the gap between strikes", "zero"], "explain": "You've sold uncovered options on both sides, so a big move either way can cause large losses."}, {"q": "An iron condor fits a view that the market will be", "options": ["Range-bound, with risk you want capped", "Strongly bullish", "Strongly bearish", "About to become very volatile"], "explain": "It's a short strangle with protective wings bought further out, which caps the loss."}, {"q": "A bear call spread is entered for", "options": ["a net credit", "a net debit", "zero cost", "unlimited profit potential"], "explain": "You sell a lower-strike call (more premium) and buy a higher-strike call (less), so you collect a credit."}, {"q": "The put–call ratio (PCR) is usually calculated as", "options": ["Put open interest ÷ call open interest", "Call premium ÷ put premium", "Strike price ÷ spot price", "Put delta ÷ call delta"], "explain": "PCR compares put and call positions, and extreme readings are often read as contrarian sentiment signals."}, {"q": "A 24,000/24,200 bull call spread costs a net ₹90. What is the maximum profit per unit?", "options": ["₹110", "₹200", "₹90", "Unlimited"], "explain": "Maximum profit = strike gap − net premium = 200 − 90."}, {"q": "Which three things should drive your choice of option strategy?", "options": ["Your view on direction, volatility and time to expiry", "Only the stock's past returns", "Only the premium", "Only the lot size"], "explain": "The same view on direction calls for different strategies depending on what you expect from volatility and time."}]</script></div>

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [Orientation](https://zerodha.com/varsity/chapter/orientation/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="orientation" aria-label="Mark chapter 1 as read"> |
| 2 | [Bull Call Spread](https://zerodha.com/varsity/chapter/bull-call-spread/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="bull-call-spread" aria-label="Mark chapter 2 as read"> |
| 3 | [Bull Put Spread](https://zerodha.com/varsity/chapter/bull-put-spread/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="bull-put-spread" aria-label="Mark chapter 3 as read"> |
| 4 | [Call Ratio Back Spread](https://zerodha.com/varsity/chapter/call-ratio-back-spread/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="call-ratio-back-spread" aria-label="Mark chapter 4 as read"> |
| 5 | [Bear Call Ladder](https://zerodha.com/varsity/chapter/bear-call-ladder/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="bear-call-ladder" aria-label="Mark chapter 5 as read"> |
| 6 | [Synthetic Long & Arbitrage](https://zerodha.com/varsity/chapter/synthetic-long-arbitrage/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="synthetic-long-arbitrage" aria-label="Mark chapter 6 as read"> |
| 7 | [Bear Put Spread](https://zerodha.com/varsity/chapter/bear-put-spread/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="bear-put-spread" aria-label="Mark chapter 7 as read"> |
| 8 | [Bear Call Spread](https://zerodha.com/varsity/chapter/bear-call-spread/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="bear-call-spread" aria-label="Mark chapter 8 as read"> |
| 9 | [Put Ratio Back spread](https://zerodha.com/varsity/chapter/put-ratio-back-spread/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="put-ratio-back-spread" aria-label="Mark chapter 9 as read"> |
| 10 | [The Long Straddle](https://zerodha.com/varsity/chapter/the-long-straddle/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="the-long-straddle" aria-label="Mark chapter 10 as read"> |
| 11 | [The Short Straddle](https://zerodha.com/varsity/chapter/the-short-straddle/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="the-short-straddle" aria-label="Mark chapter 11 as read"> |
| 12 | [The Long & Short Strangle](https://zerodha.com/varsity/chapter/the-long-short-strangle/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="the-long-short-strangle" aria-label="Mark chapter 12 as read"> |
| 13 | [Max Pain & PCR Ratio](https://zerodha.com/varsity/chapter/max-pain-pcr-ratio/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="max-pain-pcr-ratio" aria-label="Mark chapter 13 as read"> |
| 14 | [Iron Condor](https://zerodha.com/varsity/chapter/iron-condor/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="option-strategies" data-id="iron-condor" aria-label="Mark chapter 14 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/option-strategies/). The study notes above are an independent summary, not Varsity's text.</small>
