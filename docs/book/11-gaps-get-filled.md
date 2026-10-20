# Chapter 11 — "Gaps get filled"

Three generations have said it. Schabacker named the gap types in 1930; Nison wrote that
"windows become support and resistance"; the ICT school's fair-value gap is the same claim with a
three-candle definition; and crypto traders repeat that "95% of CME gaps fill" without anyone having
sourced the study, because there is none. Both crypto forms were tested with the same question: does
price return to the gap more often than it returns to a level of the same size that nobody is watching?

## The CME weekend gap

Bitcoin futures on the CME stop trading on Friday afternoon and reopen Sunday evening (Chicago time).
Spot trades through the weekend, so the futures chart reopens on Sunday evening with a gap. The test used spot
prices at the CME close and reopen hours as the proxy (the futures gap is this plus a change in basis,
a few basis points), on BTC and ETH, 2020 through 2025, 213 and 245 weekends with a gap of at least
half a percent. The control: weekday moves over the same 49 hours (Monday 16:00 to Wednesday 17:00
Chicago, and so on), graded identically, matched to the weekend gaps by size.

| BTC, |gap| ≥ 0.5% | weekend gap revisited | same-size weekday move revisited | difference |
|---|---|---|---|---|
| within 24h | 48.8% | 26.6% | **+9.5pp** [+2.9, +15.9] |
| within 72h | 66.2% | 42.6% | **+10.3pp** [+4.3, +16.2] |
| **within 7 days** | 74.6% | 61.8% | **+1.7pp** [−4.1, +7.5] |
| within 30 days | 86.4% | 77.7% | +1.7pp |
| median time to the revisit | 17 hours | 39 hours | |

ETH is the same shape (+10.4 and +10.5 points at 24 and 72 hours, +7.1 at a week, +3.1 at a month). The
raw "95%" is not reached at 30 days on either coin; 86% is.

![Figure 5. Share of gaps revisited within each horizon: the CME weekend gap against a weekday move of the same size (BTC and ETH, gaps of at least 0.5%). The folklore's 95% is not reached in a month.](figures/f11_gap_fill.png)

So the folklore has a true half and a useless half. True: the first days of the week revisit the Friday
close about ten points more often than a weekday move of the same size — a thin weekend move has a
reverting component in its *path*. Useless: by a week the difference is two points on BTC and seven on
ETH, under the ten-point bar either would need; the close-to-close return over 72 hours is no different
from a weekday's (the mean actually runs *with* the gap, the median against it — the fat-tail split
again); and fading the gap at the reopen, with the fill as the target and a stop one gap-width beyond,
**loses −0.34R on BTC and −0.19R on ETH, with a median outcome of −1R**, because the stop is hit before
the fill in most of the cases that eventually do fill. The gap fills, and you are stopped out before it
does.

## The fair-value gap

A bullish fair-value gap is three 4-hour candles where the third's low is above the first's high — a
"displacement" bar in the middle has left an untraded zone. The ICT claim is that price returns to the
zone (to its midpoint, the "consequent encroachment") and that the zone acts as support. 39,551 such gaps
of at least a tenth of an ATR on 24 coins, 20,116 bullish and 19,435 bearish, 313 weeks. The control: a
level at the same relative distance from the close, on a bar with the same one- and six-bar displacement
and no gap in it.

| | bullish FVG midpoint touched | matched level touched | difference |
|---|---|---|---|
| within 24h | 63.7% | 63.2% | +0.4pp [−1.5, +2.3] |
| **within 72h** | 78.1% | 78.2% | **−0.0pp** [−1.8, +1.7] |
| within 7 days | 85.8% | 85.9% | 0.0 |
| within 30 days | 93.1% | 92.9% | +0.1 |

Bearish gaps: 75.3% vs 74.3% at 72 hours, +1.0pp [−1.0, +3.0]. "FVGs get filled" is numerically true —
three in four are revisited within three days, nine in ten within a month — and it is exactly as true of
a price the same distance from a bar with the same displacement that has no gap in it. The fair-value gap
is not a level. Bullish: not supported; bearish: inconclusive at a one-point excess.

## The one trade in the level family that did not lose to its control

The ICT entry is a resting limit at the gap's midpoint. Tested through the simulator — wait up to 72
hours for the fill, hold 72 hours, 2-ATR stop, 6-ATR target, net of fees, scored per *opportunity* so an
unfilled order counts as zero — against the same limit at the same depth on a matched bar:

| limit at the FVG midpoint | n | filled | net R per opportunity | half-years positive | vs matched random limit |
|---|---|---|---|---|---|
| **bullish, long** | 20,072 | 76% | **+0.038R** [−0.018, +0.094] | **8 of 12** | **+0.036R** [+0.006, +0.067] |
| bearish, short | 19,374 | 74% | −0.010R | 3 of 12 | +0.010R [−0.020, +0.041] |

Every other visible-level limit in this book either lost to its control (the channel rails, by 0.05–0.08R)
or matched it within noise (the flip retest, the pattern throwback). This one beats it, on
the long side, with an interval clear of zero, in eight of twelve half-years. Its absolute return still
includes zero and its bearish mirror is flat, so it is a lead under the bar, not a result. The reading
that makes sense of it is not about gaps: the midpoint of a bullish FVG is the middle of a strong up bar's
range, so a limit there is a mechanical pullback-into-an-impulse entry — the pattern Adam Grimes calls
the quintessential trend trade — and Chapter 15 tests it under that name.

## What the chapter settles

Weekend gaps are revisited sooner, not more, and not profitably. Fair-value gaps are revisited as often
as any price the same distance away. Nison's windows, twenty-five years later, are the same claim, and
it would have had the same answer.
