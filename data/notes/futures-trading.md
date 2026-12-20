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
