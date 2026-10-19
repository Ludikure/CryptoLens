# Pre-declared: "gaps get filled" — the CME weekend gap and the fair-value gap (G1)

**Status: PRE-DECLARED 2026-10-18. No conditional number computed before the commit carrying this note.**

Related: [[ta-canon-coverage]] (G1), [[level-chart-lines]] (the same-distance random control),
[[channel-rail-fade]] (limits at visible levels lose), [[level-daily-close]], [[edge-methodology]].

User: *"ok, run it."* — after the canon review found the gap claims to be the most-repeated crypto TA
claims with no vault entry. Schabacker (1930) named the gap types; Nison's "windows become support";
the ICT canon's fair-value gap; the "95% of CME gaps fill" folklore (no sourced study exists).

## Common

- **Data:** `vision_backfill/klines_long/`, 24 symbols, hourly OHLC, 2020-01-01 → 2026-07-31.
  Development < **2025-12-29** (the sister notes' boundary); the holdout is opened ONCE, only for a
  cell that passes on development.
- **Clusters:** calendar weeks; every CI a week-cluster bootstrap (5,000 draws; joint resampling for
  differences). Fee 0.171% round trip. Both claims are "price returns to a level" claims, so both are
  judged against **what price does at a level of the same size that nobody is watching**.

## G1a — the CME weekend gap (BTC primary; ETH replication)

- **Gap:** CME trades Sun 17:00 → Fri 16:00 America/Chicago. Spot proxy: `P_close` = BTC spot close of
  the hourly bar ending Fri 16:00 CT; `P_open` = spot close of the bar ending Sun 17:00 CT (DST
  handled by the zone). gap = P_open / P_close − 1. **Caveat stated now:** the futures gap is the spot
  weekend move plus the basis change; the spot proxy measures the weekend move, which is what the
  gap IS; the basis term is a few bp.
- **Fill:** after the reopen bar, price trades back to `P_close` (gap up: a later low ≤ P_close; gap
  down: a later high ≥ P_close) within **24h, 72h, 7d, 30d**. Reported for all gaps and for |gap| ≥ 0.5%.
- **Control:** weekday pseudo-gaps of the same 49-hour span: Mon → Wed, Tue → Thu, Wed → Fri, each
  16:00 → 17:00 CT, fill measured identically from the span's end. Excess = weekend fill rate −
  control fill rate **within |gap| bins** (<1%, 1–2%, 2–4%, >4%), pooled with the weekend bin weights.
- **Trade:** fade the gap at the reopen close (short a gap up, long a gap down), target = the fill,
  stop = 1 × |gap| beyond the reopen, 72h time stop at the mark; net of fee; same on the controls.
- **Verdict:** SUPPORTED if at 7d the excess ≥ +10pp with CI lower bound > 0 AND the fade's net mean
  and median R > 0. NOT SUPPORTED if the excess CI upper bound < +5pp. INCONCLUSIVE otherwise.
- **Power:** ~310 development weekends; fill rates near 70% give an excess se ≈ 3.5pp (CI ± 7pp). A
  +10pp effect is detectable; a true ZERO lands INCONCLUSIVE with "at the control's rate" — stated now.
  ETH shares the weeks, so it replicates the sign, not the power.

## G1b — the fair-value gap (24 symbols, 4H)

- **Object:** 4H bars from the hourly series on the 00:00 UTC grid (`CB.to_4h`). Bullish FVG at bar i:
  `low[i+1] > high[i−1]` with gap ≥ 0.1 ATR(14); bearish mirror. Zone = [high[i−1], low[i+1]];
  **consequent encroachment (CE)** = the zone midpoint; formation = the close of bar i+1.
- **Fill:** after formation, a touch of the CE within **6 / 18 / 42 / 180 bars** (24h / 72h / 7d / 30d);
  full fill = a touch of the far edge, reported alongside.
- **Control:** bars with no FVG in the same symbol × half-year × r1 bin × r6 bin (signed in the FVG's
  direction, `CB.R1_EDGES / R6_EDGES`, cells ≥ 5 bars), with a level at the SAME relative distance
  from the close as the event's CE. Control touch rates are precomputed on a distance grid and
  interpolated at each event's distance. Excess = FVG touch − matched touch.
- **Trade (the ICT entry):** resting limit at the CE after formation, `_payoff` 1.2.0 `entry_mode='limit'`,
  wait 72h, hold 72h, 2 ATR stop, 6 ATR target, per OPPORTUNITY (unfilled = 0), vs the same limit at
  the same depth on the matched bars (the control [[channel-rail-fade]] used).
- **Verdict:** SUPPORTED if the 72h CE-touch excess ≥ +5pp with CI lower bound > 0 AND the limit
  trade's oppR mean > 0 and exceeds the control's with CI lower bound > 0. NOT SUPPORTED if the
  excess CI upper bound < +2pp. INCONCLUSIVE otherwise.
- **Power:** FVGs of ≥ 0.1 ATR are a few percent of 4H bars → thousands per side over ~310 weeks;
  CI on the excess ≈ ± 3pp; NOT SUPPORTED is reachable.

## Predictions, recorded before running

1. CME: raw fill within 7d 65–80% for |gap| ≥ 0.5%, the "95%" figure reached only at 30d and only
   because every level near price is eventually revisited; the size-matched weekday control fills
   within ± 5pp of it at every horizon; the fade trade nets ≈ −fee. Verdict INCONCLUSIVE at zero.
2. FVG: CE touched within 72h in 55–70% of cases; the matched control within ± 3pp; the limit trade
   at the CE −0.03 to −0.08R per opportunity and no better than the matched limit, as every visible
   level has scored. Verdict NOT SUPPORTED or INCONCLUSIVE at zero; zero SUPPORTED cells.
3. Fill rates fall monotonically with |gap| size in both arms alike.

## Amendments

(labelled, if any)

## Results

(to be written)
