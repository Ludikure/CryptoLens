# Pre-declared: do Fed rate SURPRISES move BTC — how much, and which way?

**Status: PRE-DECLARATION. Written and committed before any number in the RESULT section was
computed.**

Related: [[news-catalyst-test]], [[edge-direction-primitive]], [[rejected-hypotheses]].

## Why this is not a repeat of [[news-catalyst-test]]

That test timestamped every Fed release at 23:59:59 UTC of its date — deliberately discarding
the same-day reaction ("the largest part of the move") — and mixed rate decisions with minutes
and technical notices. It measured the DAY AFTER Fed news. The user's question
(2026-09-19: *"How about interest rate changes? I would think that this would have a high
impact"*) is about the announcement itself, and specifically about SURPRISES: expected changes
are priced in before the meeting.

## Data

- **Surprises:** SF Fed U.S. Monetary Policy Event-Study Database (Acosta, Ajello, Bauer, Loria,
  Miranda-Agrippino 2025; last update 2026-09-17), `mps.csv` — the first principal component of
  money-market-futures moves, normalised to move the 1-year Treasury yield one-for-one, in
  percentage points. **ME** = the monetary-event window (10 min before the statement → 60 min
  after the press conference starts). Positive = HAWKISH. Saved with the event timestamps
  (Eastern Time) and the S&P 500 / DXY window returns as `ml-training/fomc_usmpd_events.csv`.
- **Price:** BTCUSDT 1h Binance (`vision_backfill/klines_long`, to 2026-07-31), extended to
  2026-09-19 from the box's own 1h archive (`vision_backfill/box_ext_1h.csv`; on the 744
  overlapping hours the two agree to ≤ 0.15%). ETHUSDT the same way, as a replication.
- **Events:** every FOMC monetary event 2020-01-01 → 2026-09-16. **Headline = scheduled meetings
  only** (the March-2020 emergency actions landed inside a crash and are reported separately).

## Measures (per event)

Anchor: the hourly bar containing the statement time (converted ET → UTC with DST). Windows run
from that bar's OPEN:

- **W2 — PRIMARY** (statement + most of the press conference), W4, W24 secondary.
- `range_W` = (highest high − lowest low) / open; `ret_W` = close / open − 1.
- **Baseline:** the same W window, starting at the same UTC hour, on each of the prior 28
  calendar days, excluding any day with an FOMC statement or minutes release.
  `rangeRatio` = range_W / median(baseline ranges); `zret` = ret_W / sd(baseline returns). This
  controls time of day (14:00 ET is the US afternoon) and the prevailing volatility regime.

## Questions and verdict rules (scheduled meetings, BTC, W2)

**Q1 — do Fed days move BTC more?** SUPPORTED if the mean of log(rangeRatio) is > 0 with a 95%
bootstrap CI (over events) excluding 0. Meetings are ~6 weeks apart, so events are independent.

**Q1b — do bigger surprises move it more?** SUPPORTED if the OLS slope of log(rangeRatio) on
|ME| is positive with a two-sided permutation p < 0.05 (10,000 shuffles of ME across events).

**Q2 — does a hawkish surprise push BTC down?** SUPPORTED if the slope of zret on ME is NEGATIVE
with permutation p < 0.05. p ≥ 0.05 is **INCONCLUSIVE**, never "no effect" — see power.

**Positive control, decided before running:** the S&P 500's own window return (from the database)
regressed on ME must be negative with p < 0.05 on the same events. Stocks falling on hawkish
surprises is the textbook result; if it does not appear, the event set or the surprise measure is
wrong for this period and nothing about BTC is read.

## Power, stated before running

~57 scheduled meetings. A two-sided correlation test at α = 0.05 detects |r| ≥ 0.26; 80% power
needs |r| ≈ 0.36. **Only a strong direction effect can be found**; a modest one will read
INCONCLUSIVE. Q1 (a volatility jump) needs no such luck if the effect is the size usually
reported for FOMC afternoons.

## Predictions, recorded before running

1. Q1 SUPPORTED: the W2 range on Fed days is 1.5-2.5× a normal afternoon.
2. Q1b positive slope, but not significant — most meetings are near-zero surprises.
3. Q2 negative slope (hawkish → BTC down) but INCONCLUSIVE at this n.
4. The positive control passes (S&P negative, p < 0.05).
5. W24 carries less than W2 on both questions — the reaction is fast.

## RESULT

*(not yet run)*
