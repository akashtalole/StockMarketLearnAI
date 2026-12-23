"""Building blocks shared by the pages."""
from __future__ import annotations

import reflex as rx

from quantkit import data

from . import charts
from .format import Cell, Row, Stat
from .state import Desk

SURFACE, LINE, INK, MUTED = "#191919", "rgba(255,255,255,0.10)", "#efefef", "#9c9c9c"
GOOD, BAD = "#53c556", "#f0787a"
PAGES = [("/screener", "Screener", "list-filter"), ("/watchlist", "Watchlist", "eye"), ("/", "Technical", "candlestick-chart"), ("/backtest", "Backtest", "history"), ("/fundamentals", "Fundamentals", "file-spreadsheet"),
         ("/valuation", "Valuation", "scale"), ("/pairs", "Pairs", "git-compare"), ("/portfolio", "Portfolio", "pie-chart")]


def tone_color(tone) -> rx.Var:
    return rx.match(tone, ("good", GOOD), ("bad", BAD), INK)


def panel(title: str, *children, note=None, **props) -> rx.Component:
    return rx.box(
        rx.heading(title, as_="h2", size="3", weight="medium"),
        rx.text(note, size="2", color=MUTED, margin_top="0.25rem", max_width="75ch") if note is not None else rx.fragment(),
        rx.box(*children, margin_top="0.75rem"),
        background=SURFACE, border=f"1px solid {LINE}", border_radius="8px", padding="1rem", min_width="0", **props)


def figure(fig, label: str) -> rx.Component:
    return rx.box(rx.plotly.finance(data=fig, config=charts.CONFIG, width="100%", use_resize_handler=True), role="img", aria_label=label, width="100%", min_width="0")


def _stat(s: Stat) -> rx.Component:
    return rx.box(
        rx.text(s.label, size="1", color=MUTED), rx.text(s.value, size="5", weight="medium", color=tone_color(s.tone), line_height="1.5"),
        rx.cond(s.note != "", rx.text(s.note, size="1", color=MUTED)),
        padding="0.6rem 0.8rem", border=f"1px solid {LINE}", border_radius="6px", background=SURFACE)


def stat_grid(items, least: str = "11.5rem") -> rx.Component:
    return rx.box(rx.foreach(items, _stat), display="grid", grid_template_columns=f"repeat(auto-fill, minmax({least}, 1fr))", gap="0.6rem")


def _cell(prose: bool):
    """In a prose table every column is text: left-aligned and allowed to wrap."""
    def cell(c: Cell, i: int) -> rx.Component:
        return rx.table.cell(c.text, color=tone_color(c.tone), background=c.bg, font_weight=rx.cond(c.strong, "600", "400"), white_space="normal" if prose else "nowrap",
                             text_align="left" if prose else rx.cond(i == 0, "left", "right"), font_variant_numeric="tabular-nums")
    return cell


def grid_table(t, prose: bool = False) -> rx.Component:
    """The first column is text; the rest are figures, right-aligned. Scrolls sideways when narrow."""
    return rx.box(
        rx.table.root(
            rx.table.header(rx.table.row(rx.foreach(t.headers, lambda h, i: rx.table.column_header_cell(h, white_space="nowrap", color=MUTED, font_weight="400", text_align="left" if prose else rx.cond(i == 0, "left", "right"))))),
            rx.table.body(rx.foreach(t.rows, lambda r: rx.table.row(rx.foreach(r.cells, _cell(prose))))),
            size="1", width="100%"),
        overflow_x="auto", width="100%", tab_index=0)


def verdict(text, tone) -> rx.Component:
    return rx.box(rx.text(text, size="3", max_width="80ch"), border_left=rx.match(tone, ("good", f"3px solid {GOOD}"), ("bad", f"3px solid {BAD}"), f"3px solid {MUTED}"), padding="0.4rem 0 0.4rem 0.9rem")


def columns(*children, wide: str = "24rem") -> rx.Component:
    return rx.box(*children, display="grid", grid_template_columns=f"repeat(auto-fit, minmax(min({wide}, 100%), 1fr))", gap="1rem", align_items="start")


def field(label: str, control: rx.Component, **props) -> rx.Component:
    return rx.el.label(rx.text(label, size="1", color=MUTED, margin_bottom="0.2rem"), control, display="block", **props)


def market_select() -> rx.Component:
    return field("Market", rx.select(list(data.MARKETS), value=Desk.market, on_change=Desk.set_market))


def period_select(run) -> rx.Component:
    return field("Price history", rx.select(list(data.PERIODS), value=Desk.period, on_change=[Desk.set_period, run]))


def symbol_bar(run, *extra, period: bool = True) -> rx.Component:
    return rx.el.form(
        rx.flex(
            field("Symbol", rx.input(name="symbol", default_value=Desk.symbol, key=Desk.symbol, placeholder="RELIANCE", width="10rem", max_length=20, auto_complete=False)),
            market_select(), period_select(run) if period else rx.fragment(), *extra, rx.button("Analyse", type="submit"),
            gap="0.75rem", wrap="wrap", align="end"),
        on_submit=[Desk.submit, run])


def header(state, moved: bool = False) -> rx.Component:
    return rx.flex(
        rx.box(rx.heading(state.title, as_="h1", size="6", weight="medium"), rx.text(state.subtitle, size="2", color=MUTED)),
        rx.flex(rx.text(state.last, size="6", weight="medium"), rx.text(state.move, size="3", color=tone_color(state.move_tone)) if moved else rx.fragment(), gap="0.6rem", align="baseline"),
        justify="between", align="end", wrap="wrap", gap="0.75rem")


def body(state, run, *children, demo: bool = True) -> rx.Component:
    """Error, first load, or results. During a reload the old results stay, dimmed."""
    return rx.box(
        rx.cond(state.error != "", rx.box(
            rx.text(state.error, size="3"),
            rx.button("Use the demo data", on_click=[Desk.use_demo, run], variant="soft", margin_top="0.75rem") if demo else rx.fragment(),
            role="alert", border=f"1px solid {BAD}", border_radius="8px", padding="1rem", background=SURFACE)),
        rx.cond(state.loading & ~state.ready, rx.flex(rx.spinner(size="3"), rx.text("Fetching data and calculating", color=MUTED), gap="0.75rem", align="center", padding="3rem 0")),
        rx.cond(state.ready, rx.flex(*children, direction="column", gap="1rem", opacity=rx.cond(state.loading, "0.45", "1"), transition="opacity 150ms", aria_busy=state.loading)),
        margin_top="1.25rem")


def nav(current: str) -> rx.Component:
    def item(route, label, icon):
        on = route == current
        return rx.link(rx.flex(rx.icon(icon, size=16), rx.text(label, size="2"), gap="0.6rem", align="center"), href=route, underline="none", color=INK if on else MUTED,
                       background="rgba(255,255,255,0.07)" if on else "transparent", padding="0.5rem 0.75rem", border_radius="6px", white_space="nowrap", _hover={"color": INK}, **({"aria_current": "page"} if on else {}))
    return rx.el.nav(
        rx.text("Analyst Studio", weight="medium", size="3", padding="0.5rem 0.75rem", white_space="nowrap"),
        *[item(*p) for p in PAGES],
        aria_label="Tools", display="flex", flex_direction=["row", "row", "row", "column"], gap="0.15rem", overflow_x="auto", padding="0.75rem",
        width=["100%", "100%", "100%", "13rem"], flex_shrink="0", border_right=["none", "none", "none", f"1px solid {LINE}"], border_bottom=[f"1px solid {LINE}", f"1px solid {LINE}", f"1px solid {LINE}", "none"])


def shell(current: str, *children) -> rx.Component:
    return rx.flex(
        nav(current),
        rx.el.main(
            *children,
            rx.text("For learning only. Not investment advice, and not from a SEBI-registered adviser. Data comes from Yahoo Finance and may be late, wrong or missing; check company filings before relying on it.",
                    size="1", color=MUTED, margin_top="2rem", max_width="80ch"),
            flex="1", min_width="0", padding=["1rem", "1rem", "1.5rem"], max_width="86rem"),
        direction=rx.breakpoints(initial="column", lg="row"), min_height="100vh", background="#111111", color=INK)
