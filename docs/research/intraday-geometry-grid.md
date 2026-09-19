# Pre-declared: is ANY stop × target geometry profitable at 1H / 2H / 4H scale, after costs?

**Status: RESULT IN — REJECTED (2026-09-19). Pre-declared at `b60a332`, development committed at
`c6ad3be` before the one holdout look.** (A descriptive
single-cell check — 0.25 ATR stop / 0.75 ATR target on BTC — was run earlier the same day and is
quoted under "Prior"; nothing else has been computed.)

Related: [[stop-target-joint]] (4H ATR, stops ≥ 1 ATR, 72h), [[stop-width]],
[[strategy-variance-harvest]], [[strategy-breakeven]].

## Why

User, 2026-09-19: *"Did we ever explore going for 0.75R and risking only 0.25 … maybe in hourly or
2H?"* — then *"Ok test."* The vault has never tested a stop under 1 ATR or any scale below 4H.

**Prior (descriptive, BTC, 54,732 hourly entries):** 0.25 / 0.75 ATR wins 24-25% — the zero-edge
rate for a 3:1 target — under long, short, momentum and fade alike; gross ≈ 0; net −1.0R (1H),
−0.65R (2H), −0.43R (4H), because a 0.14% fee against a 0.18-0.37% stop is 0.4-0.95R per trade.

## Design

- **Data:** Binance spot 5-minute klines, BTC, ETH, SOL, XRP, DOGE (the user's favourites),
  2020-06 → 2026-09. Entries at every HH:00, filled at the close of the NEXT 5-minute bar.
- **Grid (240 cells):** ATR scale {1H, 2H, 4H} (14-bar ATR on closed bars) × stop {0.25, 0.5, 1, 2,
  3} ATR × reward:risk {1, 2, 3, 5} × rule {both, momentum, fade, long, short}.
  `both` = the average of the long and the short trade at each entry (direction-agnostic);
  `momentum` = with the sign of the last scale-bar's return, `fade` = against it.
  **`long` and `short` are reported but NOT eligible** — on 2020-26 crypto a long-only cell is
  drift, i.e. buy-and-hold with extra fees.
- **Exit:** stop or target, whichever first on the 5-minute path (same-bar tie → stop), else at
  market after **18 bars of the scale** (18h / 36h / 72h — 72h is the project's 4H standard).
- **Costs:** 0.18% round trip (0.07% fee + 0.02% spread/slippage per side), charged in R:
  cost ÷ stop distance.
- **Metric:** mean net R per entry, pooled over the five symbols.

## Selection and verdict — one look at the holdout

- **Development 2020-06 → 2024-12:** within each ATR scale, select the single eligible cell with the
  highest mean net R. Three cells are carried.
- **Holdout 2025-01 → 2026-09:** each carried cell is evaluated once. **PASS** = holdout mean net R
  > 0 with a one-sided week-block bootstrap p < 0.05 after **Holm across the three**, AND positive
  in ≥ 70% of all half-years 2020H2-2026H2. Weeks are resampled jointly across symbols, so
  cross-symbol correlation is inside the interval.
- Reported regardless: the full development map for `both`; the fee burden per stop size; the
  best and worst cells; long/short separately.

## Power

~55,000 entries per symbol, but holds overlap and the symbols move together: the honest unit is the
calendar week (~235 development, ~90 holdout). A per-entry edge of ±0.02R is detectable at the wide
stops; at tight stops the fee term dominates and the sign is not in doubt.

## Predictions

1. No carried cell passes the holdout.
2. Net R rises monotonically with stop size at every scale (the fee in R shrinks), and with
   reward:risk at stops ≥ 1 ATR — the [[stop-target-joint]] gradient, reproduced at lower scales.
3. The best eligible development cell at each scale is a ≥ 2 ATR stop with R:R ≥ 3, within ±0.03R
   of zero.
4. `momentum` and `fade` are within ±0.02R of `both` everywhere: no direction information.

## DEVELOPMENT RESULT (2026-09-19) — committed before the holdout

197,441 entries per cell (5 coins, 2020-06 → 2024-12). Mean NET R per entry, direction-agnostic:

| stop (ATR) | 1H: R:R 1 / 2 / 3 / 5 | 2H | 4H | fee in R (1H / 2H / 4H) |
|---|---|---|---|---|
| 0.25 | −0.80 / −0.77 / −0.76 / −0.76 | −0.54 … −0.52 | −0.36 … −0.35 | 0.78 / 0.53 / 0.36 |
| 0.5 | −0.39 … −0.38 | −0.27 … −0.26 | −0.18 … −0.16 | 0.39 / 0.27 / 0.18 |
| 1 | −0.20 … −0.18 | −0.13 … −0.10 | −0.09 … −0.05 | 0.20 / 0.13 / 0.09 |
| 2 | −0.10 … −0.08 | −0.07 … −0.04 | −0.045 / −0.030 / −0.017 / −0.005 | 0.10 / 0.07 / 0.04 |
| 3 | −0.065 … −0.053 | −0.044 … −0.027 | −0.030 / −0.014 / −0.006 / **+0.001** | 0.07 / 0.04 / 0.03 |

**Net R ≈ −(fee in R) in every cell**: gross is within ±0.025R of zero everywhere (1H gross map:
−0.012 … +0.025), so the geometry only decides how large the fee is in R. Both gradients are
monotone — wider stop and higher R:R are better at every scale (prediction 2 held). Rules are
indistinguishable (1H: both −0.300, momentum −0.303, fade −0.296; prediction 4 held).

**Carried to the holdout** (best eligible cell per scale — all three are the grid's corner, 3 ATR ×
R:R 5 × momentum): 1H net −0.047R (gross +0.019), 2H −0.024R (+0.020), **4H +0.016R** (+0.046). Two
of the three are negative in development already. Best of all 300 cells is long-only 4H 3 ATR × 5R
at +0.054R — drift, not eligible. (Display bug: the win% column printed 0.0 for `both`, whose
averaged R never equals the target; not a verdict field, fixed.)

## HOLDOUT RESULT (2026-09-19) — REJECTED: no geometry is profitable at 1H / 2H / 4H scale

2025-01 → 2026-08, 72,750 entries per cell, the three carried cells evaluated once:

| carried cell | holdout net R | 95% CI | gross R | Holm p | half-years > 0 | |
|---|---:|---|---:|---:|---:|---|
| 1H · 3 ATR · R:R 5 · momentum | −0.055 | [−0.080, −0.030] | +0.024 | 1.00 | 1/14 | FAIL |
| 2H · 3 ATR · R:R 5 · momentum | −0.021 | [−0.053, +0.014] | +0.033 | 1.00 | 5/14 | FAIL |
| 4H · 3 ATR · R:R 5 · momentum | +0.003 | [−0.048, +0.059] | +0.038 | 1.00 | 9/14 | FAIL |

**The whole 300-cell map is one line: net ≈ gross − fee, with gross ≈ 0.** A tight stop does not
change the odds (win rate sits at the zero-edge rate for its R:R under every rule); it only makes
the fixed round-trip cost a larger share of R — 0.78R at 0.25 ATR on the 1H scale, 0.03R at 3 ATR on
the 4H scale. The best corner of the grid (widest stop, farthest target, slowest scale) gets to
about zero net and no further. The small positive gross (+0.02 to +0.04R at R:R 5) is the fat-tail
convexity [[strategy-variance-harvest]] already measured, and it is smaller than the cost.

### Predictions scored

1. No carried cell passes — **held.**
2. Monotone in stop size and in R:R — **held** at every scale.
3. Best eligible cell ≥ 2 ATR × R:R ≥ 3, within ±0.03R of zero — **held** for 2H/4H (−0.024, +0.016);
   1H slightly outside (−0.047).
4. `momentum` / `fade` within ±0.02R of `both` — **held** (largest gap 0.007R).

**Consequence:** lower timeframes and tighter stops are closed as a direction-free idea — they make
the cost problem worse by construction. Any future intraday idea must first show a gross edge larger
than its fee in R: at a 1 ATR stop that is 0.20R (1H), 0.13R (2H), 0.09R (4H) per trade.
