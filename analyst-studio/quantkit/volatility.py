"""Volatility estimators, a GARCH(1,1) forecast and the volatility cone. All annualised."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.signal import lfilter

YEAR = 252


def estimators(df: pd.DataFrame, n: int = 21) -> pd.DataFrame:
    o, h, l, c = (np.log(df[k]) for k in ("Open", "High", "Low", "Close"))
    prev = c.shift()
    parkinson = ((h - l) ** 2).rolling(n).mean() / (4 * np.log(2))
    garman = (0.5 * (h - l) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2).rolling(n).mean()
    rogers = ((h - c) * (h - o) + (l - c) * (l - o)).rolling(n).mean()
    k = 0.34 / (1.34 + (n + 1) / (n - 1))
    yang = (o - prev).rolling(n).var() + k * (c - o).rolling(n).var() + (1 - k) * rogers
    table = {"Close to close": (c - prev).rolling(n).var(), "Parkinson": parkinson, "Garman-Klass": garman,
             "Rogers-Satchell": rogers, "Yang-Zhang": yang}
    return np.sqrt(pd.DataFrame(table).clip(lower=0) * YEAR)


def garch(close: pd.Series, horizon: int = 21) -> dict:
    """GARCH(1,1) by maximum likelihood with variance targeting."""
    r = 100 * np.log(close).diff().dropna().to_numpy()
    r = r - r.mean()
    sq, long_run = r**2, float((r**2).mean())

    def variances(alpha, beta):
        # h[t] = (1-a-b)*long_run + a*r[t-1]^2 + b*h[t-1], starting at the long-run level
        drive = (1 - alpha - beta) * long_run + alpha * np.r_[long_run, sq[:-1]]
        drive[0] = long_run
        return lfilter([1.0], [1.0, -beta], drive)

    def cost(p):
        alpha, beta = p
        if alpha < 0 or beta < 0 or alpha + beta >= 0.9995:
            return 1e10
        h = variances(alpha, beta)
        return float(0.5 * np.sum(np.log(h) + sq / h))

    best = min((minimize(cost, start, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-6})
                for start in ((0.05, 0.90), (0.10, 0.80), (0.15, 0.60))), key=lambda m: m.fun)
    alpha, beta = map(float, best.x)
    persistence = alpha + beta
    h = variances(alpha, beta)
    tomorrow = (1 - persistence) * long_run + alpha * sq[-1] + beta * h[-1]
    path = long_run + persistence ** np.arange(horizon) * (tomorrow - long_run)
    scale = lambda v: float(np.sqrt(v * YEAR) / 100)  # noqa: E731
    return {"alpha": alpha, "beta": beta, "persistence": persistence, "next": scale(tomorrow), "average": scale(path.mean()),
            "long_run": scale(long_run), "half_life": float(np.log(0.5) / np.log(persistence)) if 0 < persistence < 1 else np.nan,
            "path": np.sqrt(path * YEAR) / 100}


def cone(close: pd.Series, windows=(5, 10, 21, 42, 63, 126)) -> pd.DataFrame:
    """Where realised volatility over each window stands against its own history."""
    r, rows = np.log(close).diff(), []
    for n in windows:
        v = (r.rolling(n).std() * np.sqrt(YEAR)).dropna()
        if len(v) < n:
            continue
        rows.append({"window": n, "min": v.min(), "p25": v.quantile(.25), "median": v.median(), "p75": v.quantile(.75),
                     "max": v.max(), "now": v.iloc[-1], "rank": float((v <= v.iloc[-1]).mean())})
    return pd.DataFrame(rows)
