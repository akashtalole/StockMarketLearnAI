"""Number formatting and the small row types shared by the pages."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

SIGNS = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}
NONE = "–"


@dataclass
class Stat:
    label: str
    value: str
    note: str = ""
    tone: str = ""  # good, bad or empty


@dataclass
class Cell:
    text: str
    tone: str = ""
    bg: str = "transparent"
    strong: bool = False


@dataclass
class Row:
    cells: list[Cell] = field(default_factory=list)


@dataclass
class Table:
    headers: list[str] = field(default_factory=list)
    rows: list[Row] = field(default_factory=list)


def ok(x) -> bool:
    return x is not None and math.isfinite(x)


def pct(x, digits=1, sign=False) -> str:
    return f"{x:{'+' if sign else ''}.{digits}%}".replace("-", "−") if ok(x) else NONE


def num(x, digits=2, sign=False) -> str:
    return f"{x:{'+' if sign else ''},.{digits}f}".replace("-", "−") if ok(x) else NONE


def price(x, currency="INR", digits=None) -> str:
    if not ok(x):
        return NONE
    digits = (2 if abs(x) < 1000 else 0) if digits is None else digits
    mark = SIGNS.get(currency, f"{currency} " if currency else "")
    return f"{'−' if x < 0 else ''}{mark}{grouped(abs(x), currency, digits)}"


def grouped(x, currency, digits) -> str:
    """Thousands separators, in lakhs and crores for rupees."""
    whole, _, rest = f"{x:.{digits}f}".partition(".")
    if currency == "INR" and len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while head:
            parts.insert(0, head[-2:])
            head = head[:-2]
        whole = ",".join([*parts, tail])
    elif currency != "INR":
        whole = f"{int(whole):,}"
    return whole + (f".{rest}" if rest else "")


def big(x, currency="INR") -> str:
    """Company-sized money: crores for rupees, millions and billions otherwise."""
    if not ok(x):
        return NONE
    mark, minus, a = SIGNS.get(currency, f"{currency} "), "−" if x < 0 else "", abs(x)
    if currency == "INR":
        return f"{minus}{mark}{grouped(a / 1e7, 'INR', 0)} cr"
    return f"{minus}{mark}{a / 1e9:,.1f}B" if a >= 1e9 else f"{minus}{mark}{a / 1e6:,.0f}M"


def value(x, kind) -> str:
    return {"pct": pct(x), "x": num(x) + ("x" if ok(x) else ""), "days": num(x, 0)}[kind]


def shade(x, scale) -> str:
    """Blue above zero, red below, stronger further out. For heat tables on the dark surface."""
    if not ok(x) or not scale:
        return "transparent"
    strength = min(abs(x) / scale, 1) * 0.55
    return f"rgba(51,140,237,{strength:.2f})" if x >= 0 else f"rgba(235,98,99,{strength:.2f})"


def tone(x) -> str:
    return "" if not ok(x) or x == 0 else "good" if x > 0 else "bad"


def table(headers, rows) -> Table:
    """Rows may mix plain strings and Cells."""
    return Table(list(headers), [Row([c if isinstance(c, Cell) else Cell(str(c)) for c in r]) for r in rows])
