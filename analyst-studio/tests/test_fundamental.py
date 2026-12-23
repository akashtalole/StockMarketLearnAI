"""Fundamental side: hand-worked scores, closed-form valuations, and awkward companies."""
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from quantkit import data
from quantkit import fundamentals as f
from quantkit import portfolio as pf
from quantkit import valuation as v


@pytest.fixture
def co():
    return data.demo_company()


@pytest.fixture
def base(co):
    return v.starting_assumptions(co, 0.12, 0.065)


def test_demo_statements_balance(co):
    s = co.statements
    assert np.allclose(s.total_assets, s.equity + s.total_liabilities)


def test_dupont_multiplies_to_roe(co):
    s = co.statements
    assert np.allclose(f.dupont(co)["ROE"], s.net_income / s.equity)


def test_altman_by_hand(co):
    n = co.statements.iloc[-1]
    n = n.copy()
    n[["total_assets", "current_assets", "current_liabilities", "retained", "ebit", "equity", "total_liabilities"]] = [100, 40, 20, 30, 10, 50, 50]
    z = f.altman(replace(co, statements=n.to_frame().T))
    assert z["score"] == pytest.approx(6.56 * .2 + 3.26 * .3 + 6.72 * .1 + 1.05) and z["label"] == "Safe zone"


def test_beneish_is_neutral_for_an_unchanged_company(co):
    s = co.statements.copy()
    s.iloc[-2] = s.iloc[-1]
    s["cfo"] = s["net_income"]
    # Every index is 1 and accruals are 0, so the score is the constant plus the weights.
    assert f.beneish(replace(co, statements=s))["score"] == pytest.approx(-4.84 + .92 + .528 + .404 + .892 + .115 - .172 - .327)


def test_piotroski_counts_failures(co):
    assert f.piotroski(co)["score"] == 9
    s = co.statements.copy()
    s.iloc[-1, s.columns.get_loc("shares")] *= 1.2
    s.iloc[-1, s.columns.get_loc("cfo")] = -1
    worse = f.piotroski(replace(co, statements=s))
    assert {t["name"] for t in worse["tests"] if not t["passed"]} == {"No new shares issued", "Positive operating cash flow", "Cash flow exceeds profit"}


def test_dcf_matches_the_perpetuity_formula(co):
    """Constant growth, margin and returns must collapse to FCF / (r - g)."""
    n = co.statements.iloc[-1]
    m, tax, s2c, g, r = n.operating_income / n.revenue, 0.25, 1.5, 0.05, 0.12
    # Reinvestment is based on the revenue added that year, so in steady state it is g/(1+g) of revenue / s2c.
    first = n.revenue * (1 + g) * (m * (1 - tax) - g / (1 + g) / s2c)
    roic = m * (1 - tax) * s2c * (1 + g)
    a = v.Assumptions(g, m, tax, s2c, r, g, roic)
    d = v.dcf(co, a)
    assert d["ev"] == pytest.approx(first / (r - g), rel=1e-9)
    assert d["value"] * co.shares == pytest.approx(d["ev"] - n.total_debt - n.minority + n.cash)


def test_reverse_dcf_recovers_the_price(co, base):
    target = replace(co, price=v.dcf(co, base)["value"])
    assert v.reverse_dcf(target, base) == pytest.approx(base.growth, abs=1e-4)
    assert v.reverse_dcf(replace(co, price=1e9), base) is None


def test_sensitivity_centre_and_direction(co, base):
    t = v.sensitivity(co, base)
    assert t.iloc[2, 2] == pytest.approx(v.dcf(co, base)["value"])
    assert t.iloc[:, 2].is_monotonic_decreasing


def test_monte_carlo_is_centred_and_repeatable(co, base):
    a, b = v.monte_carlo(co, base), v.monte_carlo(co, base)
    assert a["p50"] == b["p50"] == pytest.approx(v.dcf(co, base)["value"], rel=0.05)
    assert a["p5"] < a["p25"] < a["p50"] < a["p75"] < a["p95"]


def test_explosive_assumptions_are_refused(co, base):
    with pytest.raises(data.DataError):
        v.dcf(co, replace(base, terminal=base.wacc - 0.005))


def test_residual_income_equals_book_when_returns_match_their_cost(co):
    s = co.statements.copy()
    s["equity"], s["net_income"] = 1000.0, 120.0
    assert v.residual_income(replace(co, statements=s, shares=10), 0.12) == pytest.approx(100)


def test_lenders_skip_what_does_not_apply(co):
    s = co.statements.copy()
    s[["ebit", "operating_income", "cogs", "current_assets", "current_liabilities"]] = np.nan
    bank = replace(co, statements=s, is_financial=data.is_lender("Financial Services", "Banks - Regional", s))
    assert bank.is_financial and f.altman(bank) is f.beneish(bank) is f.piotroski(bank) is None
    assert f.ratios(bank)["roe"].notna().all() and f.ratios(bank)["debt_equity"].isna().all()
    assert np.isfinite(v.cross_checks(bank, 0.12, 0.12)[0]["value"])
    with pytest.raises(data.DataError):
        v.dcf(bank, v.Assumptions(.1, .1, .25, 1, .12, .05, .14))
    assert not data.is_lender("Financial Services", "Asset Management", co.statements)


def test_loss_makers_do_not_produce_nonsense(co):
    s = co.statements.copy()
    s.loc[s.index[-1], ["net_income", "pretax", "operating_income", "ebit"]] = -1e9
    loss = replace(co, statements=s)
    assert np.isnan(f.multiples(loss)["pe"]) and [c["name"] for c in v.cross_checks(loss, .12, .12)] == ["Residual income"]
    assert f.piotroski(loss)["score"] < 9 and np.isfinite(v.dcf(loss, v.starting_assumptions(loss, .12, .065))["value"])


def test_statement_cleaning_drops_empty_years_and_uses_fallbacks():
    years = pd.to_datetime(["2026-03-31", "2025-03-31", "2022-03-31"])
    raw = pd.DataFrame([[10, 9, np.nan], [5, 4, np.nan], [50, 45, np.nan], [30, 28, np.nan]], columns=years,
                       index=["Operating Revenue", "Net Income", "Total Assets", "Common Stock Equity"])
    out = data.normalise_statements(raw, pd.DataFrame(), None)
    assert list(out.index.year) == [2025, 2026] and out.revenue.tolist() == [9, 10] and out.equity.tolist() == [28, 30]


def test_exchange_rates_put_growth_in_the_trading_currency():
    days = pd.date_range("2022-01-01", "2026-12-20")
    fx = pd.Series(np.linspace(75, 92, len(days)), index=days)
    r = data.yearly_rates(fx, pd.DatetimeIndex(["2024-03-31", "2025-03-31", "2026-03-31"]))
    assert r.iloc[-1] == pytest.approx(92) and r.is_monotonic_increasing


def test_beta_of_a_levered_index():
    idx = pd.bdate_range("2022-01-03", periods=800)
    m = pd.Series(np.random.default_rng(0).normal(0.0003, 0.01, 800), index=idx)
    out = v.beta((1 + 1.5 * m).cumprod(), (1 + m).cumprod())
    assert out["raw"] == pytest.approx(1.5, abs=0.02) and out["adjusted"] == pytest.approx(.67 * out["raw"] + .33)


def closes_for(cov, n=3000):
    r = np.random.default_rng(5).multivariate_normal([.0004] * len(cov), np.array(cov) / 252, n)
    return pd.DataFrame(100 * np.cumprod(1 + r, axis=0), columns=list("ABCDE")[:len(cov)], index=pd.bdate_range("2012-01-02", periods=n))


def test_two_asset_minimum_risk_matches_the_formula():
    p = pf.optimise(closes_for([[.04, .006], [.006, .09]]), cap=1.0)
    S = p["cov"].to_numpy()
    want = (S[1, 1] - S[0, 1]) / (S[0, 0] + S[1, 1] - 2 * S[0, 1])
    assert p["portfolios"]["Minimum risk"]["weights"]["A"] == pytest.approx(want, abs=1e-3)


def test_portfolio_rules_hold():
    p = pf.optimise(closes_for(np.diag([.04, .09, .02, .06]) + .01), cap=0.4)
    rows = p["portfolios"]
    for name, row in rows.items():
        assert sum(row["weights"].values()) == pytest.approx(1) and sum(row["risk"].values()) == pytest.approx(1)
        assert min(row["weights"].values()) >= 0 and (name == "Risk parity" or max(row["weights"].values()) <= .4 + 1e-6)
        assert rows["Minimum risk"]["vol"] <= row["vol"] + 1e-6 or name == "Risk parity"
        assert rows["Highest Sharpe"]["sharpe"] >= row["sharpe"] - 1e-4 or name == "Risk parity"
    assert list(rows["Risk parity"]["risk"].values()) == pytest.approx([.25] * 4, abs=0.01)
    assert len(p["frontier"]) >= 15


def test_pairs_separate_linked_from_unrelated():
    rng, idx = np.random.default_rng(2), pd.bdate_range("2020-01-01", periods=1000)
    x = 100 + np.cumsum(rng.normal(0, 1, 1000))
    noise = np.zeros(1000)
    for i in range(1, 1000):
        noise[i] = .9 * noise[i - 1] + rng.normal()
    linked = pf.pair(pd.DataFrame({"X": x, "Y": 20 + 2 * x + noise}, index=idx))
    apart = pf.pair(pd.DataFrame({"X": x, "Y": 300 + np.cumsum(rng.normal(0, 1, 1000))}, index=idx))
    assert linked["p_value"] < .01 and linked["half_life"] == pytest.approx(np.log(2) / -np.log(.9), rel=.4)
    assert apart["p_value"] > .05


def test_tail_risk_on_normal_returns():
    t = pf.tail_risk(pd.Series(np.random.default_rng(0).normal(0, .01, 200000)))
    for k in ("historical", "normal", "cornish_fisher"):
        assert t[k] == pytest.approx(.01645, rel=.03)
    assert t["shortfall"] == pytest.approx(.0206, rel=.03)


def test_wrong_currency_label_is_caught(co):
    """Yahoo labels HCL's rupee statements as USD. Infosys's really are in USD."""
    s, shares = co.statements, co.shares
    book = float(s.equity.iloc[-1]) / shares
    assert data.already_converted(s, shares, book * 1.05, 92)              # already in rupees
    assert not data.already_converted(s, shares, book * 92 * 0.95, 92)     # really in dollars
    assert not data.already_converted(s, shares, None, 92)                 # can't tell: trust the label


def test_demergers_and_one_offs_are_flagged(co):
    s, shares = co.statements, co.shares
    book, eps = float(s.equity.iloc[-1]) / shares, float(s.net_income.iloc[-1]) / shares
    assert data.oddities(s, shares, {"bookValue": book, "trailingEps": eps * 1.3}, "INR") == []
    assert "profit" in data.oddities(s, shares, {"bookValue": book, "trailingEps": -5}, "INR")[0]
    assert "book value" in data.oddities(s, shares, {"bookValue": book / 3, "trailingEps": eps}, "INR")[0]


def test_lenders_get_a_stricter_book_value_check(co):
    s, shares = co.statements, co.shares
    book, eps = float(s.equity.iloc[-1]) / shares, float(s.net_income.iloc[-1]) / shares
    info = {"bookValue": book / 1.34, "trailingEps": eps}  # HDFC Bank's gap
    assert data.oddities(s, shares, info, "INR") == []
    assert "book value" in data.oddities(s, shares, info, "INR", lender=True)[0]


def test_operating_income_that_misses_costs_is_replaced(co):
    s = co.statements.copy()
    assert not data.operating_income_unusable(s)
    s.iloc[1, s.columns.get_loc("operating_income")] *= 3          # one odd year isn't enough
    assert not data.operating_income_unusable(s)
    s["operating_income"] = s["ebit"] * 1.8                         # HCL's pattern
    assert data.operating_income_unusable(s)


def test_last_twelve_months(co):
    q = data.demo_quarters()
    later = q.copy()
    later.index = later.index + pd.DateOffset(months=6) + pd.offsets.MonthEnd(0)
    latest, label = data.latest_year(co, later)
    assert label == "12 months to Sep 2026" and latest.revenue == pytest.approx(later.revenue.tail(4).sum())
    assert data.latest_year(co, q)[1] == "FY26"                     # nothing newer than the annual report
    assert data.latest_year(co, later.drop(later.index[-2]))[1] == "FY26"  # a gap: don't add up
    later.iloc[-3, later.columns.get_loc("operating_income")] = np.nan
    assert data.latest_year(co, later)[1] == "FY26"


def test_bse_scrip_codes_get_a_helpful_message():
    with pytest.raises(data.DataError, match="BSE symbol"):
        data.normalise_symbol("500325", "BSE")


def test_a_rejected_lookup_is_retried_and_never_guessed(monkeypatch):
    """If Yahoo withholds the currency, dollars could be read as rupees."""
    monkeypatch.setattr(data.time, "sleep", lambda s: None)
    s = data.demo_company().statements
    raw = s.rename(columns={k: v[0] for k, v in data.FIELDS.items()}).T
    replies = []

    class Ticker:
        income_stmt, balance_sheet, cashflow = raw, None, None

        def __init__(self, symbol): pass

        @property
        def info(self):
            return replies.pop(0) if replies else {}
    monkeypatch.setattr("yfinance.Ticker", Ticker)
    replies[:] = [{}, {"currency": "INR", "currentPrice": 100, "sharesOutstanding": 1e7}]
    assert data._fetch_company("X.NS").currency == "INR" and not replies
    with pytest.raises(data.DataError, match="currency"):
        data._fetch_company("X.NS")


def test_patience_gives_up_with_the_real_error(monkeypatch):
    monkeypatch.setattr(data.time, "sleep", lambda s: None)
    calls = []

    def fail():
        calls.append(1)
        raise ValueError("no")
    with pytest.raises(ValueError):
        data.patiently(fail)
    assert len(calls) == 3
