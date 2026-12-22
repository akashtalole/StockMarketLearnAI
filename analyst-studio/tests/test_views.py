"""Every page's numbers can be built offline from the demo company."""
import pytest

from analyst_studio import format as fmt
from analyst_studio import views
from quantkit import backtest as bt
from quantkit.data import DEMO, DataError


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the demo must not touch the network")
    monkeypatch.setattr("yfinance.Ticker", refuse)


@pytest.mark.parametrize("overlay", views.OVERLAYS)
def test_technical(overlay):
    out = views.technical(DEMO, "5y", overlay, "1 year")
    assert -100 <= out["score"] <= 100 and len(out["checks"].rows) >= 14
    assert "synthetic" in out["title"].lower()


@pytest.mark.parametrize("name", list(bt.STRATEGIES))
def test_backtest(name):
    out = views.backtest(DEMO, "5y", name, *bt.STRATEGIES[name].defaults, 15)
    assert len(out["stats"]) == 6 and out["walk"].rows


@pytest.mark.parametrize("a, b, cost", [(100, 20, 15), (20, 100, -1), (20, 9999, 15), (float("nan"), 100, 15)])
def test_backtest_refuses_bad_settings(a, b, cost):
    with pytest.raises(DataError):
        views.backtest(DEMO, "5y", "Moving average crossover", a, b, cost)


def test_fundamentals_and_valuation():
    assert views.fundamentals(DEMO)["piotroski"].value == "9 of 9"
    start = views.valuation_inputs(DEMO, 6.5, 7)
    out = views.valuation(DEMO, start["beta"], 6.5, 7, *(start[k] for k in ("growth", "margin", "wacc", "terminal", "turns")))
    assert len(out["forecast"].rows) == 10 and out["stats"][0].label == "DCF value per share"


def test_tables_are_rectangular():
    out = {**views.technical(DEMO, "2y", "Supertrend", "All"), **views.fundamentals(DEMO), **views.backtest(DEMO, "10y", "Supertrend", 10, 3, 15)}
    for name, t in out.items():
        if isinstance(t, fmt.Table):
            assert all(len(r.cells) == len(t.headers) for r in t.rows), name


def test_money():
    assert fmt.price(1234567.891) == "₹12,34,568" and fmt.price(-12.5) == "−₹12.50" and fmt.price(1234.4, "USD") == "$1,234"
    assert fmt.big(1.671945e13) == "₹16,71,945 cr" and fmt.big(2.5e9, "USD") == "$2.5B" and fmt.pct(float("nan")) == "–"
