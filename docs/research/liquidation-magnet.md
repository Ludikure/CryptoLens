# Pre-declared: are liquidation clusters magnets? Does price reach them more often than matched prices?

**Status: PRE-DECLARATION. Written and committed before any number was computed.**

Related: [[liquidation-map]] (where forced flow concentrates), [[liquidation-heatmap-forward]] (the
projected map carries no symbol-specific information), [[level-chart-lines]], [[rejected-hypotheses]],
[[edge-methodology]].

User, 2026-09-20: *"Let's test it."* The single claim the liquidation overlay shipped WITHOUT: that
price is drawn toward liquidity pools, so a visible cluster is a target. [[liquidation-heatmap-forward]]
asked whether a projected map predicts where liquidations print. This asks the opposite and more
tradeable question: **given a cluster at price P, does price REACH P more often than it reaches a
comparable price with no cluster?**

## The trap this design exists to avoid

A liquidation cluster sits at a price the market recently traded. Price returns to recently-traded
prices often — that is ordinary range behaviour, not a magnet. Eight level tests here have died on
exactly this confound ([[level-chart-lines]]: levels lose to a random price at the same DISTANCE).
So the control is not "any price": it is **another recently-visited price, the same distance away,
where the market spent a similar amount of time, with little or no liquidation notional.**

## Data

- `liquidations` (box archive): 10 symbols, 2026-08-23 → 2026-09-19, 113,718 events. The feed's own
  start date is the binding constraint. Sampled feed ⇒ notional is a lower bound.
- 1h candles for the same symbols: the price path, for occupancy and for the outcome.

## Construction

Evaluation grid: every 4h, per symbol. At each time T, using ONLY data before T:

1. **Trailing map** — liquidation notional per 0.25%-wide price bucket over `[T−7d, T)`.
2. **Occupancy** — hours the 1h path spent in each bucket over the same window.
3. **Candidates** — buckets with occupancy > 0 (a price the market actually traded that week),
   between **0.5% and 10%** from the current price. The 0.5% floor removes the neighbourhood price
   is already in, where "reaching" it is trivial.
4. **Labels** — HOT = top decile of trailing liquidation notional among that event's candidates;
   COLD = bottom half. Middle deciles are dropped, as in the forward test.
5. **Outcome** — did the 1h path TOUCH that bucket within the next **24h** (primary) / **72h**
   (secondary)? Overlapping windows on a 4h grid mean one path serves several events, so all CIs are
   clustered.

## The statistic and its controls

**Primary:** P(reach | HOT) − P(reach | COLD), computed **within (distance decile × occupancy
decile) strata** and pooled by stratum size; strata need ≥ 20 of each arm. Distance and
time-already-spent are therefore matched by construction, not merely "adjusted for".

Controls reported beside it:
1. **Unmatched gap** — the naive difference, to show how much of any effect is distance/occupancy.
2. **Shuffled map** — another symbol's HOT/COLD labels at the same timestamp and bucket distance.
3. **Side split** — long-liquidation clusters (below) vs short (above), since a magnet claim should
   not depend on direction.
4. **Sub-floor check** — the same statistic with the 0.5% floor raised to 1.5%, in case the result
   lives entirely in the near band.

**Verdict bars, declared now:**
- **REAL** — matched gap ≥ **+3.0pp**, CI lower > +1.0pp, ≥ 70% of symbol-weeks positive, and the
  gap survives control 2 (shuffled labels must not reproduce it).
- **NOT SUPPORTED** — CI upper < +1.0pp.
- Otherwise INCONCLUSIVE.

Secondary, no bar: median hours to touch for HOT vs COLD; the 72h window; the gap by cluster side.

## Predictions (recorded before running)

1. **NOT SUPPORTED.** The unmatched gap will be clearly positive (clusters sit where price has been
   and where it is volatile), and most of it will vanish once distance and occupancy are matched —
   the ninth repetition of the [[level-chart-lines]] pattern.
2. The shuffled control will carry a good part of whatever remains, as in [[liquidation-heatmap-forward]].
3. If anything survives, it will be on the **short-cluster (above price)** side during this window,
   because the sample is a rising market and up-moves ran into shorts. That would be a regime
   artifact, not a magnet, and the 27-day window cannot separate the two.
4. Time-to-touch will be indistinguishable between HOT and COLD.
