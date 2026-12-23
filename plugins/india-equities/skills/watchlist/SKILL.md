---
name: watchlist
description: Check a list of NSE or BSE stocks for anything unusual, such as sharp moves, heavy volume, 52-week highs or lows and upcoming results, and explain what caused it. Use when the user asks what happened to their stocks, wants a morning or weekly update, or gives several Indian stocks and asks what's new.
argument-hint: "[symbols] [period]"
---

# Watchlist check

Follow the `market-data` skill for conventions.

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" watch TCS INFY ITC --days 5
```

Use `--days 1` for a daily check and `--days 21` for about a month. The most unusual stocks come first. Each is judged against its own normal movement, so a stock can fall 4% without being flagged.

## Explain, don't just list

For each stock with events, the top five at most:

1. Compare its move with `nifty` and its sector. If everything fell, say that once.
2. Search for the cause: results, an order, a rating change, news about the sector. Give the source and date.
3. **If you can't find a cause, say so.** Don't attach a story to a price move. Most small moves have none.
4. Say whether it changes anything about the business, or only the price.

A `break` event means an apparent crash that's probably a demerger, bonus issue or split. Confirm which before you call it a loss.

Results dates marked "expected around" are estimates. Check the exchange or the company for the actual date if it matters.

## Write it up

Start with the one thing that matters most, or "Nothing needs your attention". Then a line or two for each stock with news, upcoming dates in order, and the quiet ones in a single line. Keep the whole update under a page. Don't suggest trades.
