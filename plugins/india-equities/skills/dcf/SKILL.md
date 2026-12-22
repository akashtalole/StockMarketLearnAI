---
name: dcf
description: Build a discounted cash flow model in Excel for a company listed on NSE or BSE, with bear, base and bull cases, a live sensitivity table and a reverse DCF. Uses a residual income model for banks, NBFCs and insurers. Use when the user asks for a DCF, intrinsic value, fair value, WACC or "what is the price assuming" for an Indian stock.
argument-hint: "[company]"
---

# DCF for Indian companies

Follow the `market-data` skill for sources and conventions.

## 1. Set the market inputs

- **Risk-free rate:** the 10-year government bond yield. Look up today's and note the date. If you can't, use 6.5% and say it's a placeholder.
- **Equity risk premium:** 7% by default. It's an assumption, so show the effect of 6% and 8%.
- **Beta:** the script measures it against the Nifty 50. Use a peer average with `--beta` if the stock listed recently or trades thinly.

Keep the rupee cash flows with a rupee discount rate. Don't pair an Indian forecast with a US Treasury yield.

## 2. Build the workbook

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" dcf TCS --risk-free 6.5 --premium 7 --out TCS_dcf.xlsx
```

`model` in the output says what was built. Lenders get `residual income`: book value plus returns above the cost of equity. A cash flow DCF doesn't suit them, because debt is their raw material. By default any edge is gone after ten years. For a bank with a durable one, set "Lasting return above cost of equity" on the `Valuation` sheet, and show the value with and without it. Take shareholders' equity from the bank's latest results, because everything rests on it.

## 3. Replace the starting assumptions

The base case is only the company's own past, extended. On the `Inputs` sheet, argue each blue cell and change it where evidence supports a change:

- **Growth:** capacity plans, order book, market growth, share gains. Name the evidence.
- **Margin:** where in the cycle is it? Average several years for metals, cement, chemicals and autos.
- **Revenue per ₹1 reinvested:** new capacity often earns less than old. Check capital work in progress; money already spent on plants not yet running makes this look worse than it is.
- **Terminal growth:** no higher than the risk-free rate.
- **Bear and bull:** give each a story, not just a wider number.

Keep them as typed inputs. Never overwrite a formula. After editing with openpyxl, recalculate (LibreOffice or Excel) and confirm there are no `#` errors.

Indian adjustments worth checking: treasury income in "other income"; listed subsidiaries, which belong at market value; minority interest at market value when it's large; warrants and stock options in the share count.

## 4. Check it

- `errors` is empty, and you've dealt with `warnings`.
- Terminal value above about 75% of the total means the answer rests on the distant future. Say so.
- If "Does growth add value?" says no, higher growth lowers the value. That's correct arithmetic, not a bug. Explain it.
- A value far from the price usually means an assumption differs from the market's, not that the market is wrong. Find which one before you report it.

## 5. Report it

Start with what today's price needs you to believe: `growth_implied_by_price`, compared with the company's record. If it's null, no growth rate in the tested range fits, and the market must expect better margins, returns or a lower discount rate.

Then give the three cases, the two inputs that move the value most, and what evidence would settle each. Quote a range, not a value to the rupee.
