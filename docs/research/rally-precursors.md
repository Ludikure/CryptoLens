# Pre-declared: what preceded significant rallies — and did the same thing precede crashes?

**Status: PRE-DECLARED 2026-10-17, before any conditional number was computed.** Results are appended
below the line per arm; every amendment after this commit is labelled.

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
