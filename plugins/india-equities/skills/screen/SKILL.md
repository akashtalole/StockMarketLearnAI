---
name: screen
description: Search every company listed on NSE or BSE for ones that match financial criteria, then check the matches against their accounts. Use when the user wants stock ideas to research, asks for companies with a high return on equity, low debt, a low P/E, a good dividend or strong momentum, or says screen, filter, shortlist or "find me" about Indian stocks.
argument-hint: "[what you're looking for]"
---

# Screen Indian stocks

Follow the `market-data` skill for conventions. A screen produces names to research. It never produces a recommendation.

## 1. Turn the request into filters

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" screen --list
```

That shows the filters, their units and the ready-made presets. Translate vague words into numbers and tell the user what you chose: "good returns" might be return on equity above 18%. Unless they say otherwise, set a minimum market value of about ₹2,000 crore, because figures for smaller companies are patchier and the shares can be hard to sell.

If they want something the filters can't measure, such as good management or a growing market, say so. Screen on what's measurable, then research the rest.

## 2. Run it, with checking on

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/india.py" screen --preset "Quality at a fair price" --filter market_value=10000: --check 15
```

`--filter` can be repeated, and overrides the preset. Give limits as `low:high`, leaving either side empty.

More than about 40 matches means the filters are loose; fewer than five, tight. Adjust once, and say what you changed. Don't keep adjusting until a stock you had in mind appears.

## 3. Read the check

For each company in `checked`:

- `confirmed`: our own calculation agrees.
- `doubtful`: it misses a limit when worked out from the accounts. `misses` says where. Look at it before dropping it, because the two sources cover different months.
- `unchecked`: no accounts were available.

Pass on `warnings`, `weakness` and `cannot_see`. The last one matters: companies with missing data are skipped, so never say a company "failed" because it isn't listed.

## 4. Answer

1. What you searched for, in one line, and how many passed
2. A table of up to ten, with the figures that matter to this request
3. What the list has in common. If half are metal companies at the top of the cycle, that's the finding
4. Two or three worth a closer look, and the question each one raises
5. What the screen can't see

Offer the next step: `comps` or `dcf` for one of them.
