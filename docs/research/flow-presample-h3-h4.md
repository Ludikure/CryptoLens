# Pre-declared: do the two surviving leads (H3, H4) hold on data no analysis has touched?

**Status: PRE-DECLARATION. Written and committed before the pre-sample data was downloaded or any
number in the RESULT section was computed.**

Related: [[flow-positioning-direction]], [[cascade-exhaustion]], [[rejected-hypotheses]].

## Why this test, and why on this data

[[flow-positioning-direction]] rejected the flow/positioning hypothesis set, leaving two leads that
are below every bar:

- **H3 post-liquidation recovery** (as declared, |z| ≥ 1): predicted sign in 3-4 of 4 development
  folds (27 events), holdout 24h +0.36σ, p 0.03 (9 events).
- **H4 persistent selling at |z| ≥ 0.5** — an EXPLORATORY, post-hoc threshold: predicted sign in
  development (24h −0.51σ, 14 events) and holdout (4h −0.39σ, 24h −0.23σ, p 0.07 / 0.09, 10 events).

Both have now been SEEN on 2022-11 → 2026-09, so neither can be validated there: re-testing on seen
data would be the retrofitting this project's graveyard is full of. The only unseen data available
now is **before** the sample: Binance spot/perp 5m klines and OI metrics exist from 2020, OKX spot
trades from 2021-10. **2020-10-01 → 2022-11-06 has never been used by any flow analysis.** It covers
the 2021 bull market, the May 2021 crash and the 2022 bear (LUNA, FTX) — plenty of flushes.

## Definitions — identical to [[flow-positioning-direction]] except where data forces otherwise

Same code (`flow_direction_test.py`: `panel`, `features`, `hyp_sets`, `contrast`), same 5-minute →
hourly construction, same one-bar execution delay, same trailing-z windows, same onset rules, same
OLS contrast (flag + move z + rv ratio) with week-blocked bootstrap.

- **H3** (sharp-decline onsets, 4h move z ≤ −1.5): treated = OI 4h z ≤ **−1.0** AND spot+perp 1h
  imbalance > their 4h imbalance; comparison = all other sharp-decline onsets. Predicted **+**.
- **H4** (decline onsets, z ≤ −1.0): treated = spot 24h imbalance z ≤ **−0.5** AND OI 4h z ≥ **+0.5**;
  comparison = all other decline onsets. Predicted **−**. The 0.5 threshold is declared HERE, before
  this data is seen; it was chosen after seeing the other data, which is exactly why only unseen data
  can test it.

**Forced difference — spot flow venues.** Bybit spot has no archive before 2022-11-10, and OKX none
before 2021-10. Pooled spot imbalance is therefore **Binance only** until 2021-10, **Binance + OKX**
after. Binance carried 72% of the pooled three-venue volume in the main sample, and the flow
features are trailing z-scores, so the substitution should matter little — **measured before any
result:** on the already-seen 2022-11 → 2025-08 period, the H3 and H4 treated flags are recomputed
with Binance-only and Binance+OKX spot and compared with the three-venue flags (agreement on
treated events). If agreement on treated events is below 70% for either hypothesis, that hypothesis
is reported as NOT TESTABLE on the pre-sample rather than tested with a different construct.

## Test and bar

Pre-sample events 2020-10-01 → 2022-11-06 (so every 72h outcome ends before 2022-11-10, where the
main sample's warm-up began). **Six tests** (H3, H4 × 4h / 24h / 72h), one-sided in the predicted
direction, **Holm across the six**.

- **SUPPORTED** (per hypothesis): Holm p < 0.05 at ≥ 1 horizon AND the predicted sign at all three
  horizons.
- **NOT SUPPORTED**: wrong sign at the primary horizon (24h), or wrong sign at 2+ horizons.
- **INCONCLUSIVE**: anything else. Not "no effect".

A SUPPORTED result would still not be a trading rule — the predefined rule failed its holdout, and
at ~10 events a year no rule could be validated quickly. It would justify a forward log.

## Power, stated before running

Expected treated events: H3 ~20-30, H4 ~10-15 over ~2.1 years. At n ≈ 25 the contrast's standard
error is ~0.25σ, so 80% power needs a true effect near 0.6σ — larger than any estimate so far
(best +0.36σ). **The most likely outcome is INCONCLUSIVE for both.** Stated now so it is not read as
a failure of the idea or a success of the test.

## Predictions

1. H3: positive sign at 24h and 72h, INCONCLUSIVE.
2. H4 at 0.5: sign mixed, INCONCLUSIVE or NOT SUPPORTED — its threshold was picked after the fact
   and such leads usually fade on new data.
3. Venue agreement ≥ 80% for both (Binance dominates).

## RESULT

*(not yet run)*
