"""The six tools."""
from __future__ import annotations

import reflex as rx

from quantkit import backtest as bt
from quantkit import screener

from .components import BAD, GOOD, MUTED, body, columns, field, figure, grid_table, header, market_select, panel, period_select, shell, stat_grid, symbol_bar, tone_color, verdict
from .state import CUSTOM, DAYS, Backtest, Fundamentals, Pairs, Peers, Portfolio, Screener, Technical, Valuation, Watchlist
from .views import OVERLAYS, WINDOWS


def names_form(state, label: str, *extra, width: str = "24rem", button: str = "Analyse", period: bool = True) -> rx.Component:
    return rx.el.form(
        rx.flex(field(label, rx.input(name="names", default_value=state.names, width="100%", max_length=400), width=f"min({width}, 100%)"), market_select(),
                period_select(state.run) if period else rx.fragment(), *extra, rx.button(button, type="submit"), gap="0.75rem", wrap="wrap", align="end"),
        on_submit=state.submit)


def technical() -> rx.Component:
    s = Technical
    meter = rx.box(
        rx.box(position="absolute", left="50%", top="0", bottom="0", width="1px", background=MUTED),
        rx.box(position="absolute", top="-3px", width="12px", height="12px", border_radius="50%", border="2px solid #191919", margin_left="-6px",
               left=rx.Var.create(f"calc(50% + {s.score}% / 2)"), background=rx.match(s.score_tone, ("good", GOOD), ("bad", BAD), "#c2c2c2")),
        position="relative", height="6px", border_radius="3px", background="#383838", margin="0.9rem 0 0.4rem")
    return shell("/", symbol_bar(s.run), body(
        s, s.run, header(s, moved=True),
        columns(
            panel("Technical score", rx.flex(rx.text(s.score_text, size="8", weight="medium", color=tone_color(s.score_tone)), rx.text(s.label, size="4"), align="baseline", gap="0.75rem"), meter,
                  rx.flex(rx.text("−100 bearish", size="1", color=MUTED), rx.text("+100 bullish", size="1", color=MUTED), justify="between"),
                  rx.text("A summary of the checks below, not a forecast.", size="2", color=MUTED, margin_top="0.6rem")),
            rx.flex(stat_grid(s.groups, "7rem"), stat_grid(s.stats, "13rem"), direction="column", gap="0.6rem"), wide="22rem"),
        panel("Price", rx.flex(field("Overlay", rx.select(OVERLAYS, value=s.overlay, on_change=s.set_overlay)),
                               field("Showing", rx.segmented_control.root(*[rx.segmented_control.item(w, value=w) for w in WINDOWS], value=s.window, on_change=s.set_window)), gap="0.75rem", wrap="wrap", align="end", margin_bottom="0.75rem"),
              figure(s.chart, "Candlestick chart with overlay, support and resistance, volume and RSI")),
        columns(panel("What the score is made of", grid_table(s.checks, prose=True)),
                rx.flex(panel("Support and resistance", grid_table(s.levels), note="Prices where at least two swings turned, within half an average day's range."),
                        columns(panel("Pivots", grid_table(s.pivots)), panel("Fibonacci", grid_table(s.fibs)), wide="13rem"), direction="column", gap="1rem", min_width="0")),
        panel("Candlestick patterns on this stock", grid_table(s.patterns), note="What the stock did over the five days after each pattern, compared with its average five-day move. With fewer than 20 cases it's left uncoloured, because that's too few to judge."),
        columns(panel("Volatility", figure(s.vol_chart, "Realised volatility and GARCH forecast"), note="Rolling 21-day volatility, with a 21-day GARCH(1,1) forecast."),
                panel("Volatility cone", figure(s.cone_chart, "Current volatility against its history by window"), note="Is volatility high or low for this stock, at each horizon?")),
        rx.cond(s.has_volume, panel("Volume profile", figure(s.profile, "Volume traded at each price"), note="How much traded at each price over the period shown. Heavily traded prices often act as support or resistance.")),
    ))


def backtest() -> rx.Component:
    s = Backtest
    box = lambda label, value, change: field(label, rx.input(value=value, on_change=change, width="8.5rem", input_mode="decimal"))  # noqa: E731
    return shell("/backtest", symbol_bar(s.run, field("Strategy", rx.select(list(bt.STRATEGIES), value=s.strategy, on_change=s.set_strategy)),
                                         box(s.labels[0], s.param_a, s.set_param_a), box(s.labels[1], s.param_b, s.set_param_b), box("Cost per side (bps)", s.cost, s.set_cost)), body(
        s, s.run, header(s, moved=True), rx.text(s.about, size="2", color=MUTED), verdict(s.verdict, s.verdict_tone), stat_grid(s.stats),
        panel("Growth and drawdown", figure(s.chart, "Growth of one rupee and drawdown for the strategy, buy and hold, and walk-forward"), note="Log scale, after costs. Walk-forward picks its settings on the past two years only, then trades the next six months, over and over."),
        columns(panel("Every setting tried", grid_table(s.grid), note="Sharpe ratio by setting. A good strategy works across a neighbourhood; a lone bright cell is usually luck. The best is in bold."),
                panel("Against buy and hold", grid_table(s.compare))),
        columns(panel("Walk-forward periods", grid_table(s.walk), note="Settings that shone in training often fade when traded."), panel("Trades", grid_table(s.trades), note=s.trade_note)),
        panel("If history had shuffled differently", figure(s.boot_chart, "Range of outcomes from resampled returns"), note=s.boot_note),
    ))


def fundamentals() -> rx.Component:
    s = Fundamentals

    def score(stat, detail, about):
        return panel(about[0], rx.flex(rx.text(stat.value, size="7", weight="medium", color=tone_color(stat.tone)), rx.text(stat.note, size="2", color=MUTED), align="baseline", gap="0.6rem", wrap="wrap"),
                     rx.cond(detail.rows.length() > 0, rx.box(grid_table(detail), margin_top="0.75rem")), note=about[1])
    peers = Peers
    return shell("/fundamentals", symbol_bar(s.run, period=False), body(
        s, s.run, header(s), rx.foreach(s.notes, lambda n: rx.text(n, size="2", color=MUTED)), stat_grid(s.stats),
        panel("The record", figure(s.chart, "Revenue, profit, margins and returns by fiscal year")),
        columns(score(s.piotroski, s.piotroski_table, ("Piotroski F-score", "Nine yes-or-no tests of whether the business is improving. 7 or more is strong.")),
                rx.flex(score(s.altman, s.altman_table, ("Altman Z″-score", "Risk of financial distress. Above 2.6 is safe, below 1.1 is a warning.")),
                        score(s.beneish, s.beneish_table, ("Beneish M-score", "Do the accounts resemble those of companies that manipulated earnings? Above −1.78 deserves a closer look. It's a screen, not an accusation.")), direction="column", gap="1rem", min_width="0")),
        panel("Where return on equity comes from", grid_table(s.dupont), note="Five-step DuPont. The five drivers multiply to ROE on year-end equity, so you can see whether it's earned by margins, efficiency or debt."),
        panel("Ratios", grid_table(s.ratios), note="Returns and turnover use average balances. The last column says whether the latest year moved in the better direction."),
    ), rx.box(
        panel("Compare with peers", names_form(peers, "Two to six symbols", button="Compare", period=False),
              rx.cond(peers.error != "", rx.text(peers.error, color=BAD, size="2", margin_top="0.75rem", role="alert")),
              rx.cond(peers.loading, rx.flex(rx.spinner(), rx.text("Fetching each company", size="2", color=MUTED), gap="0.6rem", align="center", margin_top="0.75rem")),
              rx.cond(peers.ready, rx.box(grid_table(peers.peer_table), rx.text(peers.peer_note, size="2", color=MUTED, margin_top="0.5rem"), margin_top="0.75rem")),
              note="Green marks the best figure in each column: lowest for multiples and debt, highest for the rest."), margin_top="1rem"))


def slider(name: str, label: str, low: float, high: float, step: float, unit: str = "%", about: str = "") -> rx.Component:
    v = getattr(Valuation, name)
    return rx.box(
        rx.flex(rx.text(label, size="2"), rx.text(v.to_string(), unit, size="2", weight="medium"), justify="between"),
        # The browser owns the thumb, so dragging stays smooth on a slow connection. A new key resets it.
        rx.slider(default_value=[v], key=f"{name}-{Valuation.revision}", min=low, max=high, step=step, on_change=lambda x: Valuation.slide(name, x),
                  on_value_commit=lambda x: [Valuation.slide(name, x), Valuation.run], aria_label=label, margin="0.5rem 0"),
        rx.text(about, size="1", color=MUTED))


def valuation() -> rx.Component:
    s = Valuation
    grid = {"display": "grid", "grid_template_columns": "repeat(auto-fill, minmax(15rem, 1fr))", "gap": "1.1rem 1.75rem"}
    return shell("/valuation", symbol_bar(s.run, period=False), body(
        s, s.run, header(s), rx.foreach(s.notes, lambda n: rx.text(n, size="2", color=MUTED)), verdict(s.implied, ""), stat_grid(s.stats),
        panel("Your assumptions", rx.cond(~s.is_lender, rx.box(
                  slider("growth", "Revenue growth, years 1 to 5", -10, 40, 0.5, about="Then fades to terminal growth by year 10"), slider("margin", "Operating margin by year 5", 1, 60, 0.5, about="Moves there in a straight line"),
                  slider("turns", "Revenue per rupee reinvested", 0.3, 8, 0.1, "x", "Higher means growth needs less capital"), slider("wacc", "Discount rate", 6, 20, 0.1, about="Starts at the calculated WACC below"),
                  slider("terminal", "Terminal growth", 0, 7, 0.1, about="Growth forever after year 10"), **grid)),
              rx.cond(s.is_lender, rx.box(slider("beta", "Beta", 0.2, 2.5, 0.05, "", s.beta_note), slider("risk_free", "Risk-free rate", 2, 12, 0.1, about="Roughly the 10-year government bond yield"), slider("premium", "Equity risk premium", 3, 12, 0.1, about="Extra return investors ask for owning shares"), **grid)),
              rx.button("Reset to the company's record", on_click=s.reset_inputs, variant="soft", margin_top="1rem"),
              note="The starting values come from the company's own history. They're a baseline to argue with, not a forecast."),
        rx.cond(~s.is_lender, rx.flex(
            columns(panel("All methods against the price", figure(s.range_chart, "Value ranges by method against the current price")),
                    panel("10,000 simulations", figure(s.mc_chart, "Distribution of simulated values"), note="Growth, margin, discount rate and terminal growth all vary at once.")),
            panel("Sensitivity", grid_table(s.grid), note="Blue is above today's price, red is below. If a one-point change flips the answer, the answer isn't solid."), direction="column", gap="1rem")),
        panel("Second opinions", grid_table(s.checks, prose=True)),
        panel("Cost of capital", stat_grid(s.capital),
              rx.cond(~s.is_lender, rx.box(slider("beta", "Beta", 0.2, 2.5, 0.05, "", s.beta_note), slider("risk_free", "Risk-free rate", 2, 12, 0.1, about="Roughly the 10-year government bond yield"),
                                           slider("premium", "Equity risk premium", 3, 12, 0.1, about="Extra return investors ask for owning shares"), margin_top="1.1rem", **grid)),
              note="These set the cost of equity and the calculated WACC. The discount rate above stays where you put it; reset to take the new WACC."),
        rx.cond(~s.is_lender, rx.flex(panel("Ten-year forecast", grid_table(s.forecast)), panel("From cash flows to value per share", grid_table(s.bridge)), direction="column", gap="1rem")),
    ))


def pairs() -> rx.Component:
    s = Pairs
    return shell("/pairs", names_form(s, "Two symbols", width="18rem"), body(
        s, s.run, rx.box(rx.heading("Pair analysis", as_="h1", size="6", weight="medium"), rx.text(s.subtitle, size="2", color=MUTED)), verdict(s.verdict, s.verdict_tone), stat_grid(s.stats),
        panel("How stretched the spread is", figure(s.z_chart, "Spread between the pair in standard errors"), note=s.equation), panel("Both prices, starting at 100", figure(s.price_chart, "Rebased prices of both stocks")), demo=False))


def portfolio() -> rx.Component:
    s = Portfolio
    small = lambda name, label, value: field(label, rx.input(name=name, default_value=value, width="7rem", input_mode="decimal"))  # noqa: E731
    return shell("/portfolio", names_form(s, "Three to twelve symbols", small("risk_free", "Risk-free rate (%)", s.risk_free), small("cap", "Largest weight (%)", s.cap), width="28rem"), body(
        s, s.run, rx.box(rx.heading("Portfolio builder", as_="h1", size="6", weight="medium"), rx.text(s.subtitle, size="2", color=MUTED)),
        verdict("Trust the risk side more than the return side. Volatility and correlation are fairly stable, but past returns say little about future ones, so “Highest Sharpe” is the least reliable of these.", ""),
        panel("Risk and return", figure(s.chart, "Efficient frontier with portfolios and single stocks"), note="Returns are pulled halfway to the group average, and covariance uses Ledoit-Wolf shrinkage, to tame estimation error."),
        columns(panel("Weights", grid_table(s.weights)), panel("Where the risk comes from", grid_table(s.shares), note="Risk parity ignores the weight cap so that every stock can contribute equally.")),
        panel("Risk in bad times", grid_table(s.risk), note="One-day losses as a share of the portfolio. VaR 95% is exceeded on about one day in twenty; expected shortfall is the average loss on those days."),
        panel("Correlation", grid_table(s.corr)), demo=False))


def screener_page() -> rx.Component:
    s = Screener

    def box(key: str):
        c = screener.CRITERIA[key]
        one = lambda side: rx.input(name=f"{key}_{side}", default_value=s.boxes[f"{key}_{side}"], key=f"{key}-{side}-{s.revision}", placeholder="any", width="100%", input_mode="decimal", aria_label=f"{c.label}, {'lowest' if side == 'low' else 'highest'}")  # noqa: E731
        return rx.box(rx.text(c.label, rx.text.span(f" ({c.unit})", color=MUTED), size="1", margin_bottom="0.2rem"), rx.flex(one("low"), rx.text("to", size="1", color=MUTED), one("high"), gap="0.4rem", align="center"))
    return shell("/screener", rx.el.form(
        rx.flex(field("Start from", rx.select([*screener.PRESETS, CUSTOM], value=s.preset, on_change=s.set_preset)),
                field("Exchange", rx.segmented_control.root(*[rx.segmented_control.item(x, value=x) for x in screener.EXCHANGES], value=s.exchange, on_change=s.set_exchange)), gap="0.75rem", wrap="wrap", align="end"),
        rx.text(s.about, " ", rx.text.span(s.weakness, color=MUTED), size="2", max_width="80ch", margin="0.75rem 0"),
        rx.box(*[box(k) for k in screener.CRITERIA], display="grid", grid_template_columns="repeat(auto-fill, minmax(12.5rem, 1fr))", gap="0.75rem 1.25rem"),
        rx.button("Search", type="submit", margin_top="1rem"), on_submit=s.submit), body(
        s, s.run, rx.box(rx.heading(s.summary, as_="h1", size="5", weight="medium"), rx.text(s.criteria, size="2", color=MUTED)),
        rx.cond(s.checked,
                rx.text("The first 15 were recalculated from their own accounts, allowing for small differences. “Doubtful” means our figure misses one of your limits. It isn't a verdict on the company.", size="2", color=MUTED, max_width="80ch"),
                rx.flex(rx.button("Check the first 15 against their accounts", on_click=s.check, variant="soft"), rx.text("Screeners get figures wrong. This recalculates them and takes a few seconds.", size="2", color=MUTED), gap="0.75rem", align="center", wrap="wrap")),
        panel("Matches", grid_table(s.table), note=s.gap), demo=False))


def watchlist() -> rx.Component:
    s = Watchlist
    span = field("Look back", rx.segmented_control.root(*[rx.segmented_control.item(x, value=x) for x in DAYS], value=s.span, on_change=s.set_span))
    return shell("/watchlist", names_form(s, "Up to 30 symbols, remembered in this browser", span, width="30rem", button="Update", period=False), body(
        s, s.run, rx.box(rx.heading("What needs a look", as_="h1", size="6", weight="medium"), rx.text(s.subtitle, size="2", color=MUTED)),
        rx.cond(s.problem != "", rx.text(s.problem, size="2", color=BAD)),
        panel("Most unusual first", rx.cond(s.table.rows.length() > 0, grid_table(s.table, prose=True), rx.text("Nothing unusual in any of them.")), note="Each stock is judged against its own normal behaviour, so a 4% day counts for a calm stock and not for a wild one."),
        rx.text(s.calm, size="2", color=MUTED), demo=False))
