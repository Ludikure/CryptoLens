# Weekly RSI + moving-average combinations as holding systems, judged without leaning on buy-and-hold

**Status:** PRE-DECLARED 2026-10-24. Written before anything was computed. Results are appended below the line.
**Script:** `ml-training/weekly_rsi_ma_combos.py`. Parents: [[weekly-holding-systems]] (`cc7d5ce`),
[[weekly-oversold-followup]] (`45b0274`), [[weekly-direction]].

## Question

User: *"Does any combination of rsi and ema or sma on weekly provide any signal to buy and hold? … Measure it. Buying
and holding is misleading because btc history is short and it was only going up for a long time."*

The parent tested weekly RSI rules and weekly MA rules separately as holding systems, and one RSI-entry/SMA-exit
rule. It never held an RSI + MA **combination** as a position. [[weekly-direction]] tested combinations for next-week
and next-month direction only (0 of 168).

The user's objection to buy-and-hold is correct as a benchmark problem: on a series that rose ~95%/yr, any rule that
is out of the market part of the time loses to B&H on return by construction, and a rule that is in during the rise
looks good by construction. So **no verdict here uses beating B&H's return**. Four benchmarks that do not reward the
drift are used instead.

## Benchmarks that remove the up-drift

1. **Exposure-matched constant holding.** A rule invested e% of the time is compared with holding e% of the money in
   the coin every day. Daily excess `x_t = net_t − e · r_t`. Its annualised mean is the **timing alpha**: the return
   the rule earns from *when* it is in, after taking away what the drift pays any position of that average size. B&H
   has timing alpha 0 by definition; a rule with positive timing alpha would have made money on a coin with zero drift.
2. **Circular-shift random timing** (the parent's): 2,000 shifts of the rule's own position series by at least 26
   weeks. Same exposure, trade count and durations, random timing. Percentile of the real rule.
3. **Cycle windows.** BTC split at the halvings, fixed here: [start, 2016-07-09), [2016-07-09, 2020-05-11),
   [2020-05-11, 2024-04-20), [2024-04-20, 2025-12-29). Each window holds a bull and a bear. Timing alpha per window.
   Bull and bear phases (peak to trough and trough to peak, dated from the close series, descriptive only): share of
   each fall avoided and each rise captured.
4. **Coins that went down.** The 24-coin panel from 2020 (rules start after the 50-week warm-up, ~end-2021): most alts
   are below their 2021 prices, so B&H lost money. Does a rule make money where B&H did not? Median CAGR of the rule
   vs B&H, and the share of coins with timing alpha > 0. ETH (Coinbase 2016) and XRP (Bitstamp 2016; XRP spent
   2018–2024 below its 2018 high) are the long replications.

## Rules (32, fixed here; none added after the run)

MA ∈ {SMA, EMA} of weekly closes; RSI is Wilder RSI-14 on weekly closes. Positions are long or cash.

| Family | Rule | Count |
|---|---|---:|
| Components (references) | close > MA n, n ∈ {20, 40, 50}, SMA and EMA | 6 |
| | RSI > 50, RSI > 55 | 2 |
| C1 AND filter | hold while close > MA n AND RSI > L; n ∈ {20, 40, 50}, MA ∈ {SMA, EMA}, L ∈ {50, 55} | 12 |
| C3 dip in uptrend | enter when RSI < E while close > SMA n; exit when close < SMA n; E ∈ {40, 45}, n ∈ {40, 50} | 4 |
| C4 asymmetric | enter when close > MA n AND RSI > 50; exit only when close < MA n; n ∈ {20, 40, 50}, SMA and EMA | 6 |
| C5 cross + filter | MA10 > MA40 AND RSI > 50, SMA and EMA | 2 |

Hysteresis rules (C3, C4) take entries only after the 50-week warm-up (no carried-in positions; the parent's M3 defect).

Execution, data, fee and window are the parent's: weekly signal at the Sunday close, traded at the next daily close,
fee 0.0855% per side (0.25% robustness run), development < 2025-12-29. BTC Bitstamp from 2012.

## Verdict rule

A rule is **SUPPORTED** only if all hold:
- BTC random-timing percentile, Holm-adjusted across the 32 rules, p < 0.05;
- BTC timing alpha > 0, and White's Reality Check on `x_t` across the 32 rules p < 0.05;
- at least 5 completed BTC trades;
- timing alpha > 0 in at least 3 of the 4 BTC cycle windows;
- random-timing percentile > 50 on ETH and XRP, and timing alpha > 0 on at least 60% of panel coins with a trade.

**NOT SUPPORTED** if the BTC percentile < 50, or BTC timing alpha < 0 and the panel's median timing alpha ≤ 0.
Otherwise **INCONCLUSIVE**. Only SUPPORTED rules open the holdout.

**Does combining add anything?** For each combination, its timing alpha minus that of its best single component
(the MA rule and the RSI rule it is built from, best of the two on the same asset). "Adds value" requires the
difference > 0 on BTC, ETH and XRP and in the panel median. Descriptive; not a verdict.

## Predictions (mine, before the run)

1. No rule is SUPPORTED.
2. BTC trend components and combinations show positive timing alpha (random percentile > 90), as in the parent.
3. AND filters lower exposure and drawdown; no combination beats its best component by more than 5 pp/yr of timing
   alpha on BTC, and "adds value" holds for no combination.
4. On the panel, combinations lose less than B&H (higher median CAGR), but the median CAGR stays negative.
5. BTC timing alpha is positive in the two complete cycle windows that contain the 2018 and 2022 bears, and
   negative or near zero in the last, short window.

---

## Results
