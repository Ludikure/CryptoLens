# Pre-declared: does a forward liquidation heatmap predict where liquidations actually print?

**Status: DONE (2026-09-19), pre-declared at `1e0541a` before any number was computed.
Result: the forward map scores 2.23× — and ANOTHER COIN'S MAP pasted onto the same chart scores
2.05×. Where the two disagree the coin's own map wins 1.08× [0.61, 1.78], 16 of 38 symbol-weeks.
The skill is in the generic distance profile, not in knowing where this coin's positions sit.
NOT SUPPORTED on control 4. The one-line prior-7d-extreme rule (2.75×) beats the whole model.**

Related: [[liquidation-map]] (the observed-side characterisation this builds on), [[level-chart-lines]],
[[rejected-hypotheses]], [[edge-methodology]].

User, 2026-09-19: *"Can we build both forward looking and backward looking one and then we could
actually see how accurate forward looking one is."* That is the test commercial heatmaps never
publish: Coinglass and peers **assume** a leverage mix and **assume** entry prices from open-interest
changes, and have no ground truth to check the result against. The box records per-event forced
liquidations, so the estimate can be graded against what actually happened.

## Data (all from the box, exported 2026-09-19)

- `oi_snapshots` — 78,230 rows, 10 symbols (BTC, ETH, SOL, XRP, ADA, DOGE, BNB, LINK, AVAX, LTC),
  2026-06-03 → 2026-09-19, **median cadence 21 min**: open interest, mark price, funding, long %.
- `liquidations` — 113,718 events for the same 10 symbols, **2026-08-23 → 2026-09-19** (the feed's
  start date is the binding constraint: 27 days), each with side, price, qty, notional.
- `candles` 1h for the same symbols — the price path, for time-at-price occupancy.

**Known data limits, stated in advance:** Binance throttles the forced-liquidation stream to ~1
message/sec/symbol, so observed notional is a **lower bound** and the map is reliable about WHERE,
not HOW MUCH. `long_percent` is an account ratio, not a notional ratio. A 21-min OI cadence cannot
see intra-interval entries.

## The forward map (the estimate being graded)

Built only from information available at time T. For each consecutive pair of OI snapshots up to T:

1. `dOI = OI(t) − OI(t−1)` in base units. Only **increases** create positions; the entry price is
   the mean of the two marks.
2. The new OI splits long/short by `long_percent(t)` (**primary**) or 50/50 (**secondary**).
3. Each side's new notional is spread over a fixed leverage mix, declared here and not tuned:
   **10× 40%, 25× 30%, 50× 20%, 100× 10%**. A long entered at P with leverage L is projected to
   liquidate at `P × (1 − 1/L)`, a short at `P × (1 + 1/L)` (maintenance margin ignored — it is
   small next to 1/L).
4. **Removal**, both rules pre-declared: (a) when price trades through a projected level, that
   cluster is gone (it liquidated); (b) when OI falls, every surviving cluster is scaled down
   pro-rata (we cannot know which positions closed).
5. Output: estimated live liquidation notional per **0.25%-wide price bucket**, within ±10% of price.

## The backward map (ground truth)

Observed liquidation notional per identical 0.25% bucket over the **next 24h** (primary) / **72h**
(secondary) after T, long and short liquidations kept separate.

## Scoring — the question and its controls

Liquidations happen where price goes, so a raw overlap would mostly measure the price path. The
test therefore runs **within the buckets price actually visited** in the scoring window, and uses the
[[liquidation-map]] intensity metric: liquidation notional per unit of time spent in the bucket.

    intensity(bucket) = liq notional share / time-at-price share

**Primary statistic:** the intensity ratio between buckets the forward map calls HOT (top decile of
estimated notional) and buckets it calls COLD (bottom half), among visited buckets only.

**Controls, each of which must be beaten:**
1. **Distance-from-price** — hot buckets sit nearer price; the ratio is recomputed within
   distance-from-price deciles, and the map must keep its advantage.
2. **Time-at-price occupancy** — already in the denominator, and reported raw as a sanity check.
3. **The prior-7-day extreme rule** — the known 30-40× structural fact. The map must add lift
   *over* it, tested on the subset of buckets that rule does NOT flag.
4. **Shuffled map** — the same forward map applied to a different symbol, same timestamp.

**Evaluation grid:** every 4h from 2026-08-23 to 2026-09-19, 10 symbols (~1,600 events). CIs are the
wider of symbol- and calendar-day cluster bootstraps, and consistency is counted over symbol-weeks.

**Verdict bars, declared now:**
- **REAL** — hot/cold intensity ratio ≥ **1.5×**, CI lower > 1.2, positive in ≥ 70% of symbol-weeks,
  AND the advantage survives control 1 and adds over control 3.
- **NOT SUPPORTED** — CI upper < 1.2×.
- Anything else is INCONCLUSIVE. A ratio near 1.0 means the map knows nothing the price path and the
  distance to price do not already say.

Secondary, reported without a bar: the ratio by leverage tier (which assumed leverage, if any, lands
nearest the truth); 72h window; the 50/50 split variant; and calibration — realized notional by
decile of estimated notional.

## Predictions (recorded before running)

1. The forward map **fails**: ratio 1.0-1.3, driven mostly by distance-from-price, NOT SUPPORTED.
   The leverage mix is invented and the 21-min cadence cannot locate entries.
2. The prior-7-day extreme rule beats the OI-derived map — a one-line rule beating the elaborate one,
   as in every level test here so far.
3. If any tier fits better than the others it will be the **low**-leverage end (10-25×), because
   high-leverage clusters sit so close to entry that they are consumed within minutes and never
   survive to be predicted.
4. The backward map is worth shipping regardless of this result; it is observed fact, not a model.

## RESULT — the forward map is a distance profile, not a position map

`ml-training/liq_heatmap.py`. Window 2026-08-23 → 2026-09-19 (the liquidation feed's own start),
10 symbols, 113,718 observed liquidations, $2.5B notional. 1,534 events on the 4h grid, 30,695
visited buckets, 19,015 scored. Overlapping 24h windows mean one liquidation can appear in up to
six events — hence the symbol- and day-clustered CIs.

| test | ratio (liq $ per hour spent, HOT ÷ COLD) | 95% CI | symbol-weeks | verdict |
|---|---:|---|---:|---|
| **PRIMARY** forward map (OI deltas + leverage mix) | **2.23×** | [1.77, 2.68] | 39/40 | passes its own bar |
| CONTROL 3 the one-line prior-7d-extreme rule | **2.75×** | [1.76, 4.70] | 39/40 | **beats the model** |
| CONTROL 3b the map, inside the 7d range only | 1.97× | [1.58, 2.42] | 37/40 | survives |
| **CONTROL 4** the SAME map on a DIFFERENT coin | **2.05×** | [1.66, 2.50] | 40/40 | **kills it** |
| CONTROL 4b where the two maps disagree, own vs other | **1.08×** | [0.61, 1.78] | 16/38 | coin flip |

**The verdict is NOT SUPPORTED, on control 4, exactly as the pre-declaration required ("each of
which must be beaten").** A map built from another coin's open interest, pasted onto this coin's
chart at the same timestamps, is worth 2.05× against the real map's 2.23×. When the two disagree —
the only place symbol-specific knowledge can show up — the coin's own map wins 1.08×, inside noise,
in 16 of 38 symbol-weeks. Everything the model appears to know is the *shape*: leveraged positions
liquidate at 1%, 2%, 4% and 10% from where they were opened, and price has been in a similar place
recently on every coin, so those distances are hot everywhere at once.

Control 1 says the same thing more quietly: inside distance-from-price bands the lift is 1.09-1.94×
with no ordering (1.22 / 1.58 / 1.80 / 1.09 / 1.94), i.e. it is not a clean residual effect.

**Calibration is real but shallow** — observed liquidation $/hour by decile of the estimate: 0.46,
0.44, 0.57, 0.85, 0.73, 0.88, 1.30, 1.29, 1.49, **1.95**× the average bucket. Monotone over the
top half, which is why the naive number looks good.

**Secondary.** Single-tier maps: 25× 2.24, 50× 1.89, 10× 1.71, 100× 1.33 — the highest leverage is
the worst, consistent with those clusters being consumed within minutes of being created. The
long/short split assumption is **irrelevant**: replacing `long_percent` with a flat 50/50 gives
2.23×, identical to three decimals of the primary — the one input that could have been
symbol-specific contributes nothing.

### Predictions, scored

1. "Ratio 1.0-1.3, NOT SUPPORTED" — **half wrong**: the magnitude is 2.23×, far above what I
   expected. The substance held: no symbol-specific value. The naive statistic would have shipped
   this; the shuffle control is the only reason it did not.
2. "The 7d-extreme rule beats it" — **held** (2.75× vs 2.23×), as in every level test here.
3. "Low tiers fit best" — **partly**: 25× best, 100× clearly worst, but 10× under 25×.
4. "The backward map is worth shipping regardless" — unchanged; it is observed fact.

### What this means for a heatmap feature

A Coinglass-style forward overlay would draw confident bands that this measurement says carry no
information about *this* coin beyond "positions liquidate at round fractions from recent price".
Shipping it would be shipping the illusion. The **observed** map — where cascades actually printed —
is data, and it plus the 7-day-extreme rule already carries the whole measured effect
([[liquidation-map]]: 30-40× intensity, replicated). That is the version worth putting on the chart.
