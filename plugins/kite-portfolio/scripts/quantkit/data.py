# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.
"""Market data: Yahoo Finance through yfinance, plus a synthetic offline demo.

Statements are normalised to one set of field names, and converted to the
currency the share trades in (some Indian companies report in USD).
"""
from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

SYMBOL_RE = re.compile(r"^[A-Z0-9^][A-Z0-9&.\-=^]{0,19}$")
DEMO = "DEMO"
PERIODS = {"6 months": "6mo", "1 year": "1y", "2 years": "2y", "5 years": "5y", "10 years": "10y"}
MARKETS = {"NSE": ".NS", "BSE": ".BO", "Exact symbol": ""}


class DataError(Exception):
    """A problem with the data that is worth showing to the user as is."""


# Canonical name -> Yahoo row names, best first.
FIELDS = {
    "revenue": ["Total Revenue", "Operating Revenue"],
    "cogs": ["Cost Of Revenue", "Reconciled Cost Of Revenue"],
    "sga": ["Selling General And Administration"],
    "operating_income": ["Operating Income", "EBIT"],
    "ebit": ["EBIT", "Operating Income"],
    "interest": ["Interest Expense", "Interest Expense Non Operating"],
    "pretax": ["Pretax Income"],
    "tax": ["Tax Provision"],
    "net_income": ["Net Income", "Net Income Common Stockholders"],
    "da": ["Reconciled Depreciation", "Depreciation And Amortization"],
    "total_assets": ["Total Assets"],
    "current_assets": ["Current Assets"],
    "current_liabilities": ["Current Liabilities"],
    "cash": ["Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"],
    "receivables": ["Accounts Receivable", "Receivables"],
    "inventory": ["Inventory"],
    "payables": ["Accounts Payable", "Payables"],
    "ppe": ["Net PPE"],
    "total_debt": ["Total Debt"],
    "lt_debt": ["Long Term Debt And Capital Lease Obligation", "Long Term Debt"],
    "equity": ["Stockholders Equity", "Common Stock Equity"],
    "minority": ["Minority Interest"],
    "retained": ["Retained Earnings"],
    "total_liabilities": ["Total Liabilities Net Minority Interest"],
    "shares": ["Ordinary Shares Number", "Share Issued"],
    "cfo": ["Operating Cash Flow"],
    "capex": ["Capital Expenditure"],
    "dividends": ["Cash Dividends Paid", "Common Stock Dividend Paid"],
}


@dataclass
class Prices:
    symbol: str
    name: str
    currency: str
    frame: pd.DataFrame  # Open High Low Close Volume, tz-naive daily index
    source: str


@dataclass
class Company:
    symbol: str
    name: str
    sector: str
    industry: str
    currency: str
    price: float
    shares: float
    statements: pd.DataFrame  # index: fiscal year end, columns: FIELDS
    is_financial: bool = False
    notes: list[str] = field(default_factory=list)
    source: str = "Yahoo Finance"
    fx: pd.Series | None = None  # set when the statements were converted from another currency
    ebit_only: bool = False      # Yahoo's operating income was unusable, so EBIT stands in for it

    @property
    def market_cap(self) -> float:
        return self.price * self.shares


# --------------------------------------------------------------------- helpers

class _Cache:
    """Small thread-safe TTL cache, so page switches don't refetch."""

    def __init__(self, ttl: float, size: int = 128):
        self.ttl, self.size, self.items, self.lock = ttl, size, {}, threading.Lock()

    def get(self, key, make):
        now = time.monotonic()
        with self.lock:
            hit = self.items.get(key)
            if hit and now - hit[0] < self.ttl:
                return hit[1]
        value = make()  # outside the lock: a slow fetch must not block others
        with self.lock:
            if len(self.items) >= self.size:
                self.items.pop(min(self.items, key=lambda k: self.items[k][0]))
            self.items[key] = (now, value)
        return value


_prices = _Cache(900)
_companies = _Cache(3600)
_quarters = _Cache(3600)


def patiently(fetch, usable=lambda x: True, tries: int = 3, wait: float = 1.0):
    """Call `fetch` until its result is usable. Yahoo rejects some requests, mostly in bursts."""
    for attempt in range(tries):
        try:
            result = fetch()
            if usable(result):
                return result
        except Exception:
            if attempt == tries - 1:
                raise
        if attempt < tries - 1:
            time.sleep(wait * (attempt + 1))
    return result


def normalise_symbol(text: str, market: str = "NSE") -> str:
    """'reliance' on NSE -> 'RELIANCE.NS'. Indices, FX and suffixed symbols pass through."""
    symbol = (text or "").strip().upper()
    if not symbol:
        raise DataError("Enter a stock symbol, for example RELIANCE.")
    if not SYMBOL_RE.match(symbol):
        raise DataError(f"'{symbol[:20]}' isn't a valid symbol.")
    if symbol == DEMO or symbol.startswith("^") or "=" in symbol or symbol.endswith((".NS", ".BO")):
        return symbol
    if symbol.isdigit():
        raise DataError(f"{symbol} looks like a BSE scrip code. Use the BSE symbol instead, for example RELIANCE for 500325.")
    return symbol + MARKETS.get(market, "")


def parse_symbols(text: str, market: str, least: int, most: int) -> list[str]:
    parts = [p for p in re.split(r"[\s,;]+", text or "") if p]
    symbols = list(dict.fromkeys(normalise_symbol(p, market) for p in parts))
    if not least <= len(symbols) <= most:
        raise DataError(f"Enter between {least} and {most} different symbols, separated by commas.")
    return symbols


def clean_ohlcv(raw: pd.DataFrame) -> pd.DataFrame:
    """Drop unusable rows and repair highs and lows that don't contain the body."""
    frame = raw[["Open", "High", "Low", "Close", "Volume"]].astype(float).copy()
    index = pd.DatetimeIndex(frame.index)
    frame.index = (index.tz_localize(None) if index.tz is not None else index).normalize()
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    ohlc = ["Open", "High", "Low", "Close"]
    frame = frame.dropna(subset=ohlc)
    frame = frame[(frame[ohlc] > 0).all(axis=1)]
    frame["High"] = frame[ohlc].max(axis=1)
    frame["Low"] = frame[ohlc].min(axis=1)
    frame["Volume"] = frame["Volume"].fillna(0)
    return frame


# --------------------------------------------------------------------- prices

def get_prices(symbol: str, period: str = "2y") -> Prices:
    if symbol == DEMO:
        return demo_prices(period)
    return _prices.get((symbol, period), lambda: _fetch_prices(symbol, period))


def _fetch_prices(symbol: str, period: str) -> Prices:
    import yfinance as yf

    try:
        ticker = yf.Ticker(symbol)
        raw = ticker.history(period=period, auto_adjust=True)
    except Exception as error:  # yfinance raises many types; all mean "no data"
        raise DataError(f"Yahoo Finance didn't return prices for {symbol}. Try again, or use the demo data.") from error
    if raw is None or raw.empty:
        raise DataError(f"No price history found for {symbol}. Check the symbol and the market.")
    frame = clean_ohlcv(raw)
    if len(frame) < 60:
        raise DataError(f"{symbol} has only {len(frame)} days of prices; at least 60 are needed.")
    meta = getattr(ticker, "history_metadata", None) or {}
    return Prices(symbol, meta.get("longName") or meta.get("shortName") or symbol,
                  meta.get("currency") or "", frame, "Yahoo Finance")


def get_closes(symbols: list[str], period: str) -> pd.DataFrame:
    """Aligned closes for several symbols, on the dates they all traded."""
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=6) as pool:
        found = list(pool.map(lambda s: get_prices(s, period), symbols))
    closes = pd.concat({p.symbol: p.frame["Close"] for p in found}, axis=1).dropna()
    if len(closes) < 60:
        raise DataError("These symbols share fewer than 60 trading days in this period.")
    return closes


# --------------------------------------------------------------------- companies

def get_company(symbol: str) -> Company:
    if symbol == DEMO:
        return demo_company()
    return _companies.get(symbol, lambda: _fetch_company(symbol))


def normalise_statements(*tables: pd.DataFrame, needed=("net_income", "total_assets", "equity"), how="any") -> pd.DataFrame:
    """Merge raw Yahoo statements into one frame: fiscal years down, FIELDS across."""
    tables = [t for t in tables if t is not None and not t.empty]
    if not tables:
        return pd.DataFrame(columns=list(FIELDS))
    raw = pd.concat(tables)
    raw = raw[~raw.index.duplicated()].apply(pd.to_numeric, errors="coerce")
    out = pd.DataFrame(index=raw.columns, columns=list(FIELDS), dtype=float)
    for name, candidates in FIELDS.items():
        for row in candidates:
            if row in raw.index:
                out[name] = out[name].fillna(raw.loc[row])
    out.index = pd.DatetimeIndex(out.index)
    out = out.sort_index()
    # Yahoo often lists an older year with almost every value missing.
    return out.dropna(subset=list(needed), how=how)


def yearly_rates(fx: pd.Series, years: pd.DatetimeIndex) -> pd.Series:
    """One rate per fiscal year, so ratios within a year are untouched.

    Uses each year's average rate, scaled so the latest year is at today's rate:
    growth then includes currency moves, and the valuation starts from today's money.
    """
    average = pd.Series([fx[y - pd.DateOffset(years=1):y].mean() for y in years], index=years)
    return average * fx.iloc[-1] / average.iloc[-1]


def operating_income_unusable(statements: pd.DataFrame) -> bool:
    """Whether Yahoo's operating income leaves out major costs.

    EBIT normally exceeds operating income, because it adds other income. When operating
    income is far above EBIT year after year (HCL Technologies), costs are missing from it.
    A single bad year is different: that's usually an impairment inside EBIT.
    """
    ratio = (statements["operating_income"] / statements["ebit"].where(statements["ebit"] > 0)).dropna()
    return len(ratio) >= 2 and ratio.median() > 1.25


def already_converted(statements: pd.DataFrame, shares: float, book_value, rate: float) -> bool:
    """Whether statements labelled as foreign are really in the trading currency.

    Yahoo's label is sometimes wrong (HCL Technologies), but its book value per share
    is in the trading currency, so the statements must match it before or after converting.
    """
    ours = float(statements["equity"].iloc[-1]) / shares
    if not book_value or book_value <= 0 or ours <= 0:
        return False  # nothing to check against: trust the label
    return abs(np.log(ours / book_value)) < abs(np.log(ours * rate / book_value))


def oddities(statements: pd.DataFrame, shares: float, info: dict, currency: str, lender: bool = False) -> list[str]:
    """Warn when the annual figures are far from Yahoo's recent ones, as after a demerger or one-off gain."""
    last, found = statements.iloc[-1], []
    book, stated = last["equity"] / shares, info.get("bookValue")
    if lender and stated and stated > 0 and not 0.8 < book / stated < 1.25:
        # Book value drives a lender's whole valuation, so a gap that's minor elsewhere matters here.
        return [f"Check book value before relying on this: the annual accounts give {book:,.2f} a share, but Yahoo's own latest figure is {stated:,.2f} ({currency}). "
                "Use the figure from the bank's results, because P/B, return on equity and the valuation all depend on it."]
    for label, ours, theirs in (("book value", last["equity"] / shares, info.get("bookValue")), ("profit", last["net_income"] / shares, info.get("trailingEps"))):
        if theirs and np.isfinite(ours) and (ours * theirs < 0 or not 0.5 < ours / theirs < 2):
            found.append(f"{ours:,.2f} against {theirs:,.2f} for {label}")
    if not found:
        return []
    return [f"Treat these results with care: per share, the last annual accounts are far from Yahoo's latest figures ({'; '.join(found)}, in {currency}). "
            "A demerger, merger or one-off gain is the usual reason."]


def is_lender(sector: str, industry: str, statements: pd.DataFrame) -> bool:
    """Banks, insurers and finance companies, whose debt is an input and not a funding choice."""
    names = ("Banks", "Credit", "Insurance", "Mortgage")
    return sector == "Financial Services" and (industry.startswith(names) or statements["ebit"].dropna().empty)


def _fetch_company(symbol: str) -> Company:
    import yfinance as yf

    try:
        ticker = yf.Ticker(symbol)
        info = patiently(lambda: yf.Ticker(symbol).info or {}, lambda i: i.get("currency") or i.get("quoteType") == "NONE")
        statements = normalise_statements(ticker.income_stmt, ticker.balance_sheet, ticker.cashflow)
    except Exception as error:
        raise DataError(f"Yahoo Finance didn't return financials for {symbol}. Try again, or use the demo data.") from error
    if statements.empty:
        raise DataError(f"No financial statements found for {symbol}. Indices, funds and some small companies have none.")

    if not info.get("currency"):
        # Without it there's no telling whether the accounts need converting, so don't guess.
        raise DataError(f"Yahoo Finance didn't say which currency {symbol} trades in. Try again in a minute.")

    notes: list[str] = []
    price = info.get("currentPrice") or info.get("regularMarketPrice")
    if not price:
        price = float(get_prices(symbol, "6mo").frame["Close"].iloc[-1])
    currency = info.get("currency") or ""
    shares = info.get("impliedSharesOutstanding") or info.get("sharesOutstanding")
    if not shares:
        known = statements["shares"].dropna()
        if known.empty:
            raise DataError(f"No share count available for {symbol}, so per-share values can't be worked out.")
        shares = known.iloc[-1]
        notes.append("Yahoo gave no current share count, so the last balance sheet's figure is used.")
    sector = info.get("sector") or "Unknown"
    industry = info.get("industry") or "Unknown"
    reported = info.get("financialCurrency") or currency
    converted = None
    if reported and currency and reported != currency:
        try:
            fx = get_prices(f"{reported}{currency}=X", "10y").frame["Close"]
        except DataError as error:
            raise DataError(f"{symbol} reports in {reported} but trades in {currency}, and no exchange rate was available.") from error
        if already_converted(statements, shares, info.get("bookValue"), float(fx.iloc[-1])):
            notes.append(f"Yahoo labels these statements as {reported}, but their size matches {currency}, so they're used as they are.")
        else:
            rates = yearly_rates(fx, statements.index)
            money = [c for c in statements.columns if c != "shares"]
            statements[money] = statements[money].mul(rates, axis=0)
            notes.append(f"Reports in {reported}. The latest year is converted to {currency} at today's rate of {fx.iloc[-1]:.2f}, "
                         f"and earlier years in line with the exchange rate at the time, so growth is in {currency} terms.")
            converted = fx
    ebit_only = operating_income_unusable(statements)
    if ebit_only:
        statements["operating_income"] = statements["ebit"]
        notes.append("Yahoo's operating income leaves out major costs for this company, so EBIT, which includes other income, is used instead.")
    notes += oddities(statements, shares, info, currency, is_lender(sector, industry, statements))
    if len(statements) < 3:
        notes.append(f"Only {len(statements)} year(s) of statements are available, so trends are weak.")
    return Company(symbol, info.get("longName") or info.get("shortName") or symbol, sector,
                   industry, currency, float(price), float(shares),
                   statements, is_lender(sector, industry, statements), notes, fx=converted, ebit_only=ebit_only)


def get_quarters(co: Company) -> pd.DataFrame:
    """Recent quarters in FIELDS form, oldest first. Yahoo leaves gaps, which stay as NaN."""
    if co.symbol == DEMO:
        return demo_quarters()
    return _quarters.get(co.symbol, lambda: _fetch_quarters(co))


def _fetch_quarters(co: Company) -> pd.DataFrame:
    import yfinance as yf

    try:
        ticker = yf.Ticker(co.symbol)
        frame = normalise_statements(ticker.quarterly_income_stmt, ticker.quarterly_balance_sheet, needed=["revenue", "net_income"], how="all")
    except Exception as error:
        raise DataError(f"Yahoo Finance didn't return quarterly results for {co.symbol}.") from error
    if co.ebit_only:
        frame["operating_income"] = frame["ebit"]
    if co.fx is not None and len(frame):  # translate each quarter at its own average rate
        rates = pd.Series([co.fx[q - pd.DateOffset(months=3):q].mean() for q in frame.index], index=frame.index)
        money = [c for c in frame.columns if c != "shares"]
        frame[money] = frame[money].mul(rates, axis=0)
    return frame


def latest_year(co: Company, quarters: pd.DataFrame) -> tuple[pd.Series, str]:
    """The last twelve months if four unbroken quarters exist, otherwise the last fiscal year."""
    annual, four = co.statements.iloc[-1].copy(), quarters.tail(4)
    label = f"FY{co.statements.index[-1].year % 100:02d}"
    flows = ["revenue", "net_income"] + ([] if co.is_financial else ["operating_income", "da"])
    unbroken = len(four) == 4 and all(80 <= d <= 100 for d in np.diff(four.index).astype("timedelta64[D]").astype(int))
    if not unbroken or four[flows].isna().any().any() or four.index[-1] <= co.statements.index[-1]:
        return annual, label
    annual[flows] = four[flows].sum()
    for item in ("total_debt", "cash", "equity", "minority"):  # balance sheets come half-yearly
        known = quarters[item].dropna()
        if len(known) and known.index[-1] > co.statements.index[-1]:
            annual[item] = known.iloc[-1]
    return annual, f"12 months to {four.index[-1]:%b %Y}"


# --------------------------------------------------------------------- demo data

def demo_prices(period: str = "2y", seed: int = 11) -> Prices:
    """Synthetic prices with volatility clustering and changing trends. Not a real stock."""
    n = {"6mo": 126, "1y": 252, "2y": 504, "5y": 1260, "10y": 2520}.get(period, 504)
    rng = np.random.default_rng(seed)
    total = 2520
    var, returns = 1.6e-4, np.empty(total)
    drift = np.repeat(rng.normal(0.0006, 0.0011, total // 90 + 1), 90)[:total]
    for i in range(total):
        shock = np.sqrt(var) * rng.standard_normal()
        returns[i] = drift[i] + shock
        var = 5e-6 + 0.08 * shock**2 + 0.89 * var
    close = 400 * np.exp(np.cumsum(returns))
    gap = rng.normal(0, 0.003, total)
    open_ = np.r_[close[0], close[:-1]] * np.exp(gap)
    spread = np.abs(rng.normal(0, 0.006, (2, total)))
    high = np.maximum(open_, close) * (1 + spread[0])
    low = np.minimum(open_, close) * (1 - spread[1])
    volume = 1e6 * np.exp(rng.normal(0, 0.35, total) + 12 * np.abs(returns))
    index = pd.bdate_range(end="2026-06-30", periods=total)
    frame = pd.DataFrame({"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume}, index=index)
    return Prices(DEMO, "Demo Industries (synthetic)", "INR", frame.tail(n), "Synthetic demo data")


def demo_company() -> Company:
    """An invented manufacturer whose statements add up. Figures in rupees."""
    cr = 1e7
    years = pd.DatetimeIndex(["2022-03-31", "2023-03-31", "2024-03-31", "2025-03-31", "2026-03-31"])
    revenue = np.array([8200, 9350, 10400, 11900, 13500.0])
    cogs = revenue * np.array([.622, .618, .612, .605, .600])
    sga = revenue * np.array([.165, .163, .162, .160, .158])
    da = np.array([420, 455, 490, 540, 600.0])
    operating = revenue - cogs - sga - da
    other = np.array([60, 66, 72, 85, 96.0])
    interest = np.array([190, 185, 172, 160, 148.0])
    pretax = operating + other - interest
    tax = pretax * .252
    net = pretax - tax
    dividends = net * .25
    equity = 4600 + np.cumsum(net - dividends)
    debt = np.array([2300, 2200, 2050, 1900, 1750.0])
    payables, other_cl = revenue * .115, revenue * .07
    assets = equity + debt + payables + other_cl
    receivables, inventory = revenue * .14, revenue * .16
    ppe = np.array([4300, 4650, 5000, 5500, 6100.0])
    cash = assets - receivables - inventory - ppe - 350
    frame = pd.DataFrame({
        "revenue": revenue, "cogs": cogs, "sga": sga, "operating_income": operating, "ebit": operating + other,
        "interest": interest, "pretax": pretax, "tax": tax, "net_income": net, "da": da, "total_assets": assets,
        "current_assets": receivables + inventory + cash, "current_liabilities": payables + other_cl + debt * .3,
        "cash": cash, "receivables": receivables, "inventory": inventory, "payables": payables, "ppe": ppe,
        "total_debt": debt, "lt_debt": debt * .7, "equity": equity, "minority": 0.0, "retained": equity - 900,
        "total_liabilities": debt + payables + other_cl, "cfo": net + da - revenue * .012,
        "capex": -(np.diff(ppe, prepend=3980) + da), "dividends": -dividends,
    }, index=years) * cr
    frame["shares"] = 22 * cr
    price = float(demo_prices().frame["Close"].iloc[-1])
    return Company(DEMO, "Demo Industries (synthetic)", "Industrials", "Specialty Manufacturing", "INR", price,
                   22 * cr, frame[list(FIELDS)], False, ["Invented company for trying the tools offline."], "Synthetic demo data")


def demo_quarters() -> pd.DataFrame:
    """Eight invented quarters that add up to the demo company's last two fiscal years."""
    annual = demo_company().statements
    dates = pd.DatetimeIndex(["2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31"])
    split = np.array([.235, .245, .255, .265])
    flows = ["revenue", "cogs", "sga", "operating_income", "ebit", "interest", "pretax", "tax", "net_income", "da"]
    out = pd.DataFrame(np.nan, index=dates, columns=list(FIELDS))
    for i, year in enumerate((-2, -1)):
        out.loc[dates[4 * i:4 * i + 4], flows] = np.outer(split, annual[flows].iloc[year])
    return out
