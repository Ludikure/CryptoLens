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

Run 1, 2026-10-24, `flow_data/weekly_combos_run1.txt` (fee 0.0855%/side); robustness `weekly_combos_fee025.txt`.
No amendments. The only edit after the run was a pandas keyword (`max(axis=1)`) to silence a deprecation warning.

**0 of 32 SUPPORTED. 2 NOT SUPPORTED (the dip-in-uptrend rules), 30 INCONCLUSIVE. Holdout not opened.**

### BTC: the timing is real-looking, after the drift is removed

Every trend component and every combination has a positive **timing alpha** of +16% to +25% a year: what the timing
earns after subtracting what holding the same average amount of BTC every day would have earned. That is the
benchmark the user asked for. B&H scores 0 on it.

| BTC 2013-08 → 2025-12 | CAGR | Sharpe | max DD | invested | timing alpha/yr | random % | cycle windows (alpha/yr) |
|---|---:|---:|---:|---:|---:|---:|---|
| B&H | +94.6% | 0.85 | −85% | 100% | 0 | — | — |
| close > SMA40 | +105% | 1.04 | −71% | 71% | **+24.8%** | 97.8 | +39 / +21 / +23 / +5 |
| close > EMA20 | +95% | 1.03 | −80% | 65% | +23.8% | 96.2 | +42 / +19 / +29 / −19 |
| C1 close > SMA20 & RSI > 50 | +91% | 1.00 | −79% | 62% | +23.6% | 96.2 | +41 / +18 / +28 / −15 |
| C4 in > SMA40 & RSI > 50, out < SMA40 | +101% | 1.02 | −71% | 70% | +23.2% | 97.4 | +41 / +18 / +23 / −7 |
| RSI > 50 | +92% | 0.98 | −79% | 66% | +21.1% | 94.5 | +37 / +12 / +30 / −17 |
| C3 RSI < 45 while > SMA50 | +7% | 0.25 | −55% | 23% | −8.6% | 29.1 | |

- **White's Reality Check on timing alpha across the 32 rules: p = 0.035** on BTC. It passes.
- **The per-rule random-timing test does not survive Holm** (best 0.70). Each rule sits at the 90th–98th percentile of
  its own shifted copies, roughly a 2–5% chance alone, and 32 tries makes that unremarkable. The rules are highly
  correlated, which is what WRC accounts for and Holm does not, so the truth lies between the two.
- **Cycle windows:** positive in 2013–16, 2016–20 and 2020–24 for every trend rule; **negative in 2024–25** for most
  (−7 to −19%/yr). Only the 50-week variants and SMA40 stayed positive. The last window is 20 months.
- **Phases:** close > SMA40 avoided 46–68% of the falls in the three big bears (2014, 2018, 2022) and captured 57–74%
  of the bull runs that followed. It avoided only 19% of the 2021 mid-cycle drop.

### Coins that fell: the rules lose less, and still lose

The 24-coin panel from end-2020: **B&H median CAGR −26%/yr; 19 of 24 coins lost money.**

| Panel | median timing alpha | coins alpha > 0 | median CAGR | coins CAGR > 0 |
|---|---:|---:|---:|---:|
| C1 close > SMA20 & RSI > 50 (best) | +6.7% | 67% | −4.4% | 38% |
| close > SMA20 | +5.5% | 75% | −8.3% | 38% |
| RSI > 55 | +5.3% | 67% | −1.7% | 42% |
| close > SMA40 (BTC's best) | −4.9% | 42% | −13.9% | 29% |
| B&H | 0 | — | −26.2% | 21% |

On the 19 coins where B&H lost money (median −29.8%/yr) the best rule's median CAGR was −3.1%, positive on 32% of
coins. **A weekly trend rule cut losses by about 20 points a year on falling alts; it did not turn them into gains.**
And the best BTC rule (SMA40) is among the worst on the panel: the ranking does not carry over.

**ETH** follows BTC (best: close > SMA20 family, alpha +29%/yr, random 98–99%, WRC p 0.106). **XRP** does not: best
alpha +12.5% (random 77%), the SMA20/EMA20 rules are negative, and every RSI > 55 rule is −24%/yr (WRC p 0.51).

### Does combining RSI with a moving average add anything? No.

Combination minus its best single component, timing alpha in pp/yr: **no combination is ahead on BTC, ETH, XRP and
the panel together.** On BTC the differences are −4.6 to +2.1 pp; panel medians are 0 to −9 pp. Adding RSI > 50 to a
price-above-MA rule mostly removes weeks the MA rule was already right about. The RSI > 55 combinations are
near-copies of RSI > 55 alone (weekly RSI > 55 almost never occurs below the 20–50-week average).

**The "buy the dip in an uptrend" rules do not work on weekly bars.** Weekly RSI never fell below 40 while BTC, ETH
or XRP was above its 40- or 50-week SMA (0 trades); at RSI < 45 there were 5–7 BTC trades and they lost (−2 to
−9%/yr alpha, random 29–43%). By the time the weekly RSI is that low, price is under its average.

### Fees

At 0.25% per side nothing moves: BTC timing alpha falls by about 0.5 pp/yr (close > SMA40 +24.3%), WRC p 0.039 /
0.113 / 0.517 on BTC / ETH / XRP, and still 0 SUPPORTED. These rules trade 1–3 times a year.

### Predictions

1. No rule SUPPORTED — **held.**
2. BTC trend rules and combinations at random percentile > 90 — **held** (89.7–97.8).
3. AND filters lower exposure and drawdown; no combination beats its best component by > 5 pp; "adds value" for none —
   **mostly held.** Exposure fell; drawdown did not (C1 SMA40 & RSI > 50 −75% vs SMA40 alone −71%).
4. Panel: combinations lose less than B&H but stay negative — **held** (−1.7 to −8% vs −26%).
5. BTC alpha positive in the 2016–20 and 2020–24 windows, ≤ 0 in 2024–25 — **held** for most rules; the 50-week and
   SMA40 rules stayed positive in the last window.

### Reading

The user's point stands and changes the picture only partly. Judged with the drift removed, **weekly trend rules on
BTC do time the market**: about +20%/yr of timing alpha, in every complete halving cycle, passing the Reality Check
across these 32 rules. That is the strongest timing result in the vault's holding tests. Three things stop it from
being SUPPORTED: the per-rule null does not survive the correction; it fails on XRP; and on the alts that fell it
cuts losses without making money, with a different best rule. It is also the same family G3 tested on daily bars and
the parent tested on weekly, so the 32 here are not the only tries. **RSI adds nothing to a moving-average rule.**
