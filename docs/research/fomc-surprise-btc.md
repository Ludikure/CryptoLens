# Pre-declared: do Fed rate SURPRISES move BTC — how much, and which way?

**Status: RESULT IN — SUPPORTED (2026-09-19). Pre-declaration committed at `35ac4f9` before any
number was computed.**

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

## RESULT (2026-09-19) — SUPPORTED on every question. Fed surprises move BTC, and hawkish means down.

`python3 fomc_surprise_test.py`, as pre-declared. One harness fix before any number existed: the
event timestamps were converted with `astype('int64') // 1e9`, which assumes nanoseconds — pandas
held them in milliseconds, so every window missed and the script crashed with no rows. Now
`.timestamp()`. 53 scheduled meetings, 2020-01 → 2026-09-16; 6 unscheduled reported separately.

**Positive control PASSED:** the S&P 500's window return on the surprise, slope −15.8 %/pp,
**r −0.73**, p 0.0001. The event set and the surprise measure are right for this period.

| BTC | W2 (primary) | W4 | W24 |
|---|---|---|---|
| Q1 range vs a normal day, same hours | **2.77×** [2.45, 3.15] (median 2.89×) | 2.55× | 1.46× |
| Q1b bigger surprise → bigger range | **r +0.44, p < 0.001** | r +0.40, p 0.004 | r +0.28, p 0.048 |
| Q2 hawkish → down (zret on surprise) | **r −0.41, p 0.002** | **r −0.52, p < 0.001** | r −0.33, p 0.015 |

**ETH replicates, slightly stronger** on direction: W2 2.43×, |ME| r +0.59, direction r −0.52
(W4 −0.56), all p < 0.01.

Surprises bigger than 2bp, descriptive: **hawkish (n 18) BTC −1.34% in 2h, −2.43% in 24h;
dovish (n 12) +0.70% / +1.29%**. The ten largest:

| meeting | surprise | S&P | BTC 2h | BTC 2h range | BTC 24h |
|---|---:|---:|---:|---:|---:|
| 2026-06-17 | +0.103 | −1.01% | −2.73% | 4.1× | −5.29% |
| **2026-09-16** | +0.092 | −1.11% | **+0.41%** | 3.3× | **+1.18%** |
| 2023-12-13 | −0.086 | +0.95% | +1.73% | 2.2× | +1.70% |
| 2022-05-04 | −0.082 | +2.29% | +2.26% | 2.8× | −5.59% |
| 2024-12-18 | +0.073 | −2.03% | −3.76% | 5.2× | −5.62% |
| 2022-06-15 | −0.072 | +1.32% | +2.43% | 8.6× | −0.25% |
| 2022-01-26 | +0.070 | −1.88% | −2.53% | 3.9× | −4.64% |
| 2025-10-29 | +0.070 | −0.40% | −1.09% | 2.9× | −3.91% |
| 2026-07-29 | −0.063 | −0.13% | −1.06% | 3.9× | +0.93% |
| 2023-06-14 | +0.053 | −0.09% | −0.61% | 2.0× | −3.39% |

This week's meeting is the clearest exception in the top ten: the 3rd-largest hawkish surprise
since 2020, and BTC went UP.

### Predictions scored

1. W2 range 1.5-2.5× — **held in sign, too small**: 2.77×.
2. |surprise| → range, positive but not significant — **failed**: r +0.44, p < 0.001.
3. Direction negative but INCONCLUSIVE at this n — **failed**: r −0.41, p 0.002. The effect is
   strong enough to show at n = 53, which I did not expect.
4. Positive control passes — **held**.
5. W24 weaker than W2 — **held** on range and Q1b; on direction W4 is the strongest.

### POST-HOC, exploratory — is anything left to trade after the announcement?

The surprise is CONTEMPORANEOUS: it is measured over the same 100 minutes as the move, so nobody
knows it beforehand. Returns measured FROM the end of the 2h window:

| from T+2h | BTC on surprise | ETH on surprise | BTC on its own first-2h move |
|---|---|---|---|
| → T+4h | r −0.28, p 0.041 | r −0.36, p 0.008 | r −0.06 |
| → T+24h | r −0.18, p 0.22 (hawkish −1.22%, dovish +0.61%) | r −0.21, p 0.13 | r +0.07 |
| → T+72h | r +0.09 | r +0.04 | r +0.12 |

Some continuation for two more hours, nothing reliable after, and six post-hoc tests, so the
2h→4h p-values are not a finding. BTC's own first-2h move predicts nothing afterwards.

### What this means

- **The largest single mechanism this project has measured for BTC direction** — but it is not a
  forecast. The direction is set by a surprise that does not exist until the statement is out,
  and the move is mostly done within ~4 hours.
- **Holding through an FOMC announcement is a ~2.8× volatility coin flip.** That is the first
  measured support for the envelope's `macro_IMMINENT` guard (and the cron's precheck), which had
  been kept on principle as "untestable". FOMC only — CPI and payrolls remain unmeasured.
- A stop sized for a normal afternoon sits inside the FOMC 2h range almost three times over.

**Shipped 2026-09-19 (`23b3674`):** the macro guard stays IMMINENT for 4h after an FOMC
announcement. Found while shipping it (`f7b4286`): the calendar feed was rate-limited and returned
nothing, so the guard had been silently off whenever the limit held. Scope: surviving large caps,
53 meetings, one regime of Fed policy (2020-2026).
