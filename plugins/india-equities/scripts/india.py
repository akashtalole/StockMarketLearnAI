#!/usr/bin/env python3
"""Data and Excel models for NSE and BSE companies. Prints JSON.

  india.py snapshot TCS
  india.py results  TCS
  india.py comps    TCS INFY HCLTECH WIPRO --out comps.xlsx
  india.py dcf      TCS --risk-free 6.5 --premium 7 --out dcf.xlsx
  india.py watch    TCS INFY ITC --days 5
  india.py screen   --preset "Deep value" --check 15
  india.py screen   --filter roe=18: --filter pe=5:25 --filter market_value=5000:
  india.py screen   --list

Symbols are NSE symbols by default. Use --market BSE for BSE. DEMO works offline.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
try:
    import numpy as np
    import pandas as pd

    from quantkit import data, fundamentals as fun, screener, valuation as val, watch
except ModuleNotFoundError as missing:
    print(json.dumps({"error": f"Python package '{missing.name}' is missing.", "fix": f"pip install -r {pathlib.Path(__file__).resolve().parent.parent / 'requirements.txt'}"}))
    sys.exit(2)


def tidy(x):
    """JSON-ready: rounded numbers, and null where a figure is unknown."""
    if isinstance(x, dict):
        return {str(k): tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), 4) if math.isfinite(x) else None
    return x.item() if isinstance(x, np.generic) else x


def _unit(co):
    return (1e7, "INR crore") if co.currency == "INR" else (1e6, f"{co.currency} million")


def snapshot(symbol: str) -> dict:
    """Everything a profile or initiation needs in one call."""
    co = data.get_company(symbol)
    unit, name = _unit(co)
    r, s = fun.ratios(co), co.statements
    closes = data.get_prices(symbol, "2y").frame["Close"]
    year = closes.tail(252)
    def back(days): return float(closes.iloc[-1] / closes.iloc[-days - 1] - 1) if len(closes) > days else None
    label = lambda d: f"FY{d.year % 100:02d}"  # noqa: E731
    keep = ("revenue", "operating_income", "da", "net_income", "cfo", "capex", "total_debt", "cash", "equity")
    try:
        latest, period = data.latest_year(co, data.get_quarters(co))
    except data.DataError:
        latest, period = s.iloc[-1], label(s.index[-1])
    out = {
        "company": co.name, "symbol": co.symbol, "sector": co.sector, "industry": co.industry, "lender": co.is_financial, "currency": co.currency, "unit": name, "source": co.source, "price_date": f"{closes.index[-1]:%Y-%m-%d}",
        "price": co.price, "market_value": co.market_cap / unit, "shares": co.shares / unit, "high_52w": year.max(), "low_52w": year.min(), "return_1m": back(21), "return_6m": back(126), "return_1y": back(252),
        "latest_period": period, "latest": {k: latest[k] / unit for k in ("revenue", "operating_income", "net_income", "equity", "total_debt", "cash")},
        "annual": {label(d): {k: row[k] / unit for k in keep} for d, row in s.iterrows()}, "ratios": {label(d): row.dropna().to_dict() for d, row in r.iterrows()}, "multiples_last_fy": fun.multiples(co),
        "growth_per_year": {"revenue": fun.growth_rate(s.revenue), "net_profit": fun.growth_rate(s.net_income)}, "warnings": co.notes,
    }
    for key, score in (("piotroski", fun.piotroski(co)), ("altman_z2", fun.altman(co)), ("beneish_m", fun.beneish(co))):
        out[key] = {k: score[k] for k in ("score", "of", "label") if k in score} if score else "not applicable to lenders" if co.is_financial else "not enough data"
    return out


def results(symbol: str) -> dict:
    """The latest quarter against a year ago and the quarter before, plus the recent run."""
    co = data.get_company(symbol)
    q = data.get_quarters(co)
    if q.empty:
        raise data.DataError(f"Yahoo has no quarterly results for {symbol}. Work from the results filing instead.")
    unit, name = _unit(co)
    now = q.iloc[-1]
    def near(months):
        want = q.index[-1] - pd.DateOffset(months=months)
        gaps = abs(q.index - want)
        return q.iloc[int(gaps.argmin())] if gaps.min() <= pd.Timedelta(days=12) else None
    before, ago = near(3), near(12)
    # An Indian financial year runs April to March: the June quarter is Q1.
    def tag(d): return f"Q{(d.month - 4) % 12 // 3 + 1} FY{(d.year + (d.month > 3)) % 100:02d}"
    items = {"revenue": "Revenue", "operating_income": "Operating income", "da": "Depreciation and amortisation", "interest": "Interest", "pretax": "Profit before tax", "tax": "Tax", "net_income": "Net profit"}
    rows = {}
    for key, title in items.items():
        a, b, c = now[key], ago[key] if ago is not None else np.nan, before[key] if before is not None else np.nan
        rows[title] = {"latest": a / unit, "year_ago": b / unit, "previous": c / unit, "yoy": a / b - 1 if b > 0 else None, "qoq": a / c - 1 if c > 0 else None}
    def margin(row, key): return row[key] / row["revenue"] if row is not None and row["revenue"] > 0 else None
    return {
        "company": co.name, "symbol": co.symbol, "unit": name, "quarter": tag(q.index[-1]), "quarter_end": f"{q.index[-1]:%Y-%m-%d}", "days_since_quarter_end": (pd.Timestamp.now().normalize() - q.index[-1]).days,
        "compared_with": {"year_ago": tag(ago.name) if ago is not None else None, "previous": tag(before.name) if before is not None else None}, "lines": rows,
        "margins": {t: {"latest": margin(now, k), "year_ago": margin(ago, k), "previous": margin(before, k)} for k, t in (("operating_income", "Operating margin"), ("net_income", "Net margin"))},
        "history": {tag(d): {"revenue": row.revenue / unit, "operating_income": row.operating_income / unit, "net_profit": row.net_income / unit} for d, row in q.iterrows()},
        "missing": [t for t, r in rows.items() if not math.isfinite(r["latest"])], "source": co.source, "warnings": co.notes,
        "not_included": "Exceptional items, segments, guidance and estimates aren't in this data. Take them from the results filing.",
    }


def span(text: str) -> tuple[str, tuple]:
    """'pe=5:25', 'roe=18:' or 'pe=:20'."""
    try:
        key, limits = text.split("=", 1)
        low, high = (float(x) if x.strip() else None for x in limits.split(":"))
        return key.strip(), (low, high)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' should look like pe=5:25, roe=18: or pe=:20") from None


def screen(a) -> dict:
    if a.list:
        return {"filters": {k: f"{c.label}, in {c.unit}" for k, c in screener.CRITERIA.items()}, "presets": {k: {"finds": about, "weakness": weak, "filters": f} for k, (about, weak, f) in screener.PRESETS.items()}}
    if a.preset and a.preset not in screener.PRESETS:
        raise data.DataError(f"No preset called '{a.preset}'. Choose from: {', '.join(screener.PRESETS)}.")
    filters = {**(screener.PRESETS[a.preset][2] if a.preset else {}), **dict(a.filter)}
    r = screener.screen(filters, a.market, a.limit)
    out = {"passed": r["total"], "shown": len(r["rows"]), "criteria": screener.describe(r["filters"]), "companies": r["rows"], "unit": "market_value in INR crore", "source": "Yahoo Finance"}
    if a.preset:
        out["weakness"] = screener.PRESETS[a.preset][1]
    if a.check and r["rows"]:
        out["checked"] = screener.verify([x["symbol"] for x in r["rows"][:min(a.check, 30)]], filters)
    try:
        c = screener.coverage(a.market)
        out["cannot_see"] = f"{c['listed'] - c['with_market_value']} of {c['listed']} {a.market} listings have no market value on Yahoo, so size filters skip them, sometimes including large companies."
    except data.DataError:
        pass
    return out


def percent(text: str) -> float:
    x = float(text)
    if not 0 < x < 30:
        raise argparse.ArgumentTypeError("use a percentage between 0 and 30, for example 6.5")
    return x / 100


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("snapshot", "results", "dcf"):
        sub.add_parser(name).add_argument("symbol")
    sub.add_parser("comps").add_argument("symbols", nargs="+", help="the target first, then its peers")
    for name in ("comps", "dcf"):
        sub.choices[name].add_argument("--out", required=True)
    d = sub.choices["dcf"]
    d.add_argument("--risk-free", type=percent, default=0.065), d.add_argument("--premium", type=percent, default=0.07), d.add_argument("--beta", type=float)
    sub.add_parser("watch").add_argument("symbols", nargs="+")
    sub.choices["watch"].add_argument("--days", type=int, default=5)
    s = sub.add_parser("screen")
    s.add_argument("--list", action="store_true", help="show the filters and presets"), s.add_argument("--preset"), s.add_argument("--filter", type=span, action="append", default=[], help="name=low:high, either side may be empty")
    s.add_argument("--limit", type=int, default=30), s.add_argument("--check", type=int, default=0, metavar="N", help="recalculate the first N from their accounts, up to 30")
    for c in sub.choices.values():
        c.add_argument("--market", choices=["NSE", "BSE"], default="NSE")
    a = p.parse_args(argv)
    try:
        if a.command == "comps":
            from sheets import comps
            out = comps(list(dict.fromkeys(data.normalise_symbol(s, a.market) for s in a.symbols)), a.out)
        elif a.command == "screen":
            out = screen(a)
        elif a.command == "watch":
            out = watch.watch(list(dict.fromkeys(data.normalise_symbol(s, a.market) for s in a.symbols)), a.days)
        elif a.command == "dcf":
            from sheets import dcf
            out = dcf(data.normalise_symbol(a.symbol, a.market), a.out, a.risk_free, a.premium, a.beta)
        else:
            out = {"snapshot": snapshot, "results": results}[a.command](data.normalise_symbol(a.symbol, a.market))
    except data.DataError as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(tidy(out), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
