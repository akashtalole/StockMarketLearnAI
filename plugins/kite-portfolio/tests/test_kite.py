"""Offline tests. The read-only check gets the most attention: it protects real money."""
import io
import json
import pathlib
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

PLUGIN = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PLUGIN / "scripts"), str(PLUGIN / "hooks")]

import read_only  # noqa: E402
import review  # noqa: E402
from quantkit import data  # noqa: E402

HOOK = json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"]["PreToolUse"][0]
COMMAND = HOOK["hooks"][0]["command"]
READS = [(t, m) for t, modes in read_only.ALLOWED.items() for m in (modes or [None])]
# Every mode in Kite MCP's published reference that changes an account.
WRITES = [("orders", "place"), ("orders", "modify"), ("orders", "cancel"), ("gtt", "place"), ("gtt", "modify"), ("gtt", "delete"), ("alerts", "create"), ("alerts", "modify"), ("alerts", "delete")]


def hook(name, args, env=None):
    done = subprocess.run(["bash", "-c", COMMAND], input=json.dumps({"tool_name": name, "tool_input": args}), capture_output=True, text=True, env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PLUGIN_ROOT": str(PLUGIN), **(env or {})})
    denied = done.returncode == 2 or '"deny"' in done.stdout
    return denied, done


@pytest.mark.parametrize("tool, mode", WRITES)
def test_the_hook_blocks_every_change(tool, mode):
    denied, done = hook(f"mcp__plugin_kite-portfolio_kite__{tool}", {"mode": mode, "tradingsymbol": "INFY"})
    assert denied and "read-only" in done.stdout


@pytest.mark.parametrize("tool, mode", READS)
def test_reads_are_allowed(tool, mode):
    assert read_only.refusal(f"mcp__kite__{tool}", {"mode": mode} if mode else {}) is None


@pytest.mark.parametrize("args", [{}, None, {"mode": "PLACE"}, {"mode": " place"}, {"mode": ["list", "place"]}, {"mode": None}, {"mode": "list "}, "place"])
def test_odd_order_calls_are_blocked(args):
    assert read_only.refusal("mcp__kite__orders", args)


def test_unknown_tools_are_blocked():
    assert "recognise" in read_only.refusal("mcp__kite__place_order", {})


def test_the_check_fails_closed():
    assert hook("mcp__kite__market", {"mode": "ltp"})[0] is False
    broken = subprocess.run(["bash", "-c", COMMAND], input="not json", capture_output=True, text=True, env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PLUGIN_ROOT": str(PLUGIN)})
    missing = subprocess.run(["/bin/bash", "-c", COMMAND], input="{}", capture_output=True, text=True, env={"PATH": "/nonexistent", "CLAUDE_PLUGIN_ROOT": str(PLUGIN)})
    assert broken.returncode == missing.returncode == 2  # 2 is the only exit code that blocks


@pytest.mark.parametrize("name, covered", [("mcp__kite__orders", True), ("mcp__plugin_kite-portfolio_kite__gtt", True), ("mcp__claude_ai_Kite__orders", True), ("mcp__claude_ai_Zerodha_Kite__alerts", True), ("Bash", False), ("mcp__github__orders", False)])
def test_which_connections_the_hook_covers(name, covered):
    import re
    assert bool(re.fullmatch(HOOK["matcher"], name)) is covered


def row(symbol, units, price, cost, **extra):
    return {"tradingsymbol": symbol, "exchange": "NSE", "isin": f"ISIN-{symbol}", "quantity": units, "t1_quantity": 0, "average_price": cost, "last_price": price, "day_change": 0, **extra}


def test_value_and_profit_by_hand():
    out = review.review([row("A", 10, 100, 80, day_change=2), row("B", 5, 200, 250, t1_quantity=5)], lookup=False)
    assert out["value"] == 3000 and out["profit"] == pytest.approx(200 - 500) and out["profit_pct"] == pytest.approx(-300 / 3300)
    assert out["today"] == 20 and out["today_pct"] == pytest.approx(20 / 2980)
    assert [h["symbol"] for h in out["holdings"]] == ["B", "A"] and out["largest_weight"] == pytest.approx(2 / 3)
    assert out["acts_like_equal_holdings"] == pytest.approx(1 / (4 / 9 + 1 / 9))


def test_the_same_share_on_two_exchanges_is_one_holding():
    out = review.review([row("A", 10, 100, 80), {**row("A", 10, 101, 90), "exchange": "BSE"}], lookup=False)
    assert out["holdings_count"] == 1 and out["value"] == 2010


def test_missing_costs_and_dead_shares():
    out = review.review([row("A", 10, 100, 80), row("DEMERGED", 10, 50, 0), row("DEAD", 10, 0, 40), row("SOLD", 0, 10, 9)], lookup=False)
    assert out["value"] == 1500 and out["profit"] == 200 and out["profit_pct"] == pytest.approx(.25)
    assert len(out["notes"]) == 3 and out["holdings"][1]["profit"] is None


@pytest.mark.parametrize("raw", [[], {"data": []}, {"status": "error"}, "x", [{"quantity": 1}], [row("A", "many", 1, 1)], [row("A", 0, 1, 1)]])
def test_bad_input_is_explained(raw):
    with pytest.raises(data.DataError):
        review.review(raw, lookup=False)


def test_kite_response_shapes():
    rows = [row("A", 1, 1, 1)]
    assert review.rows_from({"data": rows}) == review.rows_from({"data": {"holdings": rows}, "pagination": {}}) == rows


def test_risk_and_sectors(monkeypatch):
    idx, rng = pd.bdate_range("2024-01-01", periods=500), np.random.default_rng(0)
    m = rng.normal(0, .01, 500)
    make = lambda b, s: pd.Series(100 * np.cumprod(1 + b * m + rng.normal(0, s, 500)), index=idx)  # noqa: E731
    series = {"A.NS": make(1, .001), "B.NS": make(2, .001), "^NSEI": pd.Series(100 * np.cumprod(1 + m), index=idx)}
    asked = []

    def prices(symbol, period):
        asked.append(symbol)
        if symbol not in series:
            raise data.DataError("none")
        return data.Prices(symbol, symbol, "INR", pd.DataFrame({"Close": series[symbol]}), "test")

    def company(symbol):
        if symbol == "GOLDBEES.NS":
            raise data.DataError("a fund has no accounts")
        return data.demo_company()
    monkeypatch.setattr(data, "get_prices", prices)
    monkeypatch.setattr(data, "get_company", company)
    out = review.review([row("A", 1, 100, 90), row("B", 1, 100, 90), row("GOLDBEES", 1, 50, 40)])
    r = out["risk"]
    assert r["covers_weight"] == pytest.approx(.8) and r["beta_to_nifty"] == pytest.approx(1.5, abs=.05)
    assert r["share_of_risk"]["B"] == pytest.approx(2 / 3, abs=.03) and sum(r["share_of_risk"].values()) == pytest.approx(1)
    assert out["sectors"]["Industrials"] == pytest.approx(.8) and out["portfolio_pe"]["covers_weight"] == pytest.approx(.8)
    assert set(asked) == {"A.NS", "B.NS", "GOLDBEES.NS", "^NSEI"}


def test_command_line(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps([row("A", 1, 2, 1)])))
    assert review.main(["--no-lookup"]) == 0 and json.loads(capsys.readouterr().out)["value"] == 2
    monkeypatch.setattr("sys.stdin", io.StringIO("{oops"))
    assert review.main([]) == 1 and "JSON" in json.loads(capsys.readouterr().out)["error"]
