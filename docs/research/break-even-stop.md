# Pre-declared: does moving the stop to break-even at +1R help or hurt?

**Status: PRE-DECLARATION. Written and committed before any payoff number was computed.** (Only
row counts of the entry population were looked at.)

Related: [[cryptocred-rules-map]] (item B1), [[stop-width]], [[stop-target-joint]],
[[strategy-targets-bands]] (the composite-band execution), [[strategy-variance-harvest]].

## Why

The box's tracker (`outcome-tracking.ts`) applies one management rule to every setup: when price
reaches **+1R, half the position is taken off and the stop moves to entry**. It was inherited from
the iOS tracker and has never been measured against leaving the stop alone. CryptoCred (lessons 2,
13, 14) argues the automatic break-even stop is a mistake: levels are "very often" retested before
the real move, so it stops you out of trades that were right (his "swing trade graveyard").
[[stop-width]] found something adjacent — LONG trades need ROOM (4 ATR beat 2 ATR in 10/10 periods).

Theory sets the prior: for a driftless walk with no costs, no stop-moving rule changes expected
value; it only reshapes the distribution. Any difference must come from what price does after it
has gone +1R and come back — momentum (BE helps: the returners keep falling) or mean reversion (BE
hurts: the returners recover).

## Design

- **Entries:** every bar where the app's envelope would allow a trade in that direction — the
  `envelope_exports_ml` rows with `maxAllowed ≠ FLAT` and `alignedDirection` ∈ {LONG, SHORT}
  (35,248 LONG + 47,878 SHORT across 24 symbols, 2020-2026), market entry at the 4H close
  (`anchor='bar_close'`), hourly path, 72h hold, fee 0.171% round trip. Secondary population: all
  bars, both sides.
- **Geometry — PRIMARY, the app's shipped shape:** LONG stop 4 ATR / target 6 ATR (1.5R); SHORT
  stop 2 ATR / target 3 ATR (1.5R). **Secondary:** stop 2 ATR / target 6 ATR (3R), both sides —
  where a runner has farther to go and break-even has more to protect or destroy.
- **Policies on identical entries (paired):**
  - **A — HOLD:** the stop never moves.
  - **B — BE:** at +1R the stop moves to entry (full position).
  - **C — LIVE:** at +1R half is taken off at +1R and the stop moves to entry on the rest.
  - Sensitivity (reported, never decisive): B with the trigger at 0.5R, 0.75R and 1.25R.
- **Mechanics:** `_payoff.simulate` gains `be_trigger_r` / `be_partial` (module 1.2.0). The
  break-even stop is live from the bar AFTER the one that reaches the trigger (hourly bars cannot
  order intrabar; the share of trigger bars whose range also spans entry is reported). A same-bar
  tie between the initial stop and the trigger goes to the stop. **Startup assertions:**
  `be_trigger_r=None` must reproduce module 1.1.0 output exactly, and the vectorised break-even
  logic must match a bar-by-bar reference loop on a sample, or the script refuses to run.

## Verdict (primary geometry, tradable population, per side; net R per trade)

Paired difference vs HOLD, CIs by week- and symbol-cluster bootstrap (the wider one), half-year
consistency:

- **BREAK-EVEN HURTS** — difference ≤ **−0.02R**, CI upper < 0, negative in ≥ 70% of half-years.
- **BREAK-EVEN HELPS** — difference ≥ **+0.02R**, CI lower > 0, positive in ≥ 70%.
- otherwise **NO MATERIAL DIFFERENCE** in expectancy — then the choice is about variance, and the
  live rule stays unless the user prefers otherwise.

Judged separately for **B − A** (the break-even stop itself) and **C − A** (the live rule).

Reported regardless: win rate, share of trades that reach +1R, and the two mechanism numbers —
among break-even exits, the share where HOLD went on to the **target** (the "graveyard") vs the
share where HOLD went on to the **full stop** (the save); standard deviation of R per policy.

## Predictions

1. B − A inside ±0.02R on both sides: NO MATERIAL DIFFERENCE.
2. If anything, BE hurts LONG (room matters, per [[stop-width]]) and is neutral-to-helpful on SHORT.
3. C − A is negative at the 3R geometry (half the position capped at 1R while the R:R gradient
   favours far targets) and ≈ 0 at 1.5R.
4. Among break-even exits the graveyard share is smaller than the save share — CryptoCred's
   pattern is real but is the minority case.
5. BE cuts the standard deviation of R by ≥ 10%.

## RESULT

*(not yet run)*
