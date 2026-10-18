# Pre-declared: is direction predictable in SOME circumstances? A conditional search

**Status: PRE-DECLARED 2026-10-17, before any conditional number was computed.** Results are appended
below the line per arm as each runs; every amendment after this commit is labelled.

Related: [[what-we-tried]] §4 (direction, six ways), [[edge-leak-daily-candle]], [[flow-presample-h3-h4]]
(post-liquidation recovery, the most consistent lead), [[fomc-surprise-btc]], [[indicator-regime-sweep]],
[[edge-methodology]], [[rejected-hypotheses]].

User, 2026-10-17: *"I want to see if the model can predict direction during different circumstances.
There must be a time that is predictable enough for things to repeat based on the prior events.
Market cannot be so unique."* and *"People are able to predict weather and many other things."*

## What this asks that has not been asked

Direction has been measured UNCONDITIONALLY six ways and found at chance (12 primitives, two
dedicated models, level rejection, longer horizons, the leaked 94.7% that was the in-progress daily
candle). It has never been searched CONDITIONALLY — in which states, if any, does P(up) sit far
enough from 50% to pay the fee? The two places a *mechanism* rather than an indicator was examined
both showed something: post-liquidation recovery (predicted sign in three disjoint periods, under the
bar for events) and FOMC surprises (direction set by the surprise, contemporaneously). The states
below are built around situations where someone is FORCED to act — liquidations, funding, scheduled
information, thin liquidity — plus regime, sentiment and time, plus the shipped indicators as
controls that are expected at 50%.

Mode 1 of [[what-we-tried]] is CLOSED for indicator-derived direction signals. This search does not
reopen it: the indicator states (S39–S42) are included only as the baseline the others are read against.

## Common definitions

- **Data:** `csv_exports_v14`, 77 crypto symbols, 4H rows, 2020-01 → 2026-06-29, 870,170 rows, 339
  calendar weeks. Leak-fixed (the in-progress daily is excluded). Forward returns `fwdReturn4H/24H/72H`
  are in percent and measured from the row's own close, which is known at the bar's end, so the label
  needs no anchor correction.
- **Target:** direction = sign of the forward return at **4h, 24h, 72h**. Unconditional P(up):
  49.4% / 49.1% / 48.4%. Mean |return|: 1.50% / 3.78% / 6.62%.
- **Holdout:** `_harness.split_holdout` — the last 6 months, boundary 2025-12-29, 26 weeks, 82,201
  rows. Touched ONCE per arm, after development selection is frozen. Everything else is development.
- **Economic measure:** mean net % per trade = direction × forward return − 0.171 (round trip). The
  accuracy at which this is zero: **55.7% at 4h, 52.3% at 24h, 51.3% at 72h.**
- **Statistics:** CIs are the wider of the calendar-week and symbol cluster bootstraps (events in the
  same week across 77 symbols are one observation, the lesson of [[indicator-regime-sweep]]);
  one-sided p for states with a predicted direction, two-sided otherwise; **Holm across all tests in
  the arm**; half-year consistency over periods with ≥ 20 events.
- **Causality:** every state uses only values known at the row (the row's own features, prior rows'
  prices, BTC daily closes completed before the row, FOMC statement times already past).

## Arm 1 — the state table (46 states × 3 horizons = 138 tests)

`r1` = the row's own 4H return in ATR; `r6` = the trailing 24h return in ATR; streaks from the sign of
`r1`. Thresholds are fixed here and are not to be moved.

| # | state | definition | predicted |
|---|---|---|---|
| S1 | cascade | r1 ≤ −3 | UP |
| S2 | cascade + OI flush | r1 ≤ −2 AND `oiChangePct` ≤ −3% | UP |
| S3 | squeeze | r1 ≥ +3 | DOWN |
| S4 | squeeze + OI flush | r1 ≥ +2 AND `oiChangePct` ≤ −3% | DOWN |
| S5 | 24h capitulation | r6 ≤ −5 | UP |
| S6 | 24h blow-off | r6 ≥ +5 | DOWN |
| S7 | funding hot | `fundingRateRaw` ≥ 0.05 %/8h | DOWN |
| S8 | funding negative | `fundingRateRaw` ≤ −0.01 | UP |
| S9 | longs crowded | `longPctRaw` ≥ 65 | DOWN |
| S10 | shorts crowded | `longPctRaw` ≤ 45 | UP |
| S11 | OI surge, price up | `oiChangePct` ≥ +5% AND r1 > 0 | two-sided |
| S12 | OI surge, price down | `oiChangePct` ≥ +5% AND r1 < 0 | two-sided |
| S13 | taker buy aggression | `takerRatioRaw` ≥ 1.3 | two-sided |
| S14 | taker sell aggression | `takerRatioRaw` ≤ 0.75 | two-sided |
| S15 | basis rich | `basisPct` ≥ +0.10 | DOWN |
| S16 | basis negative | `basisPct` ≤ −0.10 | UP |
| S17 | extreme fear | `fearGreedIndex` ≤ 20 | UP |
| S18 | extreme greed | `fearGreedIndex` ≥ 80 | DOWN |
| S19 | own EMA regime bullish | `emaRegime` = bullish | UP |
| S20 | own EMA regime bearish | `emaRegime` = bearish | DOWN |
| S21 | BTC 90d RISING | BTC trailing 90-day return > +10% | UP |
| S22 | BTC 90d FALLING | < −10% | DOWN |
| S23 | volatility high | `atrPercentile` ≥ 90 | two-sided |
| S24 | volatility low | `atrPercentile` ≤ 10 | two-sided |
| S25 | BB breakout | `dBBPercentB` ≥ 1.0 | UP (continuation, per BB_EXTREME) |
| S26 | BB breakdown | `dBBPercentB` ≤ 0.0 | DOWN |
| S27 | bullish daily divergence | `dDivergence` = +1 | UP |
| S28 | bearish daily divergence | `dDivergence` = −1 | DOWN |
| S29 | 4+ down bars | streak ≤ −4 | UP |
| S30 | 4+ up bars | streak ≥ +4 | DOWN |
| S31–S34 | session | `hourBucket` 0 / 1 / 2 / 3 | two-sided each |
| S35 | weekend | `isWeekend` = 1 | two-sided |
| S36 | Monday open bar | UTC Monday 00:00 row | two-sided |
| S37 | post-FOMC, first bar | first 4H row ending after a scheduled statement | −sign(surprise `ME`) |
| S38 | post-FOMC, next 24h | rows 2–6 after the statement | −sign(`ME`) |
| S39 | bias aligned bullish (shipped) | `biasAlignment` | UP — control |
| S40 | bias aligned bearish (shipped) | | DOWN — control |
| S41 | daily Stoch cross up (shipped) | `dStochCross` = +1 | UP — control |
| S42 | daily Stoch cross down (shipped) | | DOWN — control |
| S43 | fear + cascade | S17 AND S1 | UP |
| S44 | FALLING + funding negative | S22 AND S8 | UP |
| S45 | RISING + funding hot | S21 AND S7 | DOWN |
| S46 | cascade on a weekend | S1 AND S35 | UP |

Per state × horizon on development: n, P(up), accuracy toward the predicted side (two-sided states:
the majority side, which is an in-sample choice the holdout must confirm), week/symbol-cluster CI,
p, Holm p, half-years with the predicted sign, mean net %, and **P(up | state) − P(up | same
half-year)** so a state that merely rides the period's drift is visible.

**Selection (development):** Holm p < 0.05 AND accuracy ≥ 55% AND ≥ 70% of half-years. **Confirmation
(holdout, once):** accuracy ≥ 55% with the CI lower bound > 50% AND mean net % > 0. A state is
**PREDICTABLE** only if it passes both; **SELECTED-UNCONFIRMED** if it passes development and the
holdout is INCONCLUSIVE (CI spans 50%); **REJECTED** otherwise. 55% is a round number fixed in
advance; the economic breakevens above are reported beside it.

## Arm 2 — analogs ("things repeat based on prior events", taken literally)

One row per symbol per day (the 00:00 UTC bar, the training pipeline's downsample). Feature vector:
the 30 numeric columns named in the script (momentum, volatility, derivatives, sentiment, time, r1,
r6), z-scored on the reference set. For each query row the **k = 50 nearest past rows across all
symbols**, reference restricted to rows at least 14 days older than the query block. Blocks: 2021,
2022, 2023, 2024, 2025 (development); 2026 H1 (holdout). Prediction = share of the 50 analogs that
went UP over 24h; also 72h.

Reported by agreement band — [0.5, 0.6), [0.6, 0.7), ≥ 0.7, each side — with two controls: (a)
**shuffled analog labels**, which gives the chance distribution of the band accuracies, and (b) the
**reference base rate**, so "the analogs predict up" is distinguished from "the past was up". A
same-symbol-only variant is reported. **Bar:** accuracy ≥ 55% in the ≥ 0.6 band in every development
block, beating both controls, then confirmed on the holdout block.

## Arm 3 — a clean direction model, by confidence

LightGBM (the production depth-4 / 150-tree config) on development daily rows, target UP at 24h and
at 72h, 3 expanding walk-forward folds with a 14-day embargo. Reported: AUC per fold; accuracy by
predicted-probability decile per fold; accuracy inside each Arm 1 state that passed development.
**Bar:** a decile with ≥ 55% accuracy in every fold. The leaked model's post-fix aggregate was ~50%;
its by-confidence curve was never published, which is the gap this arm fills.

## Power, stated in weeks

313 development weeks, 26 holdout weeks. Rare event states (S1–S6, S43–S46: ~1–3k events) are
~10 events per active week and the events in a week move together, so the effective n is ~200–400
and the week-cluster se ≈ 2.5–3.5pp — a true 55% is detectable, marginally, at 24h. Persistent states
(S19–S24) have an effective n near the number of weeks they cover (~150) → se ≈ 4pp → need ~58% to
clear. **The 26-week holdout will hold ≤ 60 events for any rare state and cannot confirm a 55% at
the CI level**; a development survivor will most likely end SELECTED-UNCONFIRMED, and that is the
honest ceiling of this dataset. Nothing is to be re-run on the holdout.

## Predictions, recorded before the run

1. **Arm 1 development: 0–2 states pass selection at 24h**, most likely among S1/S2/S5 (cascade
   recovery) or S17 (extreme fear). S37/S38 do not: the FOMC move is set as the statement lands and
   BTC's first 2h predict nothing afterwards.
2. **Time states S31–S36 all sit under 52%** at every horizon.
3. **The shipped indicator controls S39–S42 sit at 49–51%.**
4. **Regime continuation S19–S22 is within ±2pp of its own half-year base rate** — regime moves the
   base rate, the state adds nothing on top.
5. **At 4h nothing clears the 55.7% economic breakeven.**
6. **Any development survivor comes back INCONCLUSIVE on the 26-week holdout** (too few events).
7. **Arm 2: the ≥ 0.7-agreement band holds under 1% of queries and sits inside the shuffled band**;
   the [0.6, 0.7) band is within ±2pp of the reference base rate.
8. **Arm 3: no decile reaches 55% in every fold; AUC 0.50–0.53.**

## Stopping rule

Nothing PREDICTABLE → no code change; one graveyard entry; the answer to the user's question is
"not at any horizon this data can grade, in any of 46 circumstances". A SELECTED-UNCONFIRMED state →
a forward log on the box (the only way to get more weeks), no prompt change. A PREDICTABLE state →
a vault finding, then a `_payoff` measurement at the app's geometry before anything touches the prompt.

Scripts: `ml-training/cond_direction_states.py` (Arm 1), `cond_direction_analogs.py` (Arm 2),
`cond_direction_model.py` (Arm 3).

---
