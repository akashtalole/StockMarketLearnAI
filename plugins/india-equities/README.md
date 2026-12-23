# india-equities

A Claude plugin for researching companies listed on NSE and BSE. It covers the workflows in Anthropic's [financial services plugins](https://github.com/anthropics/financial-services), which assume US filings, rebuilt for Indian accounts, units and rules. The skills and scripts here are written from scratch and work without that marketplace. You can install both; ask for the India version by name if Claude picks the other one.

| Skill | Produces |
|---|---|
| `/india-equities:comps TCS` | Excel peer comparison with live formulas and implied value |
| `/india-equities:dcf TCS` | Excel DCF with three cases and sensitivity; residual income model for banks and lenders |
| `/india-equities:results TCS Q2 FY27` | Quarterly results note |
| `/india-equities:initiate TITAN` | Full research report with models |
| `/india-equities:one-pager TITAN` | Company profile |
| `/india-equities:data-pack` | Excel data pack from annual reports, offer documents or a data room |
| `/india-equities:screen low debt, high returns` | Search all of NSE or BSE, with matches checked against their accounts |
| `/india-equities:watchlist TCS INFY ITC` | What's unusual in your stocks, and why |
| `/india-equities:market-data TCS` | Figures, with Indian conventions applied; the others build on it |

You can also just ask: "Is HDFC Bank cheap against its peers?"

## Agents

Claude can hand work to these, or you can ask for one by name: "Have the thesis-challenger look at my view on Titan."

| Agent | Job | Can change files? |
|---|---|---|
| `equity-analyst` | Researches one company from start to finish. Several can run at once | Yes |
| `filings-reader` | Pulls facts with page numbers from annual reports and offer documents | No |
| `numbers-checker` | Checks a finished report or model against the sources | Told not to |
| `thesis-challenger` | Makes the best honest case against a view | Told not to |

The last two exist because an author is a poor judge of their own work. Each agent uses extra tokens, so ask for them when the answer matters.

## Install

In Claude Code:

```bash
claude plugin marketplace add akashtalole/StockMarketLearnAI
```

```bash
claude plugin install india-equities@stockmarketlearn
```

In the Claude app: open the plugins page, select **Add > Add marketplace**, and enter `akashtalole/StockMarketLearnAI`. On Team and Enterprise plans an admin may need to do this.

The scripts need Python 3.11 or newer and the packages in `requirements.txt`; Claude installs them when it first needs them.

## Data

Figures come from Yahoo Finance through `yfinance`: unofficial, for personal use, and sometimes wrong. The scripts catch several known problems (wrong currency labels, incomplete operating income, book values that disagree, demergers) and report them as warnings. **Check key figures against company filings.**

- **Network:** the scripts must be able to reach `finance.yahoo.com`. Claude's cloud sandbox may block it. There, allow the domain if you can, or give Claude the annual report and results as files.
- **Coverage:** NSE symbols work best. Small BSE-only companies may have no financials, and Yahoo often lacks quarters for banks.
- **Exchange websites:** the plugin doesn't scrape NSE or BSE. For licensed data, connect a provider such as the ones in Anthropic's core plugin.

LibreOffice is optional. With it, workbooks are calculated and checked as they're built; without it, they calculate when opened in Excel.

For research and learning, not investment advice. A person should review anything before it's used.

## Develop

`scripts/quantkit/` is a copy of `analyst-studio/quantkit`. Edit it there, then:

```bash
python ../../scripts/sync_quantkit.py
```

```bash
pytest tests
```
