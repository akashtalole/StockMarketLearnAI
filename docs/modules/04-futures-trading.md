---
title: "4. Futures Trading"
description: "Forwards vs futures, margins and M2M, leverage, shorting, pricing, hedging and open interest."
---

# 4. Futures Trading

<span class="vp-badge">Intermediate</span><span class="vp-badge">13 chapters</span>

> Forwards vs futures, margins and M2M, leverage, shorting, pricing, hedging and open interest.

[:octicons-link-external-16: Open this module on Zerodha Varsity](https://zerodha.com/varsity/module/futures-trading/){ .md-button .md-button--primary target=_blank rel=noopener }

<div class="vp-summary" data-module="futures-trading" data-total="13"></div>

<div class="vt-tutor" data-module="futures-trading" data-title="Futures Trading" data-help="../../ai-tutor/"></div>

!!! tip "Interactive explainers"
    [Futures leverage and M2M](../explainers/futures-leverage.md)

## Study notes

### Key ideas

- **Forwards come first.** A forward is a private agreement between two parties. It carries counterparty risk and is illiquid and hard to exit.
- **Futures** are standardised, exchange-traded forwards. They have a fixed lot size, expiry and contract specification, and the clearing corporation guarantees them.
- **Leverage:** you post a margin that is a fraction of the contract value, so gains *and losses* are magnified relative to your capital.
- **Margins:** an initial margin (SPAN plus exposure margin) to open a position, and daily **mark-to-market (M2M)** settlement that moves profit or loss in and out of your account every day.
- **Shorting:** futures let you profit from a falling price without owning the underlying.
- **Nifty futures:** index futures that let you trade a view on the whole market, or hedge a portfolio.
- **Pricing:** futures trade at a premium or discount to spot because of the cost of carry (interest minus dividends). Any gap beyond that invites arbitrage.
- **Hedging:** use the portfolio's beta to size a short futures position that offsets market risk. This removes systematic risk, not stock-specific risk.
- **Open interest:** the number of outstanding contracts. Read alongside price, it shows whether new money is entering a trend or positions are being unwound.
- **Physical settlement:** stock futures held to expiry settle by delivery of shares, so plan ahead or close the position before expiry.

### Formulas

$$
F = S \times \left(1 + r_f \times \frac{x}{365}\right) - d
$$

where $x$ is the number of days to expiry and $d$ is the expected dividend.

$$
\text{Hedge lots} = \frac{\beta_{\text{portfolio}} \times \text{Portfolio value}}{\text{Futures price} \times \text{Lot size}}
$$

### Open interest cheat sheet

| Price | OI | Usual reading |
|-------|----|----------------|
| ↑ | ↑ | New longs: bullish |
| ↑ | ↓ | Short covering: weak rally |
| ↓ | ↑ | New shorts: bearish |
| ↓ | ↓ | Long unwinding: weak decline |

## Quiz

8 questions on this module. Answers and explanations appear when you check; the pass mark is 70%. Your best score is saved in this browser only.

<div class="vq" data-module="futures-trading" data-title="Futures Trading"><script type="application/json">[{"q": "What problem of forward contracts do exchange-traded futures solve?", "options": ["Counterparty default risk and poor liquidity", "Forwards have no expiry date", "Forwards can only be used for stocks", "Forwards can't be used to go short"], "explain": "Futures are standardised and the clearing corporation guarantees them, so you can exit easily and don't depend on the other party."}, {"q": "Mark-to-market (M2M) means", "options": ["Profit or loss is settled into your account every day", "Profit or loss is settled only at expiry", "Your broker sets the settlement price", "Margins never change"], "explain": "Each day's gain or loss moves in or out of your margin account at the settlement price."}, {"q": "Your margin is 10% of the contract value. Roughly what share of that margin does a 3% adverse move cost you?", "options": ["30%", "3%", "10%", "0.3%"], "explain": "Leverage is 10×, so a 3% move in price is about a 30% move relative to your margin."}, {"q": "Index futures usually trade above spot mainly because of", "options": ["the cost of carry (interest net of dividends)", "brokerage charges", "taxes", "low liquidity"], "explain": "Holding the underlying until expiry has a financing cost, which the futures price reflects. Arbitrage keeps the gap in line."}, {"q": "To hedge a ₹10 lakh portfolio with a beta of 1.2 using Nifty futures, you'd short futures worth about", "options": ["₹12 lakh", "₹10 lakh", "₹8.3 lakh", "₹1.2 lakh"], "explain": "Hedge value = beta × portfolio value = 1.2 × ₹10 lakh."}, {"q": "Price rising together with rising open interest usually suggests", "options": ["new long positions", "short covering", "long unwinding", "new short positions"], "explain": "Rising open interest means new contracts are being opened. With price rising, buyers are the aggressive side."}, {"q": "Shorting a futures contract lets you", "options": ["Profit from a falling price without owning the underlying", "Trade without posting margin", "Hold the position forever without rolling over", "Avoid losses if the price rises"], "explain": "A short futures position gains when the price falls and loses when it rises, without limit."}, {"q": "Stock futures positions held until expiry in India settle by", "options": ["physical delivery of the shares", "cash only", "automatic cancellation", "automatic rollover"], "explain": "Stock derivatives are physically settled, so either close the position before expiry or be ready to deliver or receive the shares."}]</script></div>

## Chapters

Tick a chapter once you've read it on Varsity. Your progress is saved in this browser only.

| # | Chapter | Done |
|--:|---------|:----:|
| 1 | [Background – Forwards Market](https://zerodha.com/varsity/chapter/background-forwards-market/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="background-forwards-market" aria-label="Mark chapter 1 as read"> |
| 2 | [Introducing Futures Contract](https://zerodha.com/varsity/chapter/introducing-futures-contract/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="introducing-futures-contract" aria-label="Mark chapter 2 as read"> |
| 3 | [The Futures Trade](https://zerodha.com/varsity/chapter/futures-trade/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="futures-trade" aria-label="Mark chapter 3 as read"> |
| 4 | [Leverage & Payoff](https://zerodha.com/varsity/chapter/leverage-payoff/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="leverage-payoff" aria-label="Mark chapter 4 as read"> |
| 5 | [Margin & M2M](https://zerodha.com/varsity/chapter/margin-m2m/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="margin-m2m" aria-label="Mark chapter 5 as read"> |
| 6 | [Margin Calculator (Part 1)](https://zerodha.com/varsity/chapter/margin-calculator-part-1/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="margin-calculator-part-1" aria-label="Mark chapter 6 as read"> |
| 7 | [Margin Calculator (Part 2)](https://zerodha.com/varsity/chapter/margin-calculator-part-2/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="margin-calculator-part-2" aria-label="Mark chapter 7 as read"> |
| 8 | [All about Shorting](https://zerodha.com/varsity/chapter/shorting/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="shorting" aria-label="Mark chapter 8 as read"> |
| 9 | [The Nifty Futures](https://zerodha.com/varsity/chapter/nifty-futures/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="nifty-futures" aria-label="Mark chapter 9 as read"> |
| 10 | [The Futures Pricing](https://zerodha.com/varsity/chapter/futures-pricing/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="futures-pricing" aria-label="Mark chapter 10 as read"> |
| 11 | [Hedging with Futures](https://zerodha.com/varsity/chapter/hedging-futures/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="hedging-futures" aria-label="Mark chapter 11 as read"> |
| 12 | [Open Interest](https://zerodha.com/varsity/chapter/open-interest/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="open-interest" aria-label="Mark chapter 12 as read"> |
| 13 | [Quick Note on Physical Settlement](https://zerodha.com/varsity/chapter/quick-note-on-physical-settlement/){ target=_blank rel=noopener } | <input type="checkbox" class="vp-check" data-module="futures-trading" data-id="quick-note-on-physical-settlement" aria-label="Mark chapter 13 as read"> |

---

<small>Chapter titles link to the original lessons on [Zerodha Varsity](https://zerodha.com/varsity/module/futures-trading/). The study notes above are an independent summary, not Varsity's text.</small>
