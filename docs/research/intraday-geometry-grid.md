# Pre-declared: is ANY stop × target geometry profitable at 1H / 2H / 4H scale, after costs?

**Status: PRE-DECLARATION. Written and committed before the grid was computed.** (A descriptive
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

## RESULT

*(not yet run)*
