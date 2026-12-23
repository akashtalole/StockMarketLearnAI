"""Screener and watchlist, offline."""
import datetime as dt

import numpy as np
import pandas as pd
import pytest

from quantkit import data, screener, watch


def test_filters_are_checked():
    assert screener.clean({"pe": (5, 20), "roe": (None, None)}) == {"pe": (5, 20)}
    for bad in ({}, {"pe": (20, 5)}, {"pe": (-3, None)}, {"nope": (1, 2)}, {"roe": (None, None)}):
        with pytest.raises(data.DataError):
            screener.clean(bad)


def test_presets_are_valid_and_explain_their_weakness():
    for name, (about, weakness, filters) in screener.PRESETS.items():
        assert screener.clean(filters) == filters and about and weakness, name


def test_units_reach_yahoo_correctly():
    query = screener._query({"market_value": (5000, None), "debt_equity": (None, 0.5), "roe": (18, None)}, "NSE").to_dict()
    parts = {p["operands"][0]: p for p in query["operands"]}
    assert parts["intradaymarketcap"]["operands"][1] == 5000e7   # crore to rupees
    assert parts["totaldebtequity.lasttwelvemonths"]["operands"][1] == 50  # Yahoo uses percent
    assert parts["returnonequity.lasttwelvemonths"]["operands"][1] == 18 and parts["exchange"]["operands"][1] == "NSI"


def test_descriptions():
    assert screener.describe({"pe": (5, 25), "roe": (18, None), "debt_equity": (None, .5), "market_value": (5000, None)}) == ["P/E 5 to 25x", "Return on equity at least 18%", "Debt / equity at most 0.5x", "Market value at least 5,000 crore rupees"]


def test_verify_recalculates_from_the_accounts(monkeypatch):
    co = data.demo_company()

    def company(symbol):
        if symbol == "GONE.NS":
            raise data.DataError("no accounts")
        return co
    monkeypatch.setattr(screener, "get_company", company)
    monkeypatch.setattr(screener, "get_quarters", lambda c: data.demo_quarters())
    ours = screener.measured(co)
    assert ours["debt_equity"] == pytest.approx(co.statements.total_debt.iloc[-1] / co.statements.equity.iloc[-1])
    fits, gone = screener.verify(["A.NS", "GONE.NS"], {"roe": (ours["roe"] - 1, None)})
    assert fits["status"] == "confirmed" and gone["status"] == "unchecked"
    assert screener.verify(["A.NS"], {"roe": (ours["roe"] * 1.05, None)})[0]["status"] == "confirmed"  # within the allowance
    miss = screener.verify(["A.NS"], {"roe": (ours["roe"] * 1.5, None), "pe": (1, 2)})[0]
    assert miss["status"] == "doubtful" and len(miss["misses"]) == 2


def quiet(n=400, seed=0, daily=.01):
    steps = np.random.default_rng(seed).normal(0, daily, n)
    c = 100 * np.exp(np.cumsum(steps - steps.mean()))
    return pd.DataFrame({"Open": c, "High": c * 1.004, "Low": c * .996, "Close": c, "Volume": 1e5}, index=pd.bdate_range(end="2026-12-22", periods=n))


def kinds(df, **k):
    return {e["kind"]: e for e in watch.events(df, **k)}


def test_a_shock_is_noticed_and_scaled_to_the_stock():
    calm, wild = quiet(daily=.005), quiet(daily=.03)
    for df in (calm, wild):
        df.iloc[-2:, :4] *= .94
        df.iloc[-2, 4] = 8e5
    assert kinds(calm)["move"]["side"] == -1 and "Fell" in kinds(calm)["move"]["text"]
    assert "move" not in kinds(wild)  # an ordinary day for this one
    assert "8.0 times" in kinds(calm)["volume"]["text"]
    assert watch.events(calm)[0]["kind"] == "move"


def test_old_shocks_are_not_news():
    df = quiet(daily=.005)
    df.iloc[-30:, :4] *= .9
    assert "move" not in kinds(df)


def test_new_highs_and_lows():
    df = quiet(daily=.002)
    df.iloc[-1, :4] *= 1.2
    assert "high" in kinds(df) and "low" not in kinds(df)
    df.iloc[-1, :4] *= .6
    assert "low" in kinds(df)


def test_a_demerger_is_not_a_crash():
    df = quiet(daily=.005)
    df.iloc[:-100, :4] *= 3                     # an unadjusted break, 100 sessions ago
    assert not {"low", "drawdown", "break"} & set(kinds(df))
    df = quiet(daily=.005)
    df.iloc[:-3, :4] *= 3                       # and one that's just happened
    assert watch.events(df)[0]["kind"] == "break" and "demerger" in kinds(df)["break"]["text"]


def test_verify_uses_the_last_twelve_months(monkeypatch):
    co, q = data.demo_company(), data.demo_quarters()
    q.index = q.index + pd.DateOffset(months=6) + pd.offsets.MonthEnd(0)
    q["net_income"] *= 2
    monkeypatch.setattr(screener, "get_quarters", lambda c: q)
    assert screener.measured(co)["pe"] == pytest.approx(co.market_cap / q.net_income.tail(4).sum())


def test_watchlist_order_calendar_and_failures(monkeypatch):
    busy = quiet(seed=1, daily=.005)
    busy.iloc[-1, :4] *= 1.1

    def prices(symbol, period):
        if symbol == "BAD.NS":
            raise data.DataError("nothing there")
        return data.Prices(symbol, symbol, "INR", busy if symbol == "BUSY.NS" else quiet(seed=2, daily=.005), "test")
    monkeypatch.setattr(watch, "get_prices", prices)
    monkeypatch.setattr(watch, "get_calendar", lambda s: {"results": dt.date(2026, 12, 28), "estimate": True, "ex_dividend": dt.date(2026, 6, 1)} if s == "DUE.NS" else {})
    out = watch.watch(["QUIET.NS", "DUE.NS", "BAD.NS", "BUSY.NS"], today=dt.date(2026, 12, 22))
    order = [r["symbol"] for r in out["stocks"]]
    assert order[0] == "BUSY.NS" and order.index("DUE.NS") < order.index("QUIET.NS")
    due = next(r for r in out["stocks"] if r["symbol"] == "DUE.NS")
    assert "expected around 28 Dec" in " ".join(e["text"] for e in due["events"]) and "ex-dividend" not in str(due["events"])
    assert out["failed"] == ["BAD.NS: nothing there"]
    with pytest.raises(data.DataError):
        watch.watch(["BAD.NS"])
