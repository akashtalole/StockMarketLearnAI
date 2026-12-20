## Study notes

### Key ideas

- **Call option:** the buyer has the *right* to buy at the strike price and pays a premium for it. The seller (writer) collects the premium and takes on the *obligation*.
- **Put option:** the buyer has the right to sell at the strike price. A put works like insurance against a fall.
- **Payoffs:** option buyers have limited loss (the premium) and open-ended profit. Option sellers have limited profit (the premium) and large potential loss, which is why sellers post margin.
- **Moneyness:** in-the-money (ITM), at-the-money (ATM) and out-of-the-money (OTM).
- **Premium = intrinsic value + time value.** Time value decays to zero by expiry.
- **The Greeks:**
    - **Delta:** how much the premium changes for a ₹1 move in the underlying. It ranges from 0 to 1 for calls and from 0 to −1 for puts, and also approximates the probability of expiring ITM.
    - **Gamma:** how fast delta changes. It is highest for ATM options close to expiry.
    - **Theta:** time decay per day. Option buyers lose it; option sellers earn it.
    - **Vega:** sensitivity to a 1% change in volatility.
- **Volatility:** historical volatility (calculated from past prices) vs implied volatility (backed out of option prices). India VIX measures the market's expected volatility.
- **Normal distribution:** under a normal model, about 68% of outcomes fall within ±1 standard deviation and about 95% within ±2. Use this to estimate likely price ranges.
- **Physical settlement:** ITM stock options held to expiry settle by delivery of shares.

### Formulas

$$
\text{Call breakeven} = K + \text{premium}, \qquad \text{Put breakeven} = K - \text{premium}
$$

$$
\sigma_{\text{annual}} = \sigma_{\text{daily}} \times \sqrt{252}, \qquad \sigma_{\text{n days}} = \sigma_{\text{annual}} \times \sqrt{n/365}
$$

Put–call parity (European options):

$$
C - P = S - K e^{-rT}
$$

### Check yourself

??? question "You buy a deep OTM call with two days to expiry. Which Greek works hardest against you?"
    Theta. Time decay accelerates close to expiry, and a deep OTM option is almost entirely time value, so it can lose most of its premium even if the underlying barely moves.
