# Pre-declared: do BTC exchange OUTFLOWS predict the next 1-2 weeks?

**Status: PRE-DECLARED 2026-10-10 — no number in this note was computed after the commit that
added it. Results are appended below the line.**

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
