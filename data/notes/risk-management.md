## Study notes

### Key ideas

- **Two kinds of risk:** *unsystematic* risk is specific to a company and can be diversified away. *Systematic* risk is market-wide and cannot.
- **Measuring risk:** variance and standard deviation for a single asset. For a portfolio, covariance and correlation decide how much diversification actually helps.
- **The portfolio variance matrix:** build it from weights, standard deviations and the correlation matrix. Spreadsheet skills pay off here.
- **Equity curve:** a chart of account value over time. Its drawdowns tell you more about a strategy than its average return.
- **Expected returns and portfolio optimisation:** the Markowitz efficient frontier is the set of portfolios with the highest return for each level of risk.
- **Value at Risk (VaR):** the loss you should not exceed with a given confidence over a given period, for example "95% one-day VaR". It says nothing about how bad the worst 5% gets.
- **Position sizing:** decide how much to put into each trade so that a run of losses can't knock you out. Common methods are a fixed fraction of capital, a fixed unit size and percent volatility.
- **Kelly's criterion:** the growth-optimal fraction of capital to bet. In practice traders use a fraction of Kelly, because inputs are uncertain and full Kelly brings brutal drawdowns.
- **Trading biases:** loss aversion, the disposition effect (selling winners early, holding losers), anchoring, confirmation bias, overconfidence, recency and herd behaviour.

### Formulas

$$
\sigma_p^2 = w_1^2\sigma_1^2 + w_2^2\sigma_2^2 + 2 w_1 w_2 \rho_{12}\sigma_1\sigma_2
$$

$$
\text{Kelly } f^* = W - \frac{1 - W}{R}
$$

where $W$ is the win rate and $R$ is the average win divided by the average loss.

!!! tip "A practical rule"
    Risking a small, fixed share of capital per trade (often quoted as 1–2%) means you survive a losing streak. Survival comes before returns.
