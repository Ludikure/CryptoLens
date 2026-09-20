# Pre-declared: does moving the stop to break-even at +1R help or hurt?

**Status: RESULT IN — NO MATERIAL DIFFERENCE (2026-09-19). Pre-declared at `263abbe`; no amendments.**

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

## RESULT (2026-09-19) — NO MATERIAL DIFFERENCE. The live rule stays; it buys a smoother ride at no cost in expectancy.

`python3 break_even_test.py`, as pre-declared, no amendments. Both startup assertions passed
(`be_trigger_r=None` reproduces module 1.1.0 exactly; the vectorised break-even logic equals a
bar-by-bar reference on 9,000 sampled rows). Tradable population, app geometry, net R per trade:

| | LONG (4 ATR / 1.5R, n 34,322) | SHORT (2 ATR / 1.5R, n 46,588) |
|---|---|---|
| A hold | −0.0070 · sd 0.71 · win 47.8% | −0.0044 · sd 1.03 · win 46.4% |
| B break-even @1R | −0.0081 · sd 0.70 · win 46.7% | +0.0011 · sd 1.00 · win 42.1% |
| **C live rule** (half off + BE) | −0.0119 · sd 0.67 · win 48.4% | −0.0006 · sd 0.93 · win **51.8%** |
| **B − A** | **−0.0011** [−0.004, +0.002], 7/13 | **+0.0056** [−0.004, +0.015], 9/13 |
| **C − A** | **−0.0048** [−0.009, +0.000], 5/13 | **+0.0038** [−0.013, +0.021], 9/13 |

Every one of the 40 policy × side × geometry × population cells is inside ±0.02R — the largest is
C − A = −0.017R on LONG at the 3R geometry (all-bars CI [−0.032, −0.002]): capping half the
position at 1R costs a little when the target is far, as the R:R gradient predicts. Trigger level
(0.5R … 1.25R) changes nothing.

### CryptoCred's "graveyard" is real, and it is the minority case

Among trades that reached +1R and then came back to entry (where the break-even stop fires):

| | LONG app | SHORT app | LONG 3R | SHORT 3R |
|---|---:|---:|---:|---:|
| share of all trades | 1.8% | 9.7% | 13.9% | 13.5% |
| HOLD went on to the TARGET (the graveyard) | 3.8% | 12.8% | 3.1% | 3.1% |
| HOLD went on to the FULL STOP (the save) | 19.6% | 29.7% | 34.1% | 30.1% |
| HOLD timed out (mean) | 76.6% (+0.24R) | 57.5% (+0.08R) | 62.8% (+0.40R) | 66.8% (+0.25R) |
| HOLD's mean on these trades, vs 0 for break-even | +0.048R | −0.058R | +0.002R | −0.042R |

Being stopped at break-even and then watching the target print happens in 3-13% of break-even
exits; being saved from a full loss is 2-10× as common. The two roughly cancel — as the
no-free-lunch prior said they must unless price has memory at that point. It has almost none:
a hair of mean reversion on longs (break-even costs 0.05R on those trades), a hair of momentum on
shorts (it saves 0.06R).

### What the live rule actually does

It does not change what you earn; it changes how it feels. **C raises the win rate by 1-7 points
and cuts the standard deviation of R by 6-20%** (SHORT: win 46.4% → 51.8%, sd 1.03 → 0.93) with
expectancy unchanged at the app's 1.5R geometry. That is also why the Record tab's win count
overstates the edge (see the 2026-09-19 decision entry: 16W/14L at roughly zero expectancy) — the
partial turns would-be scratches into recorded wins.

### Predictions scored

1. B − A inside ±0.02R — **held** (−0.001 / +0.006).
2. BE hurts LONG, neutral-to-helpful SHORT — **held in sign**, immaterial in size.
3. C − A negative at 3R, ≈ 0 at 1.5R — **held** (−0.017 LONG 3R; −0.005 / +0.004 at 1.5R).
4. Graveyard share smaller than save share — **held** in all eight cells.
5. BE cuts sd by ≥ 10% — **failed for B** (1-5%); only C reaches it (6-20%).

### Limits

Hourly paths; the break-even stop fills exactly at entry (no slippage) and is live from the bar
after the trigger; entries are market fills at the 4H close on envelope-allowed bars, not the LLM's
chosen levels; the tracker's separate 6-hour stop-tighten rule is NOT tested here. **No code
change.** If targets ever move out to ≥ 3R, revisit the half-off: that is where it starts to cost.

---

## Addendum, pre-declared 2026-09-20: taking profit at 0.8R instead of 1R

User: *"How about a strategy of taking profit at .8R and moving tp/sl when it is reached"*. The
2026-09-19 test above measured the TRIGGER at 0.5 / 0.75 / 1.0 / 1.25R with the stop moving to
break-even; it never measured taking the profit EARLIER than 1R, and never a full exit.

Same harness (`break_even_test.py`, `_payoff` 1.2.0), same populations, same ±0.02R bar. Arms:

| arm | rule |
|---|---|
| A hold | stop never moves, target as shipped — the baseline |
| D live 1R half off | the box's rule today: 50% off at +1R, stop to entry |
| **E 0.8R half off** | 50% off at +0.8R, stop to entry — the user's rule, literally |
| **F 0.8R full exit** | 100% off at +0.8R — "take the 0.8R and go" |

**Stated limitation, before the numbers:** `_payoff` charges one round trip, so a PARTIAL exit's
extra ~half round trip (~0.04R at a 2 ATR stop, ~0.02R at 4 ATR) is NOT charged. Arms D and E are
therefore flattered by that much against A; arm F is not (it is one exit). Any "no material
difference" on D/E should be read as "no difference, and slightly worse once its fee is counted".
The "move the TP too" half is not supported by the module; the trail-instead-of-target version was
measured separately as Battery 2's M4 ([[cryptocred-battery]]: LONG +0.030R, seed-median Holm 0.060,
below the bar).

**Prediction:** E lands within ±0.02R of both A and D (the 0.5-1.25R sweep was flat across that
whole range, so 0.8R should be too). **F is materially worse at the 3R geometry** and roughly
neutral at the app's 1.5R — capping every winner at 0.8R contradicts the measured R:R gradient
(0.75R → 5.0R is worth +0.056R at a fixed stop, [[stop-target-joint]]), and the app's own target is
only 1.5R away so there is less to give up there.

### RESULT — 0.8R adds no money; it buys win rate and calm, and costs at wide targets

`ml-training/partial_08r_test.py`. Same startup checks passed (default path == module 1.1.0;
vectorised == bar-by-bar reference on 9,000 rows). Δ vs HOLD, net of 0.171%, TRADABLE population:

| arm | LONG app 1.5R (n 34,322) | SHORT app 1.5R (n 46,588) | LONG 3R | SHORT 3R |
|---|---|---|---|---|
| D live: 1R half off | −0.0048 | +0.0038 | −0.0171 | −0.0023 |
| **E 0.8R half off** | **−0.0073** [−0.0153, −0.0000] | +0.0073 | −0.0170 | +0.0010 |
| **F 0.8R full exit** | **−0.0131** [−0.0263, −0.0015] | +0.0055 | **−0.0339** [−0.0844, +0.0121] | −0.0063 |

**Every cell is "no material difference" by the pre-declared rule**, and every LONG cell is
negative before the partial's uncharged fee (~0.02R at the 4 ATR stop) is added to E and D. Only
F carries its own cost honestly, and F is the worst arm in three of four cells.

What the rule actually does is the same trade the +1R rule makes, slightly harder: **LONG app win
rate 47.8% → 49.5%, sd 0.71 → 0.63; SHORT 46.4% → 56.4%, sd 1.03 → 0.83** — at unchanged or
slightly worse expectancy. A 56% win rate that earns nothing extra is the clearest illustration in
this vault of why win rate is not the metric.

**Predictions, scored:** E within ±0.02R of A and D — **held** (worst cell −0.0073). F materially
worse at 3R — **half held**: the point estimate is −0.034R, past the materiality bar and the worst
number in the table, but its CI spans zero and only 7/13 periods are negative, so by the
pre-declared rule it is NOT a HURTS verdict. The direction agrees with [[stop-target-joint]]'s R:R
gradient; the evidence is not strong enough to call it.

**Nothing changes.** The live rule (half off at +1R) stays, because moving the partial to 0.8R is
inside the noise on both sides and costs a little on LONG.
