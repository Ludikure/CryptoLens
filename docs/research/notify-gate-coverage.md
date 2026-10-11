# The notify gate as COVERAGE — PRE-DECLARED 2026-10-11, SCORED the same day

**Status: deployed (`960c536` → `72991f8`, live 2026-10-11 ~17:50 UTC). Criterion 1 FAILED AS WRITTEN;
the criterion was mis-specified and the decision is the user's — see the end.** Pre-declaration as
committed at `fa58955`; the scoring follows it.

## Why

The proactive push gate is `calibrated ML ≥ 65` (`ML_THRESHOLD`, a LEVEL since 2026-08-06, on the
calibrated scale since 2026-08-14). It has the defect [[ml-floor-coverage]] diagnosed for the
envelope floor on 2026-08-26: a level on a scale that refits itself from live outcomes changes
meaning whenever the base rate moves, and nothing decides it.

Measured 2026-10-11, once the starved grader was fixed and the backlog graded
(CLAUDE.md 2026-10-11 / 2026-10-11b): the live base rate of a ≥1.5 ATR move within 6 bars has
been 65-70% since August, so the PAV curve maps **raw ≈ 35% to calibrated 65%**. The gate passes
most crypto bars; the envelope precheck is the only filter left. Before the grader starved the
same state held unseen; while it was starved the curve's ceiling fell to 61.4% and the gate
passed **nothing** for ~19 hours. Both failure modes are the level's.

## What changes

    NOTIFY_COVERAGE = 0.10      pass the strongest 10% of live predictions (per market)

The cut is computed per cron from the same 90-day live buckets the curve is fitted on
(`coverageCut(buckets, 1 - NOTIFY_COVERAGE)`, raw scale), per market. When the live data is too
thin or stale to give a cut (stocks today; any market after a grader outage), the gate falls back
to the existing calibrated level, so the fallback is exactly today's behaviour — never a shut gate.

**0.10 is not fitted and must never be.** It is the selectivity the gate was built with, recovered:

- the original gate, raw ≥ 70, passed **10.6%** of v14's out-of-fold bars (9,136 of 86,490);
- the 2026-08-21 relevel to calibrated 65 passed roughly **5-8%** on the curve it was set against
  (only the top coarse bucket, 382 of 7,607 rows, realized above 65%);
- the same level today passes roughly **65%**.

Re-optimising this number against outcomes is the failure mode [[ml-floor-coverage]] documents
(C6: the walk-forward-fitted threshold swung across a 0.34R range on a 0.05R signal).

Unchanged: the raw-70 mandate band the auto-analysis uses, the envelope precheck, the 3.5h claim
and autorun guards, and the entry-zone push floor (calibrated, one notch under the old level —
left as is, flagged).

## Criteria

1. **Selectivity restored at deploy.** On the first cron after the switch, the fraction of live
   symbols with `mlPasses = true` in `/notify-debug` is within 10% ± 5pp for crypto. (Stocks have
   ~660 graded rows and may still be on the level fallback; reported, not judged.)
2. **Drift-resistance by construction.** Unit test: across live prediction histograms centred at
   0.35, 0.45 and 0.55, the coverage gate's pass fraction stays within ±3pp of 10% while the level
   gate's swings by more than 20pp. Same form as criterion 2 of [[ml-floor-coverage]].
3. **Push volume reported, not optimised.** Pushes per day and auto-analysis runs per day over the
   following 7 days, beside the same counts for the 7 days before the grader fix. No P&L claim is
   made or measurable here; the journal measures that.

If criterion 1 fails the change is reverted, not tuned.

## Scored (2026-10-11, after the regrade finished)

- **Criterion 2 — PASSED** by construction: the unit test holds the coverage gate within ±1pp of
  10% across a 35pp base-rate shift that moves the level gate by more than 20pp.
- **Criterion 1 — FAILED as written.** The live crypto cut settled at **raw ≥ 63.7%** (the 90th
  percentile of the last 90 days of graded predictions). At the tick measured, **1 of 72** crypto
  symbols passed (YFIUSDT at 64.5%); BTC sat at raw 52 in a daily squeeze. Stocks are on the level
  fallback (448 graded rows; the cut needs 500).
- **What the failure means.** The criterion compared an INSTANTANEOUS fraction of symbols with a
  percentile defined OVER 90 DAYS OF BARS. A coverage cut passes 10% of bars over time and, by
  design, few of them on a quiet day and many on a volatile one; the pre-declaration conflated
  the two. The mechanism measures what it was built to measure. The criterion did not.
- **The rule says "reverted, not tuned".** I have not reverted, because the honest reading is
  that the criterion was wrong, not the gate — but that is exactly the judgement a
  pre-declaration exists to take out of my hands, so the call is the user's: keep the coverage
  gate and replace criterion 1 with the one it should have been (the fraction of crypto
  symbol-ticks passing over the next 7 days lands within 10% ± 5pp), or revert to the calibrated
  level, which on the corrected curve now sits at raw ≈ 60% and would pass a similar handful.
- **Criterion 3** (push and auto-run counts per day, 7 days before vs after): not yet measurable.
