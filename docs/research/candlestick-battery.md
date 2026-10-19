# Pre-declared: Nison's candlestick set, raw and in context (G5)

**Status: PRE-DECLARED 2026-10-18. No conditional number computed before the commit carrying this note.**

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

(labelled, if any)

## Results

(to be written)
