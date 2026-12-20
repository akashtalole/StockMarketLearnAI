"""Module catalogue. The summaries are original and written for this site."""

MODULES = [
    # (number, Varsity slug, title, level, summary)
    (1, "introduction-to-stock-markets", "Introduction to Stock Markets", "Beginner",
     "Why to invest, who regulates the market, how IPOs, exchanges, indices, orders and settlement work."),
    (2, "technical-analysis", "Technical Analysis", "Beginner",
     "Candlesticks, support and resistance, volume, moving averages, indicators, Fibonacci and Dow Theory."),
    (3, "fundamental-analysis", "Fundamental Analysis", "Beginner",
     "Read annual reports and financial statements, analyse ratios and value a business with a DCF."),
    (4, "futures-trading", "Futures Trading", "Intermediate",
     "Forwards vs futures, margins and M2M, leverage, shorting, pricing, hedging and open interest."),
    (5, "option-theory", "Options Theory for Professional Trading", "Intermediate",
     "Calls and puts, moneyness, the Greeks, volatility and the normal distribution, physical settlement."),
    (6, "option-strategies", "Option Strategies", "Advanced",
     "Spreads, ratio back spreads, straddles, strangles and iron condors for directional and volatility views."),
    (7, "markets-and-taxation", "Markets and Taxation", "Intermediate",
     "Classify market income, understand capital gains vs business income, turnover and ITR forms."),
    (8, "commodities-currency-government-securities", "Currency, Commodity, and Government Securities", "Intermediate",
     "Currency pairs, bullion, energy, metals and agri commodities, electricity derivatives and G-Secs."),
    (9, "risk-management", "Risk Management and Trading Psychology", "Advanced",
     "Variance and correlation, portfolio optimisation, VaR, position sizing, Kelly and trading biases."),
    (10, "trading-systems", "Trading Systems", "Advanced",
     "Rules-based trading: pair trading with ratios and regression, calendar spreads and momentum portfolios."),
    (11, "personalfinance", "Personal Finance – Mutual Funds", "Beginner",
     "Personal finance maths, retirement planning, mutual fund types, evaluation metrics, ETFs and asset allocation."),
    (12, "innerworth", "Innerworth – Mind over Markets", "All levels",
     "A large archive of short essays on trading psychology: discipline, fear, greed and process."),
    (13, "financial-modelling", "Integrated Financial Modelling", "Advanced",
     "Build a three-statement model in Excel, with schedules and a DCF valuation."),
    (14, "insurance", "Personal Finance – Insurance", "Beginner",
     "Behavioural traps in buying insurance, and why term and health cover come first."),
    (15, "sector-analysis", "Sector Analysis", "Intermediate",
     "Sector-specific KPIs for cement, insurance, IT, autos, banks, steel, hotels, retail and real estate."),
    (16, "social-stock-exchanges-sses", "Social Stock Exchanges (SSEs)", "Beginner",
     "How social enterprises raise money on stock exchanges, including ZCZP instruments."),
    (17, "national-pension-scheme", "NPS: National Pension System", "Beginner",
     "NPS tiers, investment choices, withdrawals, tax rules and how it compares with other retirement products."),
]

VARSITY_MODULE_URL = "https://zerodha.com/varsity/module/{slug}/"


def page_name(num: int, slug: str) -> str:
    return f"{num:02d}-{slug}"


# Interactive explainers (docs/explainers/<name>.md) linked from each module page.
EXPLAINERS = {
    "compounding": "Compounding and SIPs",
    "candlestick": "Candlestick anatomy",
    "futures-leverage": "Futures leverage and M2M",
    "volatility-ranges": "Volatility and price ranges",
    "option-greeks": "Option Greeks",
    "option-payoff": "Option payoff builder",
    "bond-yield": "Bond prices and yields",
    "diversification": "Diversification",
    "position-sizing": "Position sizing simulator",
}
MODULE_EXPLAINERS = {
    "introduction-to-stock-markets": ["compounding"],
    "technical-analysis": ["candlestick"],
    "futures-trading": ["futures-leverage"],
    "option-theory": ["option-greeks", "volatility-ranges", "option-payoff"],
    "option-strategies": ["option-payoff", "option-greeks"],
    "commodities-currency-government-securities": ["bond-yield"],
    "risk-management": ["diversification", "position-sizing"],
    "trading-systems": ["position-sizing"],
    "personalfinance": ["compounding", "bond-yield"],
    "national-pension-scheme": ["compounding"],
}
