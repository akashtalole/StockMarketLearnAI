## Study notes

### Key ideas

- **What a trading system is:** a set of rules, written before any trade, for *what* to trade, *when* to enter, *how much*, and *when* to exit. A system removes discretion, and with it many emotional mistakes.
- **Pair trading** is a market-neutral strategy. Find two historically related stocks, wait for their relationship to stretch, then bet on it snapping back (long one, short the other).
    - **Method 1:** track the price ratio between the two stocks. Measure how far the current ratio is from its average in standard deviations (the density curve), and trade the extremes.
    - **Method 2:** regress one stock's price on the other's. Check that the residuals are **stationary** using the ADF test, then trade when the residual's **error ratio** (a z-score) reaches an extreme.
- **Trade identification and live examples** show how to set entry, target and stop rules for a pair.
- **Calendar spreads:** trade the price gap between two expiries of the same underlying.
- **Momentum portfolios:** rank a universe of stocks by recent return, hold the top names, and rebalance on a fixed schedule.

### Formulas

$$
Y = \beta X + c + \varepsilon, \qquad \text{Error ratio} = \frac{\varepsilon_t}{\sigma_\varepsilon}
$$

### Backtesting pitfalls

- **Overfitting:** tuning parameters until history looks perfect.
- **Look-ahead bias:** using data you wouldn't have had at the time of the trade.
- **Survivorship bias:** testing only on stocks that still exist today.
- **Ignoring costs:** brokerage, statutory charges, slippage and impact cost.
- **Out-of-sample testing:** keep some data aside that you never use for tuning.
