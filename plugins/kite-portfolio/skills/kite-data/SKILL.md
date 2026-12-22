---
name: kite-data
description: Get exchange prices, historical candles, instrument details and option chains for NSE and BSE from Kite MCP. Use when the user has Zerodha's Kite connected and asks for a live price or quote, intraday or historical data, an option chain, or a chart, or when another skill needs fresher or more accurate prices than Yahoo Finance.
argument-hint: "[symbol or question]"
---

# Market data from Kite

This plugin only reads. Don't place, change or cancel anything.

Kite's prices come from the exchange through the user's broker, so prefer them to Yahoo's when both exist. Kite has no company accounts: use the `india-equities` skills or filings for those.

| To get | Call `market` with |
|---|---|
| The right symbol | `mode: "search"`, filtering on `name` for a company name or `tradingsymbol` for a ticker |
| Price only | `mode: "ltp"`, with instruments like `["NSE:INFY"]` |
| Today's range, volume and depth | `mode: "quote"` |
| Candles | `mode: "historical"` with the numeric instrument token, dates and interval |
| Options | `mode: "option_chain"` with the underlying and expiry |

- **Find the instrument first** when a name could mean more than one: `BAJFINANCE` and `BAJAJFINSV`, a stock and its futures, or the same stock on NSE and BSE. Ask if it's still unclear.
- **Check for gaps.** A response can list instruments it couldn't return. Say which, instead of dropping them.
- **Give the time.** State when the price is from. Outside 9:15 am to 3:30 pm IST on trading days, it's the last close.
- **Keep requests small.** Use daily candles unless the question is about the day. Each row costs context, and hundreds of minute candles add little.
- **Adjusted prices.** Before you calculate a long-run return, check for a sudden drop or jump that matches a bonus issue, split or demerger.
- **Option chains** show prices and open interest, not advice. Mention that most individual traders lose money in futures and options, as SEBI's studies have found, if the user is planning a trade.

Don't store or republish the data. It's licensed for the user's own use.

To use a Kite price in an `india-equities` workbook, replace the blue price cell and note "Kite, date and time" as the source.
