# Pre-declared: do alts follow BTC with a lag? Hourly lead-lag and the catch-up trade (G2)

**Status: DONE 2026-10-18. Pre-declared at `5e40c4f`; one labelled display fix. Result: NOT SUPPORTED, and the
sign is the other way. Alts move with BTC in the same hour (ρ 0.68) and very slightly AGAINST it in the
next (lag-1 ρ −0.019 [−0.029, −0.009]); after a BTC 2σ hour the alt goes BTC's way only 45–47% of the time
at 1h / 4h / 24h, which is the alt's own-move reversal, not a BTC effect (matched control: +0.6pp), and
nets −0.2 to −0.4% after fees. No lag at any horizon, in either half of the liquidity split, in either
direction.**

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

- **A1 (2026-10-18, display only):** the "reverse" and "shuffled" columns printed NaN in run 1 because the
  shifted series carry NaN at the tail and the pooled mean was not NaN-aware; changed to `nanmean`. No
  statistic used in the verdict was affected; the forward column and Arms B and C are unchanged.

## Results (2026-10-18)

23 alts, 52,536 development hours, 314 weeks. Liquid half: ETH, SOL, XRP, DOGE, BNB, ADA, LINK, AVAX, LTC,
DOT, FIL, NEAR; illiquid: AAVE, UNI, ATOM, SAND, AXS, ICP, ALGO, MANA, THETA, VET, EGLD.

### Arm A — pooled cross-correlation of monthly z-scored hourly returns

| lag k (h) | corr(alt[t+k], BTC[t]) | CI | liquid | illiquid | reverse corr(BTC[t+k], alt[t]) | shuffled |
|---:|---:|---|---:|---:|---:|---:|
| 0 | **+0.679** | [+0.642, +0.719] | +0.699 | +0.657 | +0.679 | +0.003 |
| 1 | **−0.019** | [−0.029, −0.009] | −0.022 | −0.016 | −0.001 | +0.004 |
| 2 | −0.013 | [−0.022, −0.004] | −0.013 | −0.013 | −0.006 | +0.000 |
| 3 | −0.010 | [−0.018, −0.003] | −0.009 | −0.011 | −0.004 | −0.005 |
| 6 | +0.003 | [−0.005, +0.011] | +0.004 | +0.003 | −0.001 | +0.010 |
| 12 | −0.003 | [−0.011, +0.006] | −0.002 | −0.003 | +0.002 | +0.008 |
| 24 | **−0.031** | [−0.040, −0.022] | −0.030 | −0.032 | −0.018 | +0.003 |

No alt has a positive lag-1 correlation; the largest is UNI at −0.004. The lag-24 value (−0.03, both
directions) is a daily-cycle anti-correlation worth one line and nothing more: R² of 0.1%.

### Arm B — the catch-up trade: BTC |r| ≥ 2σ (2,784 development hours) → alt in BTC's direction

| definition | h | n | P(correct) | CI | vs base | Holm | vs matched (small BTC move, same own bin) | net % (mean) | median |
|---|---|---:|---:|---|---:|---:|---|---:|---:|
| all shocks | 1h | 57,679 | **0.453** | [0.440, 0.466] | −4.2pp | 0.000 | +0.6pp [−0.7, +1.9] | −0.19 | −0.27 |
| | 4h | 57,679 | 0.468 | [0.453, 0.483] | −2.9pp | 0.000 | +0.2pp [−1.3, +1.7] | −0.26 | −0.30 |
| | 24h | 57,658 | 0.474 | [0.459, 0.488] | −2.5pp | 0.004 | −1.3pp [−2.8, +0.2] | −0.37 | −0.44 |
| laggard (own move < 0.5σ) | 1h | 6,123 | 0.470 | [0.444, 0.498] | −2.6pp | 0.12 | −0.6pp | −0.19 | −0.21 |
| | 4h | 6,123 | 0.481 | [0.451, 0.511] | −1.7pp | 0.27 | −0.2pp | −0.10 | −0.20 |
| | 24h | 6,123 | 0.457 | [0.425, 0.490] | −4.5pp | 0.02 | −3.2pp [−6.6, −0.1] | −0.23 | −0.60 |

### Arm C — the reverse: alt-index |r| ≥ 2σ (2,671 hours) → BTC

P(correct) 0.453 / 0.469 / 0.463 at 1h / 4h / 24h, CIs below 0.49; net −0.17 to −0.26%.

**Reading.** There is no lag. The co-movement is contemporaneous (ρ 0.68, so just under half of an alt's hourly
variance is BTC's hour — an earlier draft of this line said two thirds, confusing ρ with ρ²) and what follows is a slight REVERSAL: after a BTC shock, alts go the other way
53–55% of the time over the next day — but so do alts after a small BTC move once their own move is
matched (the matched excess is +0.6pp), so this is the alt's own hourly mean reversion wearing BTC's
clothes. The "laggard" filter, the retail version of the claim ("it hasn't moved yet"), is no better. In
R the gross is near zero and the fee takes the rest. **Verdict: NOT SUPPORTED** on the pre-declared
bounds (lag-1 upper bound −0.009 < 0.02; every catch-up upper bound ≤ 0.511 < 0.55). Holdout not opened.

### Predictions scored

1. Lag-0 0.6–0.8 — held (0.68). Lag-1 0.00–0.04 — **failed on sign** (−0.019, CI clear). Lags 2–24
   within ±0.02 — failed at lag 24 (−0.031). Shuffled within ±0.01 — held. Reverse no larger than
   forward — held.
2. The illiquid half shows the larger lag-1 — **failed**: both halves negative, the liquid one more so.
3. Catch-up 50–53% at 1h decaying to base — **failed in the interesting direction**: 45%, a reversal,
   and it is the own-move reversal, not BTC's. Mean positive but under the fee — failed (negative).
   Median ≤ 0 — held.
4. NOT SUPPORTED, zero SUPPORTED — held.

`ml-training/btc_alt_lead_lag.py`; outputs `flow_data/g2_xcorr.csv`, `g2_catchup.csv`.
