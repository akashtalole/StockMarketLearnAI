# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.
"""Search the whole Indian market, then check the matches against their accounts.

Yahoo's screener covers thousands of companies in one request, but its data has gaps:
a company with a missing figure drops out without notice. So results say how many
listings could be searched, and `verify` recalculates the ratios independently.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace

import numpy as np

from . import fundamentals as fun
from .data import Company, DataError, _Cache, get_company, get_quarters, latest_year, patiently

CRORE = 1e7
EXCHANGES = {"NSE": "NSI", "BSE": "BSE"}


@dataclass(frozen=True)
class Criterion:
    label: str
    field: str          # Yahoo's name
    unit: str           # shown after the number
    limits: tuple[float, float]
    scale: float = 1.0  # what to multiply the user's number by for Yahoo


CRITERIA = {
    "market_value": Criterion("Market value", "intradaymarketcap", "₹ crore", (0, 1e8), CRORE),
    "pe": Criterion("P/E", "peratio.lasttwelvemonths", "x", (0, 1000)),
    "pb": Criterion("P/B", "pricebookratio.quarterly", "x", (0, 200)),
    "ev_ebitda": Criterion("EV/EBITDA", "lastclosetevebitda.lasttwelvemonths", "x", (0, 500)),
    "roe": Criterion("Return on equity", "returnonequity.lasttwelvemonths", "%", (-100, 200)),
    "ebitda_margin": Criterion("EBITDA margin", "ebitdamargin.lasttwelvemonths", "%", (-100, 100)),
    "sales_growth": Criterion("Sales growth, 1 year", "totalrevenues1yrgrowth.lasttwelvemonths", "%", (-100, 1000)),
    "profit_growth": Criterion("Profit growth, 1 year", "netincome1yrgrowth.lasttwelvemonths", "%", (-100, 1000)),
    "debt_equity": Criterion("Debt / equity", "totaldebtequity.lasttwelvemonths", "x", (0, 50), 100),
    "dividend_yield": Criterion("Dividend yield", "forward_dividend_yield", "%", (0, 30)),
    "year_change": Criterion("Price change, 1 year", "fiftytwowkpercentchange", "%", (-100, 1000)),
    "volume": Criterion("Shares traded a day", "avgdailyvol3m", "shares", (0, 1e10)),
}

# name -> (what it looks for, its weakness, filters)
PRESETS = {
    "Quality at a fair price": ("High returns and little debt, without a high price.", "Often finds cyclical companies at the top of their cycle, when profits flatter both the P/E and the return on equity.",
                                {"market_value": (5000, None), "roe": (18, None), "debt_equity": (None, 0.5), "pe": (5, 25), "sales_growth": (5, None)}),
    "Steady compounders": ("Large, profitable companies that are still growing.", "Good companies are usually priced as such. This says nothing about value.",
                           {"market_value": (20000, None), "roe": (15, None), "ebitda_margin": (15, None), "sales_growth": (10, None), "profit_growth": (10, None), "debt_equity": (None, 0.5)}),
    "Deep value": ("Cheap against profits and assets.", "Cheap stocks are often cheap for a reason: weak governance, falling demand or one-off profits.",
                   {"market_value": (2000, None), "pe": (2, 10), "pb": (0.1, 1.5), "roe": (8, None)}),
    "Dividend payers": ("Above-average yield, backed by profits.", "A high yield can come from a one-off payment or a falling price. Many are government-owned.",
                        {"market_value": (5000, None), "dividend_yield": (3, 15), "roe": (12, None), "debt_equity": (None, 1)}),
    "Momentum with profits": ("Rising prices backed by rising profits.", "Momentum reverses sharply, and small stocks can be hard to sell when it does.",
                              {"market_value": (5000, None), "year_change": (30, None), "profit_growth": (20, None), "roe": (15, None), "volume": (100000, None)}),
    "Quality after a fall": ("Profitable companies whose price has dropped by a quarter or more.", "The market may know something the past figures don't show yet.",
                             {"market_value": (5000, None), "year_change": (None, -25), "roe": (15, None), "debt_equity": (None, 0.5)}),
}

_results = _Cache(900)


def clean(filters: dict) -> dict[str, tuple[float | None, float | None]]:
    """Keep the filters that are set, and reject ones that can't be right."""
    out = {}
    for key, (low, high) in filters.items():
        if key not in CRITERIA:
            raise DataError(f"'{key}' isn't a filter. Choose from: {', '.join(CRITERIA)}.")
        c = CRITERIA[key]
        for x in (low, high):
            if x is not None and not c.limits[0] <= x <= c.limits[1]:
                raise DataError(f"{c.label} must be between {c.limits[0]:,.0f} and {c.limits[1]:,.0f}.")
        if low is not None and high is not None and low >= high:
            raise DataError(f"{c.label}: the lowest value must be below the highest.")
        if low is not None or high is not None:
            out[key] = (low, high)
    if not out:
        raise DataError("Set at least one filter.")
    return out


def _query(filters: dict, exchange: str):
    from yfinance import EquityQuery as Q

    parts = [Q("eq", ["region", "in"]), Q("eq", ["exchange", EXCHANGES[exchange]])]
    for key, (low, high) in filters.items():
        c = CRITERIA[key]
        if low is not None:
            parts.append(Q("gte", [c.field, low * c.scale]))
        if high is not None:
            parts.append(Q("lte", [c.field, high * c.scale]))
    return Q("and", parts)


def screen(filters: dict, exchange: str = "NSE", limit: int = 50) -> dict:
    """Companies that pass every filter, largest first."""
    filters = clean(filters)
    if exchange not in EXCHANGES:
        raise DataError("Choose NSE or BSE.")
    limit = int(np.clip(limit, 1, 250))
    return _results.get((exchange, limit, tuple(sorted(filters.items()))), lambda: _screen(filters, exchange, limit))


def _screen(filters, exchange, limit) -> dict:
    import yfinance as yf

    try:
        found = patiently(lambda: yf.screen(_query(filters, exchange), size=limit, sortField="intradaymarketcap", sortAsc=False))
    except Exception as error:
        raise DataError("Yahoo Finance's screener didn't respond. Try again in a minute.") from error
    rows = []
    for q in found.get("quotes", []):
        cap, high = q.get("marketCap"), q.get("fiftyTwoWeekHigh")
        price = q.get("regularMarketPrice")
        rows.append({"symbol": q["symbol"], "name": q.get("longName") or q.get("shortName") or q["symbol"], "price": price, "market_value": cap / CRORE if cap else None, "pe": q.get("trailingPE"), "pb": q.get("priceToBook"),
                     "dividend_yield": q["dividendYield"] / 100 if q.get("dividendYield") is not None else None, "year_change": q["fiftyTwoWeekChangePercent"] / 100 if q.get("fiftyTwoWeekChangePercent") is not None else None,
                     "from_high": price / high - 1 if price and high else None})
    return {"total": int(found.get("total", len(rows))), "rows": rows, "filters": filters, "exchange": exchange}


def describe(filters: dict) -> list[str]:
    def show(x): return f"{x:,.10g}"
    out = []
    for key, (low, high) in filters.items():
        c = CRITERIA[key]
        span = f"{show(low)} to {show(high)}" if low is not None and high is not None else f"at least {show(low)}" if low is not None else f"at most {show(high)}"
        unit = {"x": "x", "%": "%"}.get(c.unit, f" {c.unit}")
        out.append(f"{c.label} {span}{unit}" if not c.unit.startswith("₹") else f"{c.label} {span} crore rupees")
    return out


def measured(co: Company) -> dict[str, float]:
    """The same measures, worked out from the company's own accounts.

    Profits cover the last twelve months where Yahoo has them. Growth compares full years.
    """
    try:
        s, _ = latest_year(co, get_quarters(co))
    except DataError:
        s = co.statements.iloc[-1]
    recent = co.statements.copy()
    recent.iloc[-1] = s
    r, m = fun.ratios(co).iloc[-1], fun.multiples(replace(co, statements=recent))
    r = r.copy()
    r[["roe", "debt_equity"]] = fun.ratios(replace(co, statements=recent)).iloc[-1][["roe", "debt_equity"]]
    margin = (s.operating_income + s.da) / s.revenue if not co.is_financial and s.revenue > 0 else np.nan
    pct = lambda x: 100 * x  # noqa: E731
    return {"market_value": co.market_cap / CRORE, "pe": m["pe"], "pb": m["pb"], "ev_ebitda": m["ev_ebitda"], "roe": pct(r.roe), "ebitda_margin": pct(margin), "sales_growth": pct(r.revenue_growth), "profit_growth": pct(r.profit_growth),
            "debt_equity": r.debt_equity, "dividend_yield": pct(m["dividend_yield"])}


# How far our figure may miss a limit before it counts. Annual accounts and Yahoo's
# trailing figures cover different months, so small differences are expected.
SLACK = 0.10


def verify(symbols: list[str], filters: dict) -> list[dict]:
    """Recalculate each match from its accounts, and list where it no longer fits."""
    filters = clean(filters)

    def one(symbol):
        try:
            co = get_company(symbol)
        except DataError as error:
            return {"symbol": symbol, "status": "unchecked", "misses": [], "warnings": [str(error)], "piotroski": None}
        ours, misses, compared = measured(co), [], 0
        for key, (low, high) in filters.items():
            x = ours.get(key)
            if x is None or not np.isfinite(x):
                continue
            compared += 1
            if (low is not None and x < low - abs(low) * SLACK) or (high is not None and x > high + abs(high) * SLACK):
                c = CRITERIA[key]
                misses.append(f"{c.label} is {x:,.1f}{'x' if c.unit == 'x' else '%' if c.unit == '%' else ' ' + c.unit}")
        score = fun.piotroski(co)
        return {"symbol": symbol, "status": "doubtful" if misses else "confirmed" if compared else "unchecked", "misses": misses, "warnings": [n for n in co.notes if n.startswith(("Treat", "Check"))],
                "piotroski": f"{score['score']} of {score['of']}" if score else None, "lender": co.is_financial}
    with ThreadPoolExecutor(max_workers=5) as pool:
        return list(pool.map(one, symbols))


def coverage(exchange: str = "NSE") -> dict:
    """How many listings a size filter can and can't see."""
    def count():
        import yfinance as yf
        from yfinance import EquityQuery as Q

        base = [Q("eq", ["region", "in"]), Q("eq", ["exchange", EXCHANGES[exchange]])]
        try:
            size = lambda q: patiently(lambda: yf.screen(Q("and", q), size=1))["total"]  # noqa: E731
            return {"listed": size(base), "with_market_value": size([*base, Q("gt", ["intradaymarketcap", 0])])}
        except Exception as error:
            raise DataError("Yahoo Finance's screener didn't respond. Try again in a minute.") from error
    return _results.get(("coverage", exchange), count)
