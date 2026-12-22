"""Backtesting that tries hard not to flatter the strategy.

A signal seen at a day's close is traded at the NEXT day's open, costs are paid on
every change of position, and results come with tests for luck and overfitting.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew

from . import indicators as ind

YEAR = 252


def _hold(enter: pd.Series, leave: pd.Series) -> pd.Series:
    """1 from an entry signal until an exit signal, else 0. An exit wins a tie."""
    state = pd.Series(np.nan, index=enter.index)
    state[enter.fillna(False).astype(bool)] = 1.0
    state[leave.fillna(False).astype(bool)] = 0.0
    return state.ffill().fillna(0.0)


def _ma_cross(df, fast, slow):
    return (ind.sma(df["Close"], fast) > ind.sma(df["Close"], slow)).astype(float)


def _breakout(df, entry, leave):
    return _hold(df["Close"] > ind.donchian(df, entry)["upper"], df["Close"] < ind.donchian(df, leave)["lower"])


def _rsi_dip(df, n, level):
    r = ind.rsi(df["Close"], n)
    return _hold((r < level) & (df["Close"] > ind.sma(df["Close"], 200)), r > 55)


def _supertrend(df, n, k):
    return (ind.supertrend(df, n, k)["side"] > 0).astype(float)


def _bollinger(df, n, k):
    b = ind.bollinger(df["Close"], n, k)
    return _hold(df["Close"] < b["lower"], df["Close"] > b["mid"])


def _momentum(df, lookback, trend):
    c = df["Close"]
    return ((c > c.shift(lookback)) & (c > ind.sma(c, trend))).astype(float)


@dataclass(frozen=True)
class Strategy:
    rule: Callable
    labels: tuple[str, str]
    defaults: tuple[float, float]
    grid: tuple[tuple, tuple]
    limits: tuple[tuple[float, float], tuple[float, float]]
    about: str
    valid: Callable = lambda a, b: True


STRATEGIES = {
    "Moving average crossover": Strategy(_ma_cross, ("Fast average", "Slow average"), (20, 100), ((10, 20, 30, 50), (50, 100, 150, 200)), ((2, 150), (5, 300)),
        "Hold while the fast average is above the slow one.", lambda a, b: a < b),
    "Donchian breakout": Strategy(_breakout, ("Entry high (days)", "Exit low (days)"), (50, 20), ((20, 40, 55, 80), (10, 20, 30, 40)), ((5, 250), (2, 200)),
        "Buy a new high, sell a new low. The classic trend-following rule."),
    "RSI pullback in an uptrend": Strategy(_rsi_dip, ("RSI length", "Buy below"), (5, 30), ((2, 3, 5, 14), (15, 20, 30, 40)), ((2, 50), (5, 50)),
        "Buy an oversold dip while price is above its 200-day average, sell when RSI passes 55."),
    "Supertrend": Strategy(_supertrend, ("ATR length", "ATR multiple"), (10, 3), ((7, 10, 14, 21), (2, 3, 4, 5)), ((3, 60), (1, 10)),
        "Hold while the Supertrend is rising."),
    "Bollinger reversion": Strategy(_bollinger, ("Length", "Band width (SD)"), (20, 2), ((10, 20, 30, 50), (1.5, 2, 2.5, 3)), ((5, 200), (0.5, 4)),
        "Buy below the lower band, sell at the middle band."),
    "Time-series momentum": Strategy(_momentum, ("Lookback (days)", "Trend filter (days)"), (126, 200), ((63, 126, 189, 252), (50, 100, 150, 200)), ((10, 300), (5, 300)),
        "Hold while price is above its level a set time ago and above its long average."),
}


def simulate(df: pd.DataFrame, signal: pd.Series, cost_bps: float = 15) -> pd.DataFrame:
    """Daily returns from trading yesterday's closing signal at today's open."""
    held = signal.shift().fillna(0.0)          # position from today's open
    before = held.shift().fillna(0.0)          # position carried overnight into today
    overnight = (df["Open"] / df["Close"].shift() - 1).fillna(0.0)
    intraday = df["Close"] / df["Open"] - 1
    cost = (held - before).abs() * cost_bps / 1e4
    net = (1 + before * overnight) * (1 - cost) * (1 + held * intraday) - 1
    return pd.DataFrame({"ret": net, "position": held})


def trades(df: pd.DataFrame, run: pd.DataFrame, cost_bps: float = 15) -> pd.DataFrame:
    """Completed and open long trades, entered and left at the open."""
    pos, change = run["position"], run["position"].diff().fillna(run["position"])
    starts, ends = df.index[change > 0], df.index[change < 0]
    rows, keep = [], (1 - cost_bps / 1e4)
    for i, start in enumerate(starts):
        closed = i < len(ends)
        end = ends[i] if closed else df.index[-1]
        leave = df["Open"][end] * keep if closed else df["Close"][end]
        rows.append({"entry": start, "exit": end, "open": not closed, "days": int(pos[start:end].sum()),
                     "ret": float(leave / df["Open"][start] * keep - 1)})
    return pd.DataFrame(rows, columns=["entry", "exit", "open", "days", "ret"])


def drawdown(ret: pd.Series) -> pd.Series:
    equity = (1 + ret).cumprod()
    return equity / np.maximum(equity.cummax(), 1.0) - 1


def metrics(ret: pd.Series) -> dict[str, float]:
    years, growth = len(ret) / YEAR, float((1 + ret).prod())
    sd, downside = ret.std(), np.sqrt((ret.clip(upper=0) ** 2).mean())
    cagr = growth ** (1 / years) - 1 if growth > 0 else -1.0
    worst = float(drawdown(ret).min())
    return {"total": growth - 1, "cagr": cagr, "vol": float(sd * np.sqrt(YEAR)),
            "sharpe": float(ret.mean() / sd * np.sqrt(YEAR)) if sd > 0 else 0.0,
            "sortino": float(ret.mean() / downside * np.sqrt(YEAR)) if downside > 0 else 0.0,
            "max_dd": worst, "calmar": cagr / -worst if worst < 0 else 0.0}


def probabilistic_sharpe(ret: pd.Series, target: float = 0.0) -> float:
    """Chance that the true daily Sharpe beats `target`, allowing for skew and fat tails."""
    sd = ret.std()
    if not sd > 0:
        return float("nan")
    s = ret.mean() / sd
    spread = 1 - skew(ret) * s + (kurtosis(ret, fisher=False) - 1) / 4 * s**2
    return float(norm.cdf((s - target) * np.sqrt(len(ret) - 1) / np.sqrt(max(spread, 1e-12))))


def grid_search(df: pd.DataFrame, name: str, cost_bps: float = 15) -> dict:
    """Every parameter pair, plus the deflated Sharpe of the best one.

    Trying many settings makes the best one look good by luck. The deflated Sharpe
    (Bailey and Lopez de Prado) raises the bar to what luck alone would reach.
    """
    s = STRATEGIES[name]
    runs = {(a, b): simulate(df, s.rule(df, a, b), cost_bps)["ret"] for a, b in itertools.product(*s.grid) if s.valid(a, b)}
    daily = {k: (r.mean() / r.std() if r.std() > 0 else 0.0) for k, r in runs.items()}
    best, count = max(daily, key=daily.get), len(daily)
    euler = 0.5772156649
    luck = np.std(list(daily.values()), ddof=1) * ((1 - euler) * norm.ppf(1 - 1 / count) + euler * norm.ppf(1 - 1 / (count * np.e)))
    table = pd.DataFrame(index=s.grid[0], columns=s.grid[1], dtype=float)
    for (a, b), v in daily.items():
        table.loc[a, b] = v * np.sqrt(YEAR)
    return {"table": table, "best": best, "runs": runs, "trials": count, "deflated": probabilistic_sharpe(runs[best], luck),
            "luck": float(luck * np.sqrt(YEAR))}


def walk_forward(runs: dict, train: int = 504, test: int = 126) -> dict | None:
    """Repeatedly pick the best settings on past data only, then trade the next stretch."""
    frame = pd.DataFrame(runs)
    if len(frame) < train + test:
        return None
    pieces, picks = [], []
    for start in range(train, len(frame), test):
        past, ahead = frame.iloc[start - train:start], frame.iloc[start:start + test]
        score = (past.mean() / past.std().where(past.std() > 0)).fillna(-np.inf)
        pick = score.idxmax()
        pieces.append(ahead[pick].rename("ret"))
        picks.append({"from": ahead.index[0], "to": ahead.index[-1], "params": pick,
                      "train_sharpe": float(score.max() * np.sqrt(YEAR)), "test_sharpe": metrics(ahead[pick])["sharpe"]})
    return {"ret": pd.concat(pieces), "picks": picks}


def bootstrap(ret: pd.Series, paths: int = 1000, block: int = 20, seed: int = 7) -> dict:
    """Resample blocks of days to see how much the result depended on their order and luck."""
    r, n = ret.to_numpy(), len(ret)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, (paths, n // block + 1))
    index = ((starts[:, :, None] + np.arange(block)) % n).reshape(paths, -1)[:, :n]
    equity = np.cumprod(1 + r[index], axis=1)
    cagr = np.maximum(equity[:, -1], 1e-9) ** (YEAR / n) - 1
    worst = (equity / np.maximum(np.maximum.accumulate(equity, axis=1), 1) - 1).min(axis=1)
    return {"cagr": cagr, "max_dd": worst, "loss_chance": float((cagr < 0).mean()),
            "bands": np.percentile(equity, [5, 25, 50, 75, 95], axis=0)}
