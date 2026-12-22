"""Candlestick patterns, swing structure, support and resistance, and divergences."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import indicators as ind

# Pattern -> direction it traditionally points to.
DIRECTION = {
    "Hammer": 1, "Bullish engulfing": 1, "Piercing line": 1, "Morning star": 1, "Three white soldiers": 1, "Bullish harami": 1,
    "Shooting star": -1, "Bearish engulfing": -1, "Dark cloud cover": -1, "Evening star": -1, "Three black crows": -1, "Bearish harami": -1,
}


def candlesticks(df: pd.DataFrame) -> pd.DataFrame:
    """One boolean column per pattern. Reversal patterns require a prior trend to reverse."""
    o, h, l, c = (df[k] for k in ("Open", "High", "Low", "Close"))
    body, span = (c - o).abs(), (h - l).where(h > l)
    upper, lower = h - np.maximum(o, c), np.minimum(o, c) - l
    avg = body.rolling(14).mean().shift()
    big, small = body > 1.1 * avg, body < 0.5 * avg
    up, down = c > o, c < o
    # Trend going into the pattern: the close before it against 10 bars earlier.
    def falling(k): return c.shift(k) < c.shift(k + 10)
    def rising(k): return c.shift(k) > c.shift(k + 10)
    o1, c1, o2, c2 = o.shift(), c.shift(), o.shift(2), c.shift(2)
    mid1, mid2 = (o1 + c1) / 2, (o2 + c2) / 2
    was = lambda s, k=1: s.shift(k, fill_value=False)  # noqa: E731
    small_body = (body > 0.05 * span) & (body < 0.35 * span)
    inside = (np.maximum(o, c) < np.maximum(o1, c1)) & (np.minimum(o, c) > np.minimum(o1, c1))
    out = {
        "Hammer": small_body & (lower >= 2 * body) & (upper <= 0.15 * span) & falling(1),
        "Bullish engulfing": was(down) & up & (o <= c1) & (c >= o1) & (body > body.shift()) & falling(1),
        "Piercing line": was(down & big) & up & (o < c1) & (c > mid1) & (c < o1) & falling(1),
        "Morning star": was(down & big, 2) & was(small) & up & (c > mid2) & (np.maximum(o1, c1) < mid2) & falling(2),
        "Three white soldiers": up & was(up) & was(up, 2) & (c > c1) & (c1 > c2) & big & was(big) & (upper < 0.3 * span) & falling(3),
        "Bullish harami": was(down & big) & small & inside & falling(1),
        "Shooting star": small_body & (upper >= 2 * body) & (lower <= 0.15 * span) & rising(1),
        "Bearish engulfing": was(up) & down & (o >= c1) & (c <= o1) & (body > body.shift()) & rising(1),
        "Dark cloud cover": was(up & big) & down & (o > c1) & (c < mid1) & (c > o1) & rising(1),
        "Evening star": was(up & big, 2) & was(small) & down & (c < mid2) & (np.minimum(o1, c1) > mid2) & rising(2),
        "Three black crows": down & was(down) & was(down, 2) & (c < c1) & (c1 < c2) & big & was(big) & (lower < 0.3 * span) & rising(3),
        "Bearish harami": was(up & big) & small & inside & rising(1),
    }
    return pd.DataFrame(out).fillna(False).astype(bool)


def pattern_study(df: pd.DataFrame, horizon: int = 5) -> list[dict]:
    """How this stock moved after each pattern, against its own average move.

    Entry is the next open, exit the close `horizon` bars after the signal.
    """
    found = candlesticks(df)
    forward = df["Close"].shift(-horizon) / df["Open"].shift(-1) - 1
    base = forward.mean()
    rows = []
    for name, side in DIRECTION.items():
        hits = found.index[found[name]]
        moves = forward[hits].dropna()
        if not len(hits):
            continue
        rows.append({
            "pattern": name, "side": side, "count": int(len(hits)), "last": hits[-1],
            "mean": float(moves.mean()) if len(moves) else np.nan,
            "edge": float(side * (moves.mean() - base)) if len(moves) else np.nan,
            "hit": float((side * moves > 0).mean()) if len(moves) else np.nan,
            "enough": len(moves) >= 20,
        })
    return sorted(rows, key=lambda r: r["last"], reverse=True)


def swings(df: pd.DataFrame, wing: int = 5) -> pd.DataFrame:
    """Swing highs and lows: the extreme of `wing` bars on each side.

    A swing is only known `wing` bars after it happens.
    """
    h, l, size = df["High"], df["Low"], 2 * wing + 1
    high = h[(h == h.rolling(size, center=True).max())]
    low = l[(l == l.rolling(size, center=True).min())]
    out = pd.concat([pd.DataFrame({"price": high, "kind": 1}), pd.DataFrame({"price": low, "kind": -1})]).sort_index(kind="stable")
    # Within a run of same-kind swings keep the most extreme one, so they alternate.
    keep: list[tuple] = []
    for when, price, kind in out.itertuples():
        if keep and keep[-1][2] == kind:
            if (price - keep[-1][1]) * kind > 0:
                keep[-1] = (when, price, kind)
        else:
            keep.append((when, price, kind))
    return pd.DataFrame(keep, columns=["date", "price", "kind"])


def structure(sw: pd.DataFrame) -> tuple[str, int]:
    highs, lows = sw[sw.kind == 1].price.tolist()[-2:], sw[sw.kind == -1].price.tolist()[-2:]
    if len(highs) < 2 or len(lows) < 2:
        return "Not enough swings to read", 0
    if highs[1] > highs[0] and lows[1] > lows[0]:
        return "Uptrend: higher highs and higher lows", 1
    if highs[1] < highs[0] and lows[1] < lows[0]:
        return "Downtrend: lower highs and lower lows", -1
    return "Mixed: highs and lows disagree", 0


def levels(df: pd.DataFrame, wing: int = 5, most: int = 6) -> list[dict]:
    """Support and resistance zones: swing prices that cluster within half an ATR."""
    sw = swings(df, wing)
    if sw.empty:
        return []
    gap = 0.5 * float(ind.atr(df).iloc[-1])
    price, groups = float(df["Close"].iloc[-1]), []
    for value in np.sort(sw["price"].to_numpy()):
        if groups and value - np.mean(groups[-1]) <= gap:
            groups[-1].append(value)
        else:
            groups.append([value])
    zones = [{"price": float(np.mean(g)), "touches": len(g)} for g in groups if len(g) >= 2]
    zones.sort(key=lambda z: (-z["touches"], abs(z["price"] - price)))
    chosen = sorted(zones[:most], key=lambda z: -z["price"])
    for z in chosen:
        z["role"] = "Resistance" if z["price"] > price else "Support"
        z["distance"] = z["price"] / price - 1
    return chosen


def divergence(df: pd.DataFrame, oscillator: pd.Series, wing: int = 5, recent: int = 40) -> tuple[str, int]:
    """Price and oscillator disagreeing over the last two swings of the same kind."""
    sw = swings(df, wing)
    cutoff = df.index[-min(recent, len(df))]
    for kind, word, side in ((-1, "Bullish", 1), (1, "Bearish", -1)):
        pair = sw[sw.kind == kind].tail(2)
        if len(pair) < 2 or pair.date.iloc[-1] < cutoff:
            continue
        price, osc = pair.price.to_numpy(), oscillator.reindex(pair.date).to_numpy()
        if np.isnan(osc).any():
            continue
        if side * (price[1] - price[0]) < 0 < side * (osc[1] - osc[0]):
            low_high = "lower low" if side > 0 else "higher high"
            return f"{word}: price made a {low_high}, RSI didn't", side
    return "None on the latest swings", 0


def fibonacci(df: pd.DataFrame, lookback: int = 126) -> dict:
    """Retracements of the largest swing in the lookback window."""
    part = df.tail(lookback)
    hi, lo = part["High"].idxmax(), part["Low"].idxmin()
    top, bottom, rising = float(part["High"].max()), float(part["Low"].min()), lo < hi
    span = top - bottom
    ratios = (0.236, 0.382, 0.5, 0.618, 0.786)
    return {"rising": rising, "high": top, "low": bottom,
            "levels": {r: top - r * span if rising else bottom + r * span for r in ratios}}
