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

### Reading 1 — 2026-10-25 (`flow_data/weekly_hma20_holdout_2026-10-25.txt`)

**Implementation fix before any result was read:** the first run built the position column from a pandas Series
whose index did not match the weekly dates, so every position was NaN → 0 (0% exposure everywhere; the printed
"result" was empty, not a reading). Fixed with `.to_numpy()`; the script now asserts nothing new, but the rule was
checked to be **identical, week for week, to the parent battery's `A8 close>HMA20`** on BTC's full history.

**Verdict: MIXED.** Timing alpha > 0 on 2 of 3 long assets; panel median timing alpha −1.7%, 48% of coins positive.

| Holdout 2025-12-29 → 2026-10-19 | rule return | B&H | rule max DD | B&H max DD | invested | trades | timing alpha | random % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BTC | **+15.2%** | −6.3% | −29% | −40% | 64% | 3 | +22.7% | 79.8 |
| ETH | −2.7% | −18.6% | −41% | −53% | 67% | 3 | +13.6% | 72.0 |
| XRP | −51.2% | −30.2% | −53% | −58% | 59% | 4 | −62.3% | 8.8 |

- **BTC:** −10.6% (out 2026-02-02 at $78.7k, before the fall to $65k), +3.0%, then in 2026-07-20 at $65.2k and out
  2026-10-12 at $81.8k (+25.1%).
- **XRP:** four losing trades, each entry after a bounce that failed within weeks. The fast rule's cost is visible:
  a coin that whipsaws around its average gets bought high and sold low repeatedly.
- **Panel (23 coins, data to 2026-07-27 — before the August–October rally):** median return −26.8% against B&H −41.5%,
  smaller max drawdown on 23 of 23. But median timing alpha −1.7% and 48% positive: in a falling market, being in cash
  ~45% of the time cuts the loss by itself; the timing of those weeks was a coin flip. That is exactly what timing
  alpha was built to separate.
- Prediction (MIXED or CONFIRMED, BTC alpha positive but below +15%/yr): **half held** — MIXED, but BTC's +22.7% is
  above the bound. As pre-declared, 3–4 trades per coin carry little weight either way.

Next reading: when the price files are next extended (the panel is three months behind the long series); final
reading 2027-12-27.
