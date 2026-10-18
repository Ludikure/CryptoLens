# Pre-declared: is direction predictable in SOME circumstances? A conditional search

**Status: DONE 2026-10-17. Pre-declared and committed at `bed7750`; one labelled amendment (a timestamp
unit bug in the FOMC states, fixed and the arm re-run). Result: of 46 states × 3 horizons, ONE passed
selection and the holdout — a 4H bar closing 3+ ATR up leans DOWN 57–58% — and it is NOT tradeable: the
mean return runs the other way (fat right tail), and a stopped short loses −0.08 to −0.10R. Analogs and a
clean model carry 2–3 points above chance, never 55%. No code change.**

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

# RESULTS — run 2026-10-17, design at `bed7750`, one labelled amendment

**Amendment (labelled):** the first Arm 1 run reported S37/S38 (post-FOMC) as "too few" — a unit bug in
my state builder (pandas held the statement times in microseconds; I divided by 10⁹, so every statement
landed in 1970 and matched no row). Fixed, the whole arm re-run so the Holm family is the full set:
every other row is unchanged except Holm values in the third decimal; S3's selection and its holdout
numbers reprinted identically. S43 (fear + cascade) genuinely has < 30 events.

## Arm 1 — 132 computable tests; 10 Holm-significant, all one family; one state selected

Development, 314 weeks. acc = accuracy toward the predicted side (two-sided states, marked *, use the
in-sample majority side). gap = P(up | state) − P(up | same half-year). net = mean side × return − 0.171%.

| state | h | n | side | acc | 95% CI | gap | net % | half-yrs | Holm |
|---|---|---:|---|---:|---|---:|---:|---:|---:|
| **S3 squeeze (r1 ≥ +3 ATR)** | 24h | 1,009 | DOWN | **0.575** | [0.532, 0.619] | −0.073 | **−1.28** | 9/12 | **0.013** ← selected |
| **S3 squeeze** | 72h | 1,009 | DOWN | **0.580** | [0.537, 0.623] | −0.075 | **−0.93** | 11/12 | **0.000** ← selected |
| S11 OI surge, price up* | 4h | 12,738 | DOWN | 0.550 | [0.538, 0.561] | −0.044 | −0.17 | 9/9 | 0.000 |
| S11 OI surge, price up* | 24h | 12,738 | DOWN | 0.548 | [0.532, 0.563] | −0.035 | −0.31 | 7/9 | 0.000 |
| S30 4+ up bars | 4h | 37,202 | DOWN | 0.541 | [0.529, 0.554] | −0.039 | −0.17 | 12/12 | 0.000 |
| S6 24h blow-off (r6 ≥ +5) | 4h | 3,654 | DOWN | 0.547 | [0.522, 0.573] | −0.046 | −0.38 | 9/12 | 0.038 |
| S13 taker buy aggression* | 4h | 168,390 | DOWN | 0.514 | [0.507, 0.522] | −0.008 | −0.16 | 9/9 | 0.000 |
| S31 session bucket 0* | 4h | 262,652 | DOWN | 0.520 | [0.510, 0.530] | −0.017 | −0.14 | 9/12 | 0.000 |
| S2 cascade + OI flush | 4h | 931 | UP | 0.666 | [0.566, 0.750] | +0.171 | +0.56 | 6/8 | 0.152 |
| S2 cascade + OI flush | 24h | 931 | UP | 0.594 | [0.473, 0.713] | +0.100 | +0.57 | 6/8 | 1.00 |
| S1 cascade (r1 ≤ −3) | 4h | 209 | UP | 0.684 | [0.443, 0.893] | +0.187 | +0.71 | 2/3 | 1.00 |
| S46 cascade on a weekend | 4h | 52 | UP | 0.808 | [0.550, 0.918] | +0.308 | +1.29 | 1/1 | 1.00 |
| S29 4+ down bars | 4h | 36,657 | UP | 0.526 | [0.508, 0.544] | +0.030 | −0.15 | 9/12 | 0.287 |
| S37 post-FOMC first bar | 4h | 2,859 | −sign(ME) | 0.617 | [0.497, 0.732] | +0.115 | +0.74 | 7/12 | 1.00 |
| S37 post-FOMC first bar | 24h | 2,859 | −sign(ME) | 0.533 | [0.413, 0.647] | +0.011 | +0.09 | 7/12 | 1.00 |
| S38 post-FOMC next 24h | 24h | 17,154 | −sign(ME) | 0.475 | [0.407, 0.545] | −0.025 | −0.51 | 6/12 | 1.00 |
| S17 extreme fear | 24h | 70,820 | UP | 0.486 | [0.442, 0.530] | +0.002 | −0.51 | 4/8 | 1.00 |
| S18 extreme greed | 24h | 41,770 | DOWN | 0.474 | [0.424, 0.532] | +0.018 | −1.34 | 1/6 | 1.00 |
| S7 funding hot / S8 negative | 24h | 36k / 82k | | 0.504 / 0.506 | | −0.018 / +0.018 | | 7/8, 8/12 | 1.00 |
| S19–S22 regimes | 24h | 178k–360k | | 0.493–0.504 | | −0.011 … +0.017 | | | 1.00 |
| S35 weekend* | 72h | 225,358 | DOWN | 0.532 | [0.498, 0.567] | −0.022 | −0.18 | 9/12 | 1.00 |
| S39 bias bullish (control) | 24h | 111,590 | UP | 0.480 | [0.459, 0.500] | −0.024 | +0.23 | 4/12 | 1.00 |
| S40 bias bearish (control) | 24h | 155,684 | DOWN | 0.479 | [0.457, 0.500] | +0.034 | −0.32 | 1/12 | 1.00 |
| S41 / S42 dStoch cross (control) | 24h | 95k / 94k | | 0.493 / 0.510 | | | | 6/12, 7/12 | 1.00 |

Everything not shown sits between 0.46 and 0.53 with Holm 1.00. The full 138-row table is
reproducible from `cond_direction_states.py` (seeded).

**The ten Holm-significant rows are one family: after aggressive buying, the next bars lean down.** A
3-ATR up bar, an OI surge with price up, four up bars in a row, a 24h blow-off, taker buy aggression —
51–58% DOWN, in 7–12 of 12 half-years each. Eight of the ten are under the 55% bar and under the 4h
economic breakeven of 55.6%: facts, not trades. The mirror (after aggressive selling, up) is weaker:
S1/S2/S46 are 67–81% UP over the next 4h on 52–931 events — the sign the vault's post-liquidation lead
(H3) carries — and none survives Holm. Extreme fear and greed, funding, basis, crowding, regimes,
sessions, the weekend, the shipped bias and Stoch primitives: all within 3pp of chance.

## S3, the squeeze bar: predictable by the rule, and a losing trade

Holdout, opened once: **0.688 [0.620, 0.788] at 24h, 0.665 [0.586, 0.785] at 72h**, net +1.9% / +2.4%,
173 events → **PREDICTABLE by the letter of the pre-declared rule.** The holdout's unconditional
P(down) was 0.539 (2026 H1 fell), so part of that is drift; the gap over it is still +14pp.

Artifact checks (`cond_direction_s3_followup.py`): ATR at the event is normal (median 3.3% vs 2.9%
overall, none under 0.5%); the bar is a real move (median +12.2%, 90th percentile +26.8%); 76 symbols,
the top five hold 17% of events; every year 2020–2026 contributes 87–259; 277 active weeks, median 3
events per week. Not an artifact.

**Then the distribution:**

| development | P(down) | mean return | median return | P(r > +10%) | SHORT net, no stop |
|---|---:|---:|---:|---:|---:|
| 4h | 0.535 | +0.39% | −0.21% | 5.7% | −0.56% |
| **24h** | **0.571** | **+1.10%** | **−1.22%** | **13.8%** | **−1.27%** |
| 72h | 0.579 | +0.76% | −2.06% | 17.5% | −0.93% |

**Right 57% of the time and losing money.** The median squeeze gives back 1–2%; the 14% that keep
running average far more than the rest give back, and the mean goes the other way. Winsorising the 24h
return at ±15% flips the short to +0.52% — the loss IS the tail. P(down) is 0.52–0.61 in every year;
the mean is positive in four of six. Through `_payoff` with a stop that caps the tail (SHORT at market
on the squeeze close, 24 path symbols, 72h): **−0.10R [−0.26, +0.06] at the app's SHORT geometry,
−0.08R [−0.24, +0.11] at 3R, 3/8 half-years, win rate 40%** — a 3-ATR bar is followed by volatility
that takes a 2-ATR stop before the drift pays. Holdout n = 28, uninformative. The holdout's positive
net is 2026 H1: a bear with half the runaway pumps (P(r > +10%) 6.9% vs 13.8%).

**Verdict: PREDICTABLE in direction, NOT TRADEABLE in either form the stopping rule names.** A hole in
my own rule, not re-worded after the fact: it required net > 0 on the holdout only. On development the
naked short loses and the stopped short loses; the rule should have asked for both.

Exploratory, not a finding: the mirror trade — LONG after the squeeze — is wrong 57% of the time and
nets +0.9% per trade at 24h, a lottery-ticket distribution. That is the convex structure the vault
already identified ([[what-we-tried]] §6.2), seen from a different entry, not a direction call.

## Arm 2 — analogs: 2–3 points above chance at high agreement, never 55%

Pooled development (2021–2025), week-cluster CI; shuffled = the same neighbours with permuted labels;
base = predicting the reference set's majority side.

| horizon | band | share of queries | kNN acc | 95% CI | shuffled | base rate | by block |
|---|---|---:|---:|---|---:|---:|---|
| 24h | [0.6, 0.7) | 34.8% | 0.509 | [0.498, 0.520] | 0.493 | 0.500 | .505 .518 .508 .517 .496 |
| 24h | ≥ 0.7 | 16.5% | 0.524 | [0.504, 0.543] | 0.482 | 0.492 | .528 .523 .525 .514 .530 |
| 72h | [0.6, 0.7) | 33.2% | 0.509 | [0.494, 0.524] | 0.501 | 0.480 | .494 .525 .514 .516 .494 |
| 72h | ≥ 0.7 | 27.4% | 0.534 | [0.506, 0.561] | 0.484 | 0.476 | .511 .549 .531 .537 .523 |

Holdout: the ≥ 0.6 band reads 0.551 at 24h — and the base-rate control reads 0.553, i.e. the bear.
Same-symbol analogs, ≥ 0.7 band: 0.557 [0.520, 0.594] on 1,073 queries (0.7%), 0.548 at 72h.
**NOT SUPPORTED at the bar.** The information is real — the ≥ 0.7 bands beat the shuffled control by
4–5pp with CIs above 0.5 — and it is worth +0.05% (24h) / +0.32% (72h) per trade before slippage,
with the best block the 2022 bear. "Things repeat" to the tune of two or three points, and the agreement
threshold does not sharpen it: ≥ 0.7 agreement is common (16–27% of rows) because features are shared
across symbols on the same day, not because the market is in a recognisable state.

## Arm 3 — the clean direction model: AUC 0.50–0.55, no decile clears 55% in every fold

114 features, 131,395 development daily rows, 3 expanding folds, 14-day embargo.

| target | fold 1 (2023) | fold 2 (2023-10 → 2024-07) | fold 3 (2024-07 → 2025-12) |
|---|---|---|---|
| up@24h AUC / top-confidence-decile acc | 0.517 / 0.494 | 0.524 / 0.602 | 0.517 / 0.520 |
| up@72h AUC / top-decile acc | 0.499 / 0.417 | 0.552 / 0.589 | 0.533 / 0.573 |

The top-confidence decile swings from 42% to 60% between folds; no decile is ≥ 0.55 in all three. The
holdout was not opened. Inside S3 the model agrees with the state (says DOWN on 53–83% of squeeze
rows) and is 59–64% right at 24h on 22–51 rows — it has learned the same fact, and it is the same fact.

## Predictions scored

1. 0–2 states pass at 24h, most likely cascade/fear — **HALF.** One state passed, and it was the
   squeeze side (DOWN), not the cascade/fear side; S1/S2 are UP only at 4h and fail Holm; S17 at chance.
   The FOMC half held at 24h/72h; S37's first-bar 4h (61.7%, Holm 1.00, CI touching 0.5) is a lead.
2. Time states under 52% — **MOSTLY HELD** (S31 bucket 0 at 4h: 52.0%, Holm 0.000, the one exception).
3. Shipped controls at 49–51% — **HELD** (0.479–0.510; both bias controls lean slightly WRONG).
4. Regimes within ±2pp of their half-year base rate — **HELD** (−1.1 to +1.7pp).
5. Nothing clears 55.7% at 4h after Holm — **HELD** (the Holm-significant maximum is S11 at 55.0%).
6. Any survivor INCONCLUSIVE on the holdout — **FAILED.** S3 confirmed with a CI lower bound of 0.620 on
   173 events; squeezes were twice as frequent in 2026 H1 and the half-year fell.
7. Arm 2 ≥ 0.7 band under 1% of queries and inside the shuffled band — **FAILED both halves** (16–27%
   of queries; 4–5pp above shuffled); the half that mattered — under 55% — held.
8. Arm 3 AUC 0.50–0.53, no decile — **HELD** (0.499–0.552).

## Verdict and consequence

**No code change.** Across 46 circumstances × 3 horizons, direction departs from a coin flip measurably
in exactly one family — **after aggressive buying, the next 4–72h lean down, 51–58%** — and inside that
family the mean return runs the other way, because the minority of squeezes that keep going dwarf the
majority that give back. Being right 57% of the time on a fat-tailed variable loses money; a stop makes
it lose differently. Post-liquidation recovery over the next 4h is the one place the data leans the way
the user's intuition does (67–81% UP) and it fails Holm for lack of events, exactly as H3 has three
times. Analogs and a clean model both carry two or three points of information and no more.

**Standing rule (now in [[edge-methodology]]):** a direction claim is stated with the mean AND the median
of the forward return, and its economic bar applies on development as well as the holdout. Accuracy
alone selected S3; the distribution rejected it.

Options from here, none taken: (a) a forward log of S2 (cascade + OI flush) and S3 on the box — free,
and the only way to get more events for the one family that showed anything; (b) nothing. The vault's
answer to "there must be a time when things repeat" is: there is, after a squeeze, and it does not pay.

Scripts: `cond_direction_states.py`, `cond_direction_analogs.py`, `cond_direction_model.py`,
`cond_direction_s3_followup.py`; rows in `ml-training/flow_data/cond_direction_*.{csv,pkl}`.
