---
name: portfolio-review
description: Load this before calling Kite's portfolio tool. It runs the calculations for a review of the user's own Zerodha holdings, such as weights, profit, sectors, volatility, share of risk and the likely loss on a bad day, from two years of prices. Use for any question about their portfolio, holdings or demat account, for example how it's doing, how concentrated or diversified it is, what their biggest risk is, or what a bad day would cost.
argument-hint: "[optional question]"
---

# Portfolio review

This plugin only reads. Never place, change or cancel an order, GTT or alert, even if asked. Say that the user can do it in Kite. A block from the plugin is final, so don't look for a way round it.

## 1. Connect

If the Kite tools ask for sign-in, tell the user to connect (`/mcp` in Claude Code, or the connector's settings in the Claude app) and approve in Zerodha's own page. Never ask for a password, PIN, TOTP or API secret. Kite sessions end each morning, so signing in again is normal.

## 2. Fetch the holdings

Call `portfolio` with `mode: "holdings"` and `type: "full"`. If the response says there are more rows, fetch every page before you calculate anything.

Only fetch what the question needs. Fetch `mutual_funds` holdings if the user wants their whole picture, and `positions` only for open trades. In positions, `day` and `net` rows overlap: use `net`, and never add the two.

## 3. Run the review

Pipe the rows in. Don't save holdings to a file, or put them in a web search.

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/review.py" <<'JSON'
[{"tradingsymbol": "INFY", "exchange": "NSE", "isin": "INE009A01021", "quantity": 10, "t1_quantity": 0, "average_price": 1400, "last_price": 1115, "day_change": -4.5}]
JSON
```

Those eight fields are enough. The script sends stock symbols, but never quantities or values, to Yahoo Finance for sectors, earnings and price history. Tell the user this the first time. If they'd rather not, add `--no-lookup`.

If a package is missing, install `${CLAUDE_PLUGIN_ROOT}/requirements.txt`.

Take every total, weight and loss from the script's output. Don't work them out yourself, or make up a market shock when `risk` gives a measured one.

## 4. Read the result carefully

- **`acts_like_equal_holdings`** is the honest count of how spread out the portfolio is. Twenty stocks that act like four aren't diversified.
- **`share_of_risk`** often differs from weight. A small volatile holding can matter more than a large steady one.
- **`risk`** describes today's mix over the past two years. It isn't the user's actual return, and it only covers the part shown in `covers_weight`.
- **`profit`** compares price with average cost. It ignores dividends, sold shares and time held, so don't call it a yearly return.
- **`notes`** lists what was left out or looks wrong. Pass on anything that changes the picture.

## 5. Tell the user

Answer their question first. For a general review:

1. Value, total profit and today's change, in one line
2. The one or two things that matter most, each with its number
3. A table of the top holdings: weight, profit, share of risk
4. Sectors, if one dominates
5. What would hurt: a bad day in rupees, and the holdings that fall together
6. What's missing

Use rupees with Indian digit grouping. Turn percentages into rupees where it helps: "about ₹14,000 on a bad day" says more than "2.1%".

Point out risks and questions to consider. Don't tell them to buy, sell or hold a stock, or give a target allocation as advice. For advice, suggest a SEBI-registered investment adviser. If they hold a stock you'd like to look into, offer the `india-equities` skills if installed.
