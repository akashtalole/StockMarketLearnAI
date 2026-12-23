# Analyst Studio

Technical and fundamental analysis tools for Indian (NSE, BSE) and US stocks, with a [Reflex](https://reflex.dev) interface. It's a separate app from the study site in the rest of this repository.

> For learning only. This isn't investment advice. Prices and statements come from Yahoo Finance through `yfinance`, which is unofficial, meant for personal use, and can be late, wrong or incomplete.

## Run it

Needs Python 3.11 or newer. Run these from this folder:

```bash
pip install -r requirements.txt
```

```bash
reflex run
```

Open http://localhost:3000. Enter the symbol `DEMO` to try the single-stock tools with invented data and no internet connection.

## What's in it

| Page | Tools |
|---|---|
| **Screener** | Searches every NSE or BSE listing by 12 measures, with 6 starting points that each state their weakness. Recalculates matches from their own accounts and marks the doubtful ones |
| **Watchlist** | What's unusual in up to 30 stocks, judged against each one's normal movement, with expected results dates |
| **Technical** | Composite score with every vote explained; candles with moving averages, Bollinger Bands, Supertrend, Ichimoku or anchored VWAP; support and resistance from swing clusters; pivots, CPR and Fibonacci; 12 candlestick patterns with how *this stock* moved after each one; Yang-Zhang volatility, a GARCH(1,1) forecast and a volatility cone; volume profile; Hurst exponent |
| **Backtest** | 6 strategies traded at the next open with costs; settings grid; deflated Sharpe ratio (the best setting's edge, corrected for how many were tried); walk-forward testing; block bootstrap |
| **Fundamentals** | 20 ratios by year, five-step DuPont, Piotroski F, Altman Z″ and Beneish M scores with their parts, and a peer comparison |
| **Valuation** | Ten-year DCF driven by growth, margin and reinvestment; reverse DCF; 10,000-run Monte Carlo; sensitivity table; residual income, Graham number and earnings power value |
| **Pairs** | Regression, error ratio, Engle-Granger cointegration, half-life and spread chart |
| **Portfolio** | Efficient frontier, minimum risk, risk parity and highest Sharpe with Ledoit-Wolf covariance; risk contributions; VaR and expected shortfall |

## Choices worth knowing

- **Beta** is measured against the Nifty 50 (S&P 500 for US shares), not taken from Yahoo, whose figure for Indian stocks can be far off.
- **Companies that report in another currency**, such as Infosys, are converted year by year, so growth and the discount rate are in the same currency.
- **Yahoo's labels are checked, not trusted.** It marks some rupee statements as dollars (HCL Technologies), so the app tests them against book value per share. It also warns when a demerger or one-off has distorted the annual figures.
- **Banks, insurers and lenders** get a residual income value. The DCF, Altman, Beneish and Piotroski scores are switched off for them because they'd mislead.
- **Starting DCF assumptions** come from the company's record, a 6.5% risk-free rate and a 7% equity premium. They're deliberately plain, so many popular stocks look expensive. Move the sliders and see what today's price needs you to believe.
- **Backtests cover one stock that exists today**, so survivorship bias remains. Taxes, slippage and dividends paid in cash aren't modelled; prices are adjusted for dividends and splits.

## Layout

```
quantkit/         analysis library: no UI, usable from a notebook
analyst_studio/   Reflex app: views.py turns results into page content, state.py runs it, pages.py lays it out
tests/            maths checked against hand calculations and closed-form results, all offline
```

```bash
pip install pytest && pytest
```

## Hosting it

```bash
reflex run --env prod --frontend-port 3000 --backend-port 3000
```

Production mode serves everything on one port. Set `REFLEX_SECRET_KEY` to a fixed random value, and put it behind a login or rate limit: every visitor's requests go to Yahoo Finance from your server, and the app has neither. Reflex shows a "Built with Reflex" badge in production.
