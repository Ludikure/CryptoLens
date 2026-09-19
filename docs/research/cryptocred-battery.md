# Pre-declared: every untested CryptoCred rule, in three batteries

**Status: DONE (2026-09-19). Pre-declared and committed at `25a6137`, before any battery number was
computed. Result: 0 of 24 entry signals SUPPORTED, 0 of 12 management rules HELPS/HURTS, 0 of 7
level classes REAL.** Leads, each below its bar: TK cross LONG, RSI-50 held LONG, trailing-no-target
LONG (M4), and "violent" levels (L4).

Related: [[cryptocred-rules-map]] (sections B and C), [[break-even-stop]], [[channel-breakout]],
[[channel-rail-fade]], [[level-chart-lines]], [[intraday-geometry-grid]], [[edge-methodology]].

User, 2026-09-19: *"Yes, test everything that wasn't tested."* Every parameter below is taken from
the lessons (lesson numbers in brackets) or, where he gives none, fixed here in advance. **No
parameter is tuned.** Where his rule is discretionary ("impulsive", "clear", "reasonable") the
mechanical proxy is stated and is part of what is tested.

## Common setup

- **Data:** 24 crypto symbols, Binance hourly klines aggregated to complete 4H bars (the
  [[channel-breakout]] pipeline), 2020 → 2026-06; feature `price`/`atrPercent` from `csv_exports_v14`;
  rows > 1% off the aggregated close dropped (the ICPUSDT flat-fill).
- **Timeframe:** 4H for every rule. He names 4H as valid for all of them (1H-daily); one timeframe
  keeps the battery a single family. ATR = 14-bar mean true range.
- **Swings:** confirmed 3-bars-each-side pivots (`LV.swings`, the app's MarketStructure) — his
  "prominent swing" filter made mechanical.
- **Standard trade** (Battery 1): market entry at the signal bar's 4H close, stop 2 ATR, target
  6 ATR (3R), 72h exit, 0.171% round trip (`_payoff.simulate`, `anchor='bar_close'`) — the
  [[channel-breakout]] G1 geometry, so every result is comparable to it. Limit-entry rules use
  `entry_mode='limit'` exactly as [[channel-rail-fade]].
- **Statistics:** CIs are the wider of symbol- and calendar-week cluster bootstraps; half-year
  consistency over 13 periods; **Holm within each battery**.

## Battery 1 — entry signals (does the signal beat an equally strong bar?)

Control for market entries: **momentum-matched** same-direction trades — bars in the same symbol ×
half-year × 1-bar-return bin × 6-bar-return bin (edges as [[channel-breakout]]), cells ≥ 5, **no
exclusion window**; sanity gate: the control's mean must sit near take-all's. Control for limit
entries: **depth-matched random limits** as [[channel-rail-fade]].

| # | rule (lesson) | LONG signal (SHORT = mirror) |
|---|---|---|
| S1 | Swing-failure pattern (L2, L6) | bar trades below the latest confirmed swing low and CLOSES back above it; first SFP per swing |
| S2 | Clean double close / reclaim (L12, L5 setup 3) | level = lowest close within ±3 bars of a confirmed swing low; a close below it; the FIRST later bar to trade back to it closes above it (no touch between, by construction) |
| S3 | Flip retest, "first test best test" (L4, L5 setup 1) | after the first close above a confirmed swing high, a resting BUY limit at that level each bar until filled, or until a close ≥ 0.5 ATR back below it; first fill only |
| S4 | MSB then OTE pullback (L5 setup 2, L8) | after that close above a swing high, a BUY limit at the 0.705 retracement of the leg (prior swing low → highest high since the break), while price holds above the swing low; first fill |
| S5 | Ichimoku TK cross, doubled 20/60/120/30 (L10) | Tenkan crosses above Kijun while the close is above the cloud (his "strong" signal) |
| S6 | Kumo breakout (L10) | first close above the cloud after at least one close inside or below it |
| S7 | RSI 70/30 (L9) | RSI(14) crosses back UP through 30 |
| S8 | RSI 50-line (L9) | RSI crosses above 50 and stays above for 2 more bars; entry at the second |
| S9 | RSI failure swing (L9) | RSI trough < 30, rally to a peak, a higher trough, then an RSI close above that peak |
| S10 | RSI trendline break (L9) | line through the last two confirmed descending RSI pivot highs; RSI closes above it |
| S11 | Candlestick reversal after a trend (L1) | prior 20-bar return ≤ −3 ATR, then a bullish engulfing or a hammer (lower wick ≥ 2× body, close in the top third) |
| S12 | Breakouts WITH the higher-timeframe trend (L6, L7) | [[channel-breakout]]'s horizontal breakout (close ≥ 0.5 ATR above the last swing high), only when the close is above the 200-day EMA (1,200 4H bars) |

**24 primary tests** (12 × 2 sides). **SUPPORTED:** excess vs control ≥ +0.02R, CI lower > 0, ≥ 70%
of half-years positive, Holm p < 0.05. **NOT SUPPORTED:** CI upper < +0.02R. Else INCONCLUSIVE.
Secondary, reported only: raw net R; S7 with the trend filter; S12 against the trend ("breakdowns
in an uptrend fail", L7) — that one read as a FADE.

## Battery 2 — trade management (paired, on the same entries)

Entries and geometry exactly as [[break-even-stop]]: the envelope's 81k tradable bars, app geometry
primary (LONG 4 ATR / 1.5R, SHORT 2 ATR / 1.5R), 3R secondary. Each policy vs **HOLD**:

| # | rule (lesson) | policy |
|---|---|---|
| M1 | Time stop — "real breaks move away fast" (L7, L13) | at the close of hour 12, exit if the best excursion so far is < +0.5R |
| M2 | Evolving R — "cut near the target" (L2, L13) | take profit at 90% of the target distance |
| M3 | Interim level (L14) | stop to entry when an hourly close clears the nearest swing high/low between entry and target |
| M4 | Trail under swings (L13) | no target; stop ratchets to each new confirmed swing low (high) after entry; 72h cap |
| M5 | Invalidation on the close, not the wick (L6, L13) | stop fires only on a 4H CLOSE beyond it, filled at that close |
| M6 | **The tracker's live 6-hour tighten rule** (never tested) | after 6h, if the best excursion < +0.5R, the stop tightens to 0.7R |

A bar-by-bar reference must reproduce `_payoff`'s HOLD exactly, or the script refuses to run.
**12 primary tests** (6 × 2 sides). Same verdict words and ±0.02R bar as [[break-even-stop]].
Secondary: M1 at 4h / 24h; M2 at 80%.

## Battery 3 — levels and timing facts

**Hold-rate tests** use `LV.forward_outcome` against a **same-distance random price** (the
[[level-chart-lines]] control); REAL = gap ≥ +2pp, CI lower > 0, ≥ 70% half-years, Holm across the
7:

| # | rule (lesson) | level class vs its comparison |
|---|---|---|
| L1 | First retest of a flipped level is best (L4) | first retest of a broken swing level vs same-distance random; and first vs second retest |
| L2 | Rounded retests beat micro retests (L4, L7) | first retests after ≥ 6 bars away vs ≤ 3 bars |
| L3 | Levels that stood longer flip better (L4) | first-retest hold, top vs bottom tercile of pre-break age |
| L4 | "Violent" levels are stronger (L4) | top vs bottom tercile of the mean reaction (ATR) of pre-break touches |
| L5 | Swings that started a structure break are strong (L5) | MSB-origin swings vs other swings, each vs same-distance random |
| L6 | Weekly open, prior-day high/low (L1) | as levels, vs same-distance random |
| L7 | Fib extensions 1.272 / 1.618 after a new high (L8) | vs random extension ratios in the same legs |

**Facts** (descriptive, with CIs; no verdict bar):
F1 P(4H close beyond a 4H level | the first 1H close beyond it) (L6, L7) · F2 retest precedent —
P(breakout k retested | the previous three were) (L7) · F3 break failure rate vs bars spent within
0.25 ATR of the level in the 6 bars after the break (L7, L13) · F4 the "equilibrium swing" — the
distribution of next-swing / prior-leg size, vs a shuffled-returns null (L8).

## Predictions

1. Battery 1: no signal SUPPORTED on either side. The momentum control explains whatever raw
   difference exists. The one I am least sure of is S1/S2 (trapped-trader reversals) — their
   mirror, level run-throughs, measured real in [[channel-rail-fade]].
2. Battery 2: every policy within ±0.02R of HOLD except M4 (trailing, no target), which is worse at
   the app's 1.5R geometry and better at 3R; M5 slightly worse (fills beyond the stop).
3. Battery 3: no level class REAL. F1 ≈ 50-70% — he is right that a lower-timeframe close is weak
   evidence. F4 has no mode at 1.0 beyond the shuffled null.

## RESULT — Battery 1 (entry signals): none SUPPORTED

`cred_signals.py`, as pre-declared. Standard trade (2 ATR / 3R / 72h, net), excess over the matched
control; CIs by the wider cluster bootstrap (calendar week every time); Holm across 24.

| signal | LONG n · excess [95% CI] · half-yrs | SHORT n · excess [95% CI] · half-yrs | verdict |
|---|---|---|---|
| S1 SFP | 10,198 · −0.007 [−0.076, +0.063] · 6/13 | 9,691 · +0.003 [−0.063, +0.071] · 6/13 | inconclusive both |
| S2 CDC reclaim | 8,403 · −0.028 [−0.088, +0.038] · 4/13 | 7,322 · +0.011 [−0.058, +0.085] · 9/13 | inconclusive both |
| S3 flip retest (limit) | 15,777 · −0.009 [−0.076, +0.065] · 5/13 | 16,622 · +0.018 [−0.060, +0.095] · 7/13 | inconclusive both |
| S4 MSB→OTE (limit) | 9,356 · −0.024 [−0.104, +0.060] · 5/13 | 9,042 · **−0.083** [−0.159, −0.009] · 3/13 | SHORT **NOT SUPPORTED** |
| S5 TK cross | 1,164 · **+0.108** [−0.028, +0.243] · 9/12 · p 0.055 | 1,677 · +0.061 [−0.066, +0.191] · 7/12 | inconclusive both |
| S6 Kumo breakout | 4,823 · +0.019 [−0.063, +0.105] · 7/13 | 5,599 · +0.007 [−0.075, +0.098] · 6/13 | inconclusive both |
| S7 RSI 30/70 | 3,829 · −0.034 [−0.125, +0.065] · 5/13 | 3,917 · **−0.071** [−0.149, +0.018] · 3/13 | SHORT **NOT SUPPORTED** |
| S8 RSI 50 held | 8,895 · **+0.057** [−0.018, +0.134] · **13/13** · p 0.070 | 9,070 · +0.026 [−0.059, +0.114] · 7/13 | inconclusive both |
| S9 RSI failure swing | 2,387 · +0.008 · 9/13 | 2,372 · −0.065 [−0.161, +0.033] · 4/13 | inconclusive both |
| S10 RSI trendline | 8,754 · −0.020 · 4/13 | 9,286 · +0.020 · 10/13 | inconclusive both |
| S11 candle reversal | 7,605 · −0.056 [−0.139, +0.030] · **2/13** | 6,374 · −0.065 [−0.143, +0.024] · 3/13 | inconclusive both (negative) |
| S12 breakout with trend | 2,561 · −0.023 · 5/10 | 3,924 · −0.053 · 3/11 | inconclusive both |

Every Holm p = 1.000. Sanity gate passed (matched control vs take-all: LONG −0.030 vs −0.043, SHORT
+0.011 vs +0.013). Raw net R per trade sits between −0.13 and +0.11R; most of every raw effect is
the momentum state the control removes.

- **The trapped-trader reversals (S1 SFP, S2 CDC) are indistinguishable from an equally strong
  bar** — the one prediction I was unsure of came back null.
- **Two leads, both below every bar:** the Ichimoku TK cross above the cloud (LONG +0.11R over
  matched bars, 1,164 events, p 0.055 before correction) and RSI crossing above 50 and holding
  (LONG +0.057R, positive in **all 13 half-years**, p 0.070). After Holm across 24, neither is close.
- **Reversal candles after a trend and RSI 70/30 lose** relative to matched bars on both sides
  (2-5 of 13 half-years) — "buy the reversal pattern" underperforms simply being in that state.
- S12b (breakouts AGAINST the trend, secondary): LONG −0.037R net, SHORT +0.014R — no fade edge
  either.

## RESULT — Battery 2 (management): nothing clears the bar; two near-misses on LONG

`cred_management.py`, as pre-declared. Startup checks passed: the custom HOLD reproduces `_payoff`
exactly for every symbol/side/geometry; time-stop, tighten and close-stop equal a bar-by-bar
reference on 800 sampled trades. App geometry, the envelope's tradable entries, net R, Δ vs HOLD:

| policy | LONG (n 34,322, HOLD −0.0070) | SHORT (n 46,588, HOLD −0.0044) |
|---|---|---|
| M1 time stop 12h (< +0.5R) | +0.001 [−0.050, +0.049] · 9/13 | −0.004 [−0.042, +0.034] · 8/13 |
| M2 take profit at 90% | −0.003 [−0.005, −0.000] · 7/13 | −0.001 · 8/13 |
| M3 interim level → break-even | +0.009 [−0.015, +0.031] · 10/13 | +0.005 · 10/13 |
| **M4 trail under swings, no target** | **+0.030** [+0.008, +0.051] · **12/13** · Holm **0.060** | +0.033 [−0.014, +0.084] · 8/13 |
| **M5 stop only on a 4H close** | **+0.019** [+0.010, +0.029] · 8/13 · Holm 0.000 | −0.012 [−0.030, +0.005] · 7/13 |
| **M6 the tracker's 6h tighten (live)** | −0.004 [−0.015, +0.007] · 8/13 | +0.001 [−0.012, +0.013] · 8/13 |
| LIVE full rule (half-off + BE + tighten), secondary | −0.008 · 7/13 | +0.005 · 7/13 |

Verdicts: **no policy is HELPS or HURTS**. The two near-misses, both LONG only:

- **M4 trailing, no target** passes magnitude, CI and consistency (12/13) but fails Holm. Its p sat
  within Monte Carlo error of the line, so per the standing rule it was re-estimated over 20 seeds:
  seed-median Holm **0.060** (clears 0.05 in 5 of 20). INCONCLUSIVE, leaning positive — and at the
  3R geometry (secondary) +0.050R [+0.023, +0.082], 12/13. Consistent with [[strategy-variance-harvest]]:
  on LONG, letting winners run beats capping them. SHORT is not significant.
- **M5 stop on the 4H close** is statistically real (Holm 0.000 at every seed) but +0.019R is under
  the +0.02R bar and 8/13 is under 70% — **below materiality by the pre-declared rule**, and it
  loses on SHORT (−0.012R). Wicks through a LONG stop partly recover; short-side wicks do not.
- **The tracker's 6-hour tighten rule is immaterial** (−0.004 / +0.001) — the second live rule
  measured today, and the second to do nothing to expectancy.


## RESULT — Battery 3 (levels and facts): no level class REAL; one lead (L4)

`cred_levels.py`. Hold = a 0.5 ATR rejection before a 0.5 ATR close-through within 12 bars, on the
first real retest (price must leave the zone first); every level is scored as its excess over a
same-distance random price, 3 draws per event, same symbol and half-year. CIs are the wider of the
symbol and calendar-week bootstraps. Holm is across the 7.

| claim | n | hold vs comparison | gap [95% CI] | half-yrs | Holm | verdict |
|---|---|---|---|---|---|---|
| L1 flipped level, first retest vs random | 41,342 | 91.9 / 91.7% | +0.15 [−0.37, +0.66] | 6/14 | 1.000 | NOT SUPPORTED |
| L2 rounded (≥ 6 bars) vs micro (≤ 3) retest | 16,485 / 16,765 | 91.8 / 91.7% | +0.18 [−0.89, +1.19] | 8/14 | 1.000 | NOT SUPPORTED |
| L3 old vs young level (age terciles) | 13,815 / 14,266 | 91.8 / 92.0% | +0.24 [−0.62, +1.16] | 8/14 | 1.000 | NOT SUPPORTED |
| **L4 "violent" vs mild pre-break touches** | 13,781 / 13,781 | 92.5 / 91.3% | **+1.60 [+0.71, +2.44]** | **12/14** | **0.001** | **INCONCLUSIVE** |
| L5 MSB-origin swing vs other swings | 13,778 / 34,508 | 88.8 / 89.5% | +0.82 [−0.01, +1.62] | 11/14 | 0.189 | NOT SUPPORTED |
| L6 prior-day H/L + weekly open vs random | 93,768 | 90.3 / 90.8% | **−0.53 [−0.96, −0.11]** | **1/14** | 1.000 | NOT SUPPORTED (worse) |
| L7 fib 1.272 / 1.618 extension vs random ratio | 63,010 / 158,802 | 89.9 / 89.5% | +0.12 [−0.18, +0.42] | 9/14 | 1.000 | NOT SUPPORTED |

Secondary: the second retest of a level that held its first scores +0.70pp over random, against
+0.15pp for the first. So "first test, best test" does not hold; if anything the order runs the
other way, and both are noise. In L6, weekly opens do worst (−1.76pp), then prior-day highs
(−0.69pp) and prior-day lows (−0.18pp).

- **L4 is the first level-quality ranking in ten tests whose CI excludes zero.** Levels whose
  pre-break touches were rejected hard hold +1.6pp more often than levels that were barely
  rejected. The rank survives Holm (0.001) and holds in 12 of 14 half-years. It misses the
  pre-declared +2pp bar, so it is INCONCLUSIVE and not a finding. Even at face value it moves the
  failure rate from 8.7% to 7.5%. Hold rate is not a trade either: resting limits at levels lose
  ([[channel-rail-fade]]). It is a lead for a fresh-sample test, not a feature.
- **Disclosure: L4 was run twice.** The first run miscoded the declared definition as the pivot's
  own 12-bar departure. That proxy gives +0.45pp [−0.35, +1.28]. The declared definition gives the
  number in the table: the mean over pre-break touches (the pivot and each later re-entry of the
  0.25 ATR zone) of the largest move away within 6 bars, capped at the break bar. The table
  reports the declared version. Because the definition changed after one result was seen, the lead
  counts for less.
- **L5 was corrected in the same re-run.** Its "other swings" arm had included the origin swings
  themselves. Excluding them moved the gap from +0.69 to +0.82pp. The verdict is unchanged.
- **Prior-day highs and weekly opens hold WORSE than a random price, in 13 of 14 half-years.** This
  is the second time an obvious calendar extreme has measured worse than random on crypto (crypto
  monthly lows: [[level-monthly-extremes]]). It fits [[liquidation-map]]: stops cluster beyond the
  levels everyone watches.

**Facts** (95% CIs from a symbol-cluster bootstrap):

| fact | result |
|---|---|
| F1 first 1H close beyond a 4H swing level → the 4H bar closes beyond it too | **69.4%** [68.6, 70.2] once the final hour is excluded (that hour's close IS the 4H close); 76.8% with it |
| F1 the same for a daily level → the daily close | **62.6%** [61.3, 63.9] excluding the final hour; 64.1% with it |
| F2 breakout retested (within 0.25 ATR, 30 bars) | 92.7% overall; 95.3% after 3 of 3 prior retests; 65.9% [60.1, 72.4] after 0 of 3 (n 320) |
| F3 break fails (a close 0.5 ATR back through, 30 bars), by bars within 0.25 ATR in the 6 after | **0 bars 53.5%** · 1-2 bars 79.5% · 3-6 bars 78.8% |
| F4 next swing / prior leg in [0.9, 1.1] minus the neighbouring bins | real +0.1pp [−0.8, +1.0]; shuffled −0.2pp; median ratio 0.44 vs 0.38 |

- **F1:** he is right. On the 4H, 3 of 10 first lower-timeframe closes beyond a level are undone by
  the bar's own close. On the daily, nearly 4 of 10 are.
- **F2:** retests are the default: 93% of breaks come back to the level. Precedent correlates, but
  the "no retest" case is rare (320 of 45k windows) and looks like a trending-regime marker, not a
  tradable rule.
- **F3:** "real breaks move away fast" is descriptively true and large: 53% failure against 79%.
  Part of it is mechanical, because a close within 0.25 ATR is already halfway to the 0.5 ATR
  failure line. Even breaks that leave cleanly fail more often than not. The tradable form (M1,
  time stop) did nothing in Battery 2.
- **F4:** there is no equilibrium-swing mode; 1.0 is as common as its neighbours, as it is under
  shuffled returns.

Prediction 3 held: no level class is REAL, F1 landed in 50-70%, and F4 has no mode. The one
surprise is L4, which came closer than any level-quality ranking has before.
