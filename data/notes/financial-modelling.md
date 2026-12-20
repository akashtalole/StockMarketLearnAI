## Study notes

### Key ideas

An **integrated financial model** links the P&L, balance sheet and cash flow statement so that changing one assumption flows through all three, and on to the valuation.

1. **Workbook setup:** consistent formatting, inputs kept separate from calculations, one sheet per schedule.
2. **Historical data:** usually 5 or more years of financials, cleaned and standardised.
3. **Assumptions:** growth rates, margins, working-capital days, capex and tax rate. Ground each one in history and in industry context.
4. **Revenue model:** break revenue into its drivers (volume × price, or segments).
5. **Asset schedule:** opening gross block + capex − disposals; depreciation; net block.
6. **Debt schedule:** opening debt + borrowings − repayments, and the interest cost.
7. **Reserves schedule:** opening reserves + PAT − dividends.
8. **Projections:** a P&L and balance sheet for the forecast years.
9. **Cash flow statement:** derived from changes in the balance sheet. The model *balances* when assets equal liabilities plus equity.
10. **Valuation:** FCFF or FCFE, cost of equity (risk-free rate + β × equity risk premium), WACC with the debt tax shield, terminal growth, and DCF.

### Formulas

$$
FCFF = EBIT(1-t) + D\&A - \text{Capex} - \Delta NWC
$$

$$
WACC = \frac{E}{V}R_e + \frac{D}{V}R_d(1-t), \qquad R_e = R_f + \beta(R_m - R_f)
$$

!!! tip "Sanity checks"
    The terminal value is often more than half of the DCF value. Run a sensitivity table (WACC against terminal growth) and be suspicious when terminal growth comes close to the discount rate.
