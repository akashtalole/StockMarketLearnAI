"""Offline checks: the workbooks calculate, and agree with the Python they came from."""
import json
import pathlib
import re
import subprocess
import sys

import numpy as np
import pytest
from openpyxl import load_workbook

PLUGIN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN / "scripts"))

import india  # noqa: E402
import sheets  # noqa: E402
from quantkit import data, valuation as val  # noqa: E402

needs_office = pytest.mark.skipif(not sheets.soffice(), reason="LibreOffice isn't installed")


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("tests must not touch the network")
    monkeypatch.setattr("yfinance.Ticker", refuse)


def run(capsys, *args):
    code = india.main(list(args))
    return code, json.loads(capsys.readouterr().out)


def test_the_bundled_library_is_current():
    subprocess.run([sys.executable, PLUGIN.parent.parent / "scripts" / "sync_quantkit.py", "--check"], check=True)


@needs_office
def test_dcf_workbook_matches_python(capsys, tmp_path):
    code, out = run(capsys, "dcf", "DEMO", "--out", str(tmp_path / "d.xlsx"))
    assert code == 0 and out["calculated"] and out["errors"] == []
    co = data.demo_company()
    k = val.cost_of_capital(co, 1.0, .065, .07)
    a = val.starting_assumptions(co, k["wacc"], .065)
    w = load_workbook(tmp_path / "d.xlsx", data_only=True)
    want = val.dcf(co, a)["value"]
    assert w["DCF"]["B23"].value == pytest.approx(want, rel=1e-5)
    assert w["Scenarios"]["C5"].value == pytest.approx(want, rel=1e-5)
    assert w["Scenarios"]["B5"].value < want < w["Scenarios"]["D5"].value
    grid = np.array([[c.value for c in row] for row in w["Sensitivity"]["B5:F9"]], dtype=float)
    assert grid == pytest.approx(val.sensitivity(co, a).to_numpy(), rel=1e-5)


@needs_office
def test_switching_the_scenario_moves_the_whole_model(tmp_path):
    sheets.dcf("DEMO", tmp_path / "d.xlsx", .065, .07)
    book = load_workbook(tmp_path / "d.xlsx")
    book["Inputs"]["B4"] = 1
    assert sheets.save(book, tmp_path / "bear.xlsx")["errors"] == []
    w = load_workbook(tmp_path / "bear.xlsx", data_only=True)
    assert w["DCF"]["B23"].value == pytest.approx(w["Scenarios"]["B5"].value) == pytest.approx(w["Sensitivity"]["D7"].value)


@needs_office
def test_lender_workbook_matches_python(tmp_path, monkeypatch):
    co = data.demo_company()
    co.is_financial = True
    monkeypatch.setattr(data, "get_company", lambda s: co)
    out = sheets.dcf("DEMO", tmp_path / "b.xlsx", .065, .07)
    w = load_workbook(tmp_path / "b.xlsx", data_only=True)
    assert out["model"] == "residual income" and out["errors"] == []
    assert w["Valuation"]["B30"].value == pytest.approx(val.residual_income(co, .135), rel=1e-6)
    assert w["Sensitivity"]["D7"].value == pytest.approx(w["Valuation"]["B30"].value)


@needs_office
def test_lender_with_a_lasting_edge_matches_the_exact_formula(tmp_path, monkeypatch):
    """Constant returns and growth collapse to book x (ROE - g) / (cost of equity - g)."""
    co = data.demo_company()
    co.is_financial = True
    monkeypatch.setattr(data, "get_company", lambda s: co)
    sheets.dcf("DEMO", tmp_path / "b.xlsx", .065, .07)
    book = load_workbook(tmp_path / "b.xlsx")
    ws = book["Valuation"]
    ws["B8"], ws["B14"], ws["B9"], ws["B15"] = .165, .03, 1 - .06 / .165, .06
    sheets.save(book, tmp_path / "edge.xlsx")
    w = load_workbook(tmp_path / "edge.xlsx", data_only=True)
    assert w["Valuation"]["B29"].value == pytest.approx(ws["B5"].value * (.165 - .06) / (.135 - .06))
    assert w["Sensitivity"]["D7"].value == pytest.approx(w["Valuation"]["B30"].value)


def peers(monkeypatch, tweak=None):
    def make(symbol):
        co = data.demo_company()
        co.symbol, co.name, size = symbol, f"Company {symbol}", {"T": 1, "A": 1.2, "B": 0.8, "C": 1.5}[symbol]
        co.price *= size
        if tweak:
            tweak(co)
        return co
    monkeypatch.setattr(data, "get_company", make)
    monkeypatch.setattr(data, "get_quarters", lambda co: data.demo_quarters())


@needs_office
def test_comps_workbook(tmp_path, monkeypatch):
    peers(monkeypatch)
    out = sheets.comps(list("TABC"), tmp_path / "c.xlsx")
    ws = load_workbook(tmp_path / "c.xlsx", data_only=True)["Comps"]
    assert out["errors"] == [] and ws["G5"].value == pytest.approx(out["companies"][0]["pe"], abs=.05)
    cells = {r[0].value: r for r in ws.iter_rows(min_row=1)}
    assert cells["Median"][6].value == pytest.approx(np.median([ws[f"G{r}"].value for r in (6, 7, 8)]))  # peers only
    # Same accounts, so value at the median P/E is the median peer's price.
    assert cells["On P/E"][2].value == pytest.approx(data.demo_company().price * 1.2)


@needs_office
def test_comps_with_a_loss_maker(tmp_path, monkeypatch):
    def lose(co):
        if co.symbol == "A":
            co.statements.loc[co.statements.index[-1], ["net_income", "operating_income"]] = -9e9
    peers(monkeypatch, lose)
    out = sheets.comps(list("TABC"), tmp_path / "c.xlsx")
    ws = load_workbook(tmp_path / "c.xlsx", data_only=True)["Comps"]
    assert out["errors"] == [] and ws["G6"].value == ws["E6"].value == "n/m" and out["companies"][1]["pe"] is None


def test_comps_refuses_to_mix_lenders(tmp_path, monkeypatch):
    peers(monkeypatch, lambda co: setattr(co, "is_financial", co.symbol == "B"))
    with pytest.raises(data.DataError, match="Company B"):
        sheets.comps(list("TABC"), tmp_path / "c.xlsx")


def test_results_and_snapshot(capsys):
    _, r = run(capsys, "results", "DEMO")
    assert r["quarter"] == "Q4 FY26" and r["compared_with"] == {"year_ago": "Q4 FY25", "previous": "Q3 FY26"}
    assert r["lines"]["Revenue"]["yoy"] == pytest.approx(13500 / 11900 - 1, abs=1e-4)
    _, s = run(capsys, "snapshot", "DEMO")
    assert s["annual"]["FY26"]["revenue"] == 13500 and s["unit"] == "INR crore"


def test_errors_are_json(capsys):
    code, out = run(capsys, "results", "500325", "--market", "BSE")
    assert code == 1 and "BSE symbol" in out["error"]


def test_skills_are_well_formed():
    found = sorted(p.parent.name for p in PLUGIN.glob("skills/*/SKILL.md"))
    assert found == ["comps", "data-pack", "dcf", "initiate", "market-data", "one-pager", "results", "screen", "watchlist"]
    for name in found:
        text = (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert re.match(rf"---\nname: {name}\ndescription: .{{80,1024}}\n", text), name
        for command in re.findall(r"india\.py\" (\w+)", text):
            assert command in ("snapshot", "results", "comps", "dcf", "screen", "watch")


def test_agents_are_well_formed():
    tools = {}
    for path in sorted(PLUGIN.glob("agents/*.md")):
        text = path.read_text(encoding="utf-8")
        head = re.match(r"---\nname: ([a-z-]+)\ndescription: (.{80,1024})\n(?:tools: (.+)\n)?---\n\n", text)
        assert head and head[1] == path.stem
        tools[path.stem] = head[3]
    assert set(tools) == {"equity-analyst", "filings-reader", "numbers-checker", "thesis-challenger"}
    assert tools["filings-reader"] == "Read, Grep, Glob"  # it reads untrusted documents, so it can't act on them
    assert all("Write" not in tools[a] and "Edit" not in tools[a] for a in ("numbers-checker", "thesis-challenger"))


def test_screen_command(capsys, monkeypatch):
    from quantkit import screener
    seen = {}

    def fake(filters, exchange, limit):
        seen.update(filters=filters, exchange=exchange, limit=limit)
        return {"total": 1, "rows": [{"symbol": "DEMO", "name": "Demo"}], "filters": filters, "exchange": exchange}
    monkeypatch.setattr(screener, "screen", fake)
    monkeypatch.setattr(screener, "coverage", lambda e: {"listed": 10, "with_market_value": 7})
    code, out = run(capsys, "screen", "--preset", "Deep value", "--filter", "pe=:8", "--check", "5")
    assert code == 0 and seen["filters"]["pe"] == (None, 8) and seen["filters"]["pb"] == (0.1, 1.5)  # the filter overrides the preset
    assert out["checked"][0]["status"] in ("confirmed", "doubtful") and out["cannot_see"].startswith("3 of 10")
    assert "roe" in run(capsys, "screen", "--list")[1]["filters"]
    assert run(capsys, "screen", "--preset", "Magic")[0] == 1


@pytest.mark.parametrize("text", ["pe", "pe=5", "pe=a:b", "pe=1:2:3"])
def test_badly_written_filters(text):
    with pytest.raises(SystemExit):
        india.main(["screen", "--filter", text])


def test_watch_command(capsys):
    code, out = run(capsys, "watch", "DEMO", "--days", "21")
    assert code == 0 and out["stocks"][0]["symbol"] == "DEMO" and out["nifty"] is None  # offline, so no index
