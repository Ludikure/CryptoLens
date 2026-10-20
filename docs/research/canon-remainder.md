# Pre-declared: the remainder of the canon queue — G4 patterns, G7 calendar, G8 leftovers, G9 cross-section, G10 on-chain

**Status: DONE 2026-10-18. Pre-declared at `ba10911`; labelled amendments A1–A3 below. Result across the five: zero
SUPPORTED cells. G4: 38 pattern cells, 37 INCONCLUSIVE, 1 NOT SUPPORTED — and the Reality Check across the battery is
p = 0.014, carried by small cells (five-bar streaks +0.74R on 80 events, downside rectangle breaks +0.5R on 100–150):
a battery-level rejection with no cell-level pass, recorded as leads. G7: expiry eve and NYSE holidays are ~25%
quieter, nothing directional. G8: 26 indicator entries at chance (WRC p 0.59); floor pivots are touched LESS than a
random level the same distance away. G9: 118 state cells, none past 55%; narrow breadth and a down day across alts
lean up 4–7pp the next day. G10: MVRV < 1 marked every bottom in 8 episodes; hash ribbons nothing.**

Related: [[ta-canon-coverage]] (the queue), [[gap-fill-myths]], [[btc-alt-lead-lag]], [[trend-systems-holding]],
[[candlestick-battery]] (the first five run today), [[edge-methodology]].

## Common

Hourly OHLCV, 24 symbols (`vision_backfill/klines_long/`), 4H and midnight-grouped daily bars built from it;
77-symbol 4H closes (`csv_exports_v14`) where breadth needs the wide universe. Development < 2025-12-29;
holdout 2025-12-29 → 2026-07-31, opened once for a SUPPORTED cell. Week-cluster bootstrap CIs; fee 0.171%.
Trades through `_payoff` (market or limit, 2 ATR stop, 6 ATR target, 72h) against the momentum-matched cell
mean (symbol × half-year × r1 × r6, the G5 machinery). Direction judged at 72h / 3 days against the symbol ×
half-year base rate. Holm within each battery and **White's Reality Check across each battery's cells**
(week-resampled). Verdict per cell as in [[candlestick-battery]]: SUPPORTED if P(correct) CI lower > 0.55 and
excess-R CI lower > 0; NOT SUPPORTED if P(correct) CI upper < 0.55 and excess-R CI upper < +0.02R; else
INCONCLUSIVE. A cell is judged with ≥ 50 events in ≥ 30 weeks.

## G4 — chart patterns as objects

- **Lo–Mamaysky–Wang detector:** Nadaraya–Watson kernel smoothing of closes (Gaussian, bandwidth = 0.3 × the
  Silverman rule) over a rolling 35-bar window; local extrema of the smoothed series; every run of five
  consecutive extrema classified by LMW's ten definitions (tolerance 1.5%): head-and-shoulders and inverse,
  broadening top / bottom, triangle top / bottom, rectangle top / bottom, double top / bottom. Pattern completes
  at the fifth extremum; the trade is in the pattern's canonical direction at the close of the completing bar.
- **Bulkowski's flag:** a rise of ≥ 90% (daily) / ≥ 25% (4H) over ≤ 40 bars followed by 3–15 bars whose range
  is ≤ 25% of the rise; trade LONG on the close above the consolidation's high. **Measured-move target** is
  reported (reach rate of a 1 × pole projection) but the trade keeps the standard geometry.
- **Grimes' pullback template:** impulse ≥ 3 ATR to a 20-bar high within ≤ 10 bars; pullback touching within
  1 ATR of the 20 EMA with the pullback's 3-bar momentum below the impulse's; entry LONG on the close above the
  pullback's high. Mirror SHORT. **The Anti:** 3/10 oscillator (EMA3 − EMA10) with a 16-bar signal; signal
  rising while the oscillator dips below it and crosses back up → LONG; mirror.
- **Streaks:** 3, 4 and 5 consecutive bars of the same colour with bodies ≥ the 10-bar average; trade WITH the
  streak (continuation claim) — the G5 three-soldiers lead under its own cell.
- **Three trades per LMW pattern:** the breakout (market at completion); the throwback retest (limit at the
  pattern's level — neckline or breakout line — within 10 bars, `entry_mode='limit'`); the busted pattern (if
  the breakout closes back through the level within 5 bars, market the other way). Timeframes 4H and daily.
- Predictions: LMW patterns 48–53% correct, excess R within ±0.05, head-and-shoulders no better than the rest;
  the flag positive but rare (+0.1R, n < 100); the pullback template +0.02 to +0.06R (Grimes' small positive);
  the Anti ≈ 0; up-streaks continue (+0.1 to +0.3R), down-streaks ≈ 0; zero SUPPORTED; WRC p > 0.1.

## G7 — calendar effects with real sample sizes

- **Events:** Deribit monthly / quarterly expiry (last Friday of the month, 08:00 UTC); CME BTC futures expiry
  (last Friday, 15:00 UTC); turn of month (the last calendar day and the first two); NYSE holidays 2020–2025.
  Day-of-week and sessions were tested in [[conditional-direction-search]] and are not repeated.
- **Statistics:** mean return and mean |return| of BTC and ETH on the event day (00:00 → 00:00 UTC, and 24h
  from the expiry hour) vs other days of the same weekday, ratio of |return| with a month-cluster CI; P(up) vs
  base; the 24 hours BEFORE expiry for the "max pain pin" claim (|return| ratio). Turn of month on all 24 coins.
- **Verdict:** a SIZE effect is SUPPORTED if the |return| ratio's CI excludes 1 by ≥ 20% either way; a DIRECTION
  effect if P(up) CI lower > 0.55 or upper < 0.45. Otherwise reported.
- Predictions: expiry-day |return| 1.0–1.2× (no pin, slight expansion), direction at chance; turn of month mean
  return positive by 0.1–0.3% with a CI across zero; NYSE holidays |return| 0.8–0.9×, direction at chance.

## G8 — the indicator and level leftovers, one battery

- **Entries (4H, both sides where the rule has one):** +DI/−DI cross with ADX > 20; Parabolic SAR flip (0.02,
  0.2); SuperTrend (10, 3) flip; Donchian 20 and 55 breaks; CCI(20) crossing ±100 outward (momentum) and back
  inward (fade); Williams %R(14) crossing −20 / −80 back inward; MFI(14) crossing 20 / 80 back inward; OBV
  crossing its 20-bar average; VSA effort-without-result (volume ≥ 2 × its 20-bar average with range ≤ 0.5 ×
  the 20-bar average → fade the bar's direction); inside-bar breakout; the swing-high breakout of
  [[channel-breakout]] split by **volume ≥ 1.5 × average vs below** (Dow's confirmation).
- **Levels:** floor-trader pivots PP, R1, S1 and the Central Pivot Range from the prior day, graded like the
  FVG: touch rate within 24h / 72h vs a level at the same distance on a momentum-matched bar.
- **Descriptive:** variance ratios (6/1, 18/6, 42/18 bars) and the Hurst exponent (R/S) per symbol — one number
  for "size predictable, side not"; an SADF explosiveness flag (Phillips–Shi–Yu, 90-bar minimum window) and
  the 30-day return after it.
- Predictions: every entry within ±3pp and ±0.05R; volume-confirmed breakouts within ±0.03R of unconfirmed;
  pivots touch at the random level's rate (±2pp); variance ratios 0.9–1.1 (H ≈ 0.5, slightly below on 4H);
  SADF flags ~5% of days with a negative but noisy 30-day return.

## G9 — cross-sectional structure: breadth, dominance, cross-venue premium

- **Breadth (77 coins, daily):** % above the 50-day SMA, alt advance/decline over 24h; BTC and alt-index
  P(up) at 24h / 72h / 7d by breadth quintile vs base; a **breadth thrust** (from < 30% to > 50% above the 50D
  within 10 days) as an event.
- **Dominance:** ETH/BTC 20-day slope sign and BTC's 30-day return minus the alt index's → alt-index 7d return.
- **Coinbase premium:** Coinbase BTC-USD hourly close vs Binance BTCUSDT, z-scored over 30 days (public candles
  API); **Kimchi premium:** Upbit KRW-BTC / KRW-USDT vs Binance (no FX needed). BTC P(up) at 1h / 4h / 24h by
  premium decile vs base; the top/bottom decile as events. If a public feed cannot be fetched the arm is
  reported as not run.
- Verdict as a direction state: SUPPORTED if P(up) CI lower > 0.55 (or upper < 0.45) and net mean and median
  > 0 in the claimed direction; NOT SUPPORTED if the CI is inside [0.45, 0.55]; else INCONCLUSIVE.
- Predictions: breadth quintiles within 3pp (regime descriptors, regimes are at chance); thrust n ≈ 10–20,
  reported only; dominance slope within 3pp; premium top decile +0.5 to +1.5pp at 24h, under the fee; Kimchi
  premium extremes coincide with tops in 2021 and nothing since.

## G10 — on-chain cycle indicators, descriptive only

Hash ribbons (30D vs 60D SMA of BTC hash rate; "buy" when the 30D recrosses above after a dip), MVRV < 1 and
> 3 episodes, from Coin Metrics' community API; signal dates and the 30 / 90 / 180-day BTC returns after each.
Counted, not judged: 6–12 signals is not a test. If the API is unavailable the arm is reported as not run.


**Data provenance (2026-10-20).** The run above used Coin Metrics community data (CC BY-NC 4.0). The same tables were
re-run on our own series built from public data (`onchain_own_series.py`: hash rate from block headers via mempool.space,
realized cap from every output in `bigquery-public-data.crypto_bitcoin` valued at the Bitstamp close of its creation day,
MVRV = market cap / realized cap): MVRV log-correlation 0.9999 with Coin Metrics, the same 319 days below 1 (203 vs 200
above 3); hash ribbons 25 signals either way, means within 1–5pp (daily hash-rate noise). `onchain_descriptive.py
--source own` is now the run the book cites (`flow_data/g10_own_out.txt`). Episodes are counted as runs separated by more
than 30 days (a daily series flickers at a threshold): MVRV < 1 falls into 5 runs = 3 bear markets since 2017.

## Amendments

- **A1 (G9, implementation):** the Upbit timestamps were parsed with `astype('int64') // 1e9`; pandas 3 holds them at
  ms/µs resolution, so the join was empty and the Kimchi arm printed "not run" in run 1. Fixed with `total_seconds()`
  (the same unit bug as the FOMC states in [[conditional-direction-search]]); the arm ran in run 2.
- **A2 (G8, implementation):** a constant referenced from the wrong module aborted run 1 before output; fixed, no
  numbers existed before it.
- **A3 (G4, implementation):** two patterns completing on the same bar broke a reindex in the retest arm; fixed by
  de-duplicating the mapping. No numbers existed before it.
- **G7, an added descriptive cell:** "the Monday after expiry" was not in the pre-declaration and is reported as
  descriptive only.

## Results (2026-10-18)

### G4 — chart patterns as objects (34,580 events, 24 symbols; 4H 30,231, daily 4,349)

| cell (breakout / completion trade) | n | P(72h) [CI] | vs base | oppR | excess R vs matched [CI] |
|---|---:|---|---:|---:|---|
| 4H head-and-shoulders, SHORT | 1,149 | 0.526 [0.470, 0.579] | +2.7pp | +0.13 | +0.15 [−0.02, +0.32] |
| 4H inverse H&S, LONG | 1,109 | 0.501 | 0.0 | +0.03 | +0.06 [−0.09, +0.20] |
| 4H double top, SHORT / double bottom, LONG | 938 / 929 | 0.517 / 0.459 | +2.1 / −3.3 | −0.11 / −0.11 | −0.08 / −0.06 |
| 4H broadening top, SHORT / bottom, LONG | 719 / 793 | 0.545 / 0.474 | +4.8 / −1.4 | +0.05 / −0.07 | +0.07 / −0.03 |
| 4H triangle top, break DOWN / break UP | 705 / 183 | 0.509 / 0.470 | 0.0 / −2.5 | +0.16 / −0.04 | +0.11 [−0.07, +0.29] / −0.05 |
| 4H triangle bottom, break UP / DOWN | 647 / 244 | 0.467 / 0.475 | −3.4 / −3.8 | +0.01 / +0.11 | +0.00 / +0.05 |
| **4H rectangle top, break DOWN** | 150 | 0.600 [0.497, 0.698] | +10.8 | +0.46 | **+0.47 [+0.14, +0.80]** |
| **4H rectangle bottom, break DOWN** | 99 | 0.616 [0.472, 0.738] | +12.5 | +0.47 | **+0.53 [+0.02, +1.06]** |
| 4H rectangle top / bottom, break UP | 88 / 152 | 0.466 / 0.559 | −5.0 / +4.8 | −0.03 / +0.19 | +0.00 / +0.19 |
| 4H high-and-tight flag, LONG | 105 | 0.514 | −0.5 | −0.10 | −0.14 [−0.39, +0.12] |
| 4H pullback template (Grimes), LONG / SHORT | 1,695 / 1,464 | 0.480 / 0.463 | −2.3 / −5.1 | +0.01 / −0.03 | −0.01 / −0.07 |
| 4H the Anti, LONG / SHORT | 7,283 / 7,187 | 0.496 / 0.504 | 0.0 / 0.0 | +0.01 / +0.05 | +0.02 / +0.03 |
| 4H streak of 3 up / down | 1,841 / 1,826 | 0.525 / **0.432** | +2.4 / **−8.0** (Holm 0.06) | +0.10 / +0.01 | +0.06 / −0.05 |
| 4H streak of 4 up / down | 370 / 392 | 0.551 / 0.474 | +4.6 / −4.1 | +0.15 / +0.04 | +0.10 / −0.05 |
| **4H streak of 5 up** / down | 80 / 83 | 0.613 [0.487, 0.731] / 0.422 | +10.2 / −9.4 | **+0.98** / +0.48 | **+0.74 [+0.16, +1.27]** / +0.30 |
| D broadening bottom, LONG | 136 | 0.382 [0.284, 0.490] | −10.2 | −0.38 | **−0.33 [−0.51, −0.13]** → NOT SUPPORTED |
| D broadening top, SHORT / D triangle top, DOWN | 74 / 133 | 0.649 / 0.602 | +16 / +8 | +0.29 / +0.35 | +0.32 [+0.01, +0.58] / +0.34 [+0.02, +0.66] |
| D the Anti SHORT / LONG; D pullback LONG / SHORT | 1,082 / 1,232; 321 / 195 | 0.525 / 0.495; 0.523 / 0.482 | | +0.14 / +0.02; −0.01 / +0.06 | +0.14 / +0.03; −0.10 / −0.06 |

Busted patterns (fade through the level within 5 bars): 17 cells, 16 INCONCLUSIVE, 1 NOT SUPPORTED (daily broadening
top busted LONG −0.34R); 4H double-bottom bust SHORT +0.16R [−0.00, +0.33] the only lean. **Throwback retest** (limit at
the level, 40h wait): 4,045 opportunities, 78% filled, **+0.04R [−0.02, +0.11]** pooled; H&S neckline +0.09, nothing
clears zero. **Holm minimum 0.061** (3-bar down streaks reverse). **WRC across the 38 breakout cells: p = 0.014.**

**Reading.** By the pre-declared cell rule nothing is SUPPORTED: no cell's P(correct) lower bound reaches 0.55. By
the battery-wide correction the battery is NOT all noise — the best excess (+0.74R) is beyond what 38 cells of this
size produce by resampling in 98.6% of draws. The cells carrying it have 80–150 events in 34–82 weeks: **five
consecutive strong same-colour 4H bars continue** (up +0.74R, down +0.30R; the 3- and 4-bar versions +0.06 / +0.10
up and reversing down — the G5 three-soldiers / three-crows asymmetry resolved as "the longer the streak, the more
it continues"); **downside breaks of tight 4H rectangles continue** (+0.47 / +0.53R, from tops and bottoms alike;
upside breaks ≈ 0). Both sit beside the vault's chase-into-extended-trend findings with the opposite sign and a
different definition (a streak of strong bars vs distance from the 200D), which is a tension to resolve, not a
result. Grimes' pullback template is at zero (his small positive on US stocks does not transfer), the Anti is at
zero, the flag is negative on 105 events, double tops and bottoms lose, head-and-shoulders leans +0.15R without
clearing it, and daily broadening bottoms lose decisively. **Standing rule, recorded in [[edge-methodology]]: a
battery-level rejection (WRC) with no cell-level pass is a lead list, not a result — the cells it points at go to a
forward look, not to a claim.**

### G7 — calendar effects (BTC and ETH, 72 months)

| event (vs same weekday, other weeks) | BTC \|ret\| ratio [CI] | BTC P(up) [CI] / base | ETH \|ret\| ratio | ETH P(up) / base |
|---|---|---|---|---|
| expiry Friday (Deribit / CME) | 0.88 [0.68, 1.12] | 0.43 [0.32, 0.54] / 0.53 | 0.81 [0.64, 0.99] | 0.49 / 0.51 |
| quarterly expiry Friday (n 24) | 0.86 [0.50, 1.30] | 0.42 / 0.53 | 0.85 | 0.46 / 0.51 |
| **the day before expiry (the "pin")** | **0.73 [0.56, 0.92]** | 0.58 [0.47, 0.69] / 0.42 | **0.74 [0.56, 0.94]** | 0.57 / 0.44 |
| Deribit 08:00 → +24h; 24h BEFORE | 0.93; 0.83 [0.59, 1.16] | 0.56 [0.44, 0.67] | 0.88; 0.82 | 0.58 |
| CME 15:00 → +24h; 24h BEFORE | 1.00; 1.00 | 0.57 [0.46, 0.68] | 1.03; 0.89 | 0.58 |
| **NYSE holiday (weekday)** | **0.74 [0.56, 0.94]** | 0.52 / 0.51 | **0.77 [0.58, 0.98]** | 0.55 / 0.51 |
| Monday after expiry (descriptive) | 0.92 | 0.54; mean +0.86% [−0.01, +1.77] | 1.00 | 0.61 [0.49, 0.71]; mean **+1.36% [+0.12, +2.71]** |
| turn of month, 24 coins pooled (4,565 coin-days) | 0.93 [0.84, 1.02] | 0.50 [0.45, 0.55] / 0.50; mean +0.46% vs +0.17% (diff +0.30 [−0.26, +0.86]) | | last day P(up) 0.43 · day 1 **0.57** (+0.93%) · day 2 0.50 |

**Reading.** No SIZE or DIRECTION effect meets its bar (|ret| CI excluding 1 by ≥ 20%; P(up) past 0.55 / 0.45). Two
size leans are real but under the bar: **the day before expiry and NYSE holidays are about a quarter quieter**, CIs
clear of 1 on both coins — a pin-like calm before expiry and a US-closed lull. Expiry day itself and the hours after
it are ordinary. Turn of month: the first day of the month is up 57% with a +0.9% mean across 24 coins and the last
day is up 43%, which is a month-boundary flip worth one forward look and no more (72 clusters, pooled CI 0.45–0.55).
ETH's Monday after expiry (+1.36%, CI clear) was not pre-declared and is a descriptive cell.

### G8 — the leftovers battery (243,373 indicator events, 4H, 24 symbols)

26 entry cells: **25 INCONCLUSIVE, 1 NOT SUPPORTED** (MFI down through 80, SHORT: −0.08R [−0.16, +0.00]). Every
cell's P(correct) within 0.465–0.527; Holm minimum 0.62; **WRC p 0.59**. Leans, none clearing: Donchian-55 break
DOWN reverses (−5.8pp, P 0.465); SuperTrend flip down +0.07R; CCI −100 momentum SHORT +0.05R; DI crosses, SAR flips,
Williams %R, OBV crosses, inside-bar breaks, Donchian-20 all within ±0.03R. **Dow's volume confirmation:** swing
break UP with volume ≥ 1.5× its average +0.14R vs +0.08R below it — diff +0.06 [−0.06, +0.18]; break DOWN +0.08 vs
+0.08 — diff 0.00. **Floor pivots and the CPR (prior day's PP, R1, S1, TC, BC) are touched LESS often than a level the
same distance away on an arbitrary bar:** R1 −3.1pp [−4.4, −1.8] and S1 −2.9pp [−4.3, −1.5] within 24h, BC −2.0pp
[−3.1, −0.9]; PP and TC at −1.0 / −0.4pp. The ninth level class to measure at or below random, and the fourth (after
swings, rails, prior-day extremes) to measure BELOW. **Descriptive:** variance ratios VR(6) 0.98, VR(18) 0.96, VR(42)
0.99 (medians; BTC 1.01 / 0.98 / 1.02) — 4H returns are a random walk in variance; R/S Hurst 0.56 (0.54–0.57), the
value R/S gives for a short random series, so no persistence. SADF explosiveness flags 1.5–3.2% of days; the 30-day
return after a flag is +13.7% vs +3.3% on BTC (70 flags, bull-run continuation), −1.7% vs +7.1% on SOL — no consistent
sign.

### G9 — breadth, dominance, cross-venue premium (118 state × horizon cells)

**74 INCONCLUSIVE, 44 NOT SUPPORTED, 0 SUPPORTED**; no cell's P(up) lower bound reaches 0.55. The leans:

| state | → | P(up) [CI] | vs base |
|---|---|---|---|
| fewest alts above their 50D (Q1, 490 days) | BTC 1d / 3d / 7d | 0.555 [0.518, 0.593] / 0.573 / 0.569 | +4.4 / +4.2 / +5.0pp |
| same | alt index 1d / 3d / 7d | 0.582 [0.545, 0.619] / 0.598 [0.539, 0.656] / 0.588 | +4.4 / +6.4 / +7.2pp |
| most alts DOWN over 24h (AD Q1) / most UP (AD Q5) | BTC next day | 0.573 [0.528, 0.619] / **0.448** [0.402, 0.494] | +6.3 / −6.3pp |
| ETH/BTC falling 20d / rising | alt index 7d | 0.569 [0.516, 0.620] / 0.488 | +4.7 / −6.0pp |
| BTC leading alts 30d / lagging | alt index 7d | 0.561 / 0.514 | +5.3 / −4.9pp |
| Coinbase premium z top decile (D10) / bottom (D1) | BTC 24h | 0.550 [0.507, 0.595] / 0.500 | +2.4 / −2.5pp |
| Kimchi premium z D10 / D1 (2024-06 → 2025-12 only) | BTC 4h | 0.540 [0.507, 0.574] / 0.481 | +3.0 / −3.1pp |
| breadth thrust (<30% → >50% in 10 days), n 34 | alt index 7d | 0.53; mean −0.85%, median +0.85% | reported only |

The Coinbase premium averaged +2.9 bp (sd 11.5) over 52,226 hours, +4.7 bp in 2025; the Kimchi premium +0.04% (sd
0.10%, max +3.4%) over the 19 months the KRW-USDT market exists. The implied KRW-per-USDT in the KRW-BTC price rose
from 1,182 (2020) to 1,482 (2026).

**Reading.** Breadth is a mean-reversion descriptor at a day to a week: when few alts are above their 50-day
average, or most fell today, the next day leans up 4–7pp for BTC and the index — the G2 own-move reversal seen
cross-sectionally — and nothing reaches the 55% bar or clears the fee as a mean. Dominance states lean the
contrarian way (a falling ETH/BTC precedes a better alt week) at 5–6pp. The venue premia carry 2–3pp at the extremes,
monotone across deciles on Coinbase, under the fee.

### G10 — on-chain cycle indicators (descriptive)

**Hash ribbons:** 25 "buy" signals since 2017 (30D hash-rate SMA recrossing above the 60D after ≥ 5 days below).
Mean BTC return after a signal: +0.2% / +12.1% / +37.7% / +82.1% at 30 / 90 / 180 / 365 days, against +6.3 / +21.9 /
+50.8 / +107.7% for ALL days since 2017; P(+180d > 0) 0.60 vs 0.58. Nothing: the signal days are ordinary days.
**MVRV < 1:** 319 days in **8 episodes** since 2017; +180d **+91.6%**, P(+180d > 0) **0.89**; +365d +111%. **MVRV > 3:**
200 days in 15 episodes; +365d +14.5%, P(+180d > 0) 0.45. MVRV below 1 has marked the bottom of every cycle in the
sample; eight episodes is a description of three bear markets, not a test, and it is a holding-scale signal that
fires for weeks every three or four years.

### Predictions scored

- **G4:** LMW cells 48–53% — held for the large cells, not the rectangles; excess within ±0.05 — failed (rectangles
  +0.5, doubles −0.08); H&S no better than the rest — held (lean +0.15, not clear); flag positive — **failed**
  (−0.14); pullback template +0.02 to +0.06 — **failed** (−0.01 to −0.07); Anti ≈ 0 — held; up-streaks continue
  +0.1 to +0.3 — held and exceeded at five bars; down-streaks ≈ 0 — half (3-bar reverses, 5-bar continues); zero
  SUPPORTED — held; **WRC p > 0.1 — failed (0.014).**
- **G7:** expiry |ret| 1.0–1.2× — **failed the other way** (0.81–0.93, the eve 0.73); direction at chance — held;
  turn of month +0.1–0.3% with a CI across zero — held (+0.30 [−0.26, +0.86]); holidays 0.8–0.9× — slightly
  quieter still (0.74–0.77); direction at chance — held.
- **G8:** entries within ±3pp / ±0.05R — held bar one; volume split within ±0.03R — half (up +0.06, CI across);
  pivots at the random rate ±2pp — **failed, below it** (R1/S1 −3pp, CIs clear); VR 0.9–1.1 — held; SADF ~5% and
  negative after — failed (2–3%, no consistent sign).
- **G9:** breadth within 3pp — **failed** (+4 to +7pp in the narrow-breadth and down-day states); thrust reported —
  held; dominance within 3pp — failed (+5 / −6pp); premium top decile +0.5 to +1.5pp — held (+2.4 / +3.0, under the
  fee); Kimchi 2021 — untestable (the KRW-USDT market dates from 2024-06).

Scripts: `ml-training/chart_patterns_objects.py`, `calendar_effects.py`, `leftovers_battery.py`,
`cross_section_states.py`, `onchain_descriptive.py`, with `_canon_common.py` (bars, cached take-all pools, matched
cells, Holm, week-resampled WRC). Outputs in `flow_data/g4_*`, `g7_*`, `g8_*`, `g9_*`, `g10_out.txt`, `ext/`.
