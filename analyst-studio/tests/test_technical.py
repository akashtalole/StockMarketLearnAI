"""Technical side: published reference values, invariants, and no look-ahead."""
import numpy as np
import pandas as pd
import pytest

from quantkit import backtest as bt
from quantkit import data, patterns, signals, volatility
from quantkit import indicators as ind


@pytest.fixture(scope="module")
def df():
    return data.demo_prices("5y").frame


def bars(rows):
    return pd.DataFrame(rows, columns=["Open", "High", "Low", "Close"], index=pd.bdate_range("2025-01-01", periods=len(rows)), dtype=float).assign(Volume=1000.0)


def test_rsi_matches_wilders_method_by_hand():
    closes = pd.Series([44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28, 46.28, 46.00])
    moves = np.diff(closes)
    gain, loss = moves[:14].clip(0).mean(), -moves[:14].clip(max=0).mean()
    r = ind.rsi(closes)
    assert r.iloc[:14].isna().all()
    assert r.iloc[14] == pytest.approx(100 - 100 / (1 + gain / loss))
    assert r.iloc[14] == pytest.approx(70.46, abs=0.01)
    gain, loss = gain * 13 / 14, (loss * 13 + 0.28) / 14
    assert r.iloc[15] == pytest.approx(100 - 100 / (1 + gain / loss))


def test_oscillators_stay_in_range(df):
    k = ind.stochastic(df)
    for series in (ind.rsi(df.Close), k.k, k.d, ind.mfi(df), ind.adx(df).adx):
        assert series.dropna().between(-1e-9, 100 + 1e-9).all() and series.notna().sum() > 1000
    assert ind.cmf(df).dropna().between(-1, 1).all()


def test_flat_prices_do_not_break_anything():
    flat = bars([[100, 100, 100, 100]] * 300)
    assert ind.rsi(flat.Close).iloc[-1] == 50
    assert np.isfinite(signals.composite(flat)["score"])
    assert ind.volume_profile(flat.assign(High=101.0))["volume"].sum() == pytest.approx(300_000)


def test_supertrend_flips_only_through_its_line(df):
    st = ind.supertrend(df).join(df.Close).iloc[20:]
    assert (st.Close[st.side > 0] >= st.line[st.side > 0]).all()
    assert (st.Close[st.side < 0] <= st.line[st.side < 0]).all()


def test_volume_profile_conserves_volume(df):
    v = ind.volume_profile(df)
    assert v["volume"].sum() == pytest.approx(df.Volume.sum())
    assert v["val"] <= v["poc"] <= v["vah"]
    inside = (v["price"] >= v["val"]) & (v["price"] <= v["vah"])
    assert v["volume"][inside].sum() >= 0.7 * v["volume"].sum()


@pytest.mark.parametrize("name", list(bt.STRATEGIES))
def test_strategies_cannot_see_the_future(df, name):
    """Rewriting the future must not change any past signal."""
    s, cut = bt.STRATEGIES[name], 900
    changed = df.copy()
    changed.iloc[cut:, :4] *= 1.5
    pd.testing.assert_series_equal(s.rule(df, *s.defaults).iloc[:cut], s.rule(changed, *s.defaults).iloc[:cut])


def test_candlesticks_cannot_see_the_future(df):
    pd.testing.assert_frame_equal(patterns.candlesticks(df).iloc[:600], patterns.candlesticks(df.iloc[:600]))


def test_simulation_trades_at_the_next_open():
    df = bars([[100, 105, 99, 104], [110, 125, 109, 121], [120, 130, 119, 126], [130, 133, 128, 132]])
    run = bt.simulate(df, pd.Series([1.0, 1.0, 0.0, 0.0], index=df.index), cost_bps=0)
    # Signal at day 1's close, bought at day 2's open (110), sold at day 4's open (130).
    assert run.ret.iloc[0] == 0 and run.ret.iloc[1] == pytest.approx(121 / 110 - 1)
    assert (1 + run.ret).prod() == pytest.approx(130 / 110)
    assert (1 + bt.simulate(df, pd.Series([1.0, 1, 0, 0], index=df.index), 100).ret).prod() == pytest.approx(130 / 110 * .99**2)


@pytest.mark.parametrize("name", list(bt.STRATEGIES))
def test_trade_list_agrees_with_the_equity_curve(df, name):
    s = bt.STRATEGIES[name]
    run = bt.simulate(df, s.rule(df, *s.defaults), 15)
    listed = bt.trades(df, run, 15)
    growth = (1 + listed.ret).prod()
    if len(listed) and listed.open.iloc[-1]:
        growth /= 1 - 15 / 1e4  # the open trade hasn't paid its exit cost
    assert growth == pytest.approx((1 + run.ret).prod(), rel=2e-3 if len(listed) and listed.open.iloc[-1] else 1e-9)


def test_metrics_by_hand():
    m = bt.metrics(pd.Series([0.10, -0.20, 0.05]))
    assert m["total"] == pytest.approx(1.1 * .8 * 1.05 - 1) and m["max_dd"] == pytest.approx(-0.2)
    assert bt.metrics(pd.Series([-0.1, 0.0]))["max_dd"] == pytest.approx(-0.1)  # a loss from day one counts


def test_deflated_sharpe_is_stricter_and_noise_fails(df):
    g = bt.grid_search(df, "Supertrend")
    assert g["deflated"] < bt.probabilistic_sharpe(g["runs"][g["best"]])
    assert 0 <= g["deflated"] <= 1 and g["trials"] == 16


def test_walk_forward_trades_only_after_training(df):
    runs = bt.grid_search(df, "Moving average crossover")["runs"]
    w = bt.walk_forward(runs)
    assert w["ret"].index[0] == df.index[504] and len(w["ret"]) == len(df) - 504
    # Rewriting the last stretch can't change which settings were picked before it.
    altered = {k: r.where(r.index < w["picks"][-1]["from"], -r) for k, r in runs.items()}
    assert [p["params"] for p in bt.walk_forward(altered)["picks"]] == [p["params"] for p in w["picks"]]
    assert bt.walk_forward({k: r.iloc[:300] for k, r in runs.items()}) is None


def test_garch_recovers_known_parameters():
    rng, var, out = np.random.default_rng(3), 1.0, []
    for _ in range(6000):
        shock = np.sqrt(var) * rng.standard_normal()
        out.append(shock)
        var = 0.05 + 0.10 * shock**2 + 0.85 * var
    g = volatility.garch(pd.Series(100 * np.exp(np.cumsum(np.r_[0, out]) / 100)))
    assert g["alpha"] == pytest.approx(0.10, abs=0.03) and g["beta"] == pytest.approx(0.85, abs=0.05)


def test_range_volatility_estimators_agree_on_a_random_walk():
    steps = np.random.default_rng(1).normal(0, 0.2 / np.sqrt(252 * 400), (1500, 400))
    path = 100 * np.exp(np.cumsum(steps).reshape(1500, 400))
    open_ = np.r_[100, path[:-1, -1]]
    frame = pd.DataFrame({"Open": open_, "High": np.maximum(path.max(1), open_), "Low": np.minimum(path.min(1), open_), "Close": path[:, -1]})
    means = volatility.estimators(frame).mean()
    assert means.between(0.17, 0.22).all(), means


def test_swings_alternate(df):
    kinds = patterns.swings(df).kind.to_numpy()
    assert (kinds[1:] != kinds[:-1]).all() and len(kinds) > 50


def test_known_candles():
    fall = [[100 - i, 100.5 - i, 98.5 - i, 99 - i] for i in range(20)]
    hammer = patterns.candlesticks(bars(fall + [[79.5, 80.1, 76, 80]]))
    engulf = patterns.candlesticks(bars(fall + [[79.5, 82.5, 79.4, 82]]))
    assert hammer["Hammer"].iloc[-1] and not hammer["Shooting star"].iloc[-1]
    assert engulf["Bullish engulfing"].iloc[-1] and not engulf["Bearish engulfing"].iloc[-1]


def test_symbols():
    assert data.normalise_symbol(" reliance ") == "RELIANCE.NS" and data.normalise_symbol("m&m", "BSE") == "M&M.BO"
    assert data.normalise_symbol("^NSEI") == "^NSEI" and data.normalise_symbol("AAPL", "Exact symbol") == "AAPL"
    for bad in ("", "../etc", "A B", "x" * 40, "<script>"):
        with pytest.raises(data.DataError):
            data.normalise_symbol(bad)
    assert data.parse_symbols("tcs, infy TCS", "NSE", 2, 5) == ["TCS.NS", "INFY.NS"]
