"""Pairs statistics, portfolio optimisation and tail risk."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import kurtosis, norm, skew
from sklearn.covariance import LedoitWolf
from statsmodels.regression.linear_model import OLS
from statsmodels.tools import add_constant
from statsmodels.tsa.stattools import coint

from .data import DataError

YEAR = 252


def pair(closes: pd.DataFrame) -> dict:
    """Regress each stock on the other, keep the tighter fit, and test the residual."""
    if closes.shape[1] != 2:
        raise DataError("Pair analysis needs exactly two symbols.")
    fits = []
    for y, x in (closes.columns, closes.columns[::-1]):
        fit = OLS(closes[y], add_constant(closes[x])).fit()
        fits.append((fit.bse["const"] / np.sqrt(fit.scale), y, x, fit))  # error ratio: lower means a better defined line
    ratio, y, x, fit = min(fits, key=lambda f: f[0])
    resid = fit.resid
    # Engle-Granger, not a plain ADF: the residual was fitted, so critical values are stricter.
    stat, p_value, critical = coint(closes[y], closes[x])
    slope = float(np.polyfit(resid.shift().dropna(), resid.diff().dropna(), 1)[0])
    z = resid / np.sqrt(fit.scale)
    return {"y": y, "x": x, "beta": float(fit.params[x]), "intercept": float(fit.params["const"]), "r2": float(fit.rsquared), "error_ratio": float(ratio),
            "corr": float(closes.pct_change().corr().iloc[0, 1]), "p_value": float(p_value), "stat": float(stat), "critical": float(critical[1]),
            "half_life": float(-np.log(2) / np.log1p(slope)) if -1 < slope < 0 else float("nan"), "z": z, "now": float(z.iloc[-1])}


def covariance(returns: pd.DataFrame) -> pd.DataFrame:
    """Ledoit-Wolf shrinkage: steadier than the sample covariance, which optimisers exploit."""
    return pd.DataFrame(LedoitWolf().fit(returns.to_numpy()).covariance_ * YEAR, index=returns.columns, columns=returns.columns)


def _solve(cost, n, cap, extra=()):
    best = minimize(cost, np.full(n, 1 / n), method="SLSQP", bounds=[(0, cap)] * n,
                    constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}, *extra], options={"maxiter": 500, "ftol": 1e-12})
    if not best.success:
        raise DataError("The optimiser didn't converge for these stocks. Try a longer period or a higher weight cap.")
    w = np.clip(best.x, 0, None)
    return w / w.sum()


def optimise(closes: pd.DataFrame, risk_free: float = 0.065, cap: float = 0.4) -> dict:
    returns = closes.pct_change().dropna()
    n = returns.shape[1]
    cap = max(cap, 1 / n + 1e-6)
    cov, mean = covariance(returns), returns.mean() * YEAR
    # Past averages are poor forecasts, so pull each one halfway to the group average.
    mu = 0.5 * mean + 0.5 * mean.mean()
    S, m = cov.to_numpy(), mu.to_numpy()
    def vol(w): return np.sqrt(w @ S @ w)
    def parity(w):
        part = w * (S @ w) / (w @ S @ w)
        return 1e3 * ((part - 1 / n) ** 2).sum()
    weights = {
        "Equal weight": np.full(n, 1 / n),
        "Minimum risk": _solve(lambda w: 100 * w @ S @ w, n, cap),
        "Risk parity": _solve(parity, n, 1.0),
        "Highest Sharpe": _solve(lambda w: -(w @ m - risk_free) / vol(w), n, cap),
    }
    rows = {}
    for name, w in weights.items():
        rows[name] = {"weights": dict(zip(returns.columns, map(float, w))), "ret": float(w @ m), "vol": float(vol(w)),
                      "sharpe": float((w @ m - risk_free) / vol(w)), "risk": dict(zip(returns.columns, map(float, w * (S @ w) / (w @ S @ w)))),
                      "diversification": float(w @ np.sqrt(np.diag(S)) / vol(w))}
    low = rows["Minimum risk"]["ret"]
    order = np.sort(m)[::-1]
    fill = np.minimum(cap, np.clip(1 - cap * np.arange(n), 0, None))
    top, frontier = float(order @ fill), []
    for target in np.linspace(low, top, 20)[:-1]:
        try:
            w = _solve(lambda w: 100 * w @ S @ w, n, cap, ({"type": "eq", "fun": lambda w, t=target: w @ m - t},))
            frontier.append((float(vol(w)), float(w @ m)))
        except DataError:
            continue
    return {"returns": returns, "mu": mu, "cov": cov, "corr": returns.corr(), "portfolios": rows, "frontier": frontier}


def tail_risk(ret: pd.Series, level: float = 0.95) -> dict:
    """One-day value at risk and expected shortfall, as positive loss fractions."""
    cut = ret.quantile(1 - level)
    z, s, k = norm.ppf(1 - level), skew(ret), kurtosis(ret)
    adjusted = z + (z**2 - 1) * s / 6 + (z**3 - 3 * z) * k / 24 - (2 * z**3 - 5 * z) * s**2 / 36
    return {"historical": float(-cut), "normal": float(-(ret.mean() + z * ret.std())), "cornish_fisher": float(-(ret.mean() + adjusted * ret.std())),
            "shortfall": float(-ret[ret <= cut].mean()), "worst": float(-ret.min())}
