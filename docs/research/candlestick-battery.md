# Pre-declared: Nison's candlestick set, raw and in context (G5)

**Status: DONE 2026-10-18. Pre-declared at `3f63067`; two labelled amendments (a one-hour look-ahead in the daily
bars, caught by its fingerprint and fixed; the judging threshold made explicit). Result: 111,314 pattern events,
91 cells judged, **90 INCONCLUSIVE, 1 NOT SUPPORTED, 0 SUPPORTED**. Event-weighted P(correct) 50.06%; every cell
with ≥ 1,000 events sits between 47% and 54% and within ±0.09R of its matched control; Holm minimum 0.27; White's
Reality Check across the battery p = 0.068. Nison's own context rule changes nothing (raw 50.3% vs in-context
50.1%). Two cells have a clear excess R and small n (three white soldiers on 4H +0.44R; long-legged doji after a
down leg, daily, +0.44R) — leads under the bar.**

Related: [[ta-canon-coverage]] (G5), [[cryptocred-battery]] (S11: engulfing / hammer / star after a 3-ATR
move, 0), [[conditional-direction-search]] (S30: four up bars → down 54%), [[edge-methodology]].

## Definitions

- **Data:** 4H bars (00:00 UTC grid, `CB.to_4h`) and daily bars from the hourly series, 24 symbols,
  2020-01 → 2025-12-28 development; holdout 2025-12-29 → 2026-07-31 opened once for a SUPPORTED cell.
- **Patterns (TA-Lib-style mechanical definitions; body = |c−o|, avg body = trailing 10-bar mean, long body
  ≥ 1.5 × avg, small body ≤ 0.5 × avg, doji body ≤ 0.1 × range, shadows measured against the body):**
  hammer / hanging man (lower shadow ≥ 2 × body, upper ≤ 0.3 × body; bullish after a down leg, bearish
  after an up leg), inverted hammer / shooting star (mirror), bullish / bearish engulfing, piercing / dark
  cloud (close past the prior midpoint), morning / evening star (long body, small body gapping or
  stepping away, long body back past the midpoint), harami and harami cross, tweezers bottom / top (two
  lows / highs within 0.1 ATR after a leg), belt-hold (long body opening at its extreme), counterattack
  (equal closes), three white soldiers / three black crows (three long bodies stepping), rising / falling
  three methods (long body, three small inside bodies, long body beyond), separating lines, doji,
  long-legged doji, gravestone, dragonfly, tri-star. **22 patterns, each with its canonical side.**
- **Arms:** **raw** (every occurrence) and **in context** per Nison's own rule — a reversal pattern only
  after a leg of ≥ 2 ATR against it over the prior 10 bars, a continuation pattern only after a leg of
  ≥ 2 ATR with it.
- **Outcomes:** direction P(correct) at 6 and 18 bars on 4H (24h / 72h) and 1 and 3 bars daily, vs the
  symbol × half-year base rate of the claimed direction; and the trade through `_payoff` at the pattern
  bar's close (market entry, 2 ATR stop, 6 ATR target, 72h) vs the momentum-matched control
  (`CB` cells), both sides as the pattern dictates. Week-cluster CIs; Holm across all cells; **Aronson's
  universe-wide correction**: a White's Reality Check on the per-cell excess R across the whole battery.
- **Verdict per cell:** SUPPORTED if P(correct) CI lower bound > 0.55 at the 72h / 3-bar horizon AND the
  trade's excess R over the matched control has CI lower bound > 0. NOT SUPPORTED if P(correct) upper
  bound < 0.55 AND excess R upper bound < +0.02R. INCONCLUSIVE otherwise.
- **Power:** common patterns (engulfing, doji, hammer) occur in thousands of bars; rare ones (tri-star,
  three methods) in dozens — those are reported, not judged.

## Predictions, recorded before running

1. Every cell within 3pp of its base rate; no Holm p < 0.05; WRC p > 0.5.
2. The in-context arm is no better than raw — Nison's own rule adds nothing measurable.
3. Three soldiers / three crows lean REVERSAL (−2 to −4pp), the S30 streak result again.
4. Trade excess R within ±0.03R everywhere; zero SUPPORTED.

## Amendments

- **A1 (2026-10-18, a look-ahead caught and fixed):** run 1 grouped hourly bars into days as 01:00 → 01:00 UTC and
  mapped each daily pattern to the 4H bar closing at midnight, so one hour of the pattern's own confirmation lay
  AFTER the trade's entry. **The fingerprint: every daily cell, bullish or bearish, read +0.5 to +1.6R against its
  control** (bearish belt-hold +1.38R, bullish belt-hold +1.55R). Fixed to midnight days; run 2 is the result; the
  daily side means are now −0.02R / +0.02R. Same defect class as [[edge-leak-daily-candle]]; recorded there.
- **A2:** a cell is judged only with ≥ 50 events in ≥ 30 weeks (run 1 used ≥ 30 events and produced a Holm p of
  exactly 0 from 18 weekly clusters); the bootstrap p is floored at its resolution (1/5,000).

## Results (2026-10-18)

111,314 events on 24 symbols (95,919 on 4H, 15,395 daily), 2020 → 2025-12. 91 cells judged (52 on 4H, 39 daily);
30 more reported with too few events (morning / evening stars and the three-methods patterns are rare on a
gapless tape).

| | value |
|---|---|
| event-weighted P(correct) at the long horizon (72h / 3d) | **0.5006** |
| cells within ±3pp of their base rate | 63 of 91 |
| cells with ≥ 1,000 events: P(correct) range | 0.471 – 0.535 |
| cells with ≥ 1,000 events: excess R vs matched control | −0.094 to +0.074R |
| excess R, all judged cells: mean / median | −0.006R / −0.022R |
| cells with excess-R CI lower bound > 0 / upper bound < 0 | 3 / 0 |
| Holm minimum (direction excess vs base) | 0.273 (daily bullish harami in context, n 91) |
| **White's Reality Check across the 91 cells (best excess R +0.44)** | **p = 0.068** |
| raw vs in-context mean P(correct) | 0.503 vs 0.501 |
| verdicts | 90 INCONCLUSIVE · 1 NOT SUPPORTED (daily long-legged doji after an up leg, raw) · 0 SUPPORTED |

Cells worth a line (none clears the bar):

| cell | n | P(correct) [CI] | vs base | excess R [CI] |
|---|---:|---|---:|---|
| three white soldiers, 4H, raw (+) | 170 | 0.606 [0.519, 0.686] | +9.3pp | **+0.44R [+0.17, +0.70]** |
| three black crows, 4H, raw (−) | 186 | 0.457 [0.361, 0.556] | −6.2pp | +0.09R |
| long-legged doji after a down leg, daily, raw (+) | 133 | 0.639 [0.529, 0.739] | +14.0pp | **+0.44R [+0.15, +0.72]** |
| hammer in context, daily (+) | 265 | 0.566 [0.443, 0.684] | +8.4pp | +0.28R [+0.02, +0.56] |
| bullish harami in context, daily (+) | 91 | 0.659 [0.531, 0.786] | +18.1pp | +0.23R [−0.12, +0.63] |
| bullish engulfing, 4H, raw (+) | 11,794 | 0.508 [0.480, 0.537] | +1.7pp | +0.02R |
| bearish engulfing, 4H, raw (−) | 12,609 | 0.509 [0.480, 0.538] | +1.0pp | −0.03R |
| hammer, 4H, raw (+) | 4,798 | 0.500 [0.465, 0.536] | +0.5pp | −0.04R |
| shooting star, 4H, raw (−) | 3,252 | 0.509 [0.474, 0.546] | +1.0pp | −0.01R |
| tweezers bottom / top, 4H, raw | 10,544 / 11,510 | 0.487 / 0.516 | −0.4 / +1.8pp | +0.01 / −0.00R |

**Reading.** The common patterns — engulfing, hammers, stars, tweezers, dojis, harami, belt-holds — are at chance
on tens of thousands of events, on both timeframes, raw and in context, by direction and through a stop. The
two positive cells are rare three-bar objects (170 and 133 events) whose Holm p is 1.0 and whose contribution to
the battery-wide maximum gives WRC p 0.068: the best of 91 cells is at the edge of what 91 cells produce by
chance. The three-soldiers / three-crows pair is the one pattern with a shape: an UP streak continues (+9pp) and a
DOWN streak reverses (−6pp), i.e. an upward lean after any three-long-body streak — on 4H at 72h, which sits
beside, not against, the four-up-bars → down-at-4h state of [[conditional-direction-search]] (different horizon).
Not tradeable on these numbers; a lead for the G4 pattern battery where streaks already belong.

**Predictions scored.** 1: every cell within 3pp — 63 of 91, the rest small-n; no Holm < 0.05 — held; WRC > 0.5 —
**failed** (0.068, driven by two rare cells). 2: in-context no better — held (50.1 vs 50.3). 3: soldiers / crows
lean reversal — **half**: crows reverse, soldiers continue. 4: excess R within ±0.03R — held for every cell with
≥ 1,000 events (−0.09 to +0.07 is the full range at that size; the mean is −0.006R); zero SUPPORTED — held.

`ml-training/candlestick_battery.py`; `flow_data/g5_cells.csv`, `g5_events.csv`.
