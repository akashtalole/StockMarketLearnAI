# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.
"""Intrinsic value: driver-based DCF, reverse DCF, Monte Carlo, residual income and cross-checks."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace

import numpy as np
import pandas as pd
from scipy.optimize import brentq

from .data import DEMO, Company, DataError, get_prices
from .fundamentals import growth_rate

YEARS = 10


@dataclass(frozen=True)
class Assumptions:
    growth: float            # revenue growth in years 1-5, then fading to terminal
    margin: float            # operating margin reached by year 5
    tax: float
    sales_to_capital: float  # extra revenue earned per rupee reinvested
    wacc: float
    terminal: float
    terminal_roic: float     # return on new capital after year 10


def beta(stock: pd.Series, market: pd.Series) -> dict:
    """Weekly regression beta, shrunk a third of the way to 1 (Blume)."""
    weekly = pd.concat([stock, market], axis=1, keys=["s", "m"]).dropna().resample("W-FRI").last().pct_change(fill_method=None).dropna()
    if len(weekly) < 26 or not weekly.m.var() > 0:
        raise DataError("Not enough shared history with the index to measure beta.")
    raw = float(weekly.s.cov(weekly.m) / weekly.m.var())
    return {"raw": raw, "adjusted": 0.67 * raw + 0.33, "r2": float(weekly.s.corr(weekly.m) ** 2), "weeks": len(weekly)}


def company_beta(co: Company, index: str = "^NSEI") -> dict:
    """Beta against the Nifty 50, or against the S&P 500 for US shares. The demo uses 1."""
    if co.symbol == DEMO:
        return {"raw": 1.0, "adjusted": 1.0, "r2": float("nan"), "weeks": 0, "index": "assumed"}
    if co.currency == "USD":
        index = "^GSPC"
    out = beta(get_prices(co.symbol, "5y").frame["Close"], get_prices(index, "5y").frame["Close"])
    return {**out, "index": {"^NSEI": "Nifty 50", "^GSPC": "S&P 500"}[index]}


def new_capital_return(a: "Assumptions") -> float:
    """After-tax return on each extra rupee invested. Below the discount rate, growth destroys value."""
    return a.margin * (1 - a.tax) * a.sales_to_capital


def cost_of_capital(co: Company, beta_value: float, risk_free: float, premium: float) -> dict:
    n = co.statements.iloc[-1]
    ke = risk_free + beta_value * premium
    debt = float(n.total_debt) if np.isfinite(n.total_debt) else 0.0
    average = float(co.statements.total_debt.tail(2).mean()) if debt else 0.0
    implied = float(n.interest) / average if average and np.isfinite(n.interest) else risk_free + 0.02
    kd = float(np.clip(implied, risk_free, risk_free + 0.06))  # reported interest can be netted or capitalised
    tax = tax_rate(co)
    weight = co.market_cap / (co.market_cap + debt)
    return {"ke": ke, "kd": kd, "tax": tax, "equity_weight": weight, "wacc": weight * ke + (1 - weight) * kd * (1 - tax)}


def tax_rate(co: Company) -> float:
    s = co.statements.tail(3)
    pretax = s.pretax.sum()
    return float(np.clip(s.tax.sum() / pretax, 0.15, 0.35)) if pretax > 0 else 0.25


def starting_assumptions(co: Company, wacc: float, risk_free: float) -> Assumptions:
    """A sober starting point from the company's own record. Meant to be changed."""
    s = co.statements
    history = growth_rate(s.revenue)
    growth = float(np.clip(history if np.isfinite(history) else 0.08, 0.02, 0.20))
    margin = float(np.clip((s.operating_income / s.revenue).tail(3).mean(), 0.02, 0.60))
    n = s.iloc[-1]
    capital = n.total_debt + n.equity + np.nan_to_num(n.minority) - n.cash
    turns = n.revenue / capital if capital > 0 else 3.0
    terminal = min(0.05, risk_free - 0.01, wacc - 0.03)
    return Assumptions(growth, margin, tax_rate(co), float(np.clip(turns, 0.4, 5.0)), wacc, terminal, wacc + 0.02)


def _paths(growth, terminal, start_margin, margin):
    """Growth and margin for each forecast year. Inputs may be scalars or equal-length arrays."""
    g, tg, m = (np.atleast_1d(np.asarray(v, float))[:, None] for v in (growth, terminal, margin))
    year = np.arange(1, YEARS + 1)
    fade = np.clip((year - 5) / (YEARS - 5), 0, 1)
    return g + (tg - g) * fade, start_margin + (m - start_margin) * np.clip(year / 5, 0, 1)


def _value(co: Company, growth, margin, wacc, terminal, tax, sales_to_capital, terminal_roic) -> dict:
    n = co.statements.iloc[-1]
    base, start = float(n.revenue), float(n.operating_income / n.revenue)
    g, m = _paths(growth, terminal, start, margin)
    r, tg, roic = (np.atleast_1d(np.asarray(v, float))[:, None] for v in (wacc, terminal, terminal_roic))
    revenue = base * np.cumprod(1 + g, axis=1)
    previous = np.concatenate([np.full((len(revenue), 1), base), revenue[:, :-1]], axis=1)
    nopat = revenue * m * (1 - tax)
    reinvest = (revenue - previous) / sales_to_capital
    fcff = nopat - reinvest
    discount = (1 + r) ** -np.arange(1, YEARS + 1)
    last = nopat[:, -1:] * (1 + tg)
    tv = last * (1 - tg / roic) / (r - tg)
    pv, pv_tv = (fcff * discount).sum(axis=1), (tv * discount[:, -1:])[:, 0]
    debt, cash, minority = (float(np.nan_to_num(n[k])) for k in ("total_debt", "cash", "minority"))
    equity = pv + pv_tv - debt - minority + cash
    return {"per_share": equity / co.shares, "revenue": revenue, "margin": m, "nopat": nopat, "reinvest": reinvest, "fcff": fcff,
            "growth": g, "pv": pv, "pv_tv": pv_tv, "ev": pv + pv_tv, "debt": debt, "cash": cash, "minority": minority}


def check(a: Assumptions) -> None:
    if a.wacc - a.terminal < 0.015:
        raise DataError("The discount rate must be at least 1.5 points above terminal growth, or the value explodes.")
    if a.terminal_roic <= a.terminal or a.sales_to_capital <= 0:
        raise DataError("Return on new capital must exceed terminal growth, and sales to capital must be positive.")


def dcf(co: Company, a: Assumptions) -> dict:
    if co.is_financial:
        raise DataError("A cash flow DCF doesn't suit banks and lenders: debt is their raw material. Use the residual income value.")
    n = co.statements.iloc[-1]
    if not (n.revenue > 0 and np.isfinite(n.operating_income)):
        raise DataError("This company has no usable revenue or operating income for a DCF.")
    check(a)
    out = _value(co, **asdict(a))
    table = pd.DataFrame({k: out[k][0] for k in ("growth", "revenue", "margin", "nopat", "reinvest", "fcff")}, index=range(1, YEARS + 1))
    return {"value": float(out["per_share"][0]), "table": table, "ev": float(out["ev"][0]), "pv": float(out["pv"][0]), "pv_tv": float(out["pv_tv"][0]),
            "tv_share": float(out["pv_tv"][0] / out["ev"][0]), "debt": out["debt"], "cash": out["cash"], "minority": out["minority"]}


def sensitivity(co: Company, a: Assumptions) -> pd.DataFrame:
    """Value per share for discount rates (rows) against terminal growth (columns)."""
    waccs = a.wacc + np.array([-.02, -.01, 0, .01, .02])
    growths = a.terminal + np.array([-.01, -.005, 0, .005, .01])
    grid = [[_value(co, **asdict(replace(a, wacc=w, terminal=g)))["per_share"][0] if w - g >= 0.015 else np.nan for g in growths] for w in waccs]
    return pd.DataFrame(grid, index=waccs, columns=growths)


def reverse_dcf(co: Company, a: Assumptions) -> float | None:
    """The five-year revenue growth that would justify today's price, or None outside -20% to 60%."""
    def gap(g):
        return _value(co, **asdict(replace(a, growth=g)))["per_share"][0] - co.price
    low, high = -0.20, 0.60
    return float(brentq(gap, low, high, xtol=1e-5)) if gap(low) * gap(high) < 0 else None


def monte_carlo(co: Company, a: Assumptions, runs: int = 10000, seed: int = 7) -> dict:
    """Value distribution when growth, margin, discount rate and terminal growth are all uncertain."""
    rng = np.random.default_rng(seed)
    history = (co.statements.operating_income / co.statements.revenue).std()
    margin_sd = float(np.clip(history if np.isfinite(history) else 0.02, 0.01, 0.06))
    growth = np.clip(rng.normal(a.growth, max(0.02, abs(a.growth) * 0.3), runs), -0.15, 0.50)
    margin = np.clip(rng.normal(a.margin, margin_sd, runs), 0.005, 0.80)
    terminal = np.clip(rng.normal(a.terminal, 0.005, runs), 0, None)
    wacc = np.maximum(rng.normal(a.wacc, 0.01, runs), terminal + 0.02)
    values = _value(co, growth, margin, wacc, terminal, a.tax, a.sales_to_capital, np.maximum(a.terminal_roic, terminal + 0.02))["per_share"]
    p5, p25, p50, p75, p95 = np.percentile(values, [5, 25, 50, 75, 95])
    return {"values": values, "p5": p5, "p25": p25, "p50": p50, "p75": p75, "p95": p95, "above_price": float((values > co.price).mean())}


def residual_income(co: Company, ke: float, years: int = 10) -> float:
    """Book value plus the value of returns above the cost of equity, fading to nothing over `years`."""
    s = co.statements
    book = float(s.equity.iloc[-1])
    roe = float((s.net_income / s.equity.rolling(2, min_periods=1).mean()).tail(3).mean())
    payout = -(s.dividends.tail(3).sum()) / s.net_income.tail(3).sum()
    payout = float(np.clip(payout, 0, 1)) if np.isfinite(payout) else 0.3
    value = book
    for t in range(1, years + 1):
        now = roe + (ke - roe) * (t - 1) / years
        value += (now - ke) * book / (1 + ke) ** t
        book *= 1 + now * (1 - payout)
    return value / co.shares


def cross_checks(co: Company, ke: float, wacc: float) -> list[dict]:
    """Simple second opinions. They disagree by design: each assumes something different."""
    n = co.statements.iloc[-1]
    eps, bvps = n.net_income / co.shares, n.equity / co.shares
    rows = [{"name": "Residual income", "value": residual_income(co, ke), "about": "Book value plus excess returns that fade over 10 years"}]
    if eps > 0 and bvps > 0:
        rows.append({"name": "Graham number", "value": float(np.sqrt(22.5 * eps * bvps)), "about": "The most a defensive investor should pay: 15x earnings and 1.5x book"})
    if not co.is_financial and n.operating_income > 0:
        margin = float((co.statements.operating_income / co.statements.revenue).tail(3).mean())
        epv = n.revenue * margin * (1 - tax_rate(co)) / wacc - np.nan_to_num(n.total_debt) - np.nan_to_num(n.minority) + np.nan_to_num(n.cash)
        rows.append({"name": "Earnings power value", "value": float(epv / co.shares), "about": "Today's profits continuing forever with no growth"})
    return rows
