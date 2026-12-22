#!/usr/bin/env python3
"""Portfolio review from Kite holdings. Reads JSON on stdin, prints JSON, saves nothing.

  review.py < holdings.json
  review.py --no-lookup < holdings.json    value, weights and profit only: contacts no one

Input is a list of rows with Kite's field names: tradingsymbol, exchange, isin,
quantity, t1_quantity, average_price, last_price, day_change. Extra fields are ignored.
Only stock symbols are sent to Yahoo Finance, never quantities or values.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
try:
    import numpy as np
    import pandas as pd

    from quantkit import data, fundamentals as fun
except ModuleNotFoundError as missing:
    print(json.dumps({"error": f"Python package '{missing.name}' is missing.", "fix": f"pip install -r {pathlib.Path(__file__).resolve().parent.parent / 'requirements.txt'}"}))
    sys.exit(2)

SUFFIX = {"NSE": ".NS", "BSE": ".BO"}


def rows_from(raw) -> list[dict]:
    """Accept a plain list, or Kite's response wrapped in 'data' or 'holdings'."""
    while isinstance(raw, dict):
        inner = next((raw[k] for k in ("data", "holdings") if k in raw), None)
        if inner is None:
            raise data.DataError("Expected a list of holdings, or a Kite response containing one.")
        raw = inner
    if not isinstance(raw, list) or not raw:
        raise data.DataError("There are no holdings to review.")
    return raw


def number(row: dict, key: str, default: float | None = None) -> float:
    try:
        x = float(row.get(key, default))
    except (TypeError, ValueError):
        x = math.nan
    if not math.isfinite(x):
        raise data.DataError(f"{row.get('tradingsymbol', 'A holding')} has no usable '{key}'.")
    return x


def combine(rows: list[dict]) -> tuple[pd.DataFrame, list[str]]:
    """One line per security. Unsettled shares count; the same ISIN on two exchanges is one holding."""
    lines, notes = {}, []
    for row in rows:
        symbol = str(row.get("tradingsymbol") or "").strip().upper()
        if not symbol:
            raise data.DataError("A holding has no 'tradingsymbol'.")
        units = number(row, "quantity") + number(row, "t1_quantity", 0)
        price, cost = number(row, "last_price"), number(row, "average_price", 0)
        if units <= 0:
            notes.append(f"{symbol} has no shares left, so it's left out.")
            continue
        if price <= 0:
            notes.append(f"{symbol} has no current price, so it's left out. It may be suspended or delisted.")
            continue
        if cost <= 0:
            notes.append(f"{symbol} has no average cost in Kite, so its profit isn't counted. This is common after a transfer or demerger.")
        key = row.get("isin") or symbol
        line = lines.setdefault(key, {"symbol": symbol, "exchange": str(row.get("exchange") or "NSE").upper(), "units": 0.0, "value": 0.0, "costed_value": 0.0, "cost": 0.0, "day": 0.0})
        line["units"] += units
        line["value"] += units * price
        line["day"] += units * number(row, "day_change", 0)
        if cost > 0:
            line["cost"] += units * cost
            line["costed_value"] += units * price
    if not lines:
        raise data.DataError("None of these holdings has both shares and a price. " + " ".join(notes))
    frame = pd.DataFrame(lines.values()).sort_values("value", ascending=False, ignore_index=True)
    frame["weight"] = frame["value"] / frame["value"].sum()
    return frame, notes


def look_up(line) -> dict:
    """Sector, earnings and price history from Yahoo. Any part can be missing."""
    symbol = line.symbol.removesuffix("-BE").removesuffix("-BZ") + SUFFIX.get(line.exchange, ".NS")  # trade-to-trade series
    out = {"sector": None, "pe": None, "warnings": [], "closes": None}
    try:
        out["closes"] = data.get_prices(symbol, "2y").frame["Close"]
    except data.DataError:
        pass
    try:
        co = data.get_company(symbol)
        out.update(sector=co.sector, earnings_yield=fun.multiples(co)["earnings_yield"], warnings=[n for n in co.notes if n.startswith(("Treat", "Check"))])
    except data.DataError:
        pass
    return out


def risk(frame: pd.DataFrame, closes: dict[str, pd.Series], market: pd.Series | None) -> dict | None:
    """How today's mix would have behaved over the past two years, for the part with price history."""
    table = pd.concat(closes, axis=1).dropna() if closes else pd.DataFrame()
    if len(table) < 120:
        return None
    weights = frame.set_index("symbol")["weight"][table.columns]
    covered, w = float(weights.sum()), weights / weights.sum()
    moves = table.pct_change().dropna()
    mix = (moves * w).sum(axis=1)
    path = (1 + mix).cumprod()
    cov = moves.cov()
    share = w * (cov @ w) / (w @ cov @ w)
    cut = mix.quantile(.05)
    out = {"covers_weight": covered, "days": len(mix), "from": f"{mix.index[0]:%Y-%m-%d}", "volatility": float(mix.std() * np.sqrt(252)), "bad_day_1_in_20": float(-cut), "average_loss_on_those_days": float(-mix[mix <= cut].mean()),
           "worst_day": float(-mix.min()), "worst_fall_from_peak": float(-(path / path.cummax().clip(lower=1) - 1).min()), "share_of_risk": {k: float(v) for k, v in share.sort_values(ascending=False).head(8).items()}}
    if table.shape[1] > 1:
        c = moves.corr().where(np.triu(np.ones((table.shape[1],) * 2), 1).astype(bool)).stack().sort_values(ascending=False)
        out["move_together_most"] = [{"pair": list(k), "correlation": float(v)} for k, v in c.head(3).items()]
    if market is not None:
        both = pd.concat([mix, market.pct_change()], axis=1, keys=["p", "m"], sort=False).dropna()
        if len(both) > 100:
            out["beta_to_nifty"] = float(both.p.cov(both.m) / both.m.var())
    return out


def review(raw, lookup: bool = True) -> dict:
    frame, notes = combine(rows_from(raw))
    total, cost, costed = (float(frame[k].sum()) for k in ("value", "cost", "costed_value"))
    day = float(frame["day"].sum())
    w = frame["weight"]
    out = {
        "value": total, "holdings_count": len(frame), "profit": costed - cost if cost else None, "profit_pct": costed / cost - 1 if cost else None, "today": day, "today_pct": day / (total - day) if total > day else None,
        "largest_weight": float(w.iloc[0]), "top_5_weight": float(w.head(5).sum()), "acts_like_equal_holdings": float(1 / (w**2).sum()),
        "holdings": [{"symbol": r.symbol, "weight": r.weight, "value": r.value, "profit": r.costed_value - r.cost if r.cost else None, "profit_pct": r.costed_value / r.cost - 1 if r.cost else None} for r in frame.itertuples()],
    }
    if lookup:
        with ThreadPoolExecutor(max_workers=6) as pool:
            found = list(pool.map(look_up, frame.itertuples()))
        try:
            market = data.get_prices("^NSEI", "2y").frame["Close"]
        except data.DataError:
            market = None
        sectors = pd.Series([f["sector"] or "Not classified (funds, bonds and others)" for f in found])
        out["sectors"] = {k: float(v) for k, v in w.groupby(sectors).sum().sort_values(ascending=False).items()}
        for item, f in zip(out["holdings"], found):
            y = f.get("earnings_yield")
            item.update(sector=f["sector"], pe=1 / y if y and math.isfinite(y) and y > 0 else None)
            notes += [f"{item['symbol']}: {n}" for n in f["warnings"]]
        # Average earnings yields, not P/Es: a P/E average is distorted by near-zero profits.
        known = [(r, f["earnings_yield"]) for r, f in zip(w, found) if f.get("earnings_yield") is not None and math.isfinite(f["earnings_yield"])]
        if known and sum(r * y for r, y in known) > 0:
            out["portfolio_pe"] = {"value": sum(r for r, _ in known) / sum(r * y for r, y in known), "covers_weight": float(sum(r for r, _ in known))}
        out["risk"] = risk(frame, {s: f["closes"] for s, f in zip(frame["symbol"], found) if f["closes"] is not None and len(f["closes"]) > 250}, market)
        if out["risk"] is None:
            notes.append("Too little shared price history to measure risk.")
    out["notes"] = notes
    out["not_included"] = "Mutual funds, positions, dividends, taxes, and shares already sold."
    return out


def tidy(x):
    if isinstance(x, dict):
        return {str(k): tidy(v) for k, v in x.items()}
    if isinstance(x, list):
        return [tidy(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), 4) if math.isfinite(x) else None
    return x


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--no-lookup", action="store_true", help="don't contact Yahoo Finance")
    a = p.parse_args(argv)
    try:
        out = review(json.load(sys.stdin), not a.no_lookup)
    except json.JSONDecodeError:
        print(json.dumps({"error": "The input isn't valid JSON."}))
        return 1
    except data.DataError as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(tidy(out), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
