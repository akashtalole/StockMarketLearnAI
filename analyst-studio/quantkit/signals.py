"""A transparent composite score: every point comes with its reason."""
from __future__ import annotations

import math

import pandas as pd

from . import indicators as ind
from . import patterns

WEIGHTS = {"Trend": 0.40, "Momentum": 0.30, "Volume": 0.15, "Structure": 0.15}


def composite(df: pd.DataFrame) -> dict:
    """Score from -100 to 100. Each check votes -1, 0 or 1; groups are averaged, then weighted."""
    c = df["Close"]
    last = lambda s: float(s.iloc[-1])  # noqa: E731
    price = last(c)
    checks: list[dict] = []

    def add(group, name, value, vote, reading):
        if not math.isfinite(value):
            return  # not enough history for this check: leave it out instead of guessing
        checks.append({"group": group, "name": name, "vote": int(vote), "reading": reading})

    def sign(x):
        return (x > 0) - (x < 0)

    ma50, ma200 = last(ind.sma(c, 50)), last(ind.sma(c, 200))
    add("Trend", "Price vs 50-day average", ma50, sign(price - ma50), f"{price / ma50 - 1:+.1%}")
    add("Trend", "Price vs 200-day average", ma200, sign(price - ma200), f"{price / ma200 - 1:+.1%}")
    add("Trend", "50-day vs 200-day average", ma50 - ma200, sign(ma50 - ma200), "Above" if ma50 > ma200 else "Below")
    st = ind.supertrend(df)
    add("Trend", "Supertrend (10, 3)", last(st["line"]), last(st["side"]), "Rising" if last(st["side"]) > 0 else "Falling")
    a = ind.adx(df)
    strength, lead = last(a["adx"]), last(a["plus_di"]) - last(a["minus_di"])
    add("Trend", "ADX direction (14)", strength + lead, sign(lead) if strength >= 20 else 0, f"ADX {strength:.0f}" + ("" if strength >= 20 else ", no clear trend"))
    cloud = ind.ichimoku(df)
    top, bottom = max(last(cloud["span_a"]), last(cloud["span_b"])), min(last(cloud["span_a"]), last(cloud["span_b"]))
    add("Trend", "Ichimoku cloud", last(cloud["span_a"]) + last(cloud["span_b"]), (price > top) - (price < bottom), "Above" if price > top else "Below" if price < bottom else "Inside")

    r = last(ind.rsi(c))
    add("Momentum", "RSI (14)", r, (r > 55) - (r < 45), f"{r:.0f}" + (", overbought" if r > 70 else ", oversold" if r < 30 else ""))
    m = ind.macd(c)
    add("Momentum", "MACD histogram", last(m["hist"]), sign(last(m["hist"])), f"{last(m['hist']):+.2f}")
    k = ind.stochastic(df)
    add("Momentum", "Stochastic %K vs %D", last(k["d"]), sign(last(k["k"]) - last(k["d"])), f"{last(k['k']):.0f} / {last(k['d']):.0f}")
    if len(c) > 252:
        mom = float(c.iloc[-22] / c.iloc[-253] - 1)
        add("Momentum", "12-month return, skipping the last month", mom, sign(mom), f"{mom:+.1%}")

    if df["Volume"].tail(60).sum() > 0:  # indices and currencies have no volume
        flow = last(ind.cmf(df))
        add("Volume", "Chaikin money flow (20)", flow, (flow > 0.05) - (flow < -0.05), f"{flow:+.2f}")
        o = ind.obv(df)
        slope = last(o) - last(ind.ema(o, 21))
        add("Volume", "OBV vs its 21-day average", slope, sign(slope), "Above" if slope > 0 else "Below")
        money = last(ind.mfi(df))
        add("Volume", "Money flow index (14)", money, (money > 55) - (money < 45), f"{money:.0f}")

    text, vote = patterns.structure(patterns.swings(df))
    add("Structure", "Swing structure", 0.0, vote, text)
    text, vote = patterns.divergence(df, ind.rsi(c))
    add("Structure", "RSI divergence", 0.0, vote, text)

    groups = {}
    for name in WEIGHTS:
        votes = [x["vote"] for x in checks if x["group"] == name]
        if votes:
            groups[name] = 100 * sum(votes) / len(votes)
    total = sum(WEIGHTS[g] * v for g, v in groups.items()) / sum(WEIGHTS[g] for g in groups)
    label = ("Strongly bullish" if total >= 60 else "Bullish" if total >= 20 else
             "Strongly bearish" if total <= -60 else "Bearish" if total <= -20 else "Neutral")
    return {"score": total, "label": label, "groups": groups, "checks": checks}
