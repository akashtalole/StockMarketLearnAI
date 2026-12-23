"""Turns quantkit results into what each page shows. Pure functions, no Reflex state."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from quantkit import backtest as bt
from quantkit import data, patterns, screener, signals, volatility, watch
from quantkit import fundamentals as fun
from quantkit import indicators as ind
from quantkit import portfolio as pf
from quantkit import valuation as val

from . import charts
from .format import NONE, Cell, Stat, big, num, ok, pct, price, shade, table, tone, value

OVERLAYS = ["Moving averages", "Bollinger Bands", "Supertrend", "Ichimoku cloud", "VWAP from the swing low"]
WINDOWS = {"6 months": 126, "1 year": 252, "All": 100_000}
STOPS = "Strategies trade at the next day's open, and pay the cost on each side."


def head(p: data.Prices) -> dict:
    c = p.frame["Close"]
    move = float(c.iloc[-1] / c.iloc[-2] - 1)
    return {"title": p.name, "subtitle": f"{p.symbol} · {p.source} · to {c.index[-1]:%d %b %Y}", "last": price(float(c.iloc[-1]), p.currency), "move": pct(move, 2, True), "move_tone": tone(move)}


# ------------------------------------------------------------------ technical

def _overlay(df: pd.DataFrame, choice: str) -> dict[str, pd.Series]:
    c = df["Close"]
    if choice == "Bollinger Bands":
        b = ind.bollinger(c)
        return {"Upper band": b.upper, "20-day average": b.mid, "Lower band": b.lower}
    if choice == "Supertrend":
        st = ind.supertrend(df)
        return {"Rising support": st.line.where(st.side > 0), "Falling resistance": st.line.where(st.side < 0)}
    if choice == "Ichimoku cloud":
        i = ind.ichimoku(df)
        return {"Base line (26)": i.kijun, "Cloud edge A": i.span_a, "Cloud edge B": i.span_b}
    if choice == "VWAP from the swing low":
        start = df["Low"].tail(252).idxmin()
        return {f"VWAP since {start:%d %b %Y}": ind.anchored_vwap(df, start)}
    return {"50-day average": ind.sma(c, 50), "200-day average": ind.sma(c, 200)}


def technical(symbol: str, period: str, overlay: str, window: str) -> dict:
    p = data.get_prices(symbol, period)
    df, cur, n = p.frame, p.currency, WINDOWS[window]
    c = df["Close"]
    s, zones = signals.composite(df), patterns.levels(df)
    last, rng = float(c.iloc[-1]), float(ind.atr(df).iloc[-1])
    g, est = volatility.garch(c), volatility.estimators(df)
    prof = ind.volume_profile(df.tail(n))
    fib, piv = patterns.fibonacci(df), ind.pivots_cpr(df)
    squeezed, h = bool(ind.squeeze(df).iloc[-1]), ind.hurst(c)
    traded = df["Volume"].tail(60).sum() > 0
    study = patterns.pattern_study(df)
    vote = {1: ("Bullish", "good"), 0: ("Neutral", ""), -1: ("Bearish", "bad")}
    return {
        **head(p), "score": round(s["score"]), "score_text": num(s["score"], 0, True), "label": s["label"], "score_tone": tone(s["score"]) if abs(s["score"]) >= 20 else "",
        "groups": [Stat(k, num(v, 0, True), f"{signals.WEIGHTS[k]:.0%} of the score", tone(v)) for k, v in s["groups"].items()],
        "checks": table(["Check", "Vote", "Reading"], [[x["name"], Cell(*vote[x["vote"]]), x["reading"].replace("-", "−") if x["reading"][:1] == "-" else x["reading"]] for x in s["checks"]]),
        "stats": [
            Stat("Average daily range (ATR)", price(rng, cur), f"{rng / last:.1%} of price"),
            Stat("Volatility forecast", pct(g["average"]), f"GARCH, next 21 days. Long-run {g['long_run']:.1%}"),
            Stat("Squeeze", "On" if squeezed else "Off", "Volatility is compressed" if squeezed else "Bands are at normal width"),
            Stat("Hurst exponent", num(h), "Trending" if h > .55 else "Mean-reverting" if h < .45 else "Close to a random walk"),
        ],
        "chart": charts.price(df.tail(n), {k: x.tail(n) for k, x in _overlay(df, overlay).items()}, zones, ind.rsi(c).tail(n), overlay == "Ichimoku cloud"),
        "profile": charts.profile(prof, last), "has_volume": bool(traded),
        "vol_chart": charts.volatility(est.tail(min(n, 504)), g["path"]), "cone_chart": charts.cone(volatility.cone(c)),
        "levels": table(["Level", "Price", "From here", "Touches"], [[z["role"], price(z["price"], cur), pct(z["distance"], 1, True), z["touches"]] for z in zones]),
        "pivots": table(["Next session", "Price"], [[k, price(x, cur)] for k, x in piv.items()]),
        "fibs": table([f"Retracement of the {'rise' if fib['rising'] else 'fall'}", "Price"], [[f"{k:.1%}", price(x, cur)] for k, x in fib["levels"].items()]),
        "patterns": table(["Pattern", "Points", "Last seen", "Times", "Average 5-day move", "Edge over average", "Went the right way"],
                          [[r["pattern"], Cell(*vote[r["side"]]), f"{r['last']:%d %b %Y}", r["count"], pct(r["mean"], 2, True),
                            Cell(pct(r["edge"], 2, True), tone(r["edge"]) if r["enough"] else ""), pct(r["hit"], 0) if r["enough"] else "Too few to say"] for r in study]),
    }


# ------------------------------------------------------------------ backtest

def _setting(x) -> str:
    return f"{x:g}"


def backtest(symbol: str, period: str, name: str, a: float, b: float, cost: float) -> dict:
    s = bt.STRATEGIES[name]
    for x, (low, high), label in zip((a, b), s.limits, s.labels):
        if not low <= x <= high:
            raise data.DataError(f"{label} must be between {low:g} and {high:g}.")
    if not s.valid(a, b):
        raise data.DataError(f"{s.labels[0]} must be shorter than {s.labels[1].lower()}.")
    if not 0 <= cost <= 200:
        raise data.DataError("Cost must be between 0 and 200 basis points.")
    whole = lambda x: int(x) if float(x).is_integer() else x  # noqa: E731
    a, b = whole(a), whole(b)
    p = data.get_prices(symbol, period)
    df = p.frame
    if len(df) < 400:
        raise data.DataError("A backtest needs at least two years of prices. Choose a longer period.")
    run = bt.simulate(df, s.rule(df, a, b), cost)
    if not run["position"].any():
        raise data.DataError("These settings never triggered a trade in this period. Try different settings.")
    ret, listed = run["ret"], bt.trades(df, run, cost)
    # Buy and hold on the same footing: in at the second day's open, one entry cost.
    hold = bt.simulate(df, pd.Series(1.0, index=df.index), cost)["ret"]
    m, mh, closed = bt.metrics(ret), bt.metrics(hold), listed[~listed["open"]]["ret"]
    grid = bt.grid_search(df, name, cost)
    wf, boot = bt.walk_forward(grid["runs"]), bt.bootstrap(ret)
    curves = {"Strategy": (1 + ret).cumprod(), "Buy and hold": (1 + hold).cumprod()}
    drops = {"Strategy": bt.drawdown(ret), "Buy and hold": bt.drawdown(hold)}
    rows = [("Yearly return", "cagr", pct), ("Volatility", "vol", pct), ("Sharpe ratio", "sharpe", num), ("Sortino ratio", "sortino", num), ("Worst drawdown", "max_dd", pct), ("Return / drawdown", "calmar", num)]
    columns, compare = ["Measure", "Strategy", "Buy and hold"], [[t, f(m[k]), f(mh[k])] for t, k, f in rows]
    walk_rows, walk_stat = [], Stat("Walk-forward Sharpe", NONE, "Needs over 2.5 years of prices")
    if wf:
        mw, window = bt.metrics(wf["ret"]), hold[wf["ret"].index]
        base = bt.metrics(window)
        walk_stat = Stat("Walk-forward Sharpe", num(mw["sharpe"]), f"Unseen data. Buy and hold: {num(base['sharpe'])}", tone(mw["sharpe"] - base["sharpe"]))
        walk_rows = [[f"{x['from']:%b %Y} to {x['to']:%b %Y}", " / ".join(map(_setting, x["params"])), num(x["train_sharpe"]), Cell(num(x["test_sharpe"]), tone(x["test_sharpe"]))] for x in wf["picks"]]
        # Start the unseen-data curve level with the strategy, so they can be compared.
        curves["Walk-forward (unseen data)"] = (1 + wf["ret"]).cumprod() * curves["Strategy"].shift().fillna(1)[wf["ret"].index[0]]
        drops["Walk-forward (unseen data)"] = bt.drawdown(wf["ret"])
    t = grid["table"]
    luck = grid["deflated"]
    win, loss = closed[closed > 0], closed[closed <= 0]
    psr = bt.probabilistic_sharpe(ret)
    beats = m["sharpe"] > mh["sharpe"]
    if luck < .95:
        verdict = f"Don't trust the best setting. After trying {grid['trials']} combinations, there's only a {luck:.0%} chance its edge is more than luck. The usual bar is 95%."
    else:
        verdict = f"The best of {grid['trials']} settings clears the test for luck ({luck:.0%}). That's encouraging, but it's one stock and one period."
    return {
        **head(p), "about": f"{s.about} {STOPS}", "verdict": verdict, "verdict_tone": "good" if luck >= .95 else "bad",
        "stats": [
            Stat("Yearly return", pct(m["cagr"]), f"Buy and hold: {pct(mh['cagr'])}", tone(m["cagr"] - mh["cagr"])),
            Stat("Sharpe ratio", num(m["sharpe"]), f"Buy and hold: {num(mh['sharpe'])}", "good" if beats else "bad"),
            Stat("Worst drawdown", pct(m["max_dd"]), f"Buy and hold: {pct(mh['max_dd'])}", tone(m["max_dd"] - mh["max_dd"])),
            walk_stat,
            Stat("Chance the Sharpe is above zero", pct(psr, 0), "Adjusted for skew and fat tails"),
            Stat("Trades", str(len(listed)), f"Won {pct(float((closed > 0).mean()) if len(closed) else float('nan'), 0)} · invested {pct(float(run['position'].mean()), 0)} of the time"),
        ],
        "chart": charts.equity(curves, drops), "boot_chart": charts.bands(boot["bands"], df.index),
        "boot_note": f"In {boot['loss_chance']:.0%} of 1,000 reshuffled histories the strategy lost money. The middle 90% of yearly returns ran from {pct(np.percentile(boot['cagr'], 5))} to {pct(np.percentile(boot['cagr'], 95))}, "
                     f"and one in twenty had a drawdown deeper than {pct(np.percentile(boot['max_dd'], 5), 0)}.",
        "compare": table(columns, compare),
        "grid": table([f"{s.labels[0]} ↓  {s.labels[1]} →", *map(_setting, t.columns)],
                      [[Cell(_setting(i), strong=True), *[Cell(num(x), bg=shade(x, 1.5), strong=(i, j) == grid["best"]) for j, x in t.loc[i].items()]] for i in t.index]),
        "walk": table(["Period", "Settings", "Sharpe in training", "When traded"], walk_rows),
        "trades": table(["Bought", "Sold", "Days held", "Return"], [[f"{x.entry:%d %b %Y}", "Still open" if x.open else f"{x.exit:%d %b %Y}", x.days, Cell(pct(x.ret, 1, True), tone(x.ret))] for x in listed.tail(12)[::-1].itertuples()]),
        "trade_note": f"Average win {pct(win.mean() if len(win) else float('nan'))}, average loss {pct(loss.mean() if len(loss) else float('nan'))}. Latest 12 shown.",
    }


# ------------------------------------------------------------------ fundamentals

def company_head(co: data.Company) -> dict:
    return {"title": co.name, "subtitle": f"{co.symbol} · {co.sector} · {co.industry} · {co.source}", "last": price(co.price, co.currency), "notes": co.notes}


def fundamentals(symbol: str) -> dict:
    co = data.get_company(symbol)
    s, r, m, cur = co.statements, fun.ratios(co), fun.multiples(co), co.currency
    piot, alt, ben = fun.piotroski(co), fun.altman(co), fun.beneish(co)
    years = [f"FY{d.year % 100:02d}" for d in r.index]
    rows = []
    for group, items in fun.RATIOS.items():
        for key, (label, kind, better) in items.items():
            if r[key].isna().all():
                continue
            change = r[key].iloc[-1] - r[key].iloc[-2] if len(r) > 1 else float("nan")
            shown = [value(x, kind) for x in r[key]]
            word = NONE if not ok(change) or not better else "Same" if shown[-1] == shown[-2] else "Better" if change * better > 0 else "Worse"
            rows.append([label, *shown, Cell(word, {"Better": "good", "Worse": "bad"}.get(word, ""))])
    dp = fun.dupont(co)
    kinds = {"Asset turnover": "x", "Leverage": "x"}
    unit, name = (1e7, "₹ crore") if cur == "INR" else (1e9, f"{cur} billion")
    skipped = "Not calculated for banks, insurers and lenders: their balance sheets work differently."
    short = "Not enough data to calculate."
    empty = Stat("", NONE, skipped if co.is_financial else short)
    points = lambda parts, k: table(["Part", "Value", "Points"], [[x["name"], num(x[k]), num(x["points"], 2, True)] for x in parts])  # noqa: E731
    return {
        **company_head(co), "chart": charts.yearly(s, r, unit, name),
        "stats": [
            Stat("Market value", big(co.market_cap, cur)), Stat("P/E", num(m["pe"], 1), f"Earnings yield {pct(m['earnings_yield'])}"), Stat("P/B", num(m["pb"], 1)),
            Stat("EV / EBITDA", num(m["ev_ebitda"], 1)), Stat("Free cash flow yield", pct(m["fcf_yield"])), Stat("Dividend yield", pct(m["dividend_yield"])),
            Stat("Revenue growth", pct(fun.growth_rate(s.revenue)), f"Per year, {years[0]} to {years[-1]}"), Stat("Profit growth", pct(fun.growth_rate(s.net_income)), f"Per year, {years[0]} to {years[-1]}"),
        ],
        "ratios": table(["Ratio", *years, "Latest change"], rows),
        "dupont": table(["Driver", *years], [[Cell(k, strong=k == "ROE"), *[Cell(value(x, kinds.get(k, "pct")), strong=k == "ROE") for x in dp[k]]] for k in dp if dp[k].notna().any()]),
        "piotroski": Stat("Piotroski F-score", f"{piot['score']} of {piot['of']}", piot["label"], {"Strong": "good", "Weak": "bad"}.get(piot["label"], "")) if piot else replace(empty, label="Piotroski F-score"),
        "piotroski_table": table(["Test", "Reading", "Result"], [[x["name"], x["reading"], Cell("Pass", "good") if x["passed"] else Cell("Fail", "bad")] for x in piot["tests"]] if piot else []),
        "altman": Stat("Altman Z″-score", num(alt["score"]), alt["label"], {"Safe zone": "good", "Distress zone": "bad"}.get(alt["label"], "")) if alt else replace(empty, label="Altman Z″-score"),
        "altman_table": points(alt["parts"], "ratio") if alt else table([], []),
        "beneish": Stat("Beneish M-score", num(ben["score"]), ben["label"] + (f". {len(ben['missing'])} missing input(s) set to neutral" if ben["missing"] else ""), "good" if ben["score"] <= -1.78 else "bad") if ben else replace(empty, label="Beneish M-score"),
        "beneish_table": points(ben["parts"], "value") if ben else table([], []),
    }


def peers(symbols: list[str]) -> dict:
    """Side-by-side multiples. A symbol that fails is reported, not fatal."""
    from concurrent.futures import ThreadPoolExecutor

    def one(symbol):
        try:
            co = data.get_company(symbol)
            return co, fun.multiples(co), fun.ratios(co).iloc[-1]
        except data.DataError as error:
            return str(error)
    with ThreadPoolExecutor(max_workers=5) as pool:
        found = list(pool.map(one, symbols))
    good = [x for x in found if not isinstance(x, str)]
    if not good:
        raise data.DataError(next(x for x in found if isinstance(x, str)))
    items = [("P/E", lambda c, m, r: m["pe"], lambda x: num(x, 1), -1), ("P/B", lambda c, m, r: m["pb"], lambda x: num(x, 1), -1), ("EV/EBITDA", lambda c, m, r: m["ev_ebitda"], lambda x: num(x, 1), -1),
             ("ROE", lambda c, m, r: r.roe, pct, 1), ("Operating margin", lambda c, m, r: r.operating_margin, pct, 1), ("Debt / equity", lambda c, m, r: r.debt_equity, num, -1),
             ("Sales growth", lambda c, m, r: fun.growth_rate(c.statements.revenue), pct, 1), ("Dividend yield", lambda c, m, r: m["dividend_yield"], pct, 1)]
    grid = np.array([[get(*g) for _, get, _, _ in items] for g in good], dtype=float)
    rows = []
    for i, (co, _, _) in enumerate(good):
        cells = [Cell(co.name, strong=True), big(co.market_cap, co.currency)]
        for j, (_, _, show, better) in enumerate(items):
            col = grid[:, j]
            known = col[np.isfinite(col)]
            best = len(known) > 1 and ok(col[i]) and col[i] == (known.max() if better > 0 else known.min())
            cells.append(Cell(show(col[i]), "good" if best else ""))
        rows.append(cells)
    unusual = [f"{co.name}'s annual accounts don't match its recent figures, so its ratios may mislead; open it above for details." for co, _, _ in good if any(n.startswith(("Treat", "Check")) for n in co.notes)]
    return {"peer_table": table(["Company", "Market value", *[x[0] for x in items]], rows), "peer_note": " ".join([x for x in found if isinstance(x, str)] + unusual)}


# ------------------------------------------------------------------ valuation

def valuation_inputs(symbol: str, risk_free: float, premium: float) -> dict:
    """Starting assumptions in percent, for the sliders."""
    co = data.get_company(symbol)
    b = val.company_beta(co)
    k = val.cost_of_capital(co, b["adjusted"], risk_free / 100, premium / 100)
    out = {"beta": round(b["adjusted"], 2), "beta_note": f"Raw {b['raw']:.2f} against the {b['index']}, {b['weeks']} weeks" if b["weeks"] else "Assumed for the demo", "is_lender": co.is_financial}
    if not co.is_financial:
        a = val.starting_assumptions(co, k["wacc"], risk_free / 100)
        out.update(growth=round(a.growth * 100, 1), margin=round(a.margin * 100, 1), wacc=round(a.wacc * 100, 1), terminal=round(a.terminal * 100, 1), turns=round(a.sales_to_capital, 2))
    return out


def valuation(symbol: str, beta: float, risk_free: float, premium: float, growth: float, margin: float, wacc: float, terminal: float, turns: float) -> dict:
    co = data.get_company(symbol)
    cur, k = co.currency, val.cost_of_capital(co, beta, risk_free / 100, premium / 100)
    checks = val.cross_checks(co, k["ke"], k["wacc"])
    gap = lambda x: Cell(pct(x / co.price - 1, 0, True), tone(x - co.price))  # noqa: E731
    out = {**company_head(co), "checks": table(["Method", "Value per share", "Against price", "What it assumes"], [[c["name"], price(c["value"], cur), gap(c["value"]), c["about"]] for c in checks])}
    capital = [Stat("Cost of equity", pct(k["ke"]), f"{risk_free:g}% + {beta:.2f} × {premium:g}%")]
    if co.is_financial:
        v = checks[0]["value"]
        return {**out, "capital": capital, "stats": [Stat("Residual income value", price(v, cur), f"{pct(v / co.price - 1, 0, True)} against the price", tone(v - co.price)), Stat("Price", price(co.price, cur))],
                "implied": "This is a bank, insurer or lender. Its debt is raw material, not funding, so a cash flow DCF would mislead. It's valued on book value and returns above the cost of equity instead."}
    a = val.Assumptions(growth / 100, margin / 100, k["tax"], turns, wacc / 100, terminal / 100, wacc / 100 + 0.02)
    d, mc, grid, need = val.dcf(co, a), val.monte_carlo(co, a), val.sensitivity(co, a), val.reverse_dcf(co, a)
    roic = val.new_capital_return(a)
    if need is not None:
        implied = f"Today's price assumes revenue grows about {pct(need)} a year for five years, at your margin and discount rate. You assumed {pct(a.growth)}."
    elif d["value"] < co.price:
        implied = f"No growth rate up to 60% justifies today's price with these settings. New capital earns {pct(roic)} after tax against a {pct(a.wacc)} discount rate" + (", so growing faster lowers the value. The market must expect better margins, better returns on capital or a lower discount rate." if roic < a.wacc else ".")
    else:
        implied = "Even shrinking 20% a year would justify today's price with these settings. Check whether the assumptions are too generous."
    lows = [("DCF, 5th to 95th percentile", mc["p5"], mc["p95"], d["value"]), ("DCF, discount rate ±1 point", grid.iloc[3, 2], grid.iloc[1, 2], d["value"])]
    lows = [r for r in lows if all(map(ok, r[1:]))] + [(c["name"], c["value"], c["value"], c["value"]) for c in checks]
    t = d["table"]
    return {
        **out, "implied": implied,
        "capital": [*capital, Stat("Cost of debt", pct(k["kd"]), "Before tax, from interest paid"), Stat("Calculated WACC", pct(k["wacc"]), f"{k['equity_weight']:.0%} equity"), Stat("Tax rate", pct(k["tax"]), "Last three years"),
                    Stat("Return on new capital", pct(roic), "Above the discount rate: growth adds value" if roic > a.wacc else "Below the discount rate: growth destroys value", "good" if roic > a.wacc else "bad")],
        "stats": [Stat("DCF value per share", price(d["value"], cur), f"{pct(d['value'] / co.price - 1, 0, True)} against the price", tone(d["value"] - co.price)), Stat("Price", price(co.price, cur)),
                  Stat("Chance value beats price", pct(mc["above_price"], 0), "Across 10,000 simulations"), Stat("Growth the price implies", pct(need) if need is not None else "Out of range", "Reverse DCF"),
                  Stat("From terminal value", pct(d["tv_share"], 0), "Share resting on years after 10")],
        "mc_chart": charts.distribution(mc["values"], co.price, mc["p50"]), "range_chart": charts.ranges(lows, co.price),
        "grid": table(["Discount rate ↓  Terminal growth →", *[pct(x) for x in grid.columns]], [[Cell(pct(i), strong=True), *[Cell(price(x, cur), bg=shade(x / co.price - 1, 0.6) if ok(x) else "transparent", strong=(r, c) == (2, 2)) for c, x in enumerate(row)]] for r, (i, row) in enumerate(zip(grid.index, grid.to_numpy()))]),
        "forecast": table(["Year", "Growth", "Margin", "Revenue", "Profit after tax", "Reinvested", "Free cash flow"], [[i, pct(x.growth), pct(x.margin), *[big(x[c], cur) for c in ("revenue", "nopat", "reinvest", "fcff")]] for i, x in t.iterrows()]),
        "bridge": table(["From business value to share value", ""], [["Cash flows, years 1 to 10", big(d["pv"], cur)], ["Terminal value", big(d["pv_tv"], cur)], ["Less debt", big(-d["debt"], cur)], ["Less minority interests", big(-d["minority"], cur)],
                         ["Plus cash", big(d["cash"], cur)], [Cell("Equity value", strong=True), Cell(big(d["value"] * co.shares, cur), strong=True)], ["Shares", f"{co.shares / 1e7:,.1f} crore" if cur == "INR" else f"{co.shares / 1e6:,.0f}M"]]),
    }


# ------------------------------------------------------------------ pairs and portfolio

def short(symbol: str) -> str:
    return symbol.removesuffix(".NS").removesuffix(".BO")


def pairs(symbols: list[str], period: str) -> dict:
    closes = data.get_closes(symbols, period).rename(columns=short)
    r = pf.pair(closes)
    linked, z = r["p_value"] < .05, r["now"]
    if not linked:
        verdict = f"No reliable link. The Engle-Granger p-value is {r['p_value']:.2f}, above 0.05, so the gap between these stocks may never close. A stretched spread here isn't a signal."
    elif abs(z) >= 2.5:
        rich, cheap = (r["y"], r["x"]) if z > 0 else (r["x"], r["y"])
        verdict = f"Linked and stretched. {rich} is expensive relative to {cheap}, by {abs(z):.1f} standard errors. Pair traders watch for the gap to close, and for the link to break."
    else:
        verdict = f"Linked, but not stretched. The spread is {abs(z):.1f} standard errors from its average, inside the usual ±2.5 band."
    return {
        "verdict": verdict, "verdict_tone": "good" if linked else "bad", "subtitle": f"{closes.index[0]:%d %b %Y} to {closes.index[-1]:%d %b %Y}, {len(closes)} shared days",
        "stats": [Stat("Cointegration p-value", num(r["p_value"], 3), "Below 0.05 means linked", "good" if linked else "bad"), Stat("Spread now", num(z, 2, True), "Standard errors from average"),
                  Stat("Half-life", f"{r['half_life']:.0f} days" if ok(r["half_life"]) else NONE, "Time for half the gap to close"), Stat("Return correlation", num(r["corr"]), "Not the same as being linked"), Stat("Fit (R²)", num(r["r2"]))],
        "equation": f"{r['y']} = {num(r['intercept'])} + {num(r['beta'], 3)} × {r['x']}. For each share of {r['y']}, hedge with {num(r['beta'], 2)} of {r['x']}. {r['y']} is on the left because that direction gives the lower error ratio ({r['error_ratio']:.3f}).",
        "z_chart": charts.zscore(r["z"]), "price_chart": charts.compare(closes),
    }


def portfolio(symbols: list[str], period: str, risk_free: float, cap: float) -> dict:
    closes = data.get_closes(symbols, period).rename(columns=short)
    p = pf.optimise(closes, risk_free / 100, cap / 100)
    rows, corr = p["portfolios"], p["corr"]
    singles = {c: (float(np.sqrt(p["cov"].loc[c, c])), float(p["mu"][c])) for c in closes}
    risk = []
    for name, x in rows.items():
        t = pf.tail_risk((p["returns"] * pd.Series(x["weights"])).sum(axis=1))
        risk.append([Cell(name, strong=True), pct(x["ret"]), pct(x["vol"]), num(x["sharpe"]), num(x["diversification"]), pct(t["historical"], 2), pct(t["cornish_fisher"], 2), pct(t["shortfall"], 2), pct(t["worst"])])
    names = list(rows)
    return {
        "subtitle": f"{closes.index[0]:%d %b %Y} to {closes.index[-1]:%d %b %Y}, {len(closes)} shared days", "chart": charts.frontier(p["frontier"], rows, singles),
        "weights": table(["Stock", *names], [[Cell(c, strong=True), *[Cell(pct(rows[k]["weights"][c], 0), bg=shade(rows[k]["weights"][c], 0.6)) for k in names]] for c in closes]),
        "shares": table(["Share of risk", *names], [[Cell(c, strong=True), *[Cell(pct(rows[k]["risk"][c], 0), bg=shade(rows[k]["risk"][c], 0.6)) for k in names]] for c in closes]),
        "risk": table(["Portfolio", "Estimated return", "Volatility", "Sharpe", "Diversification", "VaR 95%", "VaR 95%, tail-adjusted", "Expected shortfall", "Worst day"], risk),
        "corr": table(["Correlation", *corr.columns], [[Cell(i, strong=True), *[Cell(num(x), bg=shade(x, 1) if i != j else "transparent") for j, x in corr.loc[i].items()]] for i in corr.index]),
    }


# ------------------------------------------------------------------ screener and watchlist

CHECKED = {"confirmed": ("Fits", "good"), "doubtful": ("Doubtful", "bad"), "unchecked": ("No accounts", "")}


def screen(filters: dict, exchange: str, check: bool) -> dict:
    """Matches for the filters. With `check`, the first 15 are recalculated from their accounts."""
    r, cover = screener.screen(filters, exchange), screener.coverage(exchange)
    if not r["rows"]:
        raise data.DataError("No company passes all of these filters. Loosen one of them.")
    checks = {c["symbol"]: c for c in screener.verify([x["symbol"] for x in r["rows"][:15]], filters)} if check else {}
    rows = []
    for x in r["rows"]:
        c = checks.get(x["symbol"])
        why = "" if not c else "; ".join(c["misses"]) or ("Figures may be distorted" if c["warnings"] else "")
        verdict = ([Cell(*CHECKED[c["status"]]), why] if c else ["Not checked", ""]) if check else []
        rows.append([Cell(short(x["symbol"]), strong=True), *verdict, x["name"], price(x["price"]), big(x["market_value"] * 1e7) if x["market_value"] else NONE, num(x["pe"], 1), num(x["pb"], 1), pct(x["dividend_yield"]), Cell(pct(x["year_change"], 0, True), tone(x["year_change"])), pct(x["from_high"], 0),
                     *([c["piotroski"] or NONE if c else NONE] if check else [])])
    shown, total = len(rows), r["total"]
    missing = cover["listed"] - cover["with_market_value"]
    return {"table": table(["Symbol", *(["Accounts", "Where it misses"] if check else []), "Company", "Price", "Market value", "P/E", "P/B", "Dividend yield", "1 year", "From 52-week high", *(["F-score"] if check else [])], rows),
            "summary": f"{total:,} {'company passes' if total == 1 else 'companies pass'}" + (f". The largest {shown} are shown" if total > shown else "") + ".", "criteria": " · ".join(screener.describe(r["filters"])),
            "gap": f"{missing:,} of {cover['listed']:,} {exchange} listings have no market value on Yahoo, so a size filter can't see them. Most are tiny, but large companies drop out at times. A company missing here hasn't necessarily failed."}


def watchlist(symbols: list[str], days: int) -> dict:
    w = watch.watch(symbols, days)
    rows, calm = [], []
    for s in w["stocks"]:
        if s["events"]:
            rows.append([Cell(short(s["symbol"]), strong=True), price(s["price"], s["currency"]), Cell(pct(s["day"], 1, True), tone(s["day"])), Cell(pct(s["period"], 1, True), tone(s["period"])), ". ".join(e["text"] for e in s["events"]) + "."])
        else:
            calm.append(f"{short(s['symbol'])} ({pct(s['period'], 1, True)})")
    n = w["nifty"]
    return {"table": table(["Stock", "Price", "Last session", f"{days} sessions", "What happened"], rows), "calm": f"Nothing unusual: {', '.join(calm)}." if calm else "", "problem": " ".join(w["failed"]),
            "subtitle": f"Nifty 50: {pct(n['day'], 1, True)} in the last session, {pct(n['period'], 1, True)} over {days} sessions" if n else "The Nifty 50 isn't available right now"}
