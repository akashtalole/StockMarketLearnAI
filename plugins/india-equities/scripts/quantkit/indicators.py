# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.
"""Technical indicators. Each takes the OHLCV frame (or a series) and uses past data only."""
from __future__ import annotations

import numpy as np
import pandas as pd


def sma(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(n).mean()


def ema(x: pd.Series, n: int) -> pd.Series:
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def wilder(x: pd.Series, n: int) -> pd.Series:
    """Wilder's smoothing, seeded with the simple average of the first n values."""
    x = x.dropna()
    if len(x) < n:
        return pd.Series(np.nan, index=x.index)
    seeded = x.iloc[n - 1:].copy()
    seeded.iloc[0] = x.iloc[:n].mean()
    return seeded.ewm(alpha=1 / n, adjust=False).mean().reindex(x.index)


def true_range(df: pd.DataFrame) -> pd.Series:
    prev = df["Close"].shift()
    tr = pd.concat([df["High"] - df["Low"], (df["High"] - prev).abs(), (df["Low"] - prev).abs()], axis=1).max(axis=1)
    tr.iloc[0] = np.nan  # no previous close on the first bar
    return tr


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    return wilder(true_range(df), n).reindex(df.index)


def rsi(x: pd.Series, n: int = 14) -> pd.Series:
    change = x.diff().dropna()
    up, down = wilder(change.clip(lower=0), n), wilder(-change.clip(upper=0), n)
    total = up + down
    return (100 * up / total.where(total > 0)).fillna(50).where(total.notna()).reindex(x.index)


def macd(x: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    line = ema(x, fast) - ema(x, slow)
    sig = line.ewm(span=signal, adjust=False, min_periods=signal).mean()
    return pd.DataFrame({"macd": line, "signal": sig, "hist": line - sig})


def bollinger(x: pd.Series, n: int = 20, k: float = 2) -> pd.DataFrame:
    mid, sd = sma(x, n), x.rolling(n).std(ddof=0)
    width = 2 * k * sd
    return pd.DataFrame({"mid": mid, "upper": mid + k * sd, "lower": mid - k * sd, "width": width / mid,
                         "pct_b": (x - mid + k * sd) / width.where(width > 0)})


def keltner(df: pd.DataFrame, n: int = 20, k: float = 1.5) -> pd.DataFrame:
    mid, rng = ema(df["Close"], n), atr(df, n)
    return pd.DataFrame({"mid": mid, "upper": mid + k * rng, "lower": mid - k * rng})


def squeeze(df: pd.DataFrame) -> pd.Series:
    """True while the Bollinger Bands sit inside the Keltner Channel: volatility is compressed."""
    b, c = bollinger(df["Close"]), keltner(df)
    return (b["upper"] < c["upper"]) & (b["lower"] > c["lower"])


def donchian(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    """Highest high and lowest low of the previous n bars, not counting today."""
    return pd.DataFrame({"upper": df["High"].rolling(n).max().shift(), "lower": df["Low"].rolling(n).min().shift()})


def adx(df: pd.DataFrame, n: int = 14) -> pd.DataFrame:
    up, down = df["High"].diff(), -df["Low"].diff()
    plus = up.where((up > down) & (up > 0), 0.0).iloc[1:]
    minus = down.where((down > up) & (down > 0), 0.0).iloc[1:]
    rng = wilder(true_range(df), n)
    pdi, mdi = 100 * wilder(plus, n) / rng, 100 * wilder(minus, n) / rng
    total = pdi + mdi
    dx = 100 * (pdi - mdi).abs() / total.where(total > 0)
    return pd.DataFrame({"adx": wilder(dx, n), "plus_di": pdi, "minus_di": mdi}).reindex(df.index)


def supertrend(df: pd.DataFrame, n: int = 10, k: float = 3) -> pd.DataFrame:
    mid, rng = (df["High"] + df["Low"]) / 2, atr(df, n)
    upper, lower = (mid + k * rng).to_numpy().copy(), (mid - k * rng).to_numpy().copy()
    close = df["Close"].to_numpy()
    line, side = np.full(len(df), np.nan), np.zeros(len(df))
    start = int(np.argmax(~np.isnan(upper))) if (~np.isnan(upper)).any() else len(df)
    for i in range(start, len(df)):
        if i == start:
            side[i] = 1 if close[i] >= mid.iloc[i] else -1
        else:
            # Bands only tighten while price stays on the same side of them.
            if not (upper[i] < upper[i - 1] or close[i - 1] > upper[i - 1]):
                upper[i] = upper[i - 1]
            if not (lower[i] > lower[i - 1] or close[i - 1] < lower[i - 1]):
                lower[i] = lower[i - 1]
            if side[i - 1] > 0:
                side[i] = -1 if close[i] < lower[i] else 1
            else:
                side[i] = 1 if close[i] > upper[i] else -1
        line[i] = lower[i] if side[i] > 0 else upper[i]
    return pd.DataFrame({"line": line, "side": side}, index=df.index)


def ichimoku(df: pd.DataFrame) -> pd.DataFrame:
    """Cloud values as they stand over each date, that is, computed 26 bars earlier."""
    def mid(n):
        return (df["High"].rolling(n).max() + df["Low"].rolling(n).min()) / 2
    tenkan, kijun = mid(9), mid(26)
    return pd.DataFrame({"tenkan": tenkan, "kijun": kijun, "span_a": ((tenkan + kijun) / 2).shift(26), "span_b": mid(52).shift(26)})


def stochastic(df: pd.DataFrame, n: int = 14, d: int = 3) -> pd.DataFrame:
    low, high = df["Low"].rolling(n).min(), df["High"].rolling(n).max()
    k = (100 * (df["Close"] - low) / (high - low).where(high > low)).rolling(d).mean()
    return pd.DataFrame({"k": k, "d": k.rolling(d).mean()})


def obv(df: pd.DataFrame) -> pd.Series:
    return (np.sign(df["Close"].diff()).fillna(0) * df["Volume"]).cumsum()


def mfi(df: pd.DataFrame, n: int = 14) -> pd.Series:
    typical = df[["High", "Low", "Close"]].mean(axis=1)
    flow, up = typical * df["Volume"], typical.diff()
    pos, neg = flow.where(up > 0, 0.0).rolling(n).sum(), flow.where(up < 0, 0.0).rolling(n).sum()
    return 100 * pos / (pos + neg).where(pos + neg > 0)


def cmf(df: pd.DataFrame, n: int = 20) -> pd.Series:
    """Chaikin money flow: volume weighted by where each bar closed in its range."""
    span = df["High"] - df["Low"]
    mult = ((2 * df["Close"] - df["High"] - df["Low"]) / span.where(span > 0)).fillna(0)
    volume = df["Volume"].rolling(n).sum()
    return (mult * df["Volume"]).rolling(n).sum() / volume.where(volume > 0)


def anchored_vwap(df: pd.DataFrame, start) -> pd.Series:
    part = df.loc[start:]
    typical, volume = part[["High", "Low", "Close"]].mean(axis=1), part["Volume"].cumsum()
    return (typical * part["Volume"]).cumsum() / volume.where(volume > 0)


def volume_profile(df: pd.DataFrame, bins: int = 40, value_area: float = 0.7) -> dict:
    """Volume by price. Each day's volume is spread evenly over that day's range."""
    edges = np.linspace(df["Low"].min(), df["High"].max(), bins + 1)
    low, high, volume = (df[c].to_numpy()[:, None] for c in ("Low", "High", "Volume"))
    overlap = np.clip(np.minimum(high, edges[1:]) - np.maximum(low, edges[:-1]), 0, None)
    span = overlap.sum(axis=1, keepdims=True)
    flat = span[:, 0] == 0
    if flat.any():
        overlap[flat, np.clip(np.searchsorted(edges, low[flat, 0], "right") - 1, 0, bins - 1)] = 1
        span = overlap.sum(axis=1, keepdims=True)
    total = (overlap / span * volume).sum(axis=0)
    poc = lo = hi = int(total.argmax())
    # Grow the value area outwards from the busiest price, taking the heavier side.
    while total[lo:hi + 1].sum() < value_area * total.sum():
        below, above = total[lo - 1] if lo else -1, total[hi + 1] if hi < bins - 1 else -1
        if above >= below:
            hi += 1
        else:
            lo -= 1
    mids = (edges[:-1] + edges[1:]) / 2
    return {"price": mids, "volume": total, "poc": float(mids[poc]), "val": float(edges[lo]), "vah": float(edges[hi + 1])}


def pivots_cpr(df: pd.DataFrame) -> dict[str, float]:
    """Classic pivots and the central pivot range for the next session."""
    h, l, c = (float(df[k].iloc[-1]) for k in ("High", "Low", "Close"))
    p, bc = (h + l + c) / 3, (h + l) / 2
    tc = 2 * p - bc
    return {"R2": p + h - l, "R1": 2 * p - l, "CPR top": max(tc, bc), "Pivot": p, "CPR bottom": min(tc, bc), "S1": 2 * p - h, "S2": p - (h - l)}


def hurst(x: pd.Series, max_lag: int = 40) -> float:
    """Scaling of price differences: about 0.5 random walk, above trending, below mean-reverting."""
    logs = np.log(x.to_numpy())
    lags = np.arange(2, min(max_lag, len(logs) // 4))
    spread = np.array([np.std(logs[k:] - logs[:-k]) for k in lags])
    return float(np.polyfit(np.log(lags), np.log(np.maximum(spread, 1e-12)), 1)[0])
