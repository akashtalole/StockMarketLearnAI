# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.
"""Ratios, DuPont, and the quality, distress and earnings-manipulation scores."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import Company


def _div(a, b):
    """a / b, with NaN where the denominator is zero or negative (the ratio has no meaning there)."""
    return a / b.where(b > 0)


# key -> (label, format, higher is better / lower is better / neither)
RATIOS = {
    "Growth": {"revenue_growth": ("Revenue growth", "pct", 1), "profit_growth": ("Net profit growth", "pct", 1)},
    "Profitability": {"gross_margin": ("Gross margin", "pct", 1), "operating_margin": ("Operating margin", "pct", 1), "net_margin": ("Net margin", "pct", 1),
                      "roe": ("Return on equity", "pct", 1), "roce": ("Return on capital employed", "pct", 1), "roa": ("Return on assets", "pct", 1)},
    "Cash quality": {"cash_conversion": ("Operating cash / net profit", "x", 1), "fcf_margin": ("Free cash flow margin", "pct", 1), "accruals": ("Accruals / assets", "pct", -1)},
    "Efficiency": {"asset_turnover": ("Asset turnover", "x", 1), "receivable_days": ("Receivable days", "days", -1), "inventory_days": ("Inventory days", "days", -1),
                   "payable_days": ("Payable days", "days", 0), "cash_cycle": ("Cash conversion cycle", "days", -1)},
    "Balance sheet": {"debt_equity": ("Debt / equity", "x", -1), "net_debt_ebitda": ("Net debt / EBITDA", "x", -1), "interest_cover": ("Interest cover", "x", 1), "current_ratio": ("Current ratio", "x", 1)},
}


def ratios(co: Company) -> pd.DataFrame:
    """Ratios by fiscal year. Returns use average balances where a prior year exists."""
    s = co.statements
    def avg(col):
        return s[col].rolling(2, min_periods=1).mean()
    ebitda = s.operating_income + s.da
    capital = s.total_assets - s.current_liabilities
    out = pd.DataFrame(index=s.index)
    out["revenue_growth"] = s.revenue.pct_change(fill_method=None)
    out["profit_growth"] = s.net_income.diff() / s.net_income.shift().where(s.net_income.shift() > 0)
    out["gross_margin"] = _div(s.revenue - s.cogs, s.revenue)
    out["operating_margin"] = _div(s.operating_income, s.revenue)
    out["net_margin"] = _div(s.net_income, s.revenue)
    out["roe"] = _div(s.net_income, avg("equity"))
    out["roce"] = _div(s.ebit, capital.rolling(2, min_periods=1).mean())
    out["roa"] = _div(s.net_income, avg("total_assets"))
    out["cash_conversion"] = _div(s.cfo, s.net_income)
    out["fcf_margin"] = _div(s.cfo + s.capex, s.revenue)
    out["accruals"] = (s.net_income - s.cfo) / avg("total_assets")
    out["asset_turnover"] = _div(s.revenue, avg("total_assets"))
    out["receivable_days"] = 365 * _div(avg("receivables"), s.revenue)
    out["inventory_days"] = 365 * _div(avg("inventory"), s.cogs)
    out["payable_days"] = 365 * _div(avg("payables"), s.cogs)
    out["cash_cycle"] = out.receivable_days + out.inventory_days.fillna(0) - out.payable_days
    out["debt_equity"] = _div(s.total_debt, s.equity)
    out["net_debt_ebitda"] = _div(s.total_debt - s.cash, ebitda)
    out["interest_cover"] = _div(s.ebit, s.interest)
    out["current_ratio"] = _div(s.current_assets, s.current_liabilities)
    if co.is_financial:  # deposits and loans make these meaningless for a lender
        keep = ["revenue_growth", "profit_growth", "net_margin", "roe", "roa"]
        out.loc[:, [c for c in out.columns if c not in keep]] = np.nan
    return out


def dupont(co: Company) -> pd.DataFrame:
    """Five-step DuPont: ROE = tax burden x interest burden x EBIT margin x turnover x leverage."""
    s = co.statements
    out = pd.DataFrame({
        "Tax burden": _div(s.net_income, s.pretax), "Interest burden": _div(s.pretax, s.ebit), "EBIT margin": _div(s.ebit, s.revenue),
        "Asset turnover": _div(s.revenue, s.total_assets), "Leverage": _div(s.total_assets, s.equity)})
    out["ROE"] = out.prod(axis=1, skipna=False)
    return out


def piotroski(co: Company) -> dict | None:
    """Nine pass-or-fail tests of improving fundamentals. A test without data is left out."""
    if len(co.statements) < 2 or co.is_financial:
        return None
    s = co.statements
    now, was = s.iloc[-1], s.iloc[-2]
    def r(row, a, b):
        return row[a] / row[b] if row[b] > 0 else np.nan
    roa, roa_was = r(now, "net_income", "total_assets"), r(was, "net_income", "total_assets")
    lev, lev_was = r(now, "lt_debt", "total_assets"), r(was, "lt_debt", "total_assets")
    cur, cur_was = r(now, "current_assets", "current_liabilities"), r(was, "current_assets", "current_liabilities")
    gm, gm_was = (1 - r(x, "cogs", "revenue") for x in (now, was))
    turn, turn_was = r(now, "revenue", "total_assets"), r(was, "revenue", "total_assets")
    raw = [
        ("Profitable", roa, 0, roa > 0, f"ROA {roa:.1%}"),
        ("Positive operating cash flow", now.cfo, 0, now.cfo > 0, "Yes" if now.cfo > 0 else "No"),
        ("Return on assets rising", roa, roa_was, roa > roa_was, f"{roa_was:.1%} to {roa:.1%}"),
        ("Cash flow exceeds profit", now.cfo, now.net_income, now.cfo > now.net_income, f"{now.cfo / now.net_income:.2f}x" if now.net_income > 0 else "Loss-making"),
        ("Long-term debt falling", lev, lev_was, lev < lev_was, f"{lev_was:.1%} to {lev:.1%} of assets"),
        ("Current ratio rising", cur, cur_was, cur > cur_was, f"{cur_was:.2f} to {cur:.2f}"),
        ("No new shares issued", now.shares, was.shares, now.shares <= was.shares * 1.005, "Unchanged" if abs(now.shares / was.shares - 1) < 5e-4 else f"{now.shares / was.shares - 1:+.1%}"),
        ("Gross margin rising", gm, gm_was, gm > gm_was, f"{gm_was:.1%} to {gm:.1%}"),
        ("Asset turnover rising", turn, turn_was, turn > turn_was, f"{turn_was:.2f} to {turn:.2f}"),
    ]
    tests = [{"name": n, "passed": bool(ok), "reading": text} for n, a, b, ok, text in raw if np.isfinite(a) and np.isfinite(b)]
    score = sum(t["passed"] for t in tests)
    share = score / len(tests) if tests else 0
    return {"score": score, "of": len(tests), "tests": tests, "label": "Strong" if share >= 7 / 9 else "Weak" if share <= 3 / 9 else "Average"}


def altman(co: Company) -> dict | None:
    """Altman Z'' for non-manufacturers and emerging markets. Safe above 2.6, distress below 1.1."""
    if co.is_financial:
        return None
    n = co.statements.iloc[-1]
    parts = {
        "Working capital / assets": (6.56, (n.current_assets - n.current_liabilities) / n.total_assets),
        "Retained earnings / assets": (3.26, n.retained / n.total_assets),
        "EBIT / assets": (6.72, n.ebit / n.total_assets),
        "Equity / liabilities": (1.05, n.equity / n.total_liabilities),
    }
    z = sum(w * v for w, v in parts.values())
    if not np.isfinite(z):
        return None
    return {"score": float(z), "label": "Safe zone" if z > 2.6 else "Distress zone" if z < 1.1 else "Grey zone",
            "parts": [{"name": k, "ratio": float(v), "points": float(w * v)} for k, (w, v) in parts.items()]}


def beneish(co: Company) -> dict | None:
    """Beneish M-score, eight variables. Above -1.78 the accounts resemble those of past manipulators."""
    if len(co.statements) < 2 or co.is_financial:
        return None
    n, w = co.statements.iloc[-1], co.statements.iloc[-2]
    def index(top, bottom):
        return top / bottom if np.isfinite(top) and np.isfinite(bottom) and bottom > 0 else np.nan
    def gross(x): return 1 - x.cogs / x.revenue
    def soft(x): return 1 - (x.current_assets + x.ppe) / x.total_assets
    def rate(x): return x.da / (x.da + x.ppe)
    def lever(x): return x.total_debt / x.total_assets
    raw = [
        ("Receivables growing faster than sales", 0.920, index(n.receivables / n.revenue, w.receivables / w.revenue), 1),
        ("Gross margin deteriorating", 0.528, index(gross(w), gross(n)), 1),
        ("Asset quality declining", 0.404, index(soft(n), soft(w)), 1),
        ("Sales growth", 0.892, index(n.revenue, w.revenue), 1),
        ("Depreciation slowing", 0.115, index(rate(w), rate(n)), 1),
        ("Overheads growing faster than sales", -0.172, index(n.sga / n.revenue, w.sga / w.revenue), 1),
        ("Leverage rising", -0.327, index(lever(n), lever(w)), 1),
        ("Accruals / assets", 4.679, (n.net_income - n.cfo) / n.total_assets, 0),
    ]
    missing = [name for name, _, v, _ in raw if not np.isfinite(v)]
    if len(missing) > 2:
        return None
    parts = [{"name": name, "value": float(v if np.isfinite(v) else neutral), "points": float(weight * (v if np.isfinite(v) else neutral))}
             for name, weight, v, neutral in raw]
    m = -4.84 + sum(p["points"] for p in parts)
    return {"score": float(m), "label": "Needs a closer look" if m > -1.78 else "No red flag", "parts": parts, "missing": missing}


def multiples(co: Company) -> dict[str, float]:
    n = co.statements.iloc[-1]
    cap = co.market_cap
    ev = cap + n.total_debt + (n.minority if np.isfinite(n.minority) else 0) - n.cash
    ebitda = n.operating_income + n.da
    def over(a, b): return float(a / b) if np.isfinite(b) and b > 0 else float("nan")
    out = {"pe": over(cap, n.net_income), "pb": over(cap, n.equity), "ps": over(cap, n.revenue), "ev_ebitda": over(ev, ebitda),
           "ev_sales": over(ev, n.revenue), "fcf_yield": float((n.cfo + n.capex) / cap),
           "dividend_yield": float(-n.dividends / cap) if np.isfinite(n.dividends) else float("nan"), "earnings_yield": float(n.net_income / cap)}
    if co.is_financial:
        out.update(ev_ebitda=float("nan"), ev_sales=float("nan"), fcf_yield=float("nan"), ps=float("nan"))
    return out


def growth_rate(series: pd.Series) -> float:
    """Compound annual growth between the first and last positive values."""
    s = series.dropna()
    if len(s) < 2 or s.iloc[0] <= 0 or s.iloc[-1] <= 0:
        return float("nan")
    years = (s.index[-1] - s.index[0]).days / 365.25
    return float((s.iloc[-1] / s.iloc[0]) ** (1 / years) - 1)
