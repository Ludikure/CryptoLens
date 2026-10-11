# Pre-declared: inflow-marked declines don't bounce — the mechanism test, and ETH

**Status: RESULT IN — INCONCLUSIVE by the rule, closed as a lead (2026-10-10). Pre-declared at `947d84f`.
The slope is flat on both coins (BTC −0.054, ETH −0.023) and ETH does not replicate the BTC tail
(+0.07R, 6/13, inside the shuffle band).**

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

## RESULT — 2026-10-10: INCONCLUSIVE by the rule; in substance, the mechanism is flat and ETH does not replicate

Run: `ml-training/exchange_flow_mechanism.py` at `947d84f` + script. No amendments. Decision rows
2,371 per coin (2020-01-01 → 2026-06-29), nothing dropped.

### Test 1 — the slope, within 24h-decline days (r6 ≤ −1 ATR, ~22% of days)

| | n | partial ρ(z, f7 \| r6, r1) | week-cluster CI | raw ρ | half-years negative | non-decline control | verdict |
|---|---:|---:|---|---:|---:|---:|---|
| **BTC** | 515 | **−0.054** | [−0.148, +0.038] | −0.063 | 6/13 | −0.006 [−0.056, +0.041] | inconclusive |
| **ETH** | 532 | **−0.023** | [−0.120, +0.068] | −0.019 | 7/13 | −0.017 [−0.069, +0.039] | inconclusive |

Neither reaches the −0.10 bar; neither CI excludes zero; half-years split evenly. The slope is
not monotone in decline depth either (BTC at ≤ −0.5 / −1 / −1.5 / −2 ATR: −0.01 / −0.05 / −0.02 /
+0.00; ETH +0.00 / −0.02 / −0.06 / +0.03). **As a continuous relation — "more inflow, less
bounce" — there is nothing.** What the parent note saw lives only in the extreme tail: within
declines, z ≥ 1.28 is followed by f7 −0.57% vs +0.52% on BTC (n 50; SHORT excess +0.36R
[−0.08, +0.75]) and −2.41% vs +0.35% on ETH (n 46; +0.21R [−0.25, +0.70]). Same sign on both
coins, noise-sized on both.

### Test 2 — ETH replication of the parent's tail test

| ETH trade | n | net R | matched ctrl | take-all | excess | CI | half-years+ | shuffle |
|---|---:|---:|---:|---:|---:|---|---:|---|
| H1 outflow → LONG, 168h | 140 | −0.009 | +0.105 | +0.072 | **−0.114** | [−0.373, +0.139] | 4/13 | inside |
| **H2 inflow → SHORT, 168h** | 157 | −0.011 | −0.084 | −0.056 | **+0.073** | [−0.168, +0.328] | 6/13 | inside |
| mirror inflow → LONG | 158 | −0.063 | +0.094 | +0.072 | −0.157 | [−0.381, +0.102] | 4/13 | inside |
| mirror outflow → SHORT | 134 | −0.239 | −0.076 | −0.056 | −0.163 | [−0.415, +0.088] | 5/13 | inside |

BTC's +0.31R (8/11, outside the band) becomes **+0.07R on ETH (6/13, inside the band)**. The
return arm on ETH (2,573 days) has BOTH tails negative at 7d — outflow −1.22pp, inflow −0.94pp,
each with a CI across zero — which reads as "an extreme flow day is a stressed day", not as a
direction. The C2 lags on ETH do not decay (t−2 −1.06, t−1 −1.03, t −1.22, t+1 −1.14): the ETH
flow series is a slow state, not day-scale information.

### Verdict

**INCONCLUSIVE** by the pre-declared rule: NOT SUPPORTED needed ETH's slope CI to sit above −0.10
(its lower bound is −0.120) or ETH's H2 CI upper bound under +0.02R (it is +0.33). That is a
statement about power, not about the effect. **Reading the point estimates honestly: the
mechanism is flat on both coins, the one coin that showed a tail effect does not have its
replication, and the parent's +0.31R now looks like the upper tail of a noisy 121-event
estimate.** On [[flow-presample-h3-h4]]'s standard — H3 was kept alive because it had the
predicted sign in 3 of 3 disjoint periods — this does not qualify: ETH is the disjoint sample,
and it shows +0.07R at 6/13.

### Predictions, scored

1. BTC ρ −0.08 to −0.15, CI excluding 0 — **FAILED** (−0.054, CI across zero).
2. ETH ρ same sign, −0.04 to −0.10, CI across zero — sign and CI **HELD**, magnitude smaller.
3. ETH H2 excess +0.10 to +0.30R, CI across zero — CI held, magnitude **under** (+0.07).
4. Non-decline ρ ≈ 0 both coins — **HELD** (−0.006, −0.017).
5. ETH H1 at zero — **HELD** (−0.11, i.e. at or below zero).
6. Modal INCONCLUSIVE with the ETH sign replicating — **HELD**, but at a size that does not matter.

### What follows

**Closed as a lead.** The remaining levers — a second vendor's attribution, and a forward log of
the flash value — would be spent confirming an effect whose replication came back at zero. Not
recommended. Per-exchange and sub-daily flows (paid tiers) remain untested and are the only
version of this idea left with a mechanism that could be sharper than "stressed day": a
Binance-only inflow spike hours before a move is a different claim from a vendor-wide daily
aggregate. Nothing ships; no code change.

## Published numbers (checked 2026-10-10, after the tests above)

So the next session does not redo the search. Every open number agrees with the two tests here.

- **Chi, Chu & Hao, arXiv 2411.06327 (2025)** — hourly flows across 30 exchanges, 2017-12 → 2023-01.
  BTC net inflow → BTC return: insignificant at 1/2/3/6h; +0.095 (t 2.0) at 4h, the WRONG sign for
  the selling-pressure story; adjusted R² 0.000–0.002. USDT net inflow → BTC: $100M predicts +0.06%
  in the next hour (t 4.2), gone by hour 3, R² 0.002 — under a 0.14% round-trip taker fee. The
  authors say "in-sample and out-of-sample" but print no out-of-sample figure, and write that the
  USDT volatility results "are not consistent across sample periods".
- **Sanhueza, 2026 dissertation (Universidad Diego Portales), 141 Bitcoin predictors** — daily,
  2014-09 → 2025-04, Coin Metrics exchange deposits and withdrawals included by name. In-sample R²
  rounds to 0.00% at 1/7/14/28 days (p 0.05–0.68). Not among the 29 predictors with any
  out-of-sample gain nor the 4 that beat a random walk at every horizon (all trend indicators).
  The best predictors in the whole set reach R² ≈ 0.13% at 1 day and ≈ 0.8% at 28 days.
- **Hoang & Baur, J. Banking & Finance 144 (2022), "Loaded for bear"** — CryptoQuant reserves at 20
  exchanges, daily, 2016-01 → 2021-06. Reserve changes negatively related to same-day AND future
  returns, significant at all horizons, claimed to beat other predictors out of sample. Coefficients
  are paywalled; the effect is partly contemporaneous; the sample ends before 2022.
- Industry vendors (Glassnode, CryptoQuant) publish charts and narratives, not backtests.

**Standing conclusion:** daily vendor-aggregate exchange flows are closed in both directions.
Per-exchange, hourly flows are untested anywhere in print and sit behind paid tiers; a number there
would be a new question, not a re-run of this one.
