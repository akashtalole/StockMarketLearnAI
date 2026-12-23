"""App state. Every tool follows one pattern: read the inputs, compute in a thread, show the result."""
from __future__ import annotations

import asyncio
import logging

import plotly.graph_objects as go
import reflex as rx

from quantkit import backtest as bt
from quantkit import data, screener

from . import views
from .format import Stat, Table

log = logging.getLogger("analyst_studio")
UNEXPECTED = "Something went wrong with this calculation. Try another symbol or period, or use the demo data."


def number(text, label: str) -> float:
    try:
        return float(str(text).strip().rstrip("%"))
    except ValueError as error:
        raise data.DataError(f"{label} must be a number.") from error


class Desk(rx.State):
    """The stock and period shared by the single-stock tools."""

    symbol: str = "RELIANCE"
    market: str = "NSE"
    period: str = "5 years"

    @rx.event
    def submit(self, form: dict):
        self.symbol = str(form.get("symbol", "")).strip().upper()

    @rx.event
    def set_market(self, value: str):
        self.market = value

    @rx.event
    def set_period(self, value: str):
        self.period = value

    @rx.event
    def use_demo(self):
        self.symbol = data.DEMO


class Tool(rx.State, mixin=True):
    """Shared by every page: loading, errors, and ignoring results that arrive too late."""

    loading: bool = False
    ready: bool = False
    error: str = ""
    title: str = ""
    subtitle: str = ""
    last: str = ""
    _job: int = 0
    _shown: tuple = ()

    async def _compute(self, key: tuple, work, force: bool = True):
        async with self:
            if not force and self._shown == key and self.ready:
                return
            self._job += 1
            job, self.loading, self.error = self._job, True, ""
        try:
            result, problem = await asyncio.to_thread(work), ""
        except data.DataError as error:
            result, problem = None, str(error)
        except Exception:
            log.exception("%s failed for %s", type(self).__name__, key)
            result, problem = None, UNEXPECTED
        async with self:
            if job != self._job:
                return  # a newer request has replaced this one
            self.loading, self.error = False, problem
            self.ready = result is not None
            self._shown = key if result is not None else ()
            for name, value in (result or {}).items():
                setattr(self, name, value)


class Technical(Tool, rx.State):
    overlay: str = "Moving averages"
    window: str = "1 year"
    move: str = ""
    move_tone: str = ""
    score: int = 0
    score_text: str = ""
    label: str = ""
    score_tone: str = ""
    has_volume: bool = True
    groups: list[Stat] = []
    stats: list[Stat] = []
    checks: Table = Table()
    levels: Table = Table()
    pivots: Table = Table()
    fibs: Table = Table()
    patterns: Table = Table()
    chart: go.Figure = go.Figure()
    profile: go.Figure = go.Figure()
    vol_chart: go.Figure = go.Figure()
    cone_chart: go.Figure = go.Figure()

    async def _go(self, force: bool):
        async with self:
            desk = await self.get_state(Desk)
            symbol, market, period, overlay, window = desk.symbol, desk.market, data.PERIODS[desk.period], self.overlay, self.window
        await self._compute((symbol, market, period, overlay, window),
                            lambda: views.technical(data.normalise_symbol(symbol, market), period, overlay, window), force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)

    @rx.event
    def set_overlay(self, value: str):
        self.overlay = value
        return Technical.run

    @rx.event
    def set_window(self, value: str | list[str]):
        self.window = str(value)
        return Technical.run


class Backtest(Tool, rx.State):
    strategy: str = "Moving average crossover"
    param_a: str = "20"
    param_b: str = "100"
    cost: str = "15"
    move: str = ""
    move_tone: str = ""
    about: str = ""
    verdict: str = ""
    verdict_tone: str = ""
    boot_note: str = ""
    trade_note: str = ""
    stats: list[Stat] = []
    compare: Table = Table()
    grid: Table = Table()
    walk: Table = Table()
    trades: Table = Table()
    chart: go.Figure = go.Figure()
    boot_chart: go.Figure = go.Figure()

    @rx.var
    def labels(self) -> list[str]:
        return list(bt.STRATEGIES[self.strategy].labels)

    async def _go(self, force: bool):
        async with self:
            desk = await self.get_state(Desk)
            symbol, market, period = desk.symbol, desk.market, data.PERIODS[desk.period]
            name, a, b, cost = self.strategy, self.param_a, self.param_b, self.cost
            labels = bt.STRATEGIES[name].labels
        await self._compute((symbol, market, period, name, a, b, cost), lambda: views.backtest(
            data.normalise_symbol(symbol, market), period, name, number(a, labels[0]), number(b, labels[1]), number(cost, "Cost")), force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)

    @rx.event
    def set_strategy(self, value: str):
        self.strategy = value
        self.param_a, self.param_b = (f"{x:g}" for x in bt.STRATEGIES[value].defaults)
        return Backtest.run

    @rx.event
    def set_param_a(self, value: str):
        self.param_a = value

    @rx.event
    def set_param_b(self, value: str):
        self.param_b = value

    @rx.event
    def set_cost(self, value: str):
        self.cost = value


class Fundamentals(Tool, rx.State):
    notes: list[str] = []
    stats: list[Stat] = []
    ratios: Table = Table()
    dupont: Table = Table()
    piotroski: Stat = Stat("", "")
    altman: Stat = Stat("", "")
    beneish: Stat = Stat("", "")
    piotroski_table: Table = Table()
    altman_table: Table = Table()
    beneish_table: Table = Table()
    chart: go.Figure = go.Figure()

    async def _go(self, force: bool):
        async with self:
            desk = await self.get_state(Desk)
            symbol, market = desk.symbol, desk.market
        await self._compute((symbol, market), lambda: views.fundamentals(data.normalise_symbol(symbol, market)), force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)


class Peers(Tool, rx.State):
    names: str = "TCS, INFY, HCLTECH, WIPRO"
    peer_note: str = ""
    peer_table: Table = Table()

    @rx.event(background=True)
    async def run(self):
        async with self:
            desk = await self.get_state(Desk)
            names, market = self.names, desk.market
        await self._compute((names, market), lambda: views.peers(data.parse_symbols(names, market, 2, 6)))

    @rx.event
    def submit(self, form: dict):
        self.names = str(form.get("names", ""))
        return Peers.run


class Valuation(Tool, rx.State):
    risk_free: float = 6.5
    premium: float = 7.0
    beta: float = 1.0
    growth: float = 8.0
    margin: float = 15.0
    wacc: float = 12.0
    terminal: float = 5.0
    turns: float = 1.5
    beta_note: str = ""
    revision: int = 0  # changes when the app, not the user, sets the sliders
    is_lender: bool = False
    implied: str = ""
    notes: list[str] = []
    stats: list[Stat] = []
    capital: list[Stat] = []
    checks: Table = Table()
    grid: Table = Table()
    forecast: Table = Table()
    bridge: Table = Table()
    mc_chart: go.Figure = go.Figure()
    range_chart: go.Figure = go.Figure()
    _company: tuple = ()

    async def _go(self, force: bool, reset: bool = False):
        async with self:
            desk = await self.get_state(Desk)
            who = (desk.symbol, desk.market)
            fresh = reset or who != self._company
            rates, revision = (self.risk_free, self.premium), self.revision
            sliders = {k: getattr(self, k) for k in ("beta", "growth", "margin", "wacc", "terminal", "turns")}

        def work():
            symbol = data.normalise_symbol(*who)
            start = views.valuation_inputs(symbol, *rates) if fresh else {}
            used = {k: start.get(k, v) for k, v in sliders.items()}
            if fresh:
                start["revision"] = revision + 1
            return {**start, **views.valuation(symbol, used["beta"], *rates, *(used[k] for k in ("growth", "margin", "wacc", "terminal", "turns"))), "_company": who}

        await self._compute((who, rates, tuple(sliders.values())), work, force or fresh)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)

    @rx.event(background=True)
    async def reset_inputs(self):
        await self._go(True, reset=True)

    @rx.event
    def slide(self, name: str, value: list[int | float]):
        if name in {"risk_free", "premium", "beta", "growth", "margin", "wacc", "terminal", "turns"}:
            setattr(self, name, float(value[0]))


class Pairs(Tool, rx.State):
    names: str = "HDFCBANK, ICICIBANK"
    verdict: str = ""
    verdict_tone: str = ""
    equation: str = ""
    stats: list[Stat] = []
    z_chart: go.Figure = go.Figure()
    price_chart: go.Figure = go.Figure()

    async def _go(self, force: bool):
        async with self:
            desk = await self.get_state(Desk)
            names, market, period = self.names, desk.market, data.PERIODS[desk.period]
        await self._compute((names, market, period), lambda: views.pairs(data.parse_symbols(names, market, 2, 2), period), force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)

    @rx.event
    def submit(self, form: dict):
        self.names = str(form.get("names", ""))
        return Pairs.run


class Portfolio(Tool, rx.State):
    names: str = "RELIANCE, TCS, HDFCBANK, ITC, SUNPHARMA, LT"
    risk_free: str = "6.5"
    cap: str = "40"
    weights: Table = Table()
    shares: Table = Table()
    risk: Table = Table()
    corr: Table = Table()
    chart: go.Figure = go.Figure()

    async def _go(self, force: bool):
        async with self:
            desk = await self.get_state(Desk)
            names, market, period, rate, cap = self.names, desk.market, data.PERIODS[desk.period], self.risk_free, self.cap

        def work():
            r, c = number(rate, "Risk-free rate"), number(cap, "Largest weight")
            if not (0 <= r <= 20 and 10 <= c <= 100):
                raise data.DataError("Use a risk-free rate from 0 to 20% and a largest weight from 10 to 100%.")
            return views.portfolio(data.parse_symbols(names, market, 3, 12), period, r, c)
        await self._compute((names, market, period, rate, cap), work, force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)

    @rx.event
    def submit(self, form: dict):
        self.names, self.risk_free, self.cap = (str(form.get(k, "")) for k in ("names", "risk_free", "cap"))
        return Portfolio.run


FILTERS = list(screener.CRITERIA)
CUSTOM = "Your own filters"
DAYS = {"1 session": 1, "5 sessions": 5, "21 sessions": 21}


def _texts(filters: dict) -> dict[str, str]:
    """Filters as the text shown in the boxes, keyed 'pe_low', 'pe_high' and so on."""
    out = {}
    for key in FILTERS:
        for side, x in zip(("low", "high"), filters.get(key, (None, None))):
            out[f"{key}_{side}"] = "" if x is None else f"{x:.10g}"
    return out


class Screener(Tool, rx.State):
    preset: str = "Quality at a fair price"
    exchange: str = "NSE"
    boxes: dict[str, str] = _texts(screener.PRESETS["Quality at a fair price"][2])
    checked: bool = False
    revision: int = 0
    summary: str = ""
    criteria: str = ""
    gap: str = ""
    table: Table = Table()

    @rx.var
    def about(self) -> str:
        return screener.PRESETS[self.preset][0] if self.preset in screener.PRESETS else "Leave a box empty to ignore it."

    @rx.var
    def weakness(self) -> str:
        return screener.PRESETS[self.preset][1] if self.preset in screener.PRESETS else ""

    async def _go(self, force: bool, check: bool):
        async with self:
            boxes, exchange = dict(self.boxes), self.exchange

        def work():
            filters = {}
            for key in FILTERS:
                pair = [boxes.get(f"{key}_{side}", "").replace(",", "").strip() for side in ("low", "high")]
                filters[key] = tuple(number(x, screener.CRITERIA[key].label) if x else None for x in pair)
            return {**views.screen(filters, exchange, check), "checked": check}
        await self._compute((exchange, check, tuple(sorted(boxes.items()))), work, force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True, False)

    @rx.event(background=True)
    async def open(self):
        async with self:
            check = self.checked
        await self._go(False, check)

    @rx.event(background=True)
    async def check(self):
        await self._go(True, True)

    @rx.event
    def set_preset(self, value: str):
        self.preset = value
        if value == CUSTOM:
            return None  # keep what's in the boxes, ready to edit
        self.boxes = _texts(screener.PRESETS[value][2])
        self.revision += 1
        return Screener.run

    @rx.event
    def set_exchange(self, value: str | list[str]):
        self.exchange = str(value)
        return Screener.run

    @rx.event
    def submit(self, form: dict):
        boxes = {k: str(form.get(k, "")) for k in self.boxes}
        if boxes != self.boxes:
            self.boxes, self.preset = boxes, CUSTOM
        return Screener.run


class Watchlist(Tool, rx.State):
    names: str = rx.LocalStorage("RELIANCE, TCS, HDFCBANK, INFY, ITC, TITAN", name="studio-watchlist")
    span: str = "5 sessions"
    calm: str = ""
    problem: str = ""
    table: Table = Table()

    async def _go(self, force: bool):
        async with self:
            desk = await self.get_state(Desk)
            names, market, days = self.names, desk.market, DAYS[self.span]
        await self._compute((names, market, days), lambda: views.watchlist(data.parse_symbols(names, market, 1, 30), days), force)

    @rx.event(background=True)
    async def run(self):
        await self._go(True)

    @rx.event(background=True)
    async def open(self):
        await self._go(False)

    @rx.event
    def set_span(self, value: str | list[str]):
        self.span = str(value)
        return Watchlist.run

    @rx.event
    def submit(self, form: dict):
        self.names = str(form.get("names", ""))
        return Watchlist.run
