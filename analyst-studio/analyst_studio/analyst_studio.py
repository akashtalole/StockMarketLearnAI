"""Analyst Studio: technical and fundamental analysis tools, built with Reflex."""
import reflex as rx

from . import pages
from .state import Backtest, Fundamentals, Pairs, Portfolio, Screener, Technical, Valuation, Watchlist

app = rx.App(style={"font_family": 'system-ui, -apple-system, "Segoe UI", sans-serif', rx.el.main: {"line_height": "1.5"}})
for route, page, title, state in (
    ("/", pages.technical, "Technical", Technical), ("/backtest", pages.backtest, "Backtest", Backtest), ("/fundamentals", pages.fundamentals, "Fundamentals", Fundamentals),
    ("/valuation", pages.valuation, "Valuation", Valuation), ("/pairs", pages.pairs, "Pairs", Pairs), ("/portfolio", pages.portfolio, "Portfolio", Portfolio),
    ("/screener", pages.screener_page, "Screener", Screener), ("/watchlist", pages.watchlist, "Watchlist", Watchlist),
):
    app.add_page(page, route=route, title=f"{title} | Analyst Studio", on_load=state.open)
