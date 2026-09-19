# Pre-declared: do spot flow and derivatives positioning predict BTC direction (4h / 24h / 72h)?

**Status: RESULT IN — REJECTED (2026-09-19). Pre-declared at `cc8ffaa`; development verdicts
committed at `0e36916` before the holdout was evaluated once.**

Related: [[untested-four]] (T3: conditional direction FAILED), [[cascade-exhaustion]],
[[liquidation-features]], [[whale-trap-validation]], [[edge-direction-primitive]],
[[edge-methodology]], [[rejected-hypotheses]].

## The hypothesis (user specification, 2026-09-19, verbatim in intent)

Public spot-trading and derivatives-positioning data improve predictions of BTC returns over the
next 4, 24 and 72 hours beyond a baseline using only price, volume and volatility.

- **H1 spot-supported continuation** — a rise with unusually strong aggressive spot buying across
  exchanges is followed by more positive returns than a comparable rise without it.
- **H2 leverage-driven fragility** — a rise with unusually rapid OI growth, high funding and weak
  spot buying is followed by lower returns and more downside than a comparable spot-supported rise.
- **H3 post-liquidation recovery** — after a sharp decline, a large OI reduction with fading
  aggressive selling is followed by stronger returns than a comparable decline without them.
- **H4 persistent selling** — a decline with sustained aggressive spot selling and rising OI is
  followed by more negative returns than a comparable decline without them.
- **H5 conditions** — the effects differ by trend/sideways and high/low volatility; any
  condition-specific rule must improve unseen-data performance.

**Prior evidence, stated so it cannot be forgotten:** direction on clean data has been a coin flip
in every test this project has run, conditionally included (T3, eight extreme states, none
survive). This test differs in its INPUTS (multi-exchange aggressive flow, OI in coin units) and
its HORIZONS (4h is new). The prior is a null.

## Data (all public; availability rules in brackets)

| series | source | granularity | available at |
|---|---|---|---|
| spot price, volume, aggressive-buy volume | Binance spot 5m klines (`taker_buy`) | 5m | bar close |
| spot aggressive buy / sell | Bybit spot trades (`side` = taker side) | tick → 5m | bar close |
| spot aggressive buy / sell | OKX spot trades (`side` = taker side) | tick → 5m | bar close |
| perp aggressive buy / sell | Binance USD-M 5m klines (`taker_buy`) | 5m | bar close |
| open interest, **in BTC** | Binance USD-M metrics `sum_open_interest` | 5m snapshot | **snapshot time + 5 min** (one bar lag) |
| funding | Binance USD-M settled rate, standardised to **per 8h** (`rate × 8 / interval_h`) | per settlement | settlement time |

OI is used in coin units, so a dollar OI rise caused only by price appreciation is not counted as
new positioning. OI is read as positioning INTENSITY, never as net long or short.

**Sample:** 2022-11-10 (Bybit spot's first file, the start of the three-exchange sample) →
2026-09-18. The first 90 days serve only as trailing-statistics warm-up.

- **Development:** 2022-11-10 → 2025-08-31.
- **Final untouched test (holdout):** 2025-09-01 → end of data. Evaluated ONCE, after every
  development decision is committed.

## Observation grid and outcome

Predictions are made hourly, at the close of each HH:00 5-minute bar (time *t*). Execution is
assumed at the close of the NEXT 5-minute bar (*t* + 5m, a one-bar signal-to-execution delay). The
outcome for horizon *H* ∈ {4h, 24h, 72h} is the Binance spot log return from *t* + 5m to
*t* + 5m + *H*, divided by the trailing volatility scale σ_H = rv7d(5m) · √(12·H) — a vol-scaled
return, so one calm and one violent year weigh alike. P(up) targets are sign(raw return) > 0.

## Features — every threshold and scale from TRAILING data only

Trailing z-scores use the hourly-sampled series over the previous **30 days** (funding: **90 days**),
excluding the current observation.

- **Baseline B (price / volume / volatility):** log returns r1h, r4h, r24h, r72h; realised vol rv24
  and rv7d (5-minute returns); rv24/rv7d; spot volume z (24h volume, log, trailing z).
- **F1 spot flow (3 exchanges):** pooled imbalance (Σbuy − Σsell)/(Σbuy + Σsell) over 1h, 4h, 24h,
  each trailing-z'd; breadth = (#exchanges with 4h-imbalance z > 0 − #exchanges with z < 0) / 3.
- **F2 perp flow:** Binance perp imbalance over 1h, 4h, 24h, trailing-z'd.
- **F3 OI:** log change of OI (BTC) over 1h, 4h, 24h, trailing-z'd.
- **F4 funding:** last settled per-8h rate, level and 90-day trailing z.
- **Combined C:** B + F1 + F2 + F3 + F4.

## Layer A — does the information exist? (answers the headline hypothesis)

Models, with **no hyperparameter search at all**: L2 logistic regression (C = 1.0) for P(up) and
ridge regression (α = 1.0) for the vol-scaled return, features standardised on each training fold.
Seven feature sets per horizon: B, B+F1, B+F2, B+F3, B+F4, C.

**Development walk-forward:** expanding window. Train 2022-11-10 (after warm-up) → fold start;
validate on 2023-11-01→2024-04-30, 2024-05-01→10-31, 2024-11-01→2025-04-30, 2025-05-01→08-31.
**Purge:** a training row is dropped if its outcome window (t, t + 5m + H] reaches the fold start.

**Primary metric:** out-of-sample log-loss of P(up), candidate minus baseline B (negative =
better). Secondary: Brier score, IC (Spearman, prediction vs realised vol-scaled return),
out-of-sample R² difference, directional accuracy, calibration (decile reliability).

**Uncertainty:** moving-block bootstrap over the hourly series, block = max(48h, 2H), 2,000
resamples; effective n reported as hours / H.

**Pass on development:** Δlog-loss < 0 in ≥ 3 of 4 folds AND pooled one-sided bootstrap p < 0.05
after **Holm correction across the 15 tests** (5 candidate sets × 3 horizons). Only sets that pass
are carried to the holdout, where each must show Δlog-loss < 0 with one-sided p < 0.05 (Holm across
the carried sets).

## Layer B — the conditional hypotheses H1-H4

Events are ONSETS, so persistent states are not counted many times: a **rise onset** is an hour
where the 4h move z = r4h / σ_4h first reaches **≥ +1.0** after being below it for the previous 24
hours; a **decline onset** reaches **≤ −1.0**; a **sharp decline onset** reaches **≤ −1.5**. Each onset
is then classified by the flow state at that hour (z thresholds fixed now: "unusual/high/large" =
|z| ≥ 1.0):

| | event set | treated | comparison | predicted sign |
|---|---|---|---|---|
| H1 | rise onsets | spot 4h imbalance z ≥ 1 AND breadth ≥ +1/3 | spot 4h imbalance z < 0 | + returns |
| H2 | rise onsets | OI 4h z ≥ 1 AND funding z ≥ 1 AND spot 4h imbalance z < 0 | spot 4h imbalance z ≥ 1 | − returns, + downside |
| H3 | sharp-decline onsets | OI 4h z ≤ −1 AND selling fading: spot+perp 1h imbalance > their 4h imbalance | all other sharp-decline onsets | + returns |
| H4 | decline onsets | spot 24h imbalance z ≤ −1 AND OI 4h z ≥ +1 | all other decline onsets | − returns |

**Contrast:** within the event set, OLS of the forward vol-scaled return on [treated flag, move z,
rv24/rv7d] — the flag coefficient, so comparable move sizes are compared. **Downside (H2):**
difference in P(forward return ≤ −1σ_H). Bootstrap over events, blocked by calendar week.
**Holm across 12 tests** (4 hypotheses × 3 horizons), one-sided in the predicted direction.
**Pass:** Holm p < 0.05 on development, same sign in ≥ 3 of 4 folds, AND same sign with one-sided
p < 0.05 on the holdout. **Threshold robustness:** re-run at |z| ≥ 0.5 and ≥ 1.5 — a pass whose sign
flips at either is reported as a finely tuned threshold and REJECTED.

**H5:** for any H1-H4 contrast, the regime split (trending = |r72h| / σ_72h ≥ 1, else sideways;
high vol = rv7d above its trailing 180-day median) is estimated on development folds only. A
condition-specific rule is adopted only if it improves the pooled development out-of-fold contrast,
and it is then held to the same holdout bar. At most 4 regimes per hypothesis; no other splits.

## Layer C — does it trade?

**One predefined rule** (no search): each hour, signal = +1 if P(up, 24h) > 0.52, −1 if < 0.48,
else 0. Position = mean of the last 24 hourly signals (each forecast is held for its 24h horizon as
a 1/24 tranche). Traded as the Binance USDT perpetual at the price 5 minutes after the signal.

**Costs:** 0.07% fee + 0.02% spread/slippage per side on every unit of turnover; funding paid or
received on the position at each actual settlement. **Comparison:** the identical rule driven by
baseline B's probabilities; results reported at matched volatility (baseline scaled to the
candidate's realised volatility), plus exposure, turnover, max drawdown, worst day.

**Pass (holdout only):** candidate net annualised return exceeds baseline's by **≥ 5 percentage
points** at matched volatility, one-sided block-bootstrap (7-day blocks) p < 0.05, positive in
≥ 3 of the 4 holdout quarters, still positive after removing the best 5% of days, and the
candidate's own net return > 0.

## Acceptance (from the specification)

- **Predictive value:** Layer A or Layer B passes on development AND holdout, with uncertainty.
- **Trading value:** Layer C passes.
- **Reject or narrow** any hypothesis whose improvement disappears after costs, fails on unseen
  periods, or needs finely tuned thresholds. **Forward paper trading** (step 12) starts only if
  Layer C passes; it is not a substitute for the holdout.

## Power, stated before running

About 25,000 hourly predictions in development and 9,000 in the holdout, but they overlap: the
effective n is about 6,000 / 1,000 / 330 at 4h / 24h / 72h in development. A log-loss gain of
0.001 (an AUC near 0.52) is at the edge of detectability at 24h and below it at 72h. Layer B's
onset counts are unknown until the data is built and are reported before any contrast.

## Predictions, recorded before running

1. Layer A: no feature set passes the holdout at 24h or 72h. If anything passes it is at 4h, and
   F2 (perp flow) is the likeliest.
2. H1-H4: none passes. H2's downside difference is the most likely to show a sign, and fail Holm.
3. H5 adopts no condition-specific rule.
4. Layer C fails after costs.

## DEVELOPMENT RESULT (2026-09-19) — committed BEFORE the holdout was evaluated

Data: 405,792 five-minute bars 2022-11-10 → 2026-09-18; 31,584 hourly predictions (22,464 dev,
9,120 holdout). Spot volume share: Binance 71.6%, Bybit 16.1%, OKX 12.3%; OKX missing 0.10% of
bars, everything else complete; 4,173 funding settlements.

**Harness fixes made before any result existed** (none changes a pre-declared rule): funding
settlement timestamps sit 1-2 ms past the 5-minute boundary for 39% of settlements, so an
exact-match lookup dropped those payments — now snapped to their bar; 346 OI snapshots report 0
(mostly 2024-07-10..15), producing infinite OI-change z-scores — dropped as feed dropouts (with them
gone no 5-minute OI change exceeds 10%); timestamps converted unit-safely; H5 implemented as
declared (regimes chosen on training data, scored out-of-fold) and, for the holdout, on ALL
development events.

**Layer A — no feature set passes.** Out-of-fold Δlog-loss vs baseline B (negative = better):

| set | 4h | 24h | 72h |
|---|---|---|---|
| B+F1 spot flow | −0.00060 (p 0.27, 2/4) | +0.00042 (1/4) | +0.00100 (1/4) |
| B+F2 perp flow | +0.00019 (2/4) | −0.00064 (p 0.23, 3/4) | −0.00049 (p 0.35, 2/4) |
| B+F3 OI | −0.00001 (2/4) | +0.00028 (1/4) | +0.00161 (1/4) |
| B+F4 funding | **+0.047** (0/4) | **+0.128** (2/4) | **+0.236** (1/4) |
| C all | +0.053 (1/4) | +0.132 (2/4) | +0.250 (0/4) |

Every Holm p = 1.000. Flow and OI sit within ±0.002 of the baseline; funding makes forecasts
substantially WORSE out of sample (the funding level shifts regime between training and test, so a
fixed linear weight extrapolates badly), and it drags the combined set down with it. **No set is
carried to the holdout.**

**Layer B — none passes.**

| | 4h | 24h | 72h | events (treated / comparison) |
|---|---|---|---|---|
| H1 | β −0.022, 0/4 folds | −0.093, 0/4 | −0.277, 0/4 | 145 / 37 — sign OPPOSITE to predicted |
| H2 | untestable | untestable | untestable | **0** / 147 — the conjunction never occurs at a rise onset |
| H3 | +0.133, 4/4, p 0.20 | +0.158, 3/4, p 0.25 | +0.266, 4/4, p 0.096 (Holm 0.57) | 27 / 214 |
| H4 | untestable | untestable | untestable | **3** / 280 |

H3 is the only hypothesis with the predicted sign, consistent across folds, and it fails Holm on
27 treated events.

**H5 — one rule ADOPTED, flagged fragile:** H3 at 72h restricted to the sideways / low-volatility
regime: restricted out-of-fold β +0.993 vs unrestricted +0.533, p 0.004, Holm 0.025. **It rests on
5 treated events.** It is carried to the holdout because the pre-declared rule says so, not because
five events are evidence.

**Layer C on development (out-of-fold, informational):** baseline −12.3%/yr, combined −13.0%/yr
net; costs are −20.5%/yr for both — turnover, not direction, decides this rule.

## HOLDOUT RESULT (2026-09-19) — REJECTED on both acceptance criteria

`flow_direction_test.py --holdout`, 2025-09-01 → 2026-09-15, 9,120 hourly predictions. One re-run
repaired DISPLAY bugs only (IC, worst day and the quarterly split printed NaN / 0-of-0 because a
pandas groupby aligned on the wrong index); no model, decision or verdict number is computed from
those fields.

**Nothing was carried from development in Layers A or B**, so the holdout numbers below are
descriptive. For the record, holdout Δlog-loss vs baseline: every set within ±0.006, the best
B+F1 at 72h −0.00202 (uncorrected p 0.037 — one of 15, and it had failed development 1/4 folds).

**H5's adopted rule FAILED:** H3 72h restricted to sideways / low volatility, β +0.115, p 0.43,
5 treated events.

**Layer C — FAIL.**

| holdout | net ann. | vol | Sharpe | max DD | gross | funding | costs |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline B rule | −58.9% | 31.9% | −1.85 | −68.2% | −39.8% | −0.9% | −18.1% |
| combined C rule | −45.0% | 32.3% | −1.39 | −59.0% | −21.1% | −1.1% | −22.9% |

C beat B by +14.6%/yr at matched volatility, positive in 4 of 5 (partial) quarters — but p 0.12,
C's own net return is −45%/yr, and without its best 5% of days it is deeply negative. Both rules
LOSE BEFORE costs: the baseline's momentum/volatility weights, learned on the 2023-25 advance,
bet long into a year in which BTC fell (holdout IC of the baseline −0.10 at 24h). Costs of
18-23%/yr alone would sink any edge this size.

### What narrows, rather than rejects

- **H3 post-liquidation recovery** is the only hypothesis with the predicted sign across
  development folds (3-4 of 4) AND at 24h in the holdout (β +0.36σ, p 0.03, 9 treated events —
  not carried, not a finding). Worth a forward log, not a rule.
- **H4 persistent selling** — EXPLORATORY, post-hoc threshold |z| ≥ 0.5 (not the declared 1.0):
  predicted negative sign in development (24h β −0.51, 14 events) and holdout (4h −0.39, 24h
  −0.23, p 0.07 / 0.09, 10 events). A lead for a separately pre-declared test.
- **H2 leverage-driven fragility is not testable in this market**: a rise onset with an OI surge,
  high funding AND spot selling occurred 0 times in development and once in the holdout (≤ 2 at
  a looser threshold). Leverage-led rallies here come WITH spot buying, not against it.
- **H1 spot-supported continuation**: wrong sign in development (0/4 folds), flat in the holdout.
  Rallies without spot buying are themselves rare (37 of 296 onsets): price up and aggressive
  buying are nearly the same event, so the "without buying" comparison barely exists.
- **Funding as a linear predictor is actively harmful** out of sample (+0.05 to +0.24 log-loss in
  development) — its level shifts regime, and a fixed weight extrapolates.

**Follow-up (2026-09-19, [[flow-presample-h3-h4]]):** on 2020-10 → 2022-11, data no flow analysis
had touched, H3 had the predicted sign at all three horizons (72h +0.51σ, 12 events) but is
INCONCLUSIVE after Monte Carlo correction (Holm ~0.078); H4 at |z| ≥ 0.5 did not replicate (β ≈ 0).

### Predictions scored

1. No Layer A set passes at 24h/72h — **held** (none passes at any horizon).
2. No H1-H4 passes — **held**; H2's downside test never ran (0 events).
3. H5 adopts no rule — **failed**: it adopted one (on 5 events), which then failed the holdout.
4. Layer C fails after costs — **held**; it fails before costs too.

### Status against the specification

- **Predictive value: NOT MET.** No repeatable improvement over the baseline on unseen data.
- **Trading value: NOT MET.** Step 12 (forward paper trading) is therefore NOT started.
- Direction remains unpredictable from price, volume, volatility, multi-exchange aggressive flow,
  OI and funding at 4h, 24h and 72h — the eleventh test to reach that result from a new direction.
