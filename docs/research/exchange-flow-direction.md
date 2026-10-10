# Pre-declared: do BTC exchange OUTFLOWS predict the next 1-2 weeks?

**Status: RESULT IN — INCONCLUSIVE both sides (2026-10-10). Pre-declaration committed at `b8edc84`
before any number was computed. H1 (outflows → LONG), the claim as proposed, is at zero in R; H2
(inflow-marked declines do not bounce) is a lead that fails the bar on its CI lower bound (−0.001).**

Related: [[flow-positioning-direction]] (spot taker flow, OI, funding — rejected),
[[flow-presample-h3-h4]], [[what-we-tried]] (lists on-chain flows as untested),
[[edge-direction-primitive]], [[rejected-hypotheses]].

## The claim

User, 2026-10-10: *"I think if we knew inflows and outflows of exchanges we could maybe predict
what btc will do."* The narrative: coins moving OFF exchanges are being withdrawn to hold
(bullish); coins moving ON are being positioned to sell (bearish). [[flow-positioning-direction]]
tested the venue-side of this (aggressive buy/sell, OI, funding) and rejected it; on-chain
exchange flows were never tested — `what-we-tried.md` names them as one of the few open
categories.

## Disclosure: an exploratory look preceded this note

On 2026-10-10, before this note, a scratchpad script looked at the whole 2017-10 → 2026-06 daily
series. It found: the bottom decile of net-flow days (biggest net OUTflow) was followed by
+2.2% over 7 days vs +0.4% for other days, 8/9 years positive, surviving day-of-week and 200D
splits; inflow days carried nothing; deciles were not monotone; the Spearman signal was zero in
2017-21 and −0.12 in 2022-26. **So there is no unseen history for this test** except the
2026-06-12 → 2026-09-19 tail (the local daily snapshot ended 2026-06-11). This note fixes the
definitions, the geometry, the controls and the verdict rule BEFORE the confirmatory run; it does
not create fresh data. The honest out-of-sample test is the forward paper log, as for H3.

## Data

- **Flows:** Coin Metrics community API v4 (free, no key), `FlowInExNtv`, `FlowOutExNtv`,
  `SplyExNtv` for `btc`, daily, 2017-01-01 → 2026-10-09, saved as
  `ml-training/exchange_flows_btc.csv` (downloaded 2026-10-10 ~02:00 UTC). Aggregate over the
  vendor's tagged exchange addresses. **Two limitations that cannot be tested historically and
  are recorded as such:** (1) a day's values publish ~01:45 UTC the next day (the `-status-time`
  field) and the latest day is `flash` (preliminary); (2) exchange-address attribution is revised
  retroactively, so the history is cleaner than the live number will be.
- **Daily price (return arm):** BTCUSDT 1d, box D1 snapshot `marketscope-worker/marketscope.db`,
  2017-08-17 → 2026-06-11 (Binance, 00:00 UTC bars).
- **Payoff arm:** `csv_exports_v14/BTCUSDT.csv` (4H rows, `price` = 4H close, `atrPercent`),
  2020-01 → 2026-06, on the hourly path `vision_backfill/klines_long/BTCUSDT.csv`.
- **Unseen tail:** 2026-06-12 → 2026-09-19 from `vision_backfill/box_ext_1h.csv` (hourly), with 4H
  close and ATR14 derived from the hourly bars (`CB.to_4h`, `LV.atr_series`). Reported, no verdict
  weight: ~9 events.

## Definitions (fixed; the exploratory ones, not re-tuned)

- `net_pct_t` = (FlowIn − FlowOut) / SplyEx × 100 for UTC day t (% of exchange-held supply).
- `z_t` = (net_pct_t − mean) / sd over the trailing 90 days ending at t (min 60). Causal.
- **EVENT (H1):** `z_t ≤ −1.2816` — the normal 10th percentile, a causal stand-in for the
  exploratory in-sample bottom decile. Expected ~10% of days; realised share reported.
- **MIRROR (H2):** `z_t ≥ +1.2816` (biggest INflow) → the bearish side of the narrative.
- Robustness arm (reported only): trailing-365-day percentile rank of `net_pct` ≤ 10%.

**Timing — the whole test depends on this.** Day t's flow is known at ~01:45 UTC on t+1. The
decision bar is the 4H bar 00:00–04:00 UTC of day t+1 (the `csv_exports_v14` row timestamped
t+1 00:00, whose `price` is the 04:00 close). Entry is at market in the hourly bar opening 04:00
UTC on t+1 (`_payoff` `anchor='bar_close'`, `entry_mode='market'`). The return arm uses
close(t+1) → close(t+1+h). Nothing uses the 00:00 close of day t+1 as an entry.

## Arms and statistics

**A. Return arm** (2017-10 → 2026-06, daily). Mean 7d and 14d forward log return, EVENT days vs
all other days. CI: circular block bootstrap of the daily series, 30-day blocks, 3,000 draws,
recomputing the difference per draw. Half-year consistency: sign of (EVENT − rest) at 7d per
half-year with ≥ 5 events.

**B. Payoff arm** (2020-01 → 2026-06) through `_payoff.simulate` 1.2.0, LONG, market entry,
**stop 2 ATR / target 6 ATR (3R) / hold 168h (7 days)**, `wait_h=0`, fee 0.171% round trip —
the battery's standard trade with the hold lengthened to the horizon the exploratory look
pointed at. Secondary: hold 72h. Primary statistic: **excess = oppR(EVENT) − ctrl**, where
`ctrl` is the momentum-matched control exactly as `cred_signals.py` builds it: the mean oppR of
the SAME simulation over every non-event decision row in the same (half-year, r1 bucket, r6
bucket) cell with ≥ 5 rows, `R1_EDGES`/`R6_EDGES` from `channel_breakout_test`. Decision rows
are restricted to the 00:00-UTC 4H row of each day (the same clock slot the events use), so the
control shares the time-of-day. CI: week-cluster bootstrap (one symbol, so the symbol cluster
is undefined). One-sided p as in `cred_signals.p_one_sided`; Holm across the two primary tests
(H1 LONG, H2 SHORT).

**C. Controls**
- **C1 shuffle:** the EVENT indicator circularly shifted by a random 60–400 days, 300 draws;
  95% band for arm A's 7d difference and arm B's excess. Observed must sit outside the band.
- **C2 lag / leak diagnostic:** the signal built from day t−1, t−2, t−3 (stale) and from day t+1
  (the future — impossible to trade). If the stale signals decay toward zero the flow carries
  information at the day scale; if the t+1 signal is far stronger than t, the flow is mostly
  contemporaneous with the move it is credited with.
- **C3 day-of-week:** arm A difference computed within each weekday and weighted (vault rule 8).
- **C4 regime:** arm A split above / below the 200D SMA (reported).

## Verdict rule (fixed before running)

Per side (H1 LONG on outflows, H2 SHORT on inflows), on arm B:
- **SUPPORTED** = excess ≥ +0.02R AND week-cluster CI lower bound > 0 AND half-years positive
  ≥ 70% (≥ 40 rows per period, `MIN_PERIOD_N`) AND Holm-adjusted p < 0.05 AND arm A's 7d
  difference CI excludes 0 AND C1 observed outside the shuffle band.
- **NOT SUPPORTED** = CI upper bound < +0.02R.
- Anything else = **INCONCLUSIVE** (a lead if arm A passes on its own).
A SUPPORTED result ships nothing by itself: it would add the flow z-score as a candidate
BTC-only feature or scanner filter for a forward paper-log period, per
[[forward-log-decision-2026-11]].

## Predictions (recorded before running)

1. Arm A 7d: +1.5 to +2.5pp, CI excluding zero (a re-measurement of the exploratory number
   under a nearly identical definition; it should reproduce). 14d same sign, larger.
2. Half-years positive: 11–13 of ~17 — on or just under the 70% bar.
3. Arm B excess at 168h: +0.03 to +0.10R, week-cluster CI spanning zero at ~230 events.
   **Modal prediction for the overall verdict: INCONCLUSIVE — a lead, not a finding.**
4. H2 (inflows → SHORT): within ±0.02R of zero; NOT SUPPORTED or INCONCLUSIVE at zero.
5. C2: stale signals decay but not to zero (flow is autocorrelated); the t+1 signal is NOT
   markedly stronger than t (exploratory contemporaneous Spearman was −0.02).
6. C1: arm A's observed difference sits outside the shuffle band; arm B's probably not.
7. Unseen tail: too few events to say anything; reported with its n.

Script: `ml-training/exchange_flow_test.py`.

---

## RESULT — 2026-10-10, both sides INCONCLUSIVE; the proposed side is at zero, the other side is a lead

Run: `ml-training/exchange_flow_test.py` at `b8edc84` + script. **One amendment, made before any
result was printed:** `MIN_PERIOD_N = 40` rows per half-year (the battery's bar, for 24 symbols) is
unreachable with ~18 events per half-year on one symbol; the per-period minimum is 5 events, as in
arm A. Nothing else changed.

### Arm A — daily returns, 2017-10 → 2026-06, 3,221 days

| | events | 7d diff | block-boot CI | 14d diff | CI | half-years+ | shuffle band |
|---|---:|---:|---|---:|---|---:|---|
| **H1** outflow z ≤ −1.28 | 228 (7.1%) | +1.01pp | [−0.58, +2.61] | +2.11pp | [+0.25, +4.18] | 12/17 | inside [−0.84, +1.42] |
| **H2** inflow z ≥ +1.28 | 210 (6.5%) | −0.45pp | [−1.89, +1.10] | −0.19pp | [−2.82, +2.63] | 7/16 | inside |
| robustness: 365d rank ≤ 10% | 305 (9.5%) | +1.57pp | [+0.09, +3.06] | +2.75pp | [+0.89, +4.74] | — | — |

H1 survives day-of-week matching unchanged (+1.01pp) and is positive above and below the 200D
(+0.44 / +1.24pp). **But the causal threshold selects 7% of days, not the exploratory decile, and
the 7d difference halves and loses its CI.** The 365-day-rank arm, which is closer to the
exploratory decile, keeps it — i.e. the number moves with the definition, which is fragility, not
robustness. C2 lag diagnostic (7d diff): t−3 +0.23 → t−2 +0.33 → t−1 +0.83 → **t +1.01** → t+1
(future, untradable) +1.18pp: the stale signals decay and the future flow is only slightly
stronger, so what is there is day-scale information, just not much of it.

### Arm B — `_payoff` 1.2.0, market entry at the 04:00 UTC bar after publication, 2 ATR / 3R, net of 0.171%, 2020-01 → 2026-06, 2,371 decision days

| trade | n | net R | matched ctrl | take-all | **excess** | week-cluster CI | p₁ | half-years+ | shuffle |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| **H1 outflow → LONG, 168h** | 170 | +0.038 | +0.047 | +0.057 | **−0.009** | [−0.260, +0.253] | 0.54 | 6/13 | inside |
| **H2 inflow → SHORT, 168h** | 121 | +0.083 | −0.227 | −0.114 | **+0.310** | [−0.001, +0.633] | 0.025 (seed-median 0.020, Holm 0.040) | 8/11 | **OUTSIDE** [−0.27, +0.26] |
| H1, 72h | 170 | +0.038 | +0.003 | +0.022 | +0.035 | [−0.145, +0.234] | 0.38 | 7/13 | inside |
| H2, 72h | 121 | +0.046 | −0.164 | −0.081 | +0.210 | [−0.026, +0.484] | 0.046 | 7/11 | OUTSIDE |
| mirror: inflow → LONG | 128 | −0.256 | +0.141 | +0.057 | −0.397 | [−0.623, −0.165] | — | **1/12** | OUTSIDE |
| mirror: outflow → SHORT | 171 | −0.310 | −0.184 | −0.114 | −0.125 | [−0.313, +0.079] | — | 4/13 | inside |

**H1 — the claim as proposed — is at zero.** A LONG the morning after a large-outflow day does
exactly what a LONG in the same momentum state does on any other day (−0.009R excess, 6/13
half-years, p 0.54). The arm A lead does not convert into R because the days it picks are
ordinary days with a slightly better week behind them.

**H2 — the side the exploratory look said carried nothing — is the lead.** Verdict by the rule is
INCONCLUSIVE: it fails SUPPORTED on the CI lower bound (−0.001) and on arm A, whose unconditional
7d difference is −0.45pp with a CI across zero. It passes the magnitude bar five times over, the
seed-median Holm p (0.040), 8/11 half-years, and sits outside the shuffle band; its mirror (buying
an inflow day) is the single worst cell in the test at 1/12 half-years.

### Post-hoc diagnostics on H2 (labelled; none of this moves the verdict)

- **Why arm A missed it.** Large-inflow days come AFTER a 24h decline (6-bar momentum median
  −0.41 ATR vs +0.07 for all days; the b6 bucket most against a SHORT holds 17% of events vs 8%
  of days). SHORTs in that state normally lose (ctrl −0.227R), because the drop usually bounces:
  the momentum-matched rows return **+1.47%** over the next 7 days; the inflow-marked days return
  **−0.05%** (return-based matched diff −1.52pp [−3.70, +0.66]). Unconditionally, "flat after a
  drop" looks like nothing — which is what the exploratory look reported.
- **Not a cell artifact.** The matched control is far from take-all (−0.227 vs −0.114), which the
  2026-09-18 rule says to treat as a defect until explained; the explanation is above (events are
  concentrated in bounce-prone cells; median backing cell has 25 rows). Without matching, excess
  is +0.20R vs take-all, +0.26R vs the half-year mean, +0.27R matched on b6 only.
- **Threshold sweep** (post-hoc): z ≥ 0.8 / 1.0 / 1.28 / 1.5 / 2.0 → excess +0.27 / +0.21 / +0.31 /
  +0.47 / +0.31R, half-years 8/13, 10/13, 8/11, 8/10, 3/4. Same sign everywhere; the CI excludes
  zero only at 0.8 and 1.5. The net R of the SHORT itself is +0.03 to +0.21R — small; the excess
  is mostly that it avoids the loss a SHORT normally takes there.
- **Unseen tail** 2026-06-12 → 2026-09-11 (derived 4H ATR agrees with v14 at median ratio 1.006):
  10 H1 events, event LONG +0.31R vs rest −0.27R, 4/10 wins; return arm −0.56pp. No information
  either way at n = 10.

### Predictions, scored

1. Arm A 7d +1.5–2.5pp with CI excluding zero — **FAILED** (+1.01pp, CI spans zero).
2. Half-years 11–13 of 17 — **HELD** (12/17).
3. Arm B H1 excess +0.03–0.10R, CI spanning zero; verdict INCONCLUSIVE — **sign FAILED**
   (−0.009R), CI and verdict held.
4. H2 within ±0.02R — **FAILED, in the interesting direction** (+0.31R).
5. Lags decay, t+1 not markedly stronger — **HELD**.
6. Arm A outside the shuffle band — **FAILED** (inside); arm B H1 inside — held.
7. Tail uninformative — **HELD**.

### What follows

Nothing ships. The user's hypothesis — outflows forecast a rise — is not supported at the trade
level and only weakly at the return level. The real lead is the opposite side and conditional:
**a 24h decline that comes with heavy exchange inflow does not bounce the way a decline usually
does.** That is a filter on LONGs after a dip (or a kill on the bounce playbook), not a SHORT
entry: the SHORT itself nets +0.08R. It is the kind of thing that fits the forward paper log — a
BTC-only flag, logged at 02:00 UTC from the vendor's flash value, graded at 7 days, with the
attribution-revision caveat tested for the first time by being live. ~70 events a year at
z ≥ 0.8; ~20 at z ≥ 1.28. It stays a lead until a pre-declared, forward test says otherwise.

**Follow-up, same day → [[exchange-flow-mechanism]]:** the slope across all decline days is flat
on both coins and ETH's replication of the tail test comes back at +0.07R (6/13, inside the shuffle
band). Closed as a lead; the forward log is not recommended.
