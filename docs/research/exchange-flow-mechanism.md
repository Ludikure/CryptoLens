# Pre-declared: inflow-marked declines don't bounce — the mechanism test, and ETH

**Status: PRE-DECLARED 2026-10-10 — no number below the line was computed before the commit that
added this note.**

Related: [[exchange-flow-direction]] (the parent test, INCONCLUSIVE both sides),
[[flow-positioning-direction]], [[rejected-hypotheses]].

## Why a second note

[[exchange-flow-direction]] found the lead on the side it did not expect: a SHORT the morning after
a large-INflow day scored +0.31R [−0.001, +0.63] over the momentum-matched control, 8/11
half-years, outside the shuffle band — and failed SUPPORTED by 0.001R on the CI and on the
unconditional return arm. The post-hoc diagnostic said why: large-inflow days follow 24h declines,
and those declines then fail to bounce (matched rows +1.47% over 7 days, inflow days −0.05%).
User: *"How can we make it conclusive?"* Two levers, fixed here before running:

1. **Test the mechanism on the whole decline population, not the inflow tail.** ~800 decline days
   instead of 121 events, and a slope has no threshold to tune.
2. **Replicate on ETH**, which Coin Metrics' free tier also covers (daily from 2015-07) and which
   has not been looked at. Different holders, different exchange wallets, correlated price.

**Seen-data disclosure.** The BTC mechanism test is confirmatory on data whose tail version
(diagnostic c of the parent note) has been seen. ETH is unseen for every arm.

## Data

- Flows: `ml-training/exchange_flows_btc.csv` (as before) and `ml-training/exchange_flows_eth.csv`
  (downloaded 2026-10-10, 2016-01-01 → 2026-10-09, latest day `flash`). Same vendor caveats.
- Prices: `csv_exports_v14/{BTC,ETH}USDT.csv` 4H features + `vision_backfill/klines_long/*.csv`
  hourly (2020-01 → 2026-06) for the payoff and the decision-row returns; box D1 daily closes for
  the ETH return arm (ETHUSDT 1d from 2019-05-27).

## Definitions (unchanged from the parent where they overlap)

- `z_t` = 90-day z-score of net flow as % of exchange supply, day t. Decision row = the 00:00 UTC
  4H row of day t+1 (its `price` is the 04:00 close, the first tradable close after publication).
- `r1`, `r6` = 1-bar and 6-bar (24h) returns in ATR units at the decision row (`CB.momentum_frame`).
- **Decline day:** `r6 ≤ −1.0` ATR at the decision row.
- `f7` = log(price 7 decision rows later / price now) — the 7-day forward return from the 04:00
  close. `oppR_SHORT` = `_payoff` SHORT, market, 2 ATR / 3R / 168h, fee 0.171%.

## Test 1 — mechanism (slope), BTC and ETH separately

Population: decline days. Primary statistic: **partial Spearman correlation of `z` with `f7`,
rank-residualised on `r6` and `r1`** — so "bigger drops bounce differently" cannot masquerade as
the flow effect. CI: week-cluster bootstrap (resample weeks, 2,000 draws). Consistency: sign per
half-year with ≥ 20 decline days. Controls, reported: the same partial correlation on NON-decline
days (is it specific to the decline state?); the raw Spearman; the tail version (z ≥ 1.28 within
declines: mean `f7` and SHORT excess vs the rest of the declines).

Per coin: **PASS** = partial ρ ≤ −0.10 AND CI upper bound < 0 AND ≥ 70% of half-years negative.
**FAIL** = CI lower bound > −0.10 (the magnitude bar is unreachable). Else inconclusive.

## Test 2 — ETH replication of the parent's tail test

`exchange_flow_test.py`'s arms A and B run unchanged on ETH: H1 outflow → LONG 168h, H2 inflow →
SHORT 168h, excess vs the momentum-matched control, week-cluster CI, half-years (≥ 5 events),
shuffle band, mirrors, C2 lags. Same per-side rule as the parent note.

## Combined verdict (fixed)

- **SUPPORTED** = Test 1 PASSES on BTC and on ETH, AND ETH's H2 excess is positive with CI lower
  bound > 0. (The parent's arm A condition is dropped: it is unconditional and the hypothesis is
  conditional. The Test 1 PASS on both coins replaces it.)
- **NOT SUPPORTED** = Test 1 FAILS on ETH, or ETH's H2 excess CI upper bound < +0.02R.
- Otherwise **INCONCLUSIVE**.
A SUPPORTED result still ships nothing: it makes the flag a candidate for the forward paper log
and, after that, for a `kill` on the dip-buy playbook — never a SHORT entry (the SHORT itself
netted +0.08R on BTC).

## Predictions

1. BTC partial ρ: −0.08 to −0.15, CI excluding 0; magnitude bar met narrowly or missed by a hair.
2. ETH partial ρ: same sign, smaller, −0.04 to −0.10; CI likely across zero → inconclusive.
3. ETH H2 tail excess: positive, +0.10 to +0.30R, CI spanning zero at ~120 events.
4. Non-decline-day partial ρ ≈ 0 on both coins (the effect is specific to the decline state).
5. ETH H1 (outflow → LONG): at zero, like BTC.
6. **Modal overall verdict: INCONCLUSIVE with the sign replicating on ETH.** P(SUPPORTED) ≈ 0.35.

Script: `ml-training/exchange_flow_mechanism.py`.

---
