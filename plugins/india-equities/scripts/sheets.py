"""Excel models for Indian equities. Every result is a live formula; only sourced figures are typed in.

Blue cells are inputs, black cells are formulas. Money is in crore unless a label says otherwise.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import shutil
import subprocess
import tempfile

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

from quantkit import data, fundamentals as fun, valuation as val

UNIT = {"INR": (1e7, "₹ crore", "₹"), "USD": (1e6, "$ million", "$")}
INPUT, FORMULA, HEAD = Font(name="Calibri", size=11, color="0000FF"), Font(name="Calibri", size=11), Font(name="Calibri", size=11, bold=True)
FILL, KEY, RULE = PatternFill("solid", fgColor="E8EDF3"), PatternFill("solid", fgColor="FFF6DD"), Border(bottom=Side("thin", color="9AA5B1"))
PCT, ONE, MULT, MONEY, SHARE = "0.0%;(0.0%);0.0%", "#,##0.0;(#,##0.0);-", '0.0"x"', "#,##0;(#,##0);-", "#,##0.00"
DISCLAIMER = "For research and learning. Not investment advice. Check every blue figure against the company's own filings before relying on this model."


def put(ws, ref, value, fmt=None, note=None, bold=False, fill=None):
    c = ws[ref]
    c.value = value
    formula = isinstance(value, str) and value.startswith("=")
    c.font = HEAD if bold else INPUT if isinstance(value, (int, float)) and not isinstance(value, bool) else FORMULA
    if bold and isinstance(value, (int, float)) and not formula:
        c.font = Font(name="Calibri", size=11, bold=True, color="0000FF")
    if fmt:
        c.number_format = fmt
    if note:
        c.comment = Comment(note, "Model", width=320, height=90)
    if fill:
        c.fill = fill
    return c


def title(ws, text, sub):
    ws["A1"].value, ws["A1"].font = text, Font(name="Calibri", size=15, bold=True)
    ws["A2"].value, ws["A2"].font = sub, Font(name="Calibri", size=10, color="5B6570")
    ws.sheet_view.showGridLines = False


def heads(ws, row, labels, start=1):
    for i, text in enumerate(labels):
        c = ws.cell(row, start + i, text)
        c.font, c.fill, c.border = HEAD, FILL, RULE
        c.alignment = Alignment(horizontal="left" if start + i == 1 or text in ("Basis", "Source", "Where the base comes from") else "right", indent=int(text in ("Basis", "Source", "Where the base comes from")), vertical="center", wrap_text=True)


def explain(ws, ref, text):
    put(ws, ref, text).alignment = Alignment(horizontal="left", indent=1)


def widths(ws, first, rest, count):
    ws.column_dimensions["A"].width = first
    for i in range(2, count + 1):
        ws.column_dimensions[L(i)].width = rest


def notes_sheet(wb, lines):
    ws = wb.create_sheet("Notes")
    title(ws, "Sources and notes", f"Built {dt.date.today():%d %b %Y}")
    for i, text in enumerate([*lines, DISCLAIMER], 4):
        ws.cell(i, 1, text).alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 120


def fin(x, default=0.0) -> float:
    return float(x) if x is not None and np.isfinite(x) else default


def soffice() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def save(wb, path) -> dict:
    """Save, then calculate with LibreOffice if present, so values show even in viewers that can't calculate."""
    path = pathlib.Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.calculation.fullCalcOnLoad = True
    for ws in wb:  # print one page wide, landscape
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    wb.save(path)
    program = soffice()
    if not program:
        return {"file": str(path), "calculated": False, "errors": []}
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([program, f"-env:UserInstallation=file://{folder}/profile", "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", folder, str(path)],
                       check=True, capture_output=True, timeout=120)
        shutil.copy(pathlib.Path(folder) / path.name, path)
    values = load_workbook(path, data_only=True)
    errors = [f"{ws.title}!{c.coordinate}: {c.value}" for ws in values for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]
    return {"file": str(path), "calculated": True, "errors": errors}


# ------------------------------------------------------------------ DCF

ROWS = [("growth", "Revenue growth, years 1 to 5", PCT), ("margin", "Operating margin by year 5", PCT), ("turns", "Revenue per ₹1 reinvested", SHARE), ("terminal", "Terminal growth", PCT),
        ("premium_wacc", "Added to the discount rate", PCT)]
ACTIVE = {"growth": "Inputs!$B$7", "margin": "Inputs!$B$8", "turns": "Inputs!$B$9", "terminal": "Inputs!$B$10", "premium_wacc": "Inputs!$B$11"}


def _block(ws, top, g, m, s2c, tg, base_rev, start_margin, tax):
    """Ten forecast years in seven rows. Years sit in columns B to K; returns the row numbers."""
    row = {k: top + i for i, k in enumerate(("year", "growth", "revenue", "margin", "nopat", "reinvest", "fcff"))}
    for i in range(10):
        c, prev = L(2 + i), L(1 + i)
        before = base_rev if i == 0 else f"{prev}{row['revenue']}"
        put(ws, f"{c}{row['year']}", f"={i + 1}" if i == 0 else f"={prev}{row['year']}+1", "0", bold=True, fill=FILL)
        put(ws, f"{c}{row['growth']}", f"={g}+({tg}-{g})*MAX(0,({c}{row['year']}-5)/5)", PCT)
        put(ws, f"{c}{row['revenue']}", f"={before}*(1+{c}{row['growth']})", MONEY)
        put(ws, f"{c}{row['margin']}", f"={start_margin}+({m}-{start_margin})*MIN(1,{c}{row['year']}/5)", PCT)
        put(ws, f"{c}{row['nopat']}", f"={c}{row['revenue']}*{c}{row['margin']}*(1-{tax})", MONEY)
        put(ws, f"{c}{row['reinvest']}", f"=({c}{row['revenue']}-{before})/{s2c}", MONEY)
        put(ws, f"{c}{row['fcff']}", f"={c}{row['nopat']}-{c}{row['reinvest']}", MONEY)
    for key, label in (("year", "Year"), ("growth", "Growth"), ("revenue", "Revenue"), ("margin", "Operating margin"), ("nopat", "Operating profit after tax"), ("reinvest", "Reinvestment"), ("fcff", "Free cash flow")):
        put(ws, f"A{row[key]}", label, bold=key == "year", fill=FILL if key == "year" else None)
    return row


def _ev(row, w, tg, roic):
    """Enterprise value of a block, as one formula."""
    f, y, n = (f"$B${row[k]}:$K${row[k]}" for k in ("fcff", "year", "nopat"))
    last = f"$K${row['nopat']}"
    return f"(SUMPRODUCT({f}/(1+{w})^{y})+{last}*(1+{tg})*(1-{tg}/{roic})/({w}-{tg})/(1+{w})^10)"


def dcf(symbol: str, path, risk_free: float, premium: float, beta: float | None = None) -> dict:
    co = data.get_company(symbol)
    if co.is_financial:
        return excess_returns(co, path, risk_free, premium, beta)
    unit, unit_name, mark = UNIT.get(co.currency, (1e7, f"{co.currency} crore", ""))
    b = val.company_beta(co)
    beta = b["adjusted"] if beta is None else beta
    k = val.cost_of_capital(co, beta, risk_free, premium)
    a = val.starting_assumptions(co, k["wacc"], risk_free)
    s, n = co.statements, co.statements.iloc[-1]
    if not (n.revenue > 0 and np.isfinite(n.operating_income)):
        raise data.DataError("This company has no usable revenue or operating income for a DCF.")
    year = f"FY{s.index[-1].year % 100:02d}"
    src = f"{co.source}, {year} annual accounts"
    wb = Workbook()

    ws = wb.active
    ws.title = "Inputs"
    title(ws, f"{co.name}: DCF inputs", f"{co.symbol} · {unit_name} unless stated · blue = input, black = formula")
    put(ws, "A4", "Scenario in use (1 bear, 2 base, 3 bull)", bold=True)
    put(ws, "B4", 2, "0", fill=KEY, note="Change this to 1, 2 or 3. Everything in the workbook follows.")
    choice = DataValidation(type="list", formula1='"1,2,3"', allow_blank=False)
    ws.add_data_validation(choice)
    choice.add("B4")
    heads(ws, 6, ["Assumption", "In use", "Bear", "Base", "Bull", "Where the base comes from"])
    step = max(0.03, abs(a.growth) * 0.3)
    tm = float(np.clip((s.operating_income / s.revenue).std(), 0.01, 0.04)) if len(s) > 2 else 0.02
    cases = {"growth": (a.growth - step, a.growth, a.growth + step), "margin": (max(a.margin - tm, 0.01), a.margin, a.margin + tm), "turns": (a.sales_to_capital * .85, a.sales_to_capital, a.sales_to_capital * 1.15),
             "terminal": (a.terminal - .01, a.terminal, a.terminal), "premium_wacc": (0.01, 0.0, 0.0)}
    why = {"growth": f"{len(s)}-year revenue growth, kept between 2% and 20%. Fades to terminal growth by year 10", "margin": "Average of the last three years. Reached in a straight line over five years",
           "turns": "Revenue divided by capital in use, latest year", "terminal": "Below the risk-free rate, and at least 3 points below the discount rate", "premium_wacc": "Extra risk in the bear case"}
    for r, (key, label, fmt) in enumerate(ROWS, 7):
        put(ws, f"A{r}", label)
        put(ws, f"B{r}", f"=CHOOSE($B$4,C{r},D{r},E{r})", fmt, fill=KEY)
        for col, x in zip("CDE", cases[key]):
            put(ws, f"{col}{r}", round(x, 6), fmt)
        explain(ws, f"F{r}", why[key])
    heads(ws, 13, ["Cost of capital", "Value", "Basis"])
    capital = [("Risk-free rate", risk_free, PCT, "10-year government bond yield. Replace with today's"), ("Beta", beta, SHARE, f"Weekly over five years against the {b['index']}, adjusted towards 1" if b["weeks"] else "Assumed"),
               ("Equity risk premium", premium, PCT, "An assumption. Test other values"), ("Cost of equity", "=B14+B15*B16", PCT, "Risk-free rate + beta × premium"), ("Cost of debt before tax", k["kd"], PCT, "Interest paid divided by average debt, within a sensible range"),
               ("Tax rate", k["tax"], PCT, "Tax paid divided by profit before tax, last three years"), ("Weight of equity", "=B31/(B31+B27)", PCT, "Market value of equity over equity plus debt"),
               ("Discount rate (WACC)", "=B20*B17+(1-B20)*B18*(1-B19)+B11", PCT, "Weighted cost, plus the scenario's extra risk"), ("Return on new capital after year 10", "=B20*B17+(1-B20)*B18*(1-B19)+0.02", PCT, "Base WACC + 2 points: a modest lasting advantage")]
    for r, (label, x, fmt, basis) in enumerate(capital, 14):
        put(ws, f"A{r}", label), put(ws, f"B{r}", x, fmt), explain(ws, f"C{r}", basis)
    heads(ws, 24, ["Company", "Value", "Source"])
    facts = [("Latest annual revenue", n.revenue / unit, MONEY, src), ("Latest annual operating income", n.operating_income / unit, MONEY, src), ("Total debt, with leases", fin(n.total_debt) / unit, MONEY, src), ("Cash and short-term investments", fin(n.cash) / unit, MONEY, src),
             ("Minority interest, book value", fin(n.minority) / unit, MONEY, src), ("Shares (crore)" if unit == 1e7 else "Shares (million)", co.shares / unit, SHARE, co.source), ("Market value", "=B30*B32", MONEY, "Shares × price"), (f"Share price ({mark or co.currency})", co.price, SHARE, f"{co.source}, {dt.date.today():%d %b %Y}")]
    for r, (label, x, fmt, basis) in enumerate(facts, 25):
        put(ws, f"A{r}", label), put(ws, f"B{r}", x, fmt, note=basis if not isinstance(x, str) else None), explain(ws, f"C{r}", basis)
    widths(ws, 42, 14, 5)
    ws.column_dimensions["F"].width = 70

    ws = wb.create_sheet("DCF")
    title(ws, f"{co.name}: discounted cash flow", unit_name)
    row = _block(ws, 4, *[ACTIVE[x] for x in ("growth", "margin", "turns", "terminal")], "Inputs!$B$25", "Inputs!$B$26/Inputs!$B$25", "Inputs!$B$19")
    put(ws, "A11", "Discount factor"), put(ws, "A12", "Present value")
    for i in range(10):
        c = L(2 + i)
        put(ws, f"{c}11", f"=1/(1+Inputs!$B$21)^{c}4", "0.000"), put(ws, f"{c}12", f"={c}{row['fcff']}*{c}11", MONEY)
    heads(ws, 14, ["From cash flow to value per share", unit_name])
    bridge = [("Present value of years 1 to 10", "=SUM(B12:K12)", MONEY), ("Terminal value in year 10", "=K8*(1+Inputs!B10)*(1-Inputs!B10/Inputs!B22)/(Inputs!B21-Inputs!B10)", MONEY), ("Present value of terminal value", "=B16*K11", MONEY), ("Enterprise value", "=B15+B17", MONEY),
              ("Less debt", "=-Inputs!B27", MONEY), ("Less minority interest", "=-Inputs!B29", MONEY), ("Plus cash", "=Inputs!B28", MONEY), ("Equity value", "=SUM(B18:B21)", MONEY),
              (f"Value per share ({mark or co.currency})", "=B22/Inputs!B30", SHARE), (f"Share price ({mark or co.currency})", "=Inputs!B32", SHARE), ("Value against price", "=B23/B24-1", PCT)]
    for r, (label, f, fmt) in enumerate(bridge, 15):
        strong = label.startswith(("Enterprise", "Equity", "Value per"))
        put(ws, f"A{r}", label, bold=strong), put(ws, f"B{r}", f, fmt, bold=strong, fill=KEY if label.startswith("Value per") else None)
    heads(ws, 27, ["Sense checks", "Result"])
    checks = [("Terminal value as a share of the total", "=B17/B18", PCT), ("Return on new capital, after tax", "=Inputs!B8*(1-Inputs!B19)*Inputs!B9", PCT), ("Does growth add value?", '=IF(B29>Inputs!B21,"Yes: new capital earns more than it costs","No: new capital earns less than it costs")', None),
              ("Discount rate above terminal growth by 1.5 points?", '=IF(Inputs!B21-Inputs!B10>=0.015,"OK","Too close: value is unreliable")', None), ("Implied EV / operating income", "=B18/Inputs!B26", MULT), ("Market EV / operating income", "=(Inputs!B31+Inputs!B27+Inputs!B29-Inputs!B28)/Inputs!B26", MULT)]
    for r, (label, f, fmt) in enumerate(checks, 28):
        put(ws, f"A{r}", label), put(ws, f"B{r}", f, fmt)
    widths(ws, 46, 13, 11)
    ws.freeze_panes = "B5"

    ws = wb.create_sheet("Scenarios")
    title(ws, "All three scenarios side by side", "Live: change any blue cell on Inputs")
    heads(ws, 4, ["", "Bear", "Base", "Bull"])
    labels = [f"Value per share ({mark or co.currency})", "Against price", "Discount rate"]
    for r, label in enumerate(labels, 5):
        put(ws, f"A{r}", label, bold=r == 5)
    for i, col in enumerate("CDE"):
        put(ws, f"A{10 + 9 * i}", ("Bear", "Base", "Bull")[i] + " case", bold=True)
        g, m, t, tg = (f"Inputs!${col}${r}" for r in (7, 8, 9, 10))
        block = _block(ws, 11 + 9 * i, g, m, t, tg, "Inputs!$B$25", "Inputs!$B$26/Inputs!$B$25", "Inputs!$B$19")
        out = L(2 + i)
        put(ws, f"{out}7", f"=Inputs!$B$21-Inputs!$B$11+Inputs!${col}$11", PCT)
        put(ws, f"{out}5", f"=({_ev(block, f'{out}$7', tg, 'Inputs!$B$22')}-Inputs!$B$27-Inputs!$B$29+Inputs!$B$28)/Inputs!$B$30", SHARE, bold=True, fill=KEY)
        put(ws, f"{out}6", f"={out}5/Inputs!$B$32-1", PCT)
    widths(ws, 34, 13, 11)

    ws = wb.create_sheet("Sensitivity")
    title(ws, "Value per share: discount rate against terminal growth", "The scenario in use. Live formulas, not a data table")
    put(ws, "A4", "Discount rate ↓   Terminal growth →", bold=True, fill=FILL)
    for i, d in enumerate((-.01, -.005, 0, .005, .01)):
        put(ws, f"{L(2 + i)}4", f"=Inputs!$B$10{d:+}" if d else "=Inputs!$B$10", PCT, bold=True, fill=FILL)
        put(ws, f"A{12 + 9 * i}", f"Workings for terminal growth in column {L(2 + i)}", bold=True)
        block = _block(ws, 13 + 9 * i, *[ACTIVE[x] for x in ("growth", "margin", "turns")], f"${L(2 + i)}$4", "Inputs!$B$25", "Inputs!$B$26/Inputs!$B$25", "Inputs!$B$19")
        for j, e in enumerate((-.02, -.01, 0, .01, .02)):
            put(ws, f"A{5 + j}", f"=Inputs!$B$21{e:+}" if e else "=Inputs!$B$21", PCT, bold=True)
            w, tg = f"$A{5 + j}", f"{L(2 + i)}$4"
            put(ws, f"{L(2 + i)}{5 + j}", f'=IF({w}-{tg}<0.015,"n/m",({_ev(block, w, tg, "Inputs!$B$22")}-Inputs!$B$27-Inputs!$B$29+Inputs!$B$28)/Inputs!$B$30)', SHARE, fill=KEY if d == e == 0 else None)
    widths(ws, 46, 13, 11)
    history_sheet(wb, co, unit, unit_name, src)
    notes_sheet(wb, [f"Statements, prices and share count: {co.source}. Prices as of {dt.date.today():%d %b %Y}.", *co.notes, "Free cash flow = operating profit after tax − reinvestment, where reinvestment = added revenue ÷ revenue per rupee of capital.",
                     "Terminal value assumes growth that must be paid for: cash flow = profit × (1 − growth ÷ return on new capital).", "Minority interest is at book value. For groups with valuable listed subsidiaries, replace it with market value.",
                     "Debt includes lease liabilities (Ind AS 116) where Yahoo reports them."])
    wb.move_sheet("DCF", -1)
    out = save(wb, path)
    d = val.dcf(co, a)
    need = val.reverse_dcf(co, a)
    return {**out, "model": "dcf", "company": co.name, "value_per_share": round(d["value"], 2), "price": co.price, "upside": round(d["value"] / co.price - 1, 4), "wacc": round(a.wacc, 4), "beta": round(beta, 2),
            "terminal_share": round(d["tv_share"], 3), "growth_implied_by_price": None if need is None else round(need, 4), "base_assumptions": {x: round(y, 4) for x, y in vars(a).items()}, "warnings": co.notes}


def history_sheet(wb, co, unit, unit_name, src):
    ws = wb.create_sheet("History")
    title(ws, f"{co.name}: past results", f"{unit_name} · {src}")
    s, years = co.statements, len(co.statements)
    heads(ws, 4, ["Year to", *[f"{d:%b %Y}" for d in s.index]])
    items = [("Revenue", "revenue"), ("Operating income", "operating_income"), ("Depreciation and amortisation", "da"), ("Net profit", "net_income"), ("Operating cash flow", "cfo"), ("Capital expenditure", "capex"), ("Total debt", "total_debt"), ("Cash", "cash"), ("Shareholders' equity", "equity")]
    for r, (label, key) in enumerate(items, 5):
        put(ws, f"A{r}", label)
        for i in range(years):
            x = s[key].iloc[i]
            put(ws, f"{L(2 + i)}{r}", float(x) / unit if np.isfinite(x) else "n/a", MONEY)
    heads(ws, 15, ["Ratios", *[""] * years])
    lines = [("Revenue growth", lambda c, p: f"=IFERROR({c}5/{p}5-1,\"n/a\")" if p else "n/a"), ("Operating margin", lambda c, p: f'=IFERROR({c}6/{c}5,"n/a")'), ("Net margin", lambda c, p: f'=IFERROR({c}8/{c}5,"n/a")'), ("Free cash flow margin", lambda c, p: f'=IFERROR(({c}9+{c}10)/{c}5,"n/a")'),
             ("Operating cash flow ÷ net profit", lambda c, p: f'=IFERROR({c}9/{c}8,"n/a")'), ("Return on equity, year end", lambda c, p: f'=IFERROR({c}8/{c}13,"n/a")')]
    for r, (label, make) in enumerate(lines, 16):
        put(ws, f"A{r}", label)
        for i in range(years):
            put(ws, f"{L(2 + i)}{r}", make(L(2 + i), L(1 + i) if i else None), PCT)
    widths(ws, 36, 14, years + 1)
    for row in ws.iter_rows(min_row=5, max_row=21, min_col=2):
        for c in row:
            c.alignment = Alignment(horizontal="right")


# ------------------------------------------------------------------ lenders

def excess_returns(co, path, risk_free, premium, beta=None) -> dict:
    """Residual income model for banks, NBFCs and insurers."""
    unit, unit_name, mark = UNIT.get(co.currency, (1e7, f"{co.currency} crore", ""))
    b, s = val.company_beta(co), co.statements
    beta = b["adjusted"] if beta is None else beta
    ke, roe = risk_free + beta * premium, float((s.net_income / s.equity.rolling(2, min_periods=1).mean()).tail(3).mean())
    payout = -(s.dividends.tail(3).sum()) / s.net_income.tail(3).sum()
    payout = float(np.clip(payout, 0, 1)) if np.isfinite(payout) else 0.3
    src = f"{co.source}, FY{s.index[-1].year % 100:02d} annual accounts"
    wb = Workbook()
    ws = wb.active
    ws.title = "Valuation"
    title(ws, f"{co.name}: residual income valuation", f"{co.symbol} · {unit_name} unless stated · blue = input, black = formula")
    heads(ws, 4, ["Inputs", "Value", "Basis"])
    rows = [("Shareholders' equity", float(s.equity.iloc[-1]) / unit, MONEY, src), ("Shares (crore)" if unit == 1e7 else "Shares (million)", co.shares / unit, SHARE, co.source), ("Share price", co.price, SHARE, f"{co.source}, {dt.date.today():%d %b %Y}"), ("Starting return on equity", roe, PCT, "Average of the last three years, on average equity"),
            ("Dividend payout", payout, PCT, "Dividends divided by profit, last three years"), ("Risk-free rate", risk_free, PCT, "10-year government bond yield. Replace with today's"), ("Beta", beta, SHARE, f"Weekly over five years against the {b['index']}, adjusted towards 1" if b["weeks"] else "Assumed"), ("Equity risk premium", premium, PCT, "An assumption. Test other values"),
            ("Cost of equity", "=B10+B11*B12", PCT, "Risk-free rate + beta × premium"), ("Lasting return above cost of equity", 0.0, PCT, "0% means any edge is gone after 10 years. Try 1% to 3% for a bank with a durable deposit advantage"),
            ("Growth after year 10", 0.05, PCT, "Only matters when the lasting return above isn't zero")]
    for r, (label, x, fmt, basis) in enumerate(rows, 5):
        put(ws, f"A{r}", label), put(ws, f"B{r}", x, fmt), explain(ws, f"C{r}", basis)
    heads(ws, 17, ["Forecast", *[f"Year {i}" for i in range(1, 11)]])
    for r, label in enumerate(("Return on equity", "Opening equity", "Profit", "Charge for equity", "Residual income", "Present value"), 18):
        put(ws, f"A{r}", label)
    for i in range(10):
        c, p = L(2 + i), L(1 + i)
        put(ws, f"{c}18", f"=$B$8+($B$13+$B$14-$B$8)*{i}/10", PCT)
        put(ws, f"{c}19", "=$B$5" if i == 0 else f"={p}19+{p}20*(1-$B$9)", MONEY)
        put(ws, f"{c}20", f"={c}19*{c}18", MONEY), put(ws, f"{c}21", f"={c}19*$B$13", MONEY), put(ws, f"{c}22", f"={c}20-{c}21", MONEY), put(ws, f"{c}23", f"={c}22/(1+$B$13)^{i + 1}", MONEY)
    heads(ws, 25, ["Value", unit_name])
    for r, (label, f, fmt) in enumerate([("Book value today", "=B5", MONEY), ("Residual income, years 1 to 10", "=SUM(B23:K23)", MONEY), ("Residual income after year 10", "=B14*(K19+K20*(1-B9))/(B13-B15)/(1+B13)^10", MONEY), ("Equity value", "=SUM(B26:B28)", MONEY), (f"Value per share ({mark or co.currency})", "=B29/B6", SHARE), ("Value against price", "=B30/B7-1", PCT), ("Price to book the model supports", "=B29/B5", MULT), ("Price to book today", "=B7*B6/B5", MULT)], 26):
        put(ws, f"A{r}", label, bold=r in (29, 30)), put(ws, f"B{r}", f, fmt, bold=r in (29, 30), fill=KEY if r == 30 else None)
    widths(ws, 40, 13, 11)

    ws, calc = wb.create_sheet("Sensitivity"), wb.create_sheet("Workings")
    title(ws, "Value per share: return on equity against cost of equity", "Live formulas")
    title(calc, "Workings for the sensitivity table", "One row per cell of the table")
    heads(calc, 4, ["Case", "Return on equity", "Cost of equity", *[f"Equity, year {i}" for i in range(1, 11)], *[f"PV, year {i}" for i in range(1, 11)], "Value per share"])
    put(ws, "A4", "Return on equity ↓   Cost of equity →", bold=True, fill=FILL)
    row = 5
    for i, d in enumerate((-.02, -.01, 0, .01, .02)):
        put(ws, f"{L(2 + i)}4", f"=Valuation!$B$13{d:+}" if d else "=Valuation!$B$13", PCT, bold=True, fill=FILL)
        for j, e in enumerate((-.04, -.02, 0, .02, .04)):
            put(ws, f"A{5 + j}", f"=Valuation!$B$8{e:+}" if e else "=Valuation!$B$8", PCT, bold=True)
            put(calc, f"A{row}", f"=\"Case \"&{row - 4}"), put(calc, f"B{row}", f"=Sensitivity!$A${5 + j}", PCT), put(calc, f"C{row}", f"=Sensitivity!{L(2 + i)}$4", PCT)
            for t in range(10):
                roe_t = f"($B{row}+($C{row}+Valuation!$B$14-$B{row})*{t}/10)"
                roe_p = f"($B{row}+($C{row}+Valuation!$B$14-$B{row})*{t - 1}/10)"
                put(calc, f"{L(4 + t)}{row}", "=Valuation!$B$5" if t == 0 else f"={L(3 + t)}{row}*(1+{roe_p}*(1-Valuation!$B$9))", MONEY)
                put(calc, f"{L(14 + t)}{row}", f"={L(4 + t)}{row}*({roe_t}-$C{row})/(1+$C{row})^{t + 1}", MONEY)
            put(calc, f"X{row}", f"=(Valuation!$B$5+SUM(N{row}:W{row})+Valuation!$B$14*M{row}*(1+($B{row}+($C{row}+Valuation!$B$14-$B{row})*0.9)*(1-Valuation!$B$9))/($C{row}-Valuation!$B$15)/(1+$C{row})^10)/Valuation!$B$6", SHARE)
            put(ws, f"{L(2 + i)}{5 + j}", f"=Workings!X{row}", SHARE, fill=KEY if d == e == 0 else None)
            row += 1
    widths(ws, 40, 13, 6), widths(calc, 12, 13, 24)
    notes_sheet(wb, [f"Statements, prices and share count: {co.source}. Prices as of {dt.date.today():%d %b %Y}.", *co.notes, "Banks and lenders are valued on book value plus returns above the cost of equity. A cash flow DCF doesn't suit them, because debt is their raw material.",
                     "Returns fade over ten years to the cost of equity plus any lasting return above it (cell B14, zero by default).", "Book value is only as good as the loan book: check gross and net NPA, restructured loans and provision cover first."])
    out = save(wb, path)
    v = val.residual_income(co, ke)
    return {**out, "model": "residual income", "company": co.name, "value_per_share": round(v, 2), "price": co.price, "upside": round(v / co.price - 1, 4), "cost_of_equity": round(ke, 4), "beta": round(beta, 2), "roe": round(roe, 4), "payout": round(payout, 3), "warnings": co.notes}


# ------------------------------------------------------------------ comps

def comps(symbols: list[str], path) -> dict:
    """The first symbol is the target; the rest are its peers."""
    from concurrent.futures import ThreadPoolExecutor

    def one(symbol):
        try:
            co = data.get_company(symbol)
            try:
                quarters = data.get_quarters(co)
            except data.DataError:
                quarters = co.statements.iloc[:0]
            return co, *data.latest_year(co, quarters)
        except data.DataError as error:
            return f"{symbol}: {error}"
    with ThreadPoolExecutor(max_workers=5) as pool:
        found = list(pool.map(one, symbols))
    failed, good = [x for x in found if isinstance(x, str)], [x for x in found if not isinstance(x, str)]
    if isinstance(found[0], str) or len(good) < 3:
        raise data.DataError("Comps need the target and at least two peers with data. " + " ".join(failed))
    target = good[0][0]
    odd = [co.name for co, _, _ in good if co.is_financial != target.is_financial]
    if odd:
        raise data.DataError(f"Don't mix lenders with other companies: their multiples mean different things. Remove {', '.join(odd)}.")
    money = {co.currency for co, _, _ in good}
    if len(money) > 1:
        raise data.DataError("These companies trade in different currencies. Compare companies from one market.")
    unit, unit_name, mark = UNIT.get(target.currency, (1e7, f"{target.currency} crore", ""))
    lender, last = target.is_financial, 5 + len(good) - 1
    wb = Workbook()
    ws = wb.active
    ws.title = "Data"
    title(ws, "Sourced figures", f"{unit_name} unless stated · {target.source} · every blue cell is an input")
    heads(ws, 4, ["Company", "Symbol", "Period", f"Price ({mark})", "Shares (crore)" if unit == 1e7 else "Shares (million)", "Debt", "Cash", "Minority interest", "Equity", "Revenue", "Operating income", "Depreciation", "Net profit", "Revenue growth a year"])
    for r, (co, y, label) in enumerate(good, 5):
        put(ws, f"A{r}", co.name, bold=r == 5), put(ws, f"B{r}", co.symbol), put(ws, f"C{r}", label)
        cells = [co.price, co.shares / unit, *[fin(y[k]) / unit for k in ("total_debt", "cash", "minority", "equity")], y.revenue / unit, *[float(y[k]) / unit if np.isfinite(y[k]) else "n/a" for k in ("operating_income", "da")], y.net_income / unit, fun.growth_rate(co.statements.revenue)]
        for i, x in enumerate(cells):
            x = "n/a" if not isinstance(x, str) and not np.isfinite(x) else x if isinstance(x, str) else float(x)
            put(ws, f"{L(4 + i)}{r}", x, PCT if i == 10 else SHARE if i < 2 else MONEY)
    widths(ws, 40, 14, 14)
    ws.row_dimensions[4].height = 32
    ws.freeze_panes = "B5"

    ws = wb.create_sheet("Comps", 0)
    title(ws, f"{target.name}: comparable companies", f"{unit_name} unless stated · formulas read the Data sheet · n/m = not meaningful")
    ratio = lambda top, bottom: f'=IFERROR(IF(AND(ISNUMBER({bottom}),{bottom}>0),{top}/{bottom},"n/m"),"n/m")'  # noqa: E731
    D = lambda col, r: f"Data!{col}{r}"  # noqa: E731
    if lender:
        columns = [("Market value", lambda r: f"={D('D', r)}*{D('E', r)}", MONEY), ("P/E", lambda r: ratio(f"B{r}", D("M", r)), MULT), ("P/B", lambda r: ratio(f"B{r}", D("I", r)), MULT), ("Return on equity", lambda r: ratio(D("M", r), D("I", r)), PCT), ("Net margin", lambda r: ratio(D("M", r), D("J", r)), PCT), ("Revenue growth", lambda r: f"={D('N', r)}", PCT)]
        implied = [("P/E", "C", "Data!$M$5", 0), ("P/B", "D", "Data!$I$5", 0)]
    else:
        ebitda = lambda r: f"({D('K', r)}+{D('L', r)})"  # noqa: E731
        columns = [("Market value", lambda r: f"={D('D', r)}*{D('E', r)}", MONEY), ("Enterprise value", lambda r: f"=B{r}+{D('F', r)}+{D('H', r)}-{D('G', r)}", MONEY), ("EBITDA", lambda r: f'=IFERROR({D("K", r)}+{D("L", r)},"n/a")', MONEY), ("EV / EBITDA", lambda r: ratio(f"C{r}", f"D{r}"), MULT), ("EV / Sales", lambda r: ratio(f"C{r}", D("J", r)), MULT),
                   ("P/E", lambda r: ratio(f"B{r}", D("M", r)), MULT), ("P/B", lambda r: ratio(f"B{r}", D("I", r)), MULT), ("EBITDA margin", lambda r: f'=IFERROR(D{r}/{D("J", r)},"n/m")', PCT), ("Return on equity", lambda r: ratio(D("M", r), D("I", r)), PCT), ("Net debt / EBITDA", lambda r: f'=IFERROR(IF(D{r}>0,({D("F", r)}-{D("G", r)})/D{r},"n/m"),"n/m")', MULT), ("Revenue growth", lambda r: f"={D('N', r)}", PCT)]
        implied = [("EV / EBITDA", "E", "$D$5", 1), ("P/E", "G", "Data!$M$5", 0)]
    heads(ws, 4, ["Company", *[c[0] for c in columns]])
    ws.row_dimensions[4].height = 32
    for r in range(5, last + 1):
        put(ws, f"A{r}", f"=Data!A{r}", bold=r == 5, fill=KEY if r == 5 else None)
        for i, (_, make, fmt) in enumerate(columns, 2):
            put(ws, f"{L(i)}{r}", make(r), fmt, bold=r == 5, fill=KEY if r == 5 else None).alignment = Alignment(horizontal="right")
    stats = last + 2
    heads(ws, stats, ["Peers only, without the target", *[""] * len(columns)])
    first = 2 if lender else 4
    for j, (label, f) in enumerate([("Highest", "MAX({})"), ("Upper quartile", "QUARTILE({},3)"), ("Median", "MEDIAN({})"), ("Lower quartile", "QUARTILE({},1)"), ("Lowest", "MIN({})")], stats + 1):
        put(ws, f"A{j}", label, bold=label == "Median")
        for i in range(first, len(columns) + 1):
            c = L(i + 1)
            put(ws, f"{c}{j}", f'=IFERROR({f.format(f"{c}6:{c}{last}")},"n/m")', columns[i - 1][2], bold=label == "Median").alignment = Alignment(horizontal="right")
    top = stats + 8
    heads(ws, top, [f"{target.name}: value per share at peer multiples ({mark})", "Lower quartile", "Median", "Upper quartile", "Median against price"])
    ws.row_dimensions[top].height = 32
    for j, (label, col, metric, ev) in enumerate(implied, top + 1):
        put(ws, f"A{j}", f"On {label}")
        for c, back in (("B", 4), ("C", 3), ("D", 2)):
            worth = f"{col}{stats + back}*{metric}" + ("-Data!$F$5-Data!$H$5+Data!$G$5" if ev else "")
            put(ws, f"{c}{j}", f'=IFERROR(IF({metric}>0,({worth})/Data!$E$5,"n/m"),"n/m")', SHARE).alignment = Alignment(horizontal="right")
        put(ws, f"E{j}", f'=IFERROR(C{j}/Data!$D$5-1,"n/m")', PCT).alignment = Alignment(horizontal="right")
    put(ws, f"A{top + len(implied) + 1}", "Share price"), put(ws, f"B{top + len(implied) + 1}", "=Data!$D$5", SHARE)
    widths(ws, 52, 13, len(columns) + 1)
    ws.freeze_panes = "B5"
    warnings = [f"{co.name}: {n}" for co, _, _ in good for n in co.notes] + failed
    periods = {label for _, _, label in good}
    if len(periods) > 1:
        warnings.append(f"Periods differ ({', '.join(sorted(periods))}), because Yahoo lacks some quarters. Fill the gaps from the companies' filings if it matters.")
    notes_sheet(wb, [f"Figures: {target.source}. Prices as of {dt.date.today():%d %b %Y}.", "Profits are for the last twelve months where four unbroken quarters exist, otherwise the last financial year. The Period column says which.", "Revenue growth is compounded over the annual accounts available, usually three or four years.",
                     "Enterprise value = market value + debt + minority interest − cash. Debt includes leases where Yahoo reports them.", *warnings])
    out = save(wb, path)
    table = []
    for co, y, label in good:
        ev = co.market_cap + fin(y.total_debt) + fin(y.minority) - fin(y.cash)
        e = y.operating_income + y.da
        table.append({"company": co.name, "symbol": co.symbol, "period": label, "market_value_cr": round(co.market_cap / unit), "pe": round(co.market_cap / y.net_income, 1) if y.net_income > 0 else None, "pb": round(co.market_cap / y.equity, 1) if y.equity > 0 else None,
                      "ev_ebitda": round(ev / e, 1) if not lender and e > 0 else None, "roe": round(y.net_income / y.equity, 3) if y.equity > 0 else None})
    return {**out, "target": target.name, "companies": table, "warnings": warnings}
