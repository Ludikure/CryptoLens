# Pre-declared: do alts follow BTC with a lag? Hourly lead-lag and the catch-up trade (G2)

**Status: PRE-DECLARED 2026-10-18. No conditional number computed before the commit carrying this note.**

Related: [[ta-canon-coverage]] (G2), [[conditional-direction-search]] (BTC-regime states at chance),
[[flow-positioning-direction]], [[edge-methodology]].

User: *"ok, run it."* "Alts follow BTC with a lag" is a direct tradeable claim heard every week, and
Dow's confirmation-of-the-averages is its ancestor. Never measured here: `ethBtcRatio` is an ML
feature, BTC's 90-day regime a state; the HOURLY lead-lag has not been looked at.

## Definitions

- **Data:** hourly closes, BTC and 23 alts (`vision_backfill/klines_long/`), 2020-01-01 → 2026-07-31;
  development < **2025-12-29**; holdout opened once for a passing cell. Log returns; for the
  correlations, returns z-scored within symbol × calendar month so volatility regimes do not drive
  the pooled number.
- **Clusters:** calendar weeks; CIs by week-cluster bootstrap (5,000 draws). Fee 0.171% round trip.

## Arms

- **A — cross-correlation.** corr(alt_{t+k}, BTC_t) for k = 0, 1, 2, 3, 6, 12, 24 hours, per symbol
  and pooled; the reverse corr(BTC_{t+k}, alt_t); and a **shuffled control** (BTC returns permuted
  within each week — keeps the weekly volatility, destroys the timing). Liquidity split: the 12
  highest vs the 12 lowest median dollar-volume symbols.
- **B — the catch-up trade.** Event = BTC hourly |return| ≥ 2σ (σ = trailing 30-day hourly std,
  lagged one hour). Two definitions: **all** such hours; and **laggard** hours, where the alt's own
  same-hour return in BTC's direction is < 0.5 × its own σ ("it hasn't moved yet"). Enter at the hour
  close in BTC's direction; P(correct) and net signed return at **1h, 4h, 24h**, against (i) the base
  rate of the claimed direction in the alt's symbol × half-year and (ii) a matched control: alt hours
  with the same own-return bin and NO BTC shock. Holm across the 6 cells (2 definitions × 3 horizons).
- **C — the reverse.** Equal-weight alt-index hourly return ≥ 2σ → BTC at 1h / 4h / 24h, same design.

## Verdict rule

- SUPPORTED: pooled lag-1 correlation CI lower bound > 0.02 AND a catch-up cell with P(correct) CI
  lower bound > 0.55 and net mean AND median > 0 on development (then the holdout, once).
- NOT SUPPORTED: lag-1 CI upper bound < 0.02 AND every catch-up cell's P(correct) upper bound < 0.55.
- INCONCLUSIVE otherwise. "Lag" claims at 2–24h are reported but carry no verdict of their own.

## Power

~52,000 development hours per symbol; BTC 2σ hours ≈ 4–5% → ~2,300 events × 23 alts, in ~310 weeks.
Week-cluster CI on P(correct) ≈ ± 2pp; on the pooled lag-1 correlation ≈ ± 0.01. NOT SUPPORTED is
reachable, which this week's other tests could not say.

## Predictions, recorded before running

1. Lag-0 correlation 0.6–0.8; **lag-1 0.00–0.04**, lags 2–24 within ± 0.02 of zero; the shuffled
   control within ± 0.01; the reverse direction no larger than the forward.
2. The illiquid half shows the larger lag-1 (0.03–0.08) — and that is where the fee eats it.
3. Catch-up P(correct) 50–53% at 1h, decaying to the base rate by 24h; laggard definition no better
   than all; mean signed return positive at 1h but under 0.171%; median ≤ 0.
4. Zero SUPPORTED cells; the verdict is NOT SUPPORTED on the stated bounds.

## Amendments

(labelled, if any)

## Results

(to be written)
