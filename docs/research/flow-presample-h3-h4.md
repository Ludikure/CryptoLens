# Pre-declared: do the two surviving leads (H3, H4) hold on data no analysis has touched?

**Status: RESULT IN (2026-09-19) — H3 INCONCLUSIVE (predicted sign at every horizon; Holm ~0.078
after Monte Carlo correction), H4 INCONCLUSIVE (≈ 0). Pre-declared at `4966bf8`.**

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

## RESULT (2026-09-19) — H3 INCONCLUSIVE, leaning positive in a third disjoint period; H4 INCONCLUSIVE

**Venue agreement (on seen data, before any pre-sample number):** Jaccard of treated events vs the
three-venue flags — H3 0.86 (Binance only) / 0.93 (Binance + OKX); H4 0.81 / 0.86. Both clear the
0.70 bar, so both were tested. (Jaccard, the stricter of the two natural "agreement" measures, was
chosen before the result; the share-of-3-venue-events-kept reads 0.86-0.96.)

Pre-sample 2020-10-01 → 2022-11-06, 18,408 hourly rows, OKX present from 2021-09-14:

| | 4h | 24h | 72h | treated / comparison |
|---|---|---|---|---|
| H3 β (σ units) | +0.262 (p 0.094) | +0.197 (p 0.139) | **+0.512** [+0.09, +0.98] (p 0.008) | 12 / 189 |
| H4 β (|z| ≥ 0.5) | +0.029 | −0.047 | −0.068 | 17 / 228 |

**The script printed "H3: SUPPORTED" (Holm 0.048). That verdict does not survive its own Monte
Carlo error, and is corrected here, against the finding.** The one-sided p comes from a 2,000-draw
bootstrap; over 20 seeds the 72h p is 0.008-0.018, median **0.013**, so the Holm-adjusted p is
~**0.078** and clears 0.05 in 1 of 20 seeds. The first run drew the lucky one. With the noise
removed H3 has the predicted sign at all three horizons but no Holm-significant horizon:
**INCONCLUSIVE**. **Standing rule: a bootstrap p within its own Monte Carlo error of a threshold is
reported at its seed-median, not at whichever seed ran first.**

What H3 looks like (post-result diagnostics, not a verdict):

- The 12 treated events: mean 72h return **+3.14%** (median +4.54%, 9 of 12 up) vs **+0.03%**
  (53% up) for the other 189 sharp-decline onsets.
- Leave-one-out: the 72h β stays in [+0.40, +0.60], positive with any single event removed.
- **Sign across three DISJOINT periods** (only this one unseen):

| period | n | 4h | 24h | 72h |
|---|---:|---:|---:|---:|
| pre-sample 2020-10 → 2022-11 | 12 | +0.26 | +0.20 | +0.51 |
| development 2023-02 → 2025-08 | 27 | +0.13 | +0.16 | +0.27 |
| holdout 2025-09 → 2026-09 | 10 | −0.32 | +0.17 | +0.20 |

Positive at 24h and 72h in all three, over 49 events. That is the most consistent directional
pattern this project has measured — and every period on its own is too small to clear a corrected
bar. It is a lead with a plausible mechanism (forced sellers gone, OI flushed, selling exhausting),
not a finding.

**H4 at |z| ≥ 0.5 did not replicate:** β ≈ 0 at every horizon on 17 events — the usual fate of a
threshold chosen after seeing the data.

### Predictions scored

1. H3 positive at 24h/72h, INCONCLUSIVE — **held** (after the Monte Carlo correction).
2. H4 mixed, INCONCLUSIVE or NOT SUPPORTED — **held** (INCONCLUSIVE, β ≈ 0).
3. Venue agreement ≥ 80% — **held** (0.81-0.93).

### Next

No new unseen data exists before 2020 (Binance OI metrics start 2020-09). The only way forward is
TIME: re-run `flow_backfill.py` + this script on events after 2026-09-19 once ~15 new H3 events
exist (~1.5-2 years at the observed rate). No server work is needed — the archives publish daily.
