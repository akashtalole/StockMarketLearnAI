# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.
"""What changed in a list of stocks, ranked by how unusual it is for each one."""
from __future__ import annotations

import datetime as dt
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from . import indicators as ind
from .data import DEMO, DataError, _Cache, get_prices

_calendars = _Cache(6 * 3600)


def get_calendar(symbol: str) -> dict:
    """Expected results date and the next ex-dividend date, where Yahoo has them."""
    def fetch():
        import yfinance as yf

        try:
            raw = yf.Ticker(symbol).calendar or {}
        except Exception:
            return {}  # a missing calendar shouldn't sink the whole watchlist
        dates = raw.get("Earnings Date") or []
        return {"results": min(dates) if dates else None, "estimate": bool(raw.get("Is Earnings Date Estimate", True)), "ex_dividend": raw.get("Ex-Dividend Date")}
    return {} if symbol == DEMO else _calendars.get(symbol, fetch)


def events(df: pd.DataFrame, days: int = 5) -> list[dict]:
    """Notable things in the last `days` sessions. Weight says how much each matters."""
    c, v, found = df["Close"], df["Volume"], []
    recent = df.index[-days:]

    def add(kind, side, weight, text):
        found.append({"kind": kind, "side": side, "weight": weight, "text": text})

    # Moves are judged against the stock's own volatility before the window, so a calm
    # stock's 4% day stands out and a wild one's doesn't.
    r = np.log(c).diff()
    normal = float(r.iloc[:-days].tail(63).std())
    if normal > 0:
        z = r.loc[recent] / normal
        day = z.abs().idxmax()
        if abs(z[day]) >= 3:
            found_move = float(np.exp(r[day]) - 1)
            add("move", np.sign(found_move), 3 + min(abs(z[day]) - 3, 3), f"{'Rose' if found_move > 0 else 'Fell'} {abs(found_move):.1%} on {day:%d %b}, {abs(z[day]):.0f} times its usual daily move")
        whole = float(c.iloc[-1] / c.iloc[-days - 1] - 1)
        if abs(np.log1p(whole)) >= 2.5 * normal * np.sqrt(days):
            add("trend", np.sign(whole), 2.5, f"{'Up' if whole > 0 else 'Down'} {abs(whole):.1%} over {days} sessions, unusual for this stock")
    usual = v.shift().rolling(50).median()
    ratio = (v / usual.where(usual > 0)).loc[recent]
    if ratio.notna().any() and ratio.max() >= 3:
        day = ratio.idxmax()
        add("volume", 0, 2 + min(ratio[day] / 10, 1), f"Volume was {ratio[day]:.1f} times normal on {day:%d %b}")
    # A one-day fall this large is nearly always a demerger or bonus issue that Yahoo hasn't
    # adjusted for. Prices before it aren't comparable, so leave them out of the year's range.
    year = df.tail(252)
    jumps = year["Close"].pct_change()
    broken = jumps.min() <= -0.3
    if broken:
        year = year.loc[jumps.idxmin():]
        if jumps.idxmin() in recent:
            add("break", 0, 5, f"Fell {abs(jumps.min()):.0%} on {jumps.idxmin():%d %b}. Check for a demerger, bonus issue or split before reading this as a loss")
    if len(df) >= 252 and not broken:
        year_high, year_low = df["High"].shift().rolling(251).max(), df["Low"].shift().rolling(251).min()
        if (df["High"] > year_high).loc[recent].any():
            add("high", 1, 2, "Reached a new 52-week high")
        if (df["Low"] < year_low).loc[recent].any():
            add("low", -1, 2.5, "Fell to a new 52-week low")
    for n in (50, 200):
        above = (c > ind.sma(c, n)).where(ind.sma(c, n).notna())
        if above.iloc[-days - 1:].notna().all() and above.iloc[-1] != above.iloc[-days - 1]:
            up = bool(above.iloc[-1])
            add("average", 1 if up else -1, 2 if n == 200 else 1, f"Moved {'above' if up else 'below'} its {n}-day average")
    x = float(ind.rsi(c).iloc[-1])
    if x >= 75 or x <= 25:
        add("rsi", 0, 1, f"RSI is {x:.0f}: {'stretched after a strong run' if x > 50 else 'stretched after heavy selling'}")
    trough = float(c.iloc[-1] / year["Close"].max() - 1)
    if trough <= -0.35:
        since = f"since {year.index[0]:%d %b %Y}, when an unadjusted demerger or bonus issue seems to have happened" if broken else "of the past year"
        add("drawdown", -1, 1, f"{abs(trough):.0%} below its highest close {since}")
    if any(e["kind"] == "break" for e in found):
        # Every price signal is distorted by the break, so only explain it.
        found = [e for e in found if e["kind"] in ("break", "volume")]
    return sorted(found, key=lambda e: -e["weight"])


def watch(symbols: list[str], days: int = 5, today: dt.date | None = None) -> dict:
    """One entry per symbol, the ones needing attention first."""
    today = today or dt.date.today()
    if not 1 <= days <= 21:
        raise DataError("Look back between 1 and 21 sessions.")

    def one(symbol):
        try:
            p = get_prices(symbol, "2y")
        except DataError as error:
            return {"symbol": symbol, "error": str(error)}
        c, found = p.frame["Close"], events(p.frame, days)
        cal = get_calendar(symbol)
        due = cal.get("results")
        if due and 0 <= (due - today).days <= 21:
            found.append({"kind": "results", "side": 0, "weight": 3 if (due - today).days <= 7 else 1.5, "text": f"Results {'expected around' if cal['estimate'] else 'due on'} {due:%d %b}"})
        ex = cal.get("ex_dividend")
        if ex and 0 <= (ex - today).days <= 14:
            found.append({"kind": "dividend", "side": 0, "weight": 1, "text": f"Goes ex-dividend on {ex:%d %b}"})
        found.sort(key=lambda e: -e["weight"])
        return {"symbol": symbol, "name": p.name, "currency": p.currency, "price": float(c.iloc[-1]), "date": f"{c.index[-1]:%Y-%m-%d}", "day": float(c.iloc[-1] / c.iloc[-2] - 1), "period": float(c.iloc[-1] / c.iloc[-days - 1] - 1),
                "events": found, "attention": round(sum(e["weight"] for e in found), 2)}
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(one, symbols))
    good = sorted((r for r in rows if "error" not in r), key=lambda r: -r["attention"])
    if not good:
        raise DataError(rows[0]["error"])
    out = {"days": days, "stocks": good, "failed": [f"{r['symbol']}: {r['error']}" for r in rows if "error" in r]}
    try:
        n = get_prices("^NSEI", "2y").frame["Close"]
        out["nifty"] = {"day": float(n.iloc[-1] / n.iloc[-2] - 1), "period": float(n.iloc[-1] / n.iloc[-days - 1] - 1)}
    except DataError:
        out["nifty"] = None
    return out
