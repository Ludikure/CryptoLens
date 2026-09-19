# Pre-declared: does trading the BREAKOUT of a trendline / channel make money?

**Status: RESULT IN — NOT SUPPORTED (2026-09-18). Pre-declaration committed at `93c69d8` before any
number in the RESULT section was computed; two post-hoc amendments are labelled as such.**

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

## RESULT (2026-09-18) — NOT SUPPORTED. Breakouts do not pay net, and the line subtracts.

`python3 channel_breakout_test.py` (as pre-declared) and `--amended` (two post-hoc corrections,
below). 24 symbols, 2020-01 → 2026-06, ~9,400 `channel` breakouts per side, 13 half-year
periods. All CIs are the WIDER cluster bootstrap, which was the calendar-WEEK one every time —
breakouts cluster in time, as assumed. Numbers below are the pre-declared run; A1 moves
nothing past the third decimal.

### Q1 — does mechanical breakout trading make money? FAIL on both sides (G1, net)

| side | n | gross R | net R | 95% CI | periods > 0 |
|---|---:|---:|---:|---|---:|
| LONG `channel` | 9,413 | +0.0104 | **−0.0262** | [−0.095, +0.047] | 7/13 |
| LONG `horizontal` | 6,848 | +0.0500 | +0.0122 | [−0.071, +0.096] | 6/13 |
| LONG take-all | 290,432 | −0.0061 | −0.0415 | [−0.099, +0.011] | |
| SHORT `channel` | 9,405 | +0.0899 | **+0.0547** | [−0.026, +0.134] | 6/13 |
| SHORT `horizontal` | 6,840 | +0.1002 | +0.0665 | [−0.041, +0.170] | 7/13 |
| SHORT take-all | 290,432 | +0.0482 | +0.0128 | [−0.045, +0.076] | |

LONG breakouts gross one hundredth of an R and the fee takes three times that. SHORT has a
positive point estimate — consistent with the short head being the project's only shippable
one, and with a sample whose take-all SHORT is itself positive — but the CI spans zero and it
is positive in 6 of 13 periods. Neither side is distinguishable from nothing. G2/G3 agree in
sign and are worse on LONG (−0.080, −0.044), in line with [[stop-target-joint]]'s monotone R:R
gradient.

### Q2 — does the drawn line add anything? NOT SUPPORTED

| contrast (G1) | LONG | SHORT |
|---|---|---|
| `channel − horizontal` | **−0.0385** [−0.088, +0.010], 4/13 → NOT SUPPORTED | −0.0117 [−0.070, +0.046], 8/13 → INCONCLUSIVE |
| `channel − randslope` | **−0.0278** [−0.060, +0.004], 3/13 → NOT SUPPORTED | −0.0099 [−0.049, +0.029], 5/13 → INCONCLUSIVE |

**`channel` is below `horizontal` AND below `randslope` in all 6 side × geometry cells — 12 of
12 contrasts negative.** A close above the last swing high beats a close above the line drawn
through the last two. Same finding as [[level-trend-channels]] from the other direction: the
pivot does the work, the fitted slope subtracts, and a random slope is at least as good.

### The user's exact pattern is the WORST subset

| subset (G1) | LONG net | SHORT net |
|---|---|---|
| line sloping AGAINST the break (falling resistance broken up / rising support broken down) | **−0.0424** (n 7,811, 6/13) | +0.0529 (n 7,974, 7/13) |
| line sloping WITH the break | +0.0527 (n 1,602) | +0.0651 (n 1,431) |
| true channel (both lines same slope) | +0.0065 | +0.0398 |
| against-the-break AND true channel (the 2026-09-18 chart) | −0.0058 | +0.0309 |

83-85% of trendline breaks are of the chart's kind, because a falling line is crossed by price
merely going SIDEWAYS — time breaks it, not strength. The break is cheap and says little. Only
25% of `channel` events coincide with a `horizontal` event: a falling line sits BELOW its anchor
pivot, so it fires earlier than the swing-high break, and the earlier entry is the plausible
(unmeasured) source of the −0.04R.

### The momentum-matched control — and a defect in my own pre-declaration

As pre-declared the contrast read `channel − matched` = **+0.139R** LONG / **+0.200R** SHORT,
"magnitude PASS" — which would have been the headline: *breakouts beat equally strong bars*.
It was an artifact. The tell was the control's own mean, −0.199R against a take-all of −0.042R.

**The pre-declared control excluded bars within 4 bars EITHER side of an event. Excluding the
bars BEFORE an event is selection on the future**: those bars' forward windows contain the
breakout itself, so dropping them strips the control of exactly its best outcomes and flatters
every event arm. With the exclusion made forward-only (`[event, event+3]`, amendment A2):

| `channel − matched` (G1) | as pre-declared | amended |
|---|---|---|
| LONG | +0.1389 [+0.067, +0.213] | **−0.0224** [−0.093, +0.051] |
| SHORT | +0.2005 [+0.121, +0.282] | **+0.0181** [−0.061, +0.097] |
| control mean LONG / SHORT | −0.199 / −0.148 | −0.037 / +0.031 |

So a breakout bar is indistinguishable from any other bar with the same 1-bar and 6-bar
momentum. The amended figure is post-hoc and is labelled as such; it does not alter the Q2
verdict, which already failed on `channel − horizontal`. **Standing note: an exclusion window
around events must never extend BEFORE them — and a control whose mean sits far from take-all
is a defect until shown otherwise.**

Amendment A1: `vision_backfill/klines_long/ICPUSDT.csv` is flat-filled at 6.44 from 2022-06-10
to 2022-08-27 (338 4H bars, feature price up to 21% away). 1,062 bars >1% off across all
symbols (0.37%) are dropped in `--amended`; no number moves past the third decimal. **This
defect is in the shared path file and is present in every `_payoff` result that includes ICP.**

### Predictions scored

1. LONG gross-positive / net-zero, SHORT net-negative, Q1 fails both, LONG narrowly — **half
   held.** LONG exactly as predicted (+0.010 gross, −0.026 net). SHORT's sign was wrong
   (+0.055) and it, not LONG, is the side closer to passing.
2. `channel ≈ horizontal ≈ randslope` within ±0.02R — **half held.** True on SHORT; on LONG the
   slope is worse than that (−0.039, −0.028). Second test in a row where "the slope carries
   nothing" understated it.
3. Momentum explains the continuation — **held, but only after fixing my own control**; as
   pre-declared it failed loudly.
4. The descending-resistance subset is no better — **held**; it is the worst LONG subset.

### What this does and does not say

It says a mechanical "enter on the 4H close beyond the line, 2 ATR stop, ride to 3R or 72h"
does not clear fees on 24 large caps over six years, that the line is worse than the swing
high it is drawn from, and that the chart pattern which prompted the test is the weakest
variant. It does NOT test a discretionary trader's selection among breakouts, a trailing exit,
or pyramiding (the structures [[strategy-variance-harvest]] found positive), and its market
fill carries no slippage. **No code change**; a channel overlay or a breakout trigger would
make the product worse. Research-layer only, no redeploy.
