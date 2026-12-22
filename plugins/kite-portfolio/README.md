# kite-portfolio

Lets Claude review your Zerodha portfolio and use exchange market data, through Zerodha's official [Kite MCP](https://zerodha.com/z-connect/featured/connect-your-zerodha-account-to-ai-assistants-with-kite-mcp). It's free with a Zerodha account.

This is an independent plugin. Zerodha doesn't make or endorse it.

- **`/kite-portfolio:portfolio-review`**: value, profit, concentration, sectors, risk and what needs attention
- **`/kite-portfolio:kite-data`**: live quotes, history, instrument search and option chains

Or just ask: "Am I too concentrated?" or "What would a bad day cost me?"

## It can't trade

Kite MCP is able to place orders. Zerodha asks you to approve ordinary orders, but **not GTTs or alert-triggered orders**. So this plugin blocks everything that changes your account: orders, GTTs and alerts. You can still see them.

| Where | How it's blocked |
|---|---|
| Claude Code | A check runs before every Kite call and allows only known read-only ones. It also covers a Kite connection you added yourself, as long as its name contains "kite". If the check can't run, the call is blocked |
| Claude app | Plugin checks may not run there. The skills tell Claude not to trade, but **also turn off the `orders`, `gtt` and `alerts` tools in the connector's settings** |

This guards against mistakes. It isn't a security boundary: anything else you connect to your account is outside it.

## Install

```bash
claude plugin marketplace add akashtalole/StockMarketLearnAI
```

```bash
claude plugin install kite-portfolio@stockmarketlearn
```

Then run `/mcp`, choose **kite**, select **Authenticate**, and sign in on Zerodha's page. You'll need to sign in again most days.

Needs Python 3.11 or newer. Install `india-equities` too if you want to research what you hold.

## Your data

- Your holdings go to Claude, so that it can answer. Check your Claude privacy settings if that matters to you.
- The review script saves nothing. It sends stock **symbols** to Yahoo Finance for sectors, earnings and price history, and never quantities or values. Use `--no-lookup` to switch that off.
- To disconnect, ask Claude to log out of Kite, and remove the app in your Kite settings.

For information and learning, not investment advice.
