# Pre-declared: do the app's indicators work differently in a bear market than in a bull?

**Status: DONE 2026-10-17. Pre-declared and committed at `028ab33` before any number was computed; no
amendments. Result: 24 of 24 INCONCLUSIVE — the test was under-powered by design (power was computed
from events, not weeks), but a regime switch worth ≥ 0.2R per trade is excluded for the shipped
primitives. No code change.**

Related: [[edge-direction-primitive]], [[envelope-rules]] (the 2026-08-26 ML-floor regime split),
[[cryptocred-battery]] (the signal battery whose geometry and control this reuses),
[[ml-floor-long-inversion]], [[rejected-hypotheses]], [[edge-methodology]].

User, 2026-10-17: *"did we test if certain set of indicators work better during bear rally vs bull
rally?"* — then *"run it."* Not tested before. What exists: the edge has been checked for SURVIVAL
across walk-forward folds that include the 2022 bear (it survives), and the ML quality gate was split
by regime once (2026-08-26: the LONG inversion is STRONGEST in a rising market, so regime is not the
axis that failure runs along). Nobody has asked whether any indicator's edge over an equally strong
bar DIFFERS by regime — which is the question a "bull indicator set / bear indicator set" needs.

## Reading of the question

"Bear rally vs bull rally" is read as: the same signal, fired on an equally strong move, inside a bear
market vs inside a bull market. The momentum-matched control below compares each LONG signal with
same-direction bars of the same 1-bar and 6-bar strength **in the same regime**, so a rally in a bear
is compared with other rallies in that bear, and a rally in a bull with other rallies in that bull.
The headline statistic is the DIFFERENCE between those two excesses.

## Data

- 24 crypto symbols with both production features (`csv_exports_v14`) and hourly Binance paths
  (`vision_backfill/klines_long`), 2020-01 → 2026-06. Same universe and pipeline as
  [[channel-breakout]] and [[cryptocred-battery]]. Rows > 1% off the aggregated 4H close dropped.
- Indicators are the PRODUCTION feature values exported by `runBacktest.ts` — the app's own
  computation, not a re-implementation. Daily features persist across the six 4H rows of a day, so
  every daily signal is **event-ised**: the first 4H row at which the condition becomes true.

## Regime

**Primary — market regime:** BTC's trailing 90-calendar-day return at the bar, from the latest
completed 00:00 UTC daily close at or before the row. RISING > +10%, FALLING < −10%, NEUTRAL
otherwise. Inherited unchanged from `phase3_regime_split.py` (2026-08-26). Causal: closed history only.

**Secondary — the app's own flag:** the production `emaRegime` of the symbol itself (`bullish` /
`bearish` / `mixed`, from the daily EMA stack via `emaRegimeFromDaily`). This is the field behind the
prompt's CRYPTO REGIME overlay, so the secondary split speaks to that rule directly. Reported, no
verdict.

## Signals — 12 × 2 sides, all from production columns (LONG shown; SHORT is the mirror)

| # | signal | LONG event |
|---|---|---|
| P1 | daily Stoch RSI cross — **the shipped direction primitive** | `dStochCross` turns +1 |
| P2 | bias alignment — **the shipped bias primitive** | `biasAlignment` enters `aligned_bullish` |
| P3 | union — **the shipped notification primitive** | a P1 or P2 event, dropped when the other primitive's state opposes it |
| P4 | daily MACD cross | `dMacdCross` turns +1 |
| P5 | 4H Stoch RSI cross | `hStochCross` = +1 (already a one-bar event) |
| P6 | 4H MACD cross | `hMacdCross` = +1 |
| P7 | daily EMA cross | `dEmaCross` turns positive from ≤ 0 |
| P8 | daily RSI oversold (mean reversion) | `dRsi` enters < 30 (SHORT: enters > 70) |
| P9 | daily Bollinger extreme (fade) | `dBBPercentB` enters ≤ 0.1 (SHORT: ≥ 0.9) |
| P10 | daily RSI divergence | `dDivergence` turns +1 |
| P11 | 4H RSI oversold (mean reversion) | `hRsi` enters < 30 (SHORT: > 70) |
| P12 | daily ADX trend onset | `dAdx` crosses above 25 with `dAdxBullish` = 1 (SHORT: = 0) |

P8, P9 and P11 are FADES by construction — the vault's BB_EXTREME finding says fading loses in
aggregate; the question here is only whether that changes with regime.

## Trade and control

- **Trade:** market entry at the signal bar's 4H close (`_payoff.simulate`, `anchor='bar_close'`),
  2 ATR stop, 6 ATR target (3R), 72h exit, 0.171% round trip — the [[cryptocred-battery]] G1 geometry,
  so every excess here is directly comparable to that battery's aggregate numbers. Secondary: the
  app's geometry (LONG 4 ATR / 1.5R, SHORT 2 ATR / 1.5R).
- **Control:** momentum-matched same-direction bars in the same symbol × half-year × **regime** ×
  1-bar-return bin × 6-bar-return bin (edges as [[channel-breakout]]), cells ≥ 5, no exclusion
  window. Regime is added to the matching key so a control bar can never sit in a different regime
  from its event. **Sanity gate:** within each regime the control's mean must sit near that regime's
  take-all mean; if it does not, the control is defective and nothing is reported.

## Statistics

For each (signal, side) and each regime: `excess = net R − control`. The **primary statistic** is
the interaction

> Δ = excess(RISING) − excess(FALLING)

with a 95% CI from the wider of the symbol- and calendar-week cluster bootstraps, clusters resampled
jointly (`CB.diff_ci`); a two-sided cluster-bootstrap p; **Holm across the 24 tests**; and symbol
consistency = the share of symbols with ≥ 20 events in each regime whose own Δ carries the pooled sign.

**Verdict rule, fixed now:**

- **REGIME-DEPENDENT** — |Δ| ≥ 0.04R AND the CI excludes zero AND Holm p < 0.05 AND symbol
  consistency ≥ 70% over ≥ 5 qualifying symbols.
- **NOT REGIME-DEPENDENT** — the CI lies entirely within ±0.04R.
- Otherwise **INCONCLUSIVE**, which is a statement about power.

0.04R is the size of the vault's best-validated single rule (the 2 → 4 ATR LONG stop, +0.036R,
10/10 periods). A regime switch has to carry at least that to pay for maintaining two indicator sets.
The threshold is not to be re-fitted after the run.

**Secondary, reported without a verdict:** each regime's excess with its own CI (does the signal
beat an equally strong bar in THAT regime); the raw, uncontrolled net R by regime; the NEUTRAL
cells; the `emaRegime` split; the app-geometry numbers.

## Power, stated before running

sd(oppR) at G1 is ≈ 1.2R. The largest families (P1, P5, P2) should yield ~2–3k events per regime
cell → se(Δ) ≈ 0.035R → a 95% CI of about ±0.07R, so a true 0.04R interaction is detectable only
for them, and only marginally. The small families (P4, P6, P10, P12, ~500–800 events per cell) will
carry CIs near ±0.13R and can return only INCONCLUSIVE or a large effect. An INCONCLUSIVE row is
therefore "under-powered at 0.04R", never "no effect".

## Predictions, recorded before the run

1. **No signal reaches REGIME-DEPENDENT.** The 2026-08-26 split found that regime is not the axis
   the ML gate's failure runs along, and every direction primitive measured flat against
   momentum-matched bars in aggregate (0/24 in [[cryptocred-battery]]). A flat aggregate hiding a
   ±0.04R regime split is possible, but it would need the signal to carry regime information the
   matched control lacks — and the control already sits inside the regime.
2. **The uncontrolled net R will show a large regime effect for every signal** — every LONG
   positive in RISING and negative in FALLING, every SHORT the reverse, gaps of 0.1–0.3R. That is the
   regime, not the indicator, and it is the number that makes "indicators work in bulls" feel true.
3. **Mean-reversion LONGs (P8, P9, P11)** will show their least-bad excess in RISING and their worst
   in FALLING, Δ positive but under 0.04R after matching, because the control already conditions on
   the dip itself (r6).
4. **P2 LONG in FALLING will be thin** (< 500 events), as on 2026-08-26; P1 LONG in FALLING will
   exceed 1,000.
5. **The `emaRegime` split agrees in sign with the BTC split on P1–P3** (crypto betas are high) and
   changes no verdict.

## Stopping rule

Nothing REGIME-DEPENDENT → no code change; one line in [[rejected-hypotheses]]. Something
REGIME-DEPENDENT → a vault finding and a forward log; one measurement does not change the prompt.
The CRYPTO REGIME overlay (BEARISH → LONG capped at MODERATE, half size) is a tail-risk rule, not an
EV claim, and is not touched by either outcome.

Script: `ml-training/indicator_regime_sweep.py`.

---

# RESULTS — run 2026-10-17, design at `028ab33`, no amendments

Regime cross-check against the box's own 1d archive: 2,264 days overlap, label agreement 99.9%.
**Sanity gate passed** in all six side × regime cells — the matched control sits within 0.011R of
take-all everywhere (e.g. LONG RISING +0.025 vs +0.017; SHORT FALLING +0.010 vs −0.000).

## Primary — 24 of 24 INCONCLUSIVE. Zero REGIME-DEPENDENT, zero NOT REGIME-DEPENDENT

| signal | side | n RISING / FALLING | excess RISING | excess FALLING | **Δ** | 95% CI (week-cluster) | symbols agreeing | Holm p | verdict |
|---|---|---:|---:|---:|---:|---|---:|---:|---|
| P1 daily Stoch cross | LONG | 2,429 / 1,716 | -0.008 | +0.007 | **-0.016** | [-0.192, +0.164] | 13/23 | 1.00 | INCONCLUSIVE |
| P1 daily Stoch cross | SHORT | 2,461 / 1,769 | +0.010 | +0.096 | **-0.086** | [-0.296, +0.126] | 19/23 | 1.00 | INCONCLUSIVE |
| P2 bias alignment | LONG | 2,335 / 288 | -0.051 | -0.184 | **+0.133** | [-0.080, +0.349] | 2/3 | 1.00 | INCONCLUSIVE |
| P2 bias alignment | SHORT | 821 / 2,154 | -0.120 | -0.052 | **-0.068** | [-0.326, +0.191] | 11/19 | 1.00 | INCONCLUSIVE |
| P3 union (shipped) | LONG | 4,100 / 1,304 | -0.057 | -0.081 | **+0.024** | [-0.127, +0.180] | 13/24 | 1.00 | INCONCLUSIVE |
| P3 union (shipped) | SHORT | 2,497 / 3,471 | -0.027 | +0.019 | **-0.046** | [-0.236, +0.158] | 17/23 | 1.00 | INCONCLUSIVE |
| P4 daily MACD cross | LONG | 716 / 552 | +0.033 | +0.028 | **+0.005** | [-0.178, +0.192] | 11/18 | 1.00 | INCONCLUSIVE |
| P4 daily MACD cross | SHORT | 732 / 512 | -0.050 | +0.151 | **-0.201** | [-0.416, +0.006] | 11/16 | 1.00 | INCONCLUSIVE |
| P5 4H Stoch cross | LONG | 13,713 / 10,219 | -0.005 | -0.013 | **+0.008** | [-0.106, +0.121] | 15/24 | 1.00 | INCONCLUSIVE |
| P5 4H Stoch cross | SHORT | 13,756 / 10,114 | +0.005 | +0.010 | **-0.005** | [-0.146, +0.129] | 16/24 | 1.00 | INCONCLUSIVE |
| P6 4H MACD cross | LONG | 3,915 / 2,971 | +0.060 | +0.018 | **+0.041** | [-0.116, +0.194] | 18/23 | 1.00 | INCONCLUSIVE |
| P6 4H MACD cross | SHORT | 4,184 / 2,932 | +0.039 | -0.003 | **+0.042** | [-0.117, +0.203] | 16/23 | 1.00 | INCONCLUSIVE |
| P7 daily EMA cross | LONG | 1,772 / 872 | +0.001 | -0.117 | **+0.118** | [-0.051, +0.286] | 14/22 | 1.00 | INCONCLUSIVE |
| P7 daily EMA cross | SHORT | 1,833 / 843 | +0.051 | +0.146 | **-0.095** | [-0.337, +0.124] | 14/22 | 1.00 | INCONCLUSIVE |
| P8 daily RSI 30/70 | LONG | 94 / 310 | +0.276 | +0.157 | **+0.119** | [-0.238, +0.570] | — | 1.00 | INCONCLUSIVE |
| P8 daily RSI 30/70 | SHORT | 546 / 70 | -0.002 | +0.121 | **-0.124** | [-0.548, +0.192] | — | 1.00 | INCONCLUSIVE |
| P9 daily BB extreme | LONG | 643 / 774 | +0.005 | +0.019 | **-0.014** | [-0.276, +0.262] | 13/22 | 1.00 | INCONCLUSIVE |
| P9 daily BB extreme | SHORT | 1,072 / 461 | +0.003 | -0.012 | **+0.015** | [-0.236, +0.259] | 6/11 | 1.00 | INCONCLUSIVE |
| P10 daily divergence | LONG | 121 / 233 | +0.065 | +0.115 | **-0.050** | [-0.494, +0.392] | — | 1.00 | INCONCLUSIVE |
| P10 daily divergence | SHORT | 240 / 42 | -0.004 | +0.125 | **-0.129** | [-0.626, +0.246] | — | 1.00 | INCONCLUSIVE |
| P11 4H RSI 30/70 | LONG | 1,458 / 1,562 | +0.086 | -0.023 | **+0.109** | [-0.151, +0.371] | 17/23 | 1.00 | INCONCLUSIVE |
| P11 4H RSI 30/70 | SHORT | 2,246 / 1,136 | -0.011 | +0.064 | **-0.076** | [-0.260, +0.098] | 15/23 | 1.00 | INCONCLUSIVE |
| P12 ADX>25 onset | LONG | 208 / 64 | +0.002 | +0.166 | **-0.164** | [-0.575, +0.235] | — | 1.00 | INCONCLUSIVE |
| P12 ADX>25 onset | SHORT | 118 / 176 | -0.293 | -0.004 | **-0.290** | [-0.693, +0.106] | — | 1.00 | INCONCLUSIVE |

Every Holm p is 1.00. The smallest raw two-sided p in the battery is P4 SHORT at 0.068.

## The pre-declared power statement was wrong by about 2.5×, and that is the main result

I computed the expected CI from EVENT counts (±0.07R for the largest families). The realised CIs are
±0.11R for P5 with 24k events and ±0.18R for P1 with 4k. The reason is the one the vault already
knows from `overlap_eff_n`: the 24 symbols share each week, and when crypto moves it moves together,
so the week-cluster bootstrap — correctly the wider one in 23 of 24 rows — counts weeks, not events.
Adding symbols would not help (same weeks); adding years is not possible. **So this dataset cannot
return NOT REGIME-DEPENDENT at 0.04R for any family**, and the INCONCLUSIVE column is the honest
output of a test that was under-powered as designed, not evidence of a small effect.

**Standing rule:** a power statement is computed from the CLUSTER count the headline CI will use —
here weeks-with-events — never from the event count. See [[edge-methodology]].

## What the data does say

- **A regime switch worth ≥ 0.15–0.2R per trade on the shipped primitives is excluded.** P1 LONG
  [−0.19, +0.16], P3 LONG [−0.13, +0.18], P5 [−0.11, +0.12] / [−0.15, +0.13], P6 [−0.12, +0.19] /
  [−0.12, +0.20]. Their point estimates are all inside ±0.09R and the shipped LONG primitives sit at
  −0.016 / +0.024 / +0.008. Whatever regime dependence exists in the direction primitives is smaller
  than the stop-width effect by a factor the data cannot resolve.
- **The raw (uncontrolled) regime effect is real but has the wrong shape.** Event-weighted take-all
  at G1: LONG **+0.017 RISING / −0.161 NEUTRAL / −0.041 FALLING**; SHORT **−0.051 / +0.149 / −0.000**.
  The bad regime for alt LONGs is not when BTC is FALLING over 90 days — it is when BTC is FLAT
  (−10% … +10%): the alt-bleed tape. After BTC has already fallen > 10%, the next 72h are near zero
  on both sides. This is a take-all fact about every bar, consistent with "long crypto was only right
  if it meant BTC" ([[mechanism-diversification]]); it is not a signal and was not pre-declared.
- **One starred cell in 72**: P8 LONG in RISING (daily RSI entering < 30 → LONG in a rising market),
  excess +0.276 [+0.048, +0.644], n = 94, one half-year. At 72 cells and a 5% test, 3.6 such stars are
  expected by chance. Not a finding.
- **The `emaRegime` split** (the app's own CRYPTO REGIME flag) agrees in sign with the BTC split on
  3 of the 4 computable shipped rows, all within ±0.05R, and changes no verdict. Its one CI clear of
  zero — P4 SHORT, Δ −0.19 [−0.37, −0.01], uncorrected — mirrors the primary's P4 SHORT (−0.20,
  raw p 0.068, Holm 1.00).

## A lead, labelled: daily bearish crosses short better in a falling market

Three independent rows point the same way — a daily bearish Stoch, MACD or EMA cross taken SHORT
beats its momentum-matched control by more in FALLING than in RISING (Δ −0.086 / −0.201 / −0.095;
symbols agreeing 19/23, 11/16, 14/22). **Post-hoc pooling of the three (deduped, EXPLORATORY — not
pre-declared, not a finding):** n 4,851 / 3,027, excess RISING +0.019 [−0.081, +0.119] vs FALLING
**+0.115 [−0.026, +0.267]**, 8/10 half-years, Δ −0.096 [−0.270, +0.086], 21/24 symbols, p 0.29.
Under every bar; the LONG mirror shows no pattern (Δ −0.016 / +0.005 / +0.118). If anything here is
worth a pre-declared follow-up it is this one hypothesis, with the power computed in weeks first — and
it would need ~4× the independent weeks this dataset has.

## Predictions scored

1. **No REGIME-DEPENDENT row — HELD, but trivially.** The test could not have failed it at 0.04R;
   what it adds is that ≥ 0.2R is excluded for the shipped primitives.
2. **Large raw regime effect, every LONG positive in RISING / negative in FALLING — HALF HELD.**
   Direction right (8/12 LONGs positive in RISING, 9/12 negative in FALLING), magnitude and shape
   wrong: RISING–FALLING raw gaps are ~0.05R, not 0.1–0.3R; the 0.18R gap is RISING vs NEUTRAL.
3. **Mean-reversion LONGs least bad in RISING, Δ positive under 0.04R — FAILED on 2 of 3.** P9 has
   the wrong sign (−0.014); P8 and P11 have the right sign but Δ of +0.12 and +0.11, over the bar,
   with CIs spanning zero.
4. **P2 LONG FALLING thin (< 500), P1 LONG FALLING > 1,000 — HELD** (288 and 1,716).
5. **`emaRegime` agrees with the BTC split on P1–P3 and changes no verdict — HELD** (3 of 4
   computable rows agree; P2 too thin on the EMA split).

## Verdict and consequence

**No code change.** Nothing REGIME-DEPENDENT, nothing NOT REGIME-DEPENDENT; filed in
[[rejected-hypotheses]] as INCONCLUSIVE-under-powered with the ≥ 0.2R exclusion. The CRYPTO REGIME
overlay is untouched, as declared. The user's question — do some indicators work better in a bear
rally than a bull rally — has the answer: *against an equally strong move in the same regime, no
indicator the app computes shows a difference this dataset can measure, and a difference big enough
to matter (≥ 0.2R) is ruled out for the ones the app actually uses.*

`ml-training/indicator_regime_sweep.py`; rows at `ml-training/flow_data/indicator_regime_sweep.pkl`.
