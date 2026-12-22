"""Plotly figures on the app's dark surface. One y-axis per panel, never two."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BLUE, ORANGE, AQUA = "#338ced", "#e76624", "#00a888"
GOOD, BAD = "#0aac23", "#dc3c3d"
INK, MUTED, GRID, SURFACE = "#efefef", "#9c9c9c", "#303030", "#191919"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
CONFIG = {"displaylogo": False, "responsive": True, "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]}


def base(fig: go.Figure, height: int, hover: str = "x unified", **layout) -> go.Figure:
    fig.update_layout(height=height, paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, hovermode=hover, bargap=0.15,
                      font={"family": FONT, "size": 12, "color": MUTED}, margin={"l": 8, "r": 12, "t": 34, "b": 8},
                      legend={"orientation": "h", "y": 1.0, "yanchor": "bottom", "x": 0, "font": {"color": MUTED}},
                      hoverlabel={"bgcolor": "#262626", "bordercolor": "#474747", "font": {"color": INK}}, dragmode="pan")
    fig.update_xaxes(gridcolor=GRID, linecolor="#474747", zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True)
    fig.update_layout(**layout)
    return fig


def line(x, y, name, color, fmt=",.2f", **kw) -> go.Scatter:
    return go.Scatter(x=x, y=y, name=name, mode="lines", line={"color": color, "width": 2, **kw.pop("line", {})}, hovertemplate=f"%{{y:{fmt}}}", **kw)


def mark(fig, y, label, row=None, col=None, side="right"):
    """A dashed reference line that carries its own name."""
    fig.add_hline(y=y, line={"color": MUTED, "width": 1.5, "dash": "6px,4px"}, annotation_text=label,
                  annotation_position=f"top {side}", annotation_font={"color": INK, "size": 11}, row=row, col=col)


def price(df: pd.DataFrame, overlay: dict[str, pd.Series], zones: list[dict], rsi: pd.Series, cloud: bool = False) -> go.Figure:
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, row_heights=[0.66, 0.14, 0.20], vertical_spacing=0.03)
    fig.add_trace(go.Candlestick(x=df.index, open=df.Open, high=df.High, low=df.Low, close=df.Close, name="Price", showlegend=False,
                                 increasing={"line": {"color": GOOD, "width": 1}, "fillcolor": GOOD},
                                 decreasing={"line": {"color": BAD, "width": 1}, "fillcolor": BAD}), 1, 1)
    for (name, series), color in zip(overlay.items(), (BLUE, ORANGE, AQUA)):
        fig.add_trace(line(series.index, series, name, color, line={"width": 1.6}), 1, 1)
    if cloud:
        fig.data[-1].update(fill="tonexty", fillcolor="rgba(51,140,237,0.10)")
    low, high = df.Low.min(), df.High.max()
    for z in zones:
        if low <= z["price"] <= high:
            mark(fig, z["price"], f"{z['role']} {z['price']:,.0f}", 1, 1, "left")
    rising = np.where(df.Close >= df.Open, GOOD, BAD)
    fig.add_trace(go.Bar(x=df.index, y=df.Volume, name="Volume", marker={"color": rising, "opacity": 0.55, "line": {"width": 0}}, showlegend=False, hovertemplate="%{y:,.3s}"), 2, 1)
    fig.add_trace(line(rsi.index, rsi, "RSI (14)", BLUE, ".0f", showlegend=False), 3, 1)
    for level, label in ((70, "Overbought 70"), (30, "Oversold 30")):
        mark(fig, level, label, 3, 1, "left")
    base(fig, 620)
    fig.update_xaxes(rangeslider_visible=False, rangebreaks=[{"bounds": ["sat", "mon"]}])
    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1, nticks=3)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=3, col=1, tickvals=[0, 50, 100])
    return fig


def profile(v: dict, last: float) -> go.Figure:
    inside = (v["price"] >= v["val"]) & (v["price"] <= v["vah"])
    fig = go.Figure()
    for keep, name, color in ((inside, "Value area (70% of volume)", BLUE), (~inside, "Outside", "#5a5a5a")):
        fig.add_trace(go.Bar(y=v["price"][keep], x=v["volume"][keep], orientation="h", name=name, marker={"color": color, "line": {"width": 0}},
                             hovertemplate="%{x:,.3s} shares near %{y:,.0f}<extra></extra>"))
    mark(fig, last, f"Last {last:,.0f}")
    return base(fig, 380, "closest", barmode="overlay", xaxis_title="Volume traded", yaxis_title="Price")


def volatility(est: pd.DataFrame, path: np.ndarray) -> go.Figure:
    fig = go.Figure([line(est.index, est["Close to close"], "Close to close", BLUE, ".1%"), line(est.index, est["Yang-Zhang"], "Yang-Zhang (uses the full bar)", ORANGE, ".1%")])
    ahead = pd.bdate_range(est.index[-1], periods=len(path) + 1)[1:]
    fig.add_trace(line(ahead, path, "GARCH forecast", AQUA, ".1%", line={"dash": "4px,3px"}))
    return base(fig, 320, yaxis_tickformat=".0%", yaxis_title="Annual volatility", yaxis_rangemode="tozero")


def cone(c: pd.DataFrame) -> go.Figure:
    x = c.window.astype(str) + "d"
    fig = go.Figure()
    for lo, hi, name, alpha in (("min", "max", "Full range", 0.12), ("p25", "p75", "Middle half", 0.25)):
        fig.add_trace(go.Scatter(x=[*x, *x[::-1]], y=[*c[hi], *c[lo][::-1]], fill="toself", fillcolor=f"rgba(51,140,237,{alpha})", mode="lines", line={"width": 0}, name=name, hoverinfo="skip"))
    fig.add_trace(line(x, c["median"], "Median", BLUE, ".1%"))
    fig.add_trace(line(x, c.now, "Now", ORANGE, ".1%").update(mode="lines+markers", marker={"size": 8, "line": {"color": SURFACE, "width": 2}}))
    return base(fig, 320, yaxis_tickformat=".0%", yaxis_title="Annual volatility", xaxis_title="Measured over")


def equity(curves: dict[str, pd.Series], drops: dict[str, pd.Series]) -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.68, 0.32], vertical_spacing=0.05)
    colors = dict(zip(curves, (BLUE, ORANGE, AQUA)))
    for name, c in curves.items():
        fig.add_trace(line(c.index, c, name, colors[name]), 1, 1)
    for name, d in drops.items():
        fig.add_trace(line(d.index, d, name, colors[name], ".1%", showlegend=False, line={"width": 1.4}), 2, 1)
    base(fig, 520)
    fig.update_yaxes(title_text="Growth of 1", type="log", row=1, col=1)
    fig.update_yaxes(title_text="Drawdown", tickformat=".0%", row=2, col=1)
    return fig


def bands(b: np.ndarray, index: pd.DatetimeIndex) -> go.Figure:
    step = max(1, len(index) // 250)
    x, b = index[::step], b[:, ::step]
    fig = go.Figure()
    for lo, hi, name, alpha in ((0, 4, "90% of paths", 0.12), (1, 3, "Middle half", 0.25)):
        fig.add_trace(go.Scatter(x=[*x, *x[::-1]], y=[*b[hi], *b[lo][::-1]], fill="toself", fillcolor=f"rgba(51,140,237,{alpha})", mode="lines", line={"width": 0}, name=name, hoverinfo="skip"))
    fig.add_trace(line(x, b[2], "Median path", BLUE))
    mark(fig, 1, "Starting capital")
    return base(fig, 340, yaxis_title="Growth of 1")


def yearly(s: pd.DataFrame, r: pd.DataFrame, unit: float, unit_name: str) -> go.Figure:
    """Three panels sharing the fiscal-year axis: size, margins, returns."""
    fig = make_subplots(rows=1, cols=3, subplot_titles=[f"Revenue and profit ({unit_name})", "Margins", "Returns"], horizontal_spacing=0.07)
    x = [f"FY{d.year % 100:02d}" for d in s.index]
    fig.add_trace(go.Bar(x=x, y=s.revenue / unit, name="Revenue", marker_color=BLUE, hovertemplate="%{y:,.0f}"), 1, 1)
    fig.add_trace(go.Bar(x=x, y=s.net_income / unit, name="Net profit", marker_color=ORANGE, hovertemplate="%{y:,.0f}"), 1, 1)
    for col, pairs in ((2, (("operating_margin", "Operating margin", BLUE), ("net_margin", "Net margin", ORANGE))), (3, (("roe", "Return on equity", BLUE), ("roce", "Return on capital", ORANGE)))):
        for key, name, color in pairs:
            if r[key].notna().any():
                fig.add_trace(line(x, r[key], name, color, ".1%").update(mode="lines+markers", marker={"size": 8, "line": {"color": SURFACE, "width": 2}}), 1, col)
        fig.update_yaxes(tickformat=".0%", rangemode="tozero", row=1, col=col)
    fig.update_yaxes(tickformat=",", row=1, col=1)
    fig.update_annotations(font={"color": INK, "size": 13}, y=1.03)
    return base(fig, 360, legend={"orientation": "h", "y": -0.12, "yanchor": "top", "x": 0}, bargap=0.3)


def distribution(values: np.ndarray, price: float, middle: float) -> go.Figure:
    lo, hi = np.percentile(values, [0.5, 99.5])
    counts, edges = np.histogram(values[(values >= lo) & (values <= hi)], bins=60)
    mids = (edges[:-1] + edges[1:]) / 2
    fig = go.Figure(go.Bar(x=mids, y=counts / len(values), marker={"color": BLUE, "line": {"width": 0}}, width=np.diff(edges) * 0.92, hovertemplate="Around %{x:,.0f}: %{y:.1%}<extra></extra>"))
    for x, label, side in ((middle, f"Median {middle:,.0f}", "top left"), (price, f"Price {price:,.0f}", "top right")):
        fig.add_vline(x=x, line={"color": MUTED, "width": 1.5, "dash": "6px,4px"}, annotation_text=label, annotation_position=side, annotation_font={"color": INK, "size": 11})
    return base(fig, 330, "closest", yaxis_tickformat=".0%", yaxis_title="Share of simulations", xaxis_title="Value per share", showlegend=False)


def ranges(rows: list[tuple[str, float, float, float]], price: float) -> go.Figure:
    """Each method's range of values, with its central estimate, against the price."""
    fig = go.Figure()
    names = [r[0] for r in rows][::-1]
    fig.add_trace(go.Bar(y=names, x=[r[2] - r[1] for r in rows][::-1], base=[r[1] for r in rows][::-1], orientation="h", width=0.4, marker={"color": BLUE, "opacity": 0.45, "line": {"width": 0}},
                         customdata=[(r[1], r[2]) for r in rows][::-1], hovertemplate="%{y}: %{customdata[0]:,.0f} to %{customdata[1]:,.0f}<extra></extra>", name="Range"))
    fig.add_trace(go.Scatter(y=names, x=[r[3] for r in rows][::-1], mode="markers", marker={"size": 10, "color": ORANGE, "line": {"color": SURFACE, "width": 2}}, hovertemplate="%{y}: %{x:,.0f}<extra></extra>", name="Central estimate"))
    fig.add_vline(x=price, line={"color": MUTED, "width": 1.5, "dash": "6px,4px"}, annotation_text=f"Price {price:,.0f}", annotation_position="top", annotation_font={"color": INK, "size": 11})
    return base(fig, 110 + 52 * len(rows), "closest", xaxis_title="Value per share", legend={"orientation": "h", "y": -0.25, "yanchor": "top", "x": 0}, xaxis_rangemode="tozero")


def zscore(z: pd.Series) -> go.Figure:
    fig = go.Figure(line(z.index, z, "Spread in standard errors", BLUE))
    for level, label in ((2.5, "+2.5: spread stretched high"), (0, "Average"), (-2.5, "−2.5: spread stretched low")):
        mark(fig, level, label, side="left")
    return base(fig, 340, yaxis_title="Standard errors", showlegend=False)


def compare(closes: pd.DataFrame) -> go.Figure:
    scaled = 100 * closes / closes.iloc[0]
    return base(go.Figure([line(scaled.index, scaled[c], c, color, ",.0f") for c, color in zip(scaled, (BLUE, ORANGE))]), 320, yaxis_title="Start = 100")


# The three cautious portfolios land close together, so each label goes its own way.
PLACES = {"Minimum risk": "middle left", "Risk parity": "bottom center", "Equal weight": "middle right"}


def frontier(points: list[tuple[float, float]], portfolios: dict, singles: dict[str, tuple[float, float]]) -> go.Figure:
    fig = go.Figure()
    if points:
        fig.add_trace(go.Scatter(x=[p[0] for p in points], y=[p[1] for p in points], mode="lines", line={"color": BLUE, "width": 2}, name="Efficient frontier", hoverinfo="skip"))
    dot = {"line": {"color": SURFACE, "width": 2}}
    tip = "%{text}<br>Return %{y:.1%}, risk %{x:.1%}<extra></extra>"
    fig.add_trace(go.Scatter(x=[v[0] for v in singles.values()], y=[v[1] for v in singles.values()], text=list(singles), mode="markers+text", textposition="bottom center", textfont={"size": 10, "color": MUTED},
                             marker={"size": 9, "color": AQUA, **dot}, name="Single stocks", hovertemplate=tip))
    fig.add_trace(go.Scatter(x=[p["vol"] for p in portfolios.values()], y=[p["ret"] for p in portfolios.values()], text=list(portfolios), mode="markers+text", textposition=[PLACES.get(k, "top center") for k in portfolios], textfont={"size": 11, "color": INK},
                             marker={"size": 12, "color": ORANGE, **dot}, name="Portfolios", hovertemplate=tip))
    risks = [v[0] for v in singles.values()] + [p["vol"] for p in portfolios.values()]
    room = 0.12 * (max(risks) - min(risks))  # so labels at the edges aren't clipped
    return base(fig, 460, "closest", xaxis_range=[min(risks) - room, max(risks) + room], xaxis_title="Annual volatility", yaxis_title="Estimated annual return", xaxis_tickformat=".0%", yaxis_tickformat=".0%")
