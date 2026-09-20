# Pre-declared: are liquidation clusters magnets? Does price reach them more often than matched prices?

**Status: DONE (2026-09-20), pre-declared at `e75ecf8` before any number was computed.
Result (observed clusters): the naive gap is +12.1pp and the MATCHED gap is −0.16pp [−3.69, +2.79], 22/40 symbol-weeks.
Clusters are reached more often only because they sit closer to price (2.25% vs 3.75%) and where
price already spent three times as long (4.4h vs 1.4h). INCONCLUSIVE by the declared bars — the
27-day feed cannot resolve ±3pp — but the point estimate is zero and every control agrees.
Result (PROJECTED clusters, the addendum): matched +3.69pp [−5.37, +11.05], 26/40 — a lead at best,
failing two of three criteria, with the shuffled control at +0.83pp. Nothing ships.**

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

## RESULT — the magnet is distance and time-at-price

`ml-training/liq_magnet_test.py`. 1,070 events, 25,974 candidate buckets (4,823 HOT / 21,151 COLD),
10 symbols, 2026-08-23 → 09-19. CIs are the wider of symbol- and day-clustered bootstraps
(1,200 resamples); consistency over symbol-weeks.

| arm | gap in P(reached within 24h) | 95% CI | symbol-weeks | verdict |
|---|---:|---|---:|---|
| **matched (distance × occupancy)** | **−0.16pp** | [−3.69, +2.79] | 22/40 | INCONCLUSIVE |
| unmatched, for comparison | **+12.09pp** | [+5.14, +18.73] | 33/40 | (the illusion) |
| control 2: shuffled labels, matched | −3.51pp | [−8.45, +1.34] | 18/34 | INCONCLUSIVE |
| control 3: long clusters (below price) | +1.65pp | [−2.10, +5.58] | 16/31 | INCONCLUSIVE |
| control 3: short clusters (above price) | +0.04pp | [−4.70, +4.11] | 21/38 | INCONCLUSIVE |
| control 4: floor raised to 1.5% | +0.78pp | [−3.24, +4.27] | 14/37 | INCONCLUSIVE |
| secondary: 72h window, matched | +3.03pp | [−0.35, +7.41] | 19/40 | INCONCLUSIVE |

**The confound is visible in the medians, and it is the whole effect.** A HOT bucket sits 2.25% from
price against 3.75% for a COLD one, and price spent 4.4 hours in it during the trailing week against
1.4. Liquidation clusters form where price lingers; price returns to where it lingers. Match those
two facts and 12.09pp becomes −0.16pp.

**Verdict discipline.** Every arm is INCONCLUSIVE rather than NOT SUPPORTED: the declared bar for
NOT SUPPORTED is a CI upper bound below +1pp, and 27 days of feed gives ±3-4pp. The honest statement
is *"the point estimate is zero, the naive effect is fully explained, and the study cannot yet
exclude a real effect smaller than ~3pp."* Re-runnable for free as the archive grows; at the current
rate ~6 months buys roughly half the width.

### Predictions, scored

1. "NOT SUPPORTED; the unmatched gap will be clearly positive and vanish on matching" — **the
   substance held exactly** (+12.09 → −0.16), the verdict word did not: the window is too short to
   reach NOT SUPPORTED.
2. "The shuffled control carries part of what remains" — nothing remained to carry; the shuffle is
   itself negative (−3.51pp).
3. "If anything survives it is the short-cluster side in this rising window" — **wrong**: the short
   side is the flatter of the two (+0.04pp vs +1.65pp for long clusters).
4. "Time-to-touch indistinguishable" — not separately computed; the 24h/72h reach rates move
   together (HOT 41.7→68.5%, COLD 29.6→53.3%), which carries the same information.

### What this means for the overlay

The bands stay as they are, and the copy stays as it is: the measured use is **stop placement** and
reading the tape, not targets. A "price is drawn to liquidity" reading has no support here — the
apparent pull is the ordinary tendency of price to revisit where it has been. That was the ninth
time a level-selection claim reduced to distance-and-occupancy ([[level-chart-lines]]).

---

## Addendum, pre-declared 2026-09-20: the PROJECTED map — the version with a mechanism

User: *"It doesn't make sense for liquidation price to be some magnet. Why would it be, it's a
historical price."* Correct, and it identifies what the test above did NOT cover. A past print is a
price where something happened; nothing rests there. The folklore's actual claim is about
**projected** clusters — where CURRENT leveraged positions would be liquidated. Those are real
future involuntary market orders at known prices, which is a mechanism ("stop hunting"), unlike a
historical print.

[[liquidation-heatmap-forward]] measured whether that projection knows where liquidations PRINT
(it does not, beyond a generic distance profile). It did not measure whether price MOVES toward the
projected levels. That is this test.

**Construction**, same harness as above (`liq_magnet_test.report_all`), one substitution:

- Labels come from the OI-derived forward map (`liq_heatmap.cluster_states`: OI increases attributed
  to the prevailing price, spread over 10/25/50/100× at 40/30/20/10, removed when price trades
  through them) instead of from the observed archive.
- **Candidates are now every 0.25% bucket between 0.5% and 10% from price, visited or not** — a
  projected level ahead of price is exactly the interesting case, so requiring prior occupancy would
  define the hypothesis away. Occupancy stays in the matching, with unvisited buckets as their own
  stratum.
- HOT = top decile of projected notional among that event's candidates; COLD = bottom half.
- Outcome, strata, CIs, consistency and verdict bars are unchanged (REAL ≥ +3pp, CI lower > +1pp,
  ≥ 70% symbol-weeks, must survive shuffled labels).

**Prediction:** fails, for the reason [[liquidation-heatmap-forward]] already established — projected
levels sit at fixed fractions (1/leverage) from recent price, so once distance is matched there is
nothing left that is specific to this coin's positions. I expect a positive UNMATCHED gap again
(projections cluster near price) collapsing to under +1pp matched, and the shuffled control to
reproduce most of whatever remains.

### RESULT (projected map) — no verdict; the one positive point estimate in this arc, inside noise

`ml-training/liq_magnet_forward_test.py`, same scoring code as above (`liq_magnet_test.report_all`).
1,070 events, 48,160 candidate buckets (8,560 HOT / 39,600 COLD).

| arm | gap in P(reached within 24h) | 95% CI | symbol-weeks | verdict |
|---|---:|---|---:|---|
| **matched (distance × occupancy)** | **+3.69pp** | [−5.37, +11.05] | 26/40 | INCONCLUSIVE |
| unmatched, for comparison | **−14.03pp** | [−21.55, −5.52] | 13/40 | NOT SUPPORTED |
| control 2: shuffled labels, matched | +0.83pp | [−7.85, +11.02] | 21/40 | INCONCLUSIVE |
| control 3: projected long clusters (below) | +3.26pp | [−1.64, +7.04] | 17/40 | INCONCLUSIVE |
| control 3: projected short clusters (above) | −0.18pp | [−8.86, +5.35] | 4/25 | INCONCLUSIVE |
| control 4: floor raised to 1.5% | +4.50pp | [−4.08, +11.79] | 28/39 | INCONCLUSIVE |
| secondary: 72h window, matched | +3.49pp | [−10.98, +14.21] | 24/40 | INCONCLUSIVE |

**The naive direction INVERTS versus the observed map**: projected clusters are reached *less* often
(15.8% vs 29.8%), because they sit further away (median 5.75% vs 4.00%) and at prices the market has
not traded — **71% of HOT buckets have zero trailing occupancy against 26% of COLD ones**. That is
the projection working as designed: it points ahead of price, not behind it.

**Why the matched estimate is weak evidence despite clearing +3pp.** It fails two of the three
criteria (CI lower −5.37, well under +1pp; 26/40 symbol-weeks, under 70%), the shuffled control sits
at +0.83pp with an overlapping interval, and the matching is doing heavy lifting: only 61 of 89
strata carry both arms at ≥20 rows, covering 70% of rows, and the arms differ sharply on the very
axis being matched. A +3.69pp point estimate with a ±8pp interval on a 27-day window is a **lead at
best**, and the honest reading is that this design cannot answer the question yet.

**Predictions, scored:** I predicted a positive unmatched gap collapsing under matching — **wrong on
both halves**. The unmatched gap is strongly *negative*, and matching moves the estimate *up*, not
down. The shuffled control did not reproduce it either. My reasoning (projections sit at fixed
fractions from price) was right about the mechanism and wrong about its sign in the data.

**Nothing ships, and the overlay does not gain a forward layer.** Two independent reasons: the
projection carries no symbol-specific information about where liquidations print
([[liquidation-heatmap-forward]]), and this test cannot distinguish +3.69pp from zero. What would
settle it is the same thing as everywhere else here — more of the box's own feed. Re-run this file
in ~6 months; the interval roughly halves.
