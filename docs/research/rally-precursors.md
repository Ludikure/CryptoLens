# Pre-declared: what preceded significant rallies — and did the same thing precede crashes?

**Status: DONE 2026-10-17. Pre-declared at `78c2b23`, no amendments. Result: what preceded significant
rallies is what preceded significant crashes (volatility); a rally model detects rallies at 2–3× base,
timely (lag-30 costs 0.15–0.20 AUC), and detects crashes at ~2× with the same score; the directional
residual is +2–4pp in volatile uptrends, never Holm-significant, worth +0.009R through a stop. Zero of 308
converse cells selected. The onset-based profile carries a selection artifact on short-term features,
explained below. No code change.**

Related: [[conditional-direction-search]] (the forward version of this question, run the same day),
[[strategy-variance-harvest]] (ML_WIN predicts movement size, not side), [[excursion-model]] (the LONG
barrier head failed the lag-30 control), [[what-we-tried]] §4, [[edge-methodology]],
[[rejected-hypotheses]].

User, 2026-10-17: *"I think the next test should be to evaluate conditions that preceded significant
rallies."*

## The trap, and the control

Every rally is preceded by some configuration, so "what preceded rallies" always produces a list — the
selection is on the outcome. The vault's prior says the list will be a volatility list: ML_WIN predicts
how big the next move is and which way it goes stays a coin flip at every score. **So the decisive
comparison is pre-rally vs pre-CRASH of the same size, not pre-rally vs normal.** A condition that
precedes rallies more than it precedes crashes carries direction; one that precedes both is a volatility
precursor, which the app already has (ML_WIN, the tail head).

## Definitions, fixed from the unconditional base rates (counts only, no feature was looked at)

- **Data:** `csv_exports_v14`, 77 crypto symbols, 4H rows, 2020-01 → 2026-06-29; development = before
  2025-12-29, holdout = the frozen last 6 months (26 weeks), opened once per arm.
- **Rally-72 (primary):** `fwdReturn72H` ≥ **+15%** — 5.4% of development bars, 9,614 distinct onsets
  (first qualifying bar of a run) across 306 weeks. **Crash-72:** ≤ −15% — 4.0%.
- **Rally-7d (secondary):** 7-day (42-row, contiguous) forward return ≥ **+30%** — 3.4%. **Crash-7d:**
  ≤ −30% — 1.4%. The up/down asymmetry at these sizes is the fat right tail of alt pumps; every
  directional statistic below subtracts the unconditional gap so that skew cannot pose as direction.
- **Features (35), all known at the row:** `dRsi hRsi dMacdHist/price hMacdHist/price dAdx hAdx dStochK
  hStochK dBBPercentB hBBPercentB dBBBandwidth dBBSqueeze atrPercentile atrPercent dVolumeRatio
  hVolumeRatio fundingRateRaw fundingSlope oiChangePct(clipped ±100/1000) takerRatioRaw longPctRaw
  basisPct fearGreedIndex ethBtcRatio vix dRsiDelta hRsiDelta r1 r6` + trailing **7-day** and **30-day**
  returns, `streak`, BTC trailing 90-day return, `distToFiftyTwoHigh` (if populated for crypto), and
  `barsSinceRally` (bars since the symbol's own last realised +15%/72h, causal).
- **Statistics:** week-cluster bootstrap CIs (the symbols share weeks); Holm within each arm;
  one-sided p where a direction is implied (rally > crash), else two-sided.
- **Economic measure:** mean 72h return of a LONG at the bar's close − 0.171%. **The net bar applies
  on development AND on the holdout** (the rule learned in [[conditional-direction-search]]).

## Arm A — the profile (descriptive, development only; the question as asked)

For each feature: mean over pre-rally ONSET bars, pre-crash ONSET bars and all bars, as standardised
differences d = (mean_group − mean_all) / sd_all; and d_rally−crash = (mean_rally − mean_crash) / sd_all
with a week-cluster CI. Reported sorted by |d_rally|, with d_crash beside each row. A feature is marked
**direction-carrying** when the rally-vs-crash CI excludes zero AND |d_rally−crash| ≥ 0.10 sd; otherwise
**volatility-carrying** when |d_rally| ≥ 0.10 and d_crash has the same sign. No verdict is attached to
Arm A; it is the picture.

## Arm B — the converse, with a declared selection rule

For each feature, deciles on development (`qcut`, ties dropped). Per cell: n, P(rally-72), P(crash-72),
and **directional lift** = [P(rally | cell) − P(crash | cell)] − [P(rally) − P(crash)], with a
week-cluster CI and a one-sided p; **Holm across all cells** (~350). Also the plain lift P(rally | cell)
/ P(rally) and its crash twin, so the volatility picture is visible beside the directional one.

**Selection:** the top five cells by directional lift among those with Holm p < 0.05 and lift ≥ +2pp.
**Confirmation (holdout, once, same decile edges):** directional lift > 0 with CI lower > 0, AND LONG
net 72h return > 0 on development AND on holdout. Verdicts: **DIRECTIONAL-PRECURSOR** (all three),
**SELECTED-UNCONFIRMED** (holdout CI spans zero), **REJECTED** otherwise.

## Arm C — a rally model, with the crash control and the lag control

LightGBM (depth 4, 150 trees — the production class) on development daily rows (00:00 UTC bar), the
114 production features + the trailing features above, target rally-72, three expanding folds with a
14-day embargo. Per fold and in the model's TOP DECILE: P(rally) vs base, P(crash) vs base, the
directional lift as above, the LONG mean 72h return net of fees; `_payoff` LONG at market on those bars
(24 path symbols) at the app's LONG geometry (4 ATR / 1.5R) and the convex 1 ATR / 5R, 72h, net of
fees. Controls: **random labels** (AUC must return 0.50 ± 0.03) and **lag-30** (features from 30 days
earlier — if the top decile's rally lift survives, the model reads a slow regime, not a precursor; the
LONG excursion head died here).

**Bar:** top-decile P(rally) ≥ 2× base in every fold (a detector) AND directional lift CI > 0 in
every fold (direction) AND LONG net return > 0 on development; only then is the holdout opened for the
top decile, where the same three must hold.

## Power, in weeks

Development: 314 weeks, ~79k rows per decile with ~4k rallies each; week-clustered, a 2pp directional
lift is detectable. Holdout: 26 weeks, 2.3% rallies (≈1,900 rows); a decile holds ~190 rally rows
across a handful of weeks, so a survivor will most likely be SELECTED-UNCONFIRMED. Stated now.

## Predictions, recorded before the run

1. **The profile is a volatility profile.** The top-10 features by |d_rally| are dominated by
   `atrPercentile`, `r1`/`r6` (recent large moves), `oiChangePct`, `dBBBandwidth`, `hVolumeRatio`,
   `fearGreedIndex`; for ≥ 7 of those 10, d_crash has the SAME sign; |d_rally−crash| < 0.10 sd for most.
   The exceptions are the signed momentum features (`r6`, `streak`, `dRsi`, the trailing returns), where
   rallies follow declines slightly more than crashes do — the cascade-recovery lead, small.
2. **Arm B: 0–3 cells survive Holm at ≥ +2pp**, candidates the lowest decile of `fearGreedIndex`, the
   lowest decile of the trailing 30-day return (deep drawdown), the lowest `fundingRateRaw` decile; any
   survivor is SELECTED-UNCONFIRMED on the holdout.
3. **Arm C: the top decile catches rallies at 2–2.5× base AND crashes at 1.5–2× base**; the LONG net
   72h return is within ±0.5% of zero; `_payoff` LONG within ±0.05R at both geometries. The bar fails
   on the direction clause.
4. **Lag-30 costs under 0.02 AUC** on the rally target — the information is slow-moving.
5. **The 7-day target repeats the 72h picture**; its plain rally lift looks directional because the
   base rates are skewed 3.4% vs 1.4%, and the directional lift, which subtracts that gap, removes it.

## Stopping rule

No DIRECTIONAL-PRECURSOR → graveyard line; the answer is "rallies and crashes share their precursors".
A SELECTED-UNCONFIRMED → forward-log candidate. A DIRECTIONAL-PRECURSOR that is also tradeable → a vault
finding and a `_payoff` measurement at the app's geometry; one measurement does not change the prompt.

Scripts: `ml-training/rally_precursors.py` (Arms A, B), `ml-training/rally_model.py` (Arm C).

---

# RESULTS — run 2026-10-17, design at `78c2b23`, no amendments

Development 787,969 rows / 314 weeks; holdout 82,200 rows / 27 weeks. Rally-72 5.39% / crash-72 3.98% on
development (9,614 / 7,344 onsets); **2.32% / 2.14% on the holdout** — 2026 H1 had half the rallies.
35 features used (`distToFiftyTwoHigh` is populated for crypto). Random-label AUC 0.485–0.528: the
harness returns chance on noise.

## Arm A — the profile, and a selection artifact in it that I did not foresee

Sorted by |d_rally| (sd units over onset bars):

| feature | d_rally | d_crash | d_rally−crash [95% CI] | reading |
|---|---:|---:|---|---|
| atrPercent | +0.78 | +0.65 | +0.14 [−0.06, +0.33] | volatility |
| r1 (the onset bar's own return) | −0.68 | +0.70 | −1.37 [−1.44, −1.28] | **onset artifact** (below) |
| streak | −0.49 | +0.40 | −0.89 | onset artifact |
| dBBBandwidth | +0.47 | +0.51 | −0.03 | volatility |
| hRsiDelta / hBBPercentB / r6 / hRsi / hMacdHist / hStochK | −0.21 … −0.34 | +0.02 … +0.34 | −0.23 … −0.63 | onset artifact |
| atrPercentile | +0.32 | +0.33 | −0.01 | volatility |
| barsSinceRally (fewer) | −0.31 | −0.33 | +0.03 | volatility |
| longPctRaw (lower) | −0.29 | −0.19 | −0.10 | volatility |
| r30d_trail | +0.18 | **+0.40** | −0.23 [−0.40, −0.04] | crashes follow BIGGER run-ups |
| r7d_trail | −0.07 | **+0.41** | −0.48 [−0.64, −0.30] | same, 7-day |
| oiChangePct | −0.07 | **+0.31** | −0.38 [−0.48, −0.29] | crashes follow OI build-ups |
| dRsi, dAdx, hAdx, vix, dVolumeRatio, hVolumeRatio, dBBPercentB | +0.14 … +0.20 | same sign | within ±0.05 | volatility |
| fearGreedIndex | +0.05 | −0.05 | +0.10 [−0.15, +0.33] | nothing |
| fundingRateRaw, fundingSlope, basisPct, takerRatioRaw, dStochK, dRsiDelta | < 0.11 | | | nothing |

**The artifact.** An onset is the FIRST bar whose 72h-forward return clears +15%. The bar before it did
not clear it, and the two forward windows share almost all their future prices — so the onset bar is
mechanically one whose close is LOWER than the previous close. That is why `r1` reads −1.37 sd between
rallies and crashes: the definition selects a down bar before a rally and an up bar before a crash, and
every feature on the same timescale (streak, 4H RSI, 4H %B, r6, 4H MACD, 4H Stoch) inherits it. These
rows are **not** evidence that rallies start after a dip. Arm B, which conditions every bar rather
than onsets, is the clean read — and there the short-term momentum deciles do not appear at the top.
**Standing rule:** an outcome-defined onset contaminates every feature on the outcome's timescale;
profile onsets with features lagged behind the onset, or condition on all bars.

**What survives in the profile:** the volatility features are the same before rallies and crashes
(atrPercent, bandwidth, ATR percentile, volume, ADX, time since the last rally: |d_rally−crash| ≤ 0.14,
CIs across zero), and the one honest directional pattern is on the OTHER side — **crashes follow
bigger 7-day / 30-day run-ups and larger OI build-ups than rallies do** (d −0.48 / −0.23 / −0.38, CIs
clear of zero), which is the squeeze finding of [[conditional-direction-search]] seen from the crash.

## Arm B — the converse: 308 cells, zero selected

Base P(rally) 0.0539, P(crash) 0.0398, gap +1.41pp. Best Holm p in the battery 0.246; nothing
clears 0.05.

| cell (development) | n | P(rally) | P(crash) | directional lift [95% CI] | Holm | LONG net 72h |
|---|---:|---:|---:|---|---:|---:|
| dBBBandwidth top decile | 78,801 | 0.126 | 0.071 | +4.1pp [+1.2, +6.8] | 0.61 | +1.73% |
| atrPercent top decile | 78,798 | **0.145 = 2.7×** | **0.092 = 2.3×** | +3.9pp [−0.3, +7.7] | 1.00 | +1.85% |
| dRsi top decile (> 65.5) | 79,041 | 0.109 | 0.057 | +3.9pp [+0.7, +6.8] | 1.00 | +1.86% |
| r7d_trail top decile (> +17%) | 77,937 | 0.112 | 0.065 | +3.3pp [+0.6, +5.9] | 1.00 | +1.18% |
| r30d_trail top decile (> +43%) | 76,530 | 0.119 | 0.073 | +3.2pp [−0.3, +6.6] | 1.00 | +1.48% |
| dBBPercentB top decile (> 0.95) | 78,847 | 0.093 | 0.048 | +3.2pp [+0.9, +5.4] | 1.00 | +1.45% |
| barsSinceRally 1–5 | 72,130 | 0.110 | 0.066 | +3.0pp [+0.7, +5.3] | 1.00 | +1.16% |
| fearGreedIndex ≤ 20 (the contrarian candidate) | — | not in the top 15 | | | | |

**Plain lift is the volatility picture exactly as predicted:** the top atrPercent decile catches
rallies at 2.7× base and crashes at 2.3×; bandwidth 2.3× / 1.8×; 30-day run-up 2.2× / 1.8×; ATR
percentile 2.2× / 1.9×. The directional residual on top of that is +2 to +4pp, concentrated in one
kind of cell — **already in a volatile uptrend** (high daily RSI, high trailing return, %B above the
band, wide bands) — positive in sign across all of them, Holm-insignificant in every one, and absent
from every contrarian cell (fear, drawdown, negative funding: none in the top 15). The holdout was not
opened for any cell.

## Arm C — the rally model: a real, timely detector, mostly of volatility

118 features, 131,395 development daily rows, three expanding folds.

| fold | AUC rally | same score vs CRASH | random label | **lag-30** | top decile: rally × base | crash × base | directional lift [CI] | LONG net 72h |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 1 (2023) | 0.659 | 0.627 | 0.485 | 0.455 | 2.45× | 2.24× | +2.5pp [−0.2, +5.6] | +0.28% |
| 2 (2023-10 → 2024-07) | **0.733** | 0.553 | 0.506 | 0.568 | 3.01× | 1.90× | **+7.0pp [+0.9, +12.8]** | +2.66% |
| 3 (2024-07 → 2025-12) | 0.663 | 0.598 | 0.528 | 0.508 | 2.03× | 1.88× | +1.8pp [−2.5, +6.1] | +1.09% |

- **Rallies are detectable**: AUC 0.66–0.73, top decile 2–3× base in every fold. That is far above the
  direction model's 0.52 ([[conditional-direction-search]] Arm 3) — the target is magnitude.
- **And the same score ranks crashes at 0.55–0.63**, catching them at 1.9–2.2× base. Roughly four
  fifths of what the detector knows is "a big move is coming".
- **The lag-30 control FAILS the way I did not expect: AUC falls 0.15–0.20** (to 0.46–0.57), and the
  lagged top decile catches crashes MORE than rallies (0.8–1.7× vs 1.7–2.3×). The information is
  timely — current volatility state — not a slow regime. This is the opposite of the LONG excursion
  head in [[excursion-model]], which barely decayed under the lag.
- **The directional residual is positive in all three folds** (+1.8 / +7.0 / +2.5pp) and clears zero
  in one. The LONG mean 72h return in the top decile is positive in all three (+0.3 / +2.7 / +1.1%)
  against a take-all near zero — the fat right tail of volatile uptrends, the same shape as Arm B.
- **Through `_payoff` it is worth nothing**: LONG at the app's geometry **+0.009R [−0.07, +0.09]**,
  3/6 half-years, win rate 47%; the convex 1 ATR / 5R **−0.124R [−0.32, +0.06]**, 1/6. A stop placed
  inside a high-volatility bar is hit before the drift pays — the third time this session that a
  positive mean return and a zero stopped-trade return have come from the same bars.

**Development bar: FAIL** on the direction clause (two of three folds), so the holdout stays closed.

## Predictions scored

1. Volatility profile, ≥ 7 of the top 10 sharing sign with crashes — **HALF.** Every volatility
   feature shares its sign with crashes; the top 10 by |d_rally| read 5/10 only because the onset
   artifact pushed the 4H momentum features in with inverted signs — the "signed momentum features
   lean the other way, small" clause had the right sign and missed the mechanism and the size.
2. 0–3 cells survive Holm — **HELD (0)**; the named contrarian candidates — **WRONG**, none is near the
   top; the top directional cells are volatile UPTRENDS.
3. Rally 2–2.5× / crash 1.5–2× / LONG net within ±0.5% / `_payoff` within ±0.05R / bar fails on
   direction — **MOSTLY HELD**: 2.0–3.0× and 1.9–2.2×; the LONG mean return FAILED (+0.3 to +2.7%);
   APP geometry held (+0.009R), convex failed (−0.12R); the bar failed on direction as predicted.
4. Lag-30 costs under 0.02 AUC — **FAILED decisively** (0.15–0.20). The detector is timely.
5. The 7-day target repeats the picture — **HELD** (the `lift7d` column orders the same cells).

## Verdict and consequence

**No DIRECTIONAL-PRECURSOR. No code change.** What preceded significant rallies is what preceded
significant crashes: elevated volatility (ATR, bandwidth, volume, ADX), a recent large move, little
time since the last big move. A model built on those conditions detects rallies at 2–3× base and is
genuinely timely — and it detects crashes at ~2× with the same score, so it is the tail head
([[strategy-variance-harvest]]) with a longer horizon, not a rally model. The directional residual
that is left — volatile uptrends produce somewhat more big up-moves than big down-moves, and a positive
mean return — is consistent in sign, never significant after Holm, and uncollectable through a stop.
The only directional precursor the profile shows with a clear interval runs the other way: **crashes
follow larger run-ups and larger OI build-ups than rallies do.**

**Lead, labelled, not a finding:** the "already in a volatile uptrend" cells (top deciles of daily
RSI, 7-/30-day return, %B, bandwidth) carry +3–4pp of directional lift and +1.2–1.9% mean 72h return
on development. It conflicts in sign with the 2026-08-26 LONG inversion (high-ML LONG bars in greed
had a NEGATIVE mean 24h return), which conditioned on ML and mood over 24h; the two are not the same
cell, and reconciling them would be its own pre-declared test. Nothing is proposed.

Scripts: `ml-training/rally_precursors.py`, `ml-training/rally_model.py`; cells and profile in
`ml-training/flow_data/rally_precursors_*.csv`, payoff rows in `rally_model_payoff.pkl`.
