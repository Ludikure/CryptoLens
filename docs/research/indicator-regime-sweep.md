# Pre-declared: do the app's indicators work differently in a bear market than in a bull?

**Status: PRE-DECLARED 2026-10-17, before any number was computed.** Results are appended below the
line once the script has run; every amendment after that is labelled.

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
