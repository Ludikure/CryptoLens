# Pre-declared: does trading the BREAKOUT of a trendline / channel make money?

**Status: PRE-DECLARATION. Written and committed before any number in the RESULT section was
computed.**

Related: [[level-trend-channels]], [[strategy-variance-harvest]], [[stop-target-joint]],
[[edge-methodology]], [[rejected-hypotheses]].

## Why this is not a repeat of [[level-trend-channels]]

That test (2026-08-28c) measured whether a sloped line **HOLDS** better than a horizontal one
— a bounce-quality measure. It never measured the P&L of trading the **break**, which is what
a chartist means by "riding the channel breakout", and which is the claim the user made from a
BTC 4H chart on 2026-09-18 (falling channel, upside break, "could have made thousands").

The vault gives the claim real prior support: continuation of an ESTABLISHED move mildly
persists (pyramiding +0.216R, breakout-reset re-entry +0.157R in [[strategy-variance-harvest]]).
So "breakouts make money" is plausible. What is unmeasured is (1) whether it survives fees on
a mechanical rule, and (2) whether the **drawn line** adds anything over the two cheaper
explanations — the pivot it passes through, and the momentum of the bar that broke it.

## The traps

1. **Hindsight construction.** The chart that prompted this was drawn after the break. Lines
   here are mechanical: the two most recent confirmed swing pivots of one kind (`LV.swings`,
   N=3), known only once pivot 2 CONFIRMS (p2+3). A line is **superseded** the moment a newer
   pivot of the same kind confirms — a live chartist redraws — and abandoned after
   `LV.MAX_LEVEL_AGE` (120 bars).
2. **The wrong control** (the 2026-08-28 lesson, three times over). A breakout bar is, by
   construction, a bar that closed strongly in one direction. If continuation exists it may be
   the MOMENTUM, not the line. And the line passes through a swing pivot, so it may be the
   PIVOT, not the slope. Both get their own control.
3. **Forking payoff geometry.** One primary geometry decides the verdict; two others are
   robustness only.
4. **Dependent observations.** Crypto breaks cluster in calendar time (BTC moves, every alt
   breaks the same day). CIs are cluster bootstraps by SYMBOL and by CALENDAR WEEK; the wider
   is the headline.

## Event definition

4H bars aggregated from the hourly path (`vision_backfill/klines_long`, 24 symbols, 2020-01 →
2026-07) on the 00:00 UTC grid. **Startup assertion:** the aggregated 4H close must equal the
feature export's `price` on shared timestamps, or the script refuses to run (detection and
simulation must be looking at the same bar).

For a resistance line through swing highs (p1,y1),(p2,y2): `L(j) = y2 + slope·(j − p2)`.
An **up-break** is the first bar `j` in the line's validity window with
`close[j] > L(j) + 0.5·ATR[j]` and `close[j−1] <= L(j−1) + 0.5·ATR[j−1]` (a genuine crossing,
`j−1 >= confirm`). Trade LONG. Mirror for support lines / down-breaks / SHORT. One event per
line. Near-vertical lines (|slope| > 0.5 ATR/bar) are dropped, as in 2026-08-28c.
`0.5 ATR` is `LV.BREAK_ATR`, unchanged from every previous level test.

## Arms

| arm | construction | isolates |
|---|---|---|
| `channel` | fitted line through the last two confirmed pivots | the claim |
| **`horizontal`** | SAME anchor pivot, slope 0 (same function, slope=0) | **the incumbent: "break of the last swing high/low"** |
| `randslope` | same anchor, slope drawn from the slopes seen so far | does the FITTED slope matter? |
| **`momentum-matched`** | non-event bars in the same symbol × half-year × 1-bar-return bin × 6-bar-return bin (returns in ATR, direction-signed; edges r1 `[0, .5, 1, 1.5, 2, 3]`, r6 `[-2, 0, 2, 4, 6]`), ≥4 bars from any event of any arm on that side, cells with ≥5 control bars; per-event excess = event − cell mean, coverage reported | **is it the line, or just the strong bar?** |
| `take-all` | every bar, same direction | the drift |

## Payoff

`_payoff.simulate`, `anchor='bar_close'`, `entry_mode='market'` (fill at the breakout bar's 4H
close), fee 0.171% round trip (module default; the user's measured 0.14% is lower, so this is
conservative), 72h time exit. Feature `price`/`atrPercent` from `csv_exports_v14`.

- **G1 — PRIMARY ("ride"): stop 2 ATR, target 6 ATR (3R).**
- G2 (robustness, the scanner's shape): stop 1 ATR, target 5 ATR (5R).
- G3 (robustness, a plain bracket): stop 2 ATR, target 3 ATR (1.5R).

LONG and SHORT are judged separately — crypto drift is asymmetric and the 2026-08-26 entry
found entry rules invert by side.

## Verdict rule (per side, on G1, net of fees)

Two separate questions, because the user's belief is really the first one:

**Q1 — does mechanical breakout trading make money at all?** `channel` net mean oppR > 0 with
the WIDER cluster CI's lower bound > 0, and positive in ≥ 70% of half-year periods (n ≥ 40).

**Q2 — does the drawn line add anything?** SUPPORTED only if ALL of:
- `channel − horizontal` ≥ **+0.02R**, CI lower bound > 0;
- `channel − momentum-matched` ≥ **+0.02R**, CI lower bound > 0;
- `channel > horizontal` in ≥ 70% of half-year periods (n ≥ 40 each arm).

CI upper bound under +0.02R → **NOT SUPPORTED**. CI spanning +0.02R → **INCONCLUSIVE**, never
"no effect". +0.02R is the same magnitude bar as [[stop-target-joint]].

## Pre-declared secondary cuts (reported, never decisive)

- **The user's exact pattern:** up-break of a DESCENDING resistance line (slope < 0); mirror =
  down-break of an ASCENDING support line.
- **A true channel:** the concurrent opposite line (last two pivots of the other kind) slopes
  the same way.
- Overlap: share of `channel` events that are the same bar as a `horizontal` event.

## Scope limits, stated in advance

Crypto only (no hourly stock paths exist in the repo). Surviving-symbol universe (24 large
caps). Market fill at the close with no slippage — optimistic on exactly the bars where
slippage is worst. No trailing exit: `_payoff` has none, and adding one inside this test would
be a second hypothesis riding on the first.

## Power, stated before running

A detection-only smoke test (three symbols, NO payoff computed) gives ~490 `channel` events per
side per full-history symbol and ~340 `horizontal`, so ~10k / ~7.5k events per side across 24
symbols. With per-trade sd ≈ 1.2R the naive se is ≈ 0.012R; a week-cluster design effect of
3-5 puts the honest se at ≈ 0.02-0.03R. **So Q1 can resolve an edge of ~±0.05R and no
finer, and a Q2 contrast near the +0.02R bar will likely land INCONCLUSIVE** unless the joint
resampling (the arms share weeks and often bars) tightens it. That outcome is reportable as
such and is not a null. Aggregated-4H-close vs feature-`price` parity on the same smoke test:
median 4.6e-04 — the figure `_payoff.py` documents for the correct anchor.

## Predictions, recorded before running

1. Q1: `channel` LONG is positive GROSS and roughly zero NET; SHORT is negative net. I expect
   Q1 to fail on both sides, LONG narrowly.
2. Q2: `channel ≈ horizontal ≈ randslope` within ±0.02R — the slope carries nothing, as it
   carried nothing for holds.
3. The momentum-matched control explains most of whatever continuation exists: events minus
   matched < +0.02R.
4. The descending-resistance subset (the user's chart) is no better than the full arm.

My record on these priors is mixed — prediction 1 of [[stop-target-joint]] was half wrong and
the 2026-08-28c prior was weaker than the result — so they are here to be scored, not trusted.

## RESULT

*(not yet run)*
