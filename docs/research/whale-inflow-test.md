# Pre-declared: large BTC inflows into offshore exchanges → BTC over the next 4h / 24h / 72h

**Status: DONE 2026-12-07. Pre-declared and committed at `7915d39`; no amendments. Result:
INCONCLUSIVE; the holdout was not opened. The pooled development excess (24h −0.88% [−1.31, −0.46])
comes from 2020–22 only; 2023–25 runs the other way (+0.35%), the SHORT's net median is negative, and
a post-hoc same-week control shrinks the 2020–22 effect to −0.1/−0.2% with every CI across zero.
Large inflows mark bad WEEKS; the inflow hour is not a better short than any other hour that week.**

Related: [[whale-exchange-flows-feasibility]] (step 1, how the series was built),
[[exchange-flow-direction]] and [[exchange-flow-mechanism]] (the daily vendor-aggregate tests),
[[edge-methodology]], [[rejected-hypotheses]].

User, 2026-11-29 → 12-07: *"I think we should explore if we can figure from blockchain if certain
whales moved a lot of BTC to or away from exchanges."* Then, after the feasibility study, *"Yes"* to
writing the narrow inflow test in advance.

## What was seen before this note (disclosed)

- **The daily aggregate version was already tested** on Coin Metrics' exchange flows, 2017–2026: big
  inflow days followed 24h declines that then failed to bounce (SHORT excess +0.31R at 7 days, BTC);
  that lead was flat as a slope and did not replicate on ETH, and was closed. It overlaps these years
  and points the same way as the hypothesis below. This test's events are new (sub-daily, per
  exchange, our own labels), its price outcomes are not unseen.
- **The feasibility study read no prices.** Counts, sizes and recognition delays only.
- Counts by unit and threshold, and the placebo power below, were computed before any event outcome.

## The question

When at least 1,000 BTC arrives at an offshore exchange within one hour, from senders that are not
exchanges moving coins around, does BTC do worse over the next 4h / 24h / 72h than it does after hours
with the same recent momentum — badly enough to short?

## Events (built by `whale_inflow_test.py events` from the feasibility data)

- Point-in-time inflows of ≥ 100 BTC per transaction into labelled exchange wallets (`events_pit`), using only
  labels known at the time.
- **Recognised in time:** kept only if the deposit was recognisable within 24h of its block (`known_time −
  block_time ≤ 24h`). A deposit identified months later is not an event.
- **Not a hop:** dropped if any sending address was paid by any labelled exchange in the previous 7 days.
- **Exchanges:** Binance, OKX, Bybit, Bitfinex, HTX, Gemini, Deribit, Crypto.com, Bitstamp (the
  "major nine"). Kraken is reported separately (its point-in-time labels start in 2023).
- **Unit (primary):** summed per (exchange, hour of recognition); an event is an exchange-hour with
  **≥ 1,000 BTC**. Exchange-hours in the same hour merge into one event hour. Fully point-in-time.
- **Entry:** the BTC/USDT spot close of the hour AFTER the recognition hour (1–2h after recognition;
  absorbs block-timestamp skew). Binance spot hourly bars, 0 gaps 2019-12 → 2026-12-06.

| primary unit (major nine, ≥ 1,000 BTC) | event hours | weeks |
|---|---:|---:|
| development 2020-01-01 → 2025-12-28 | 1,644 | 270 |
| of which 2020–22 | 1,367 | 153 |
| of which 2023–25 | 277 | 117 |
| holdout 2025-12-29 → 2026-12-05 | 102 | 36 |

## Statistics

For each event hour and horizon h ∈ {4, 24, 72}:

- **Forward return** fwd_h = log close(entry + h) − log close(entry), in %.
- **Control:** the mean fwd_h of every hour in the same half-year × past-24h-return quintile ×
  past-4h-return tercile (quantiles within the half-year). The control pool excludes the 72h AFTER
  each event, never the hours before one (standing rule). Sanity check: the pool's mean must sit near
  the mean of all hours.
- **Excess** ex_h = fwd_h − control. Claimed direction: negative.
- 95% CI of the mean excess from a **week-cluster bootstrap** (5,000 draws). Also reported: median
  excess, P(down) vs the control's P(down), and the **SHORT's net return** −fwd_h − 0.171% (mean and median).

## Verdict (primary: 24h)

- **SUPPORTED** (development) requires all of:
  - mean 24h excess ≤ −0.20% with CI upper bound < 0;
  - median 24h excess < 0;
  - SHORT net mean > 0 AND median > 0 (the net-after-fees bar applies on development, standing rule);
  - 24h excess < 0 in both halves (2020–22, 2023–25);
  - 4h and 72h excess < 0.
- **NOT SUPPORTED:** CI lower bound of the 24h excess > −0.20%. That rules out an effect of the bar's
  size in the claimed direction, including any effect that runs the other way.
- **INCONCLUSIVE:** anything else.
- **Holdout** (2025-12-29 → 2026-12-05), opened once and only if development is SUPPORTED:
  24h excess < 0 AND SHORT net mean > 0 confirms. Otherwise the final verdict is INCONCLUSIVE.

**Reported, not in the verdict:**
- the ≥ 5,000 BTC arm (186 hours / 79 weeks);
- the sender-cluster unit: (sender cluster × exchange × hour) ≥ 1,000 BTC. Its sender clusters use
  full-history co-spending, so the grouping carries some look-ahead;
- Kraken alone (159 hours, 2023–25);
- 24h excess by year.

## Power (placebo, computed before any event outcome was read)

The real event hours were shifted by ±1, ±2 and ±3 years, with one offset for all events, so the
weekly clustering is kept and the outcomes say nothing about inflows. **24h excess CI half-width:
median 0.30%** (0.23–0.47%), MDE at 80% ≈ 0.43%. So:

- SUPPORTED needs a mean 24h excess of about −0.30% or more negative (and a short that beats BTC's drift plus fees);
- NOT SUPPORTED needs the excess to be about +0.10% or higher;
- anything between is INCONCLUSIVE, the most likely outcome. That would mean the data cannot settle it,
  not that inflows carry no effect.

## Limits stated in advance

- **Offshore exchanges only.** Coinbase publishes no addresses, so Coinbase and all spot-ETF custody
  flows are invisible. Our labels see 33% of Coin Metrics' inflow volume overall, 57% in 2022, 19% in 2026.
- 2020–22 dominates the development events (83%); the 2023–25 half is the replication.
- About 12% of HTX deposit labels are a payment processor (CoinPayments), not HTX.

## Predictions (mine, before running)

1. INCONCLUSIVE.
2. The 24h excess is negative but small, between −0.05% and −0.25%.
3. The SHORT's net mean is negative on development (BTC's 2020–21 drift plus the fee outweigh any effect).
4. The ≥ 5,000 BTC arm is more negative than the ≥ 1,000 arm.
5. 2020–22 shows a larger effect than 2023–25 (coverage was better then).

`ml-training/whale_inflow_test.py` (`events` / `power` / `dev` / `holdout`).

## Results

### Development, 2020-01-01 → 2025-12-28 (primary: major nine, exchange-hours ≥ 1,000 BTC)

1,644 event hours, 270 weeks. Control pool mean fwd24 +0.110% vs all hours +0.114% (sanity passes);
the events' matched cells average +0.559% (events sit in strong half-years, 2020–21).

| h | mean excess | 95% CI | median excess | P(down) vs control | SHORT net mean / median |
|---|---:|---|---:|---|---|
| 4h | −0.147% | [−0.284, −0.016] | −0.060% | 0.515 vs 0.469 | −0.068% / −0.138% |
| **24h** | **−0.878%** | **[−1.305, −0.455]** | −0.463% | 0.492 vs 0.435 | +0.148% / **−0.204%** |
| 72h | −1.489% | [−2.515, −0.458] | −0.638% | 0.501 vs 0.410 | +0.234% / −0.162% |

| criterion | needed | got |
|---|---|---|
| 24h excess ≤ −0.20%, CI upper < 0 | yes | −0.878, −0.455 ✔ |
| median 24h excess < 0 | yes | −0.463 ✔ |
| SHORT net mean AND median > 0 | yes | +0.148 / **−0.204 ✘** |
| 24h excess < 0 in both halves | yes | 2020–22 −1.126 ✔, **2023–25 +0.346 ✘** |
| 4h and 72h excess < 0 | yes | ✔ |

**Development verdict: INCONCLUSIVE** (not NOT SUPPORTED: the CI lower bound is far below −0.20%).
Holdout not opened, as the rule states.

By year (24h excess): 2020 −0.56%, 2021 −1.53%, 2022 −1.15%, **2023 +0.65%, 2024 +0.14%, 2025 +0.08%**.

| half | hours / weeks | 4h | 24h | 72h |
|---|---|---:|---:|---:|
| 2020–22 | 1,367 / 153 | −0.184% | −1.126% [−1.627, −0.633] | −2.004% |
| 2023–25 | 277 / 117 | +0.033% | +0.346% [−0.050, +0.746] | +1.055% [+0.307, +1.881] |

In the 2020–22 half the control pool's mean is +0.424% against +0.076% for all hours. Events are so
dense there (1,367 hours in 153 weeks) that excluding 72h after each removes much of the sample, and
what it removes had low returns. Per the standing rule, a control that far from take-all is a warning;
the post-hoc check below is what it called for.

**Secondary (reported, not judged):**
- ≥ 5,000 BTC: 186 hours / 79 weeks, 24h −0.996% [−1.722, −0.204], P(down) 0.597 vs 0.484, SHORT net
  +0.79% mean / +0.46% median — but 171 of the 186 hours are 2020–22.
- Sender-cluster unit: 1,415 hours, 24h −0.852% [−1.309, −0.418], the same as the primary.
- Kraken alone (2023–25 only): 24h +0.385% [−0.094, +0.916], the same sign as the major nine in 2023–25.

### Post-hoc diagnostic (after the verdict; development only; not part of the rule)

The half-year × momentum control cannot absorb inflows bunching inside crash weeks. Compare each event
hour with the other hours of the SAME calendar week instead. This control also absorbs any slow effect the
inflow itself has on its week, so it is conservative.

| control | 4h | 24h | 72h |
|---|---:|---:|---:|
| same week | −0.073% [−0.206, +0.050] | −0.112% [−0.511, +0.239], median +0.023% | +0.070% |
| same week × past-24h tercile | −0.099% [−0.237, +0.033] | −0.202% [−0.634, +0.199], median −0.032% | −0.166% |
| … 2020–22 only, same week × tercile | −0.115% | −0.210% [−0.701, +0.239] | −0.180% |

Within its week, an inflow hour is followed by ordinary returns. The −0.9% came from WHICH weeks
whales deposited in (the 2021 and 2022 sell-offs), not from the hour they did it.

### Predictions

1. INCONCLUSIVE — held.
2. 24h excess between −0.05% and −0.25% — failed (−0.88%; within-week it is −0.11 to −0.20%).
3. SHORT net mean negative — failed on the mean (+0.15%), held on the median (−0.20%).
4. ≥ 5,000 more negative than ≥ 1,000 — held at 4h and 24h, not at 72h.
5. 2020–22 larger than 2023–25 — held, and the sign flipped.

### Reading

Watching large offshore deposits does not time BTC. In 2020–22 they arrived during sell-offs that
kept going for days, so they read as bearish against a coarse control; within the week they arrived
in, they carry nothing, and since 2023 they have been followed by slightly BETTER returns. Coverage
has fallen from 57% to 19% of vendor inflow volume while Coinbase and the ETFs took over the flow, so
the instrument is also going blind. Closed as a lead. Untested and not recommended: outflows (the
change trap), Coinbase (no public addresses).
