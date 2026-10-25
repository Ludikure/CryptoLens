# One rule, forward: weekly close > Hull MA 20 on the holdout

**Status:** PRE-DECLARED 2026-10-25. Written before the holdout was scored. Results are appended below the line.
**Script:** `ml-training/weekly_hma20_holdout.py`. Parent: [[weekly-indicator-holding-battery]] (`4346d64`).

## Why this is allowed

The parent's holdout rule opens the frozen period only for a SUPPORTED rule, and close > Hull MA 20 was INCONCLUSIVE:
it passed every replication leg (ETH, XRP, 78% of the falling panel) and failed only the multiple-testing legs (Holm
0.28, WRC 0.11) after ~100 weekly rules across four notes. The user approved scoring it forward (*"Yes, go ahead"*).

This is a **new, single confirmatory test**: one rule, fixed here, nothing tuned, so there is no family to correct
for. What it cannot do is undo the selection: the rule was chosen as the best of many on the development data, so
its development numbers are optimistic, and only data it was not chosen on can say more.

## The rule (fixed; identical to the parent)

- Weekly bars Monday → Sunday, complete weeks. HMA 20 = WMA4(2 · WMA10(close) − WMA20(close)).
- Long when the Sunday weekly close > HMA 20, else cash. Traded at the next daily close. Fee 0.0855% per side.
- Indicators use all data up to each week; that is causal, so the pre-holdout history only warms them up.

## Data and window

- **Holdout:** 2025-12-29 → the last complete week in each file. Today: BTC / ETH / XRP to 2026-10-19 (~42 weeks);
  the 23-coin panel to 2026-07-31 (~30 weeks; NEAR excluded as in the parent).
- The position on 2025-12-29 is the state at the 2025-12-28 close (known then).

## Statistics

Per asset over the holdout: CAGR and B&H CAGR, max drawdown both, exposure, trades, **timing alpha** (annualised mean
of net − exposure × coin return), and a circular-shift random-timing percentile (2,000 shifts of at least 28 days; the
parent's 182-day minimum does not fit a 300-day window).

## Verdict (fixed here)

- **CONFIRMED:** timing alpha > 0 on at least 2 of BTC / ETH / XRP, AND panel median timing alpha > 0, AND ≥ 60% of
  panel coins with timing alpha > 0.
- **FAILED:** BTC timing alpha < 0 AND panel median timing alpha < 0.
- Otherwise **MIXED**.

**Power, stated before the result:** 30–42 weeks hold perhaps 2–6 trades per coin, and the panel's coins share one
market. A rule with a true +20%/yr timing alpha could fail this window, and a rule with none could pass it. CONFIRMED
would be weak evidence and FAILED would be weak evidence. The window can only say something loud if the rule fails
everywhere, or passes everywhere with the drawdown cut.

## Forward log

The same script re-scores with the same rule and criteria whenever the price files are extended. **The final reading
is at 2027-12-27** (two years of holdout); interim readings are reported and never change the rule.

## Prediction (mine, before the run)

Development showed +25.7%/yr on BTC; selection shrinkage makes the true figure smaller. I expect **MIXED or CONFIRMED
with BTC timing alpha positive but below +15%/yr**, and a smaller drawdown than B&H on most coins. About a 50% chance
of CONFIRMED.

---

## Results
