# Chapter 13 — Candlesticks

Steve Nison's 1991 book introduced Japanese candlestick patterns to Western traders (second edition 2001). It describes some two dozen one-to-five-bar shapes —
hammers, engulfing patterns, stars, dojis, harami, three white soldiers — each a reversal or continuation
signal, each to be read in context. Nison's own rule is that a candle needs *confirmation*: a prior
trend to reverse, or a Western indicator to agree. This chapter tests the set he describes, raw and
with his context rule, on 4-hour and daily bars for 24 coins over six years.

## The battery

Twenty-two patterns, defined mechanically the way charting libraries define them (body sizes relative to
a ten-bar average, shadows relative to the body, dojis at a tenth of the range), each with its canonical
side. Two arms per pattern: every occurrence, and only those after a prior leg of at least two ATR
against a reversal pattern or with a continuation one. Two outcomes: the direction of price 72 hours
(4H) or three days (daily) later against the base rate for that coin and half-year, and a trade at the
pattern's close — 2-ATR stop, 6-ATR target, 72 hours, net of fees — against the momentum-matched control:
all other bars of that coin in that half-year with the same one- and six-bar displacement (the event bar
itself excluded). 111,314 pattern events. Holm across the cells and a Reality Check across the battery.

A third of Nison's patterns are built on gaps between candles — tasuki, gapping plays, side-by-side white
lines, upside-gap two crows — and gaps do not occur on a 24-hour market whose candles open where the
previous one closed. Those objects cannot exist here and were not tested. (His "windows become support"
is Chapter 11's fair-value gap, and had its answer there.)

## The result

| | |
|---|---|
| events | 111,314 (95,919 on 4H, 15,395 daily) |
| cells judged (≥ 50 events in ≥ 30 weeks) | 91 |
| **event-weighted probability the pattern was right at 72h / 3 days** | **50.06%** |
| cells within three points of their base rate | 63 of 91 |
| cells with at least 1,000 events: range of hit rates | 47.1% – 53.5% |
| cells with at least 1,000 events: excess return vs matched control | −0.09R to +0.07R |
| smallest Holm-adjusted p-value | 0.27 |
| Reality Check across the battery | p = 0.068 |
| raw arm vs Nison's in-context arm, mean hit rate | 50.3% vs 50.1% |
| verdicts | 90 inconclusive, 1 not supported, **0 supported** |

![Figure 7. Probability of the pattern's direction across the judged candlestick cells: a distribution centred on a coin flip, none past the 55% bar.](figures/f13_candles_hist.png)

The common patterns are at chance on tens of thousands of events each, on both timeframes, raw and in
context, by direction and through a stop:

| pattern (4H, raw) | n | right at 72h | vs base | excess R |
|---|---|---|---|---|
| bullish engulfing | 11,794 | 50.8% | +1.7pp | +0.02R |
| bearish engulfing | 12,609 | 50.9% | +1.0pp | −0.03R |
| hammer | 4,798 | 50.0% | +0.5pp | −0.04R |
| shooting star | 3,252 | 50.9% | +1.0pp | −0.01R |
| tweezers bottom / top | 10,544 / 11,510 | 48.7% / 51.6% | −0.4 / +1.8pp | +0.01 / 0.00R |
| doji after a down leg / up leg | 4,891 / 4,708 | 48.5% / 51.1% | −0.5 / +1.2pp | −0.01 / 0.00R |
| harami, bullish / bearish | 1,857 / 1,856 | 52.5% / 51.8% | +3.6 / +2.3pp | +0.05 / −0.02R |

Nison's context rule is central to his method. In this crypto sample, a mechanical version of it — a
prior leg of two ATR in the required direction — did not improve the hit rate: patterns with that context
were right 50.1% of the time, patterns anywhere 50.3%. A discretionary reader applying context by eye was
not tested and could do differently.

## The two cells that stand out, and what the battery says about them

| cell | n | right | vs base | excess R |
|---|---|---|---|---|
| three white soldiers, 4H | 170 | 60.6% [51.9, 68.6] | +9.3pp | **+0.44R** [+0.17, +0.70] |
| three black crows, 4H | 186 | 45.7% | −6.2pp | +0.09R |
| long-legged doji after a down leg, daily | 133 | 63.9% [52.9, 73.9] | +14.0pp | **+0.44R** [+0.15, +0.72] |

Two rare three-bar objects with excess returns whose intervals clear zero. Each has a Holm-adjusted
p-value of 1.0 on direction, and together they produce the battery's Reality Check of 0.068: the best of
91 cells is at the edge of what 91 cells of these sizes produce by chance. They are leads, not results,
and the soldiers-versus-crows pair has a shape worth remembering for Chapter 15: three strong up bars
*continue* and three strong down bars *reverse* in direction — though not in R, and the five-bar streaks of
Chapter 15 continue in both directions: the longer the streak, the more it continues.

## The leak this battery caught

The first run of this battery grouped the hourly data into days from 01:00 to 01:00 UTC rather than
midnight to midnight, and mapped each daily pattern to the 4-hour bar that closes at midnight. One hour
of the pattern's own confirmation therefore fell *after* the simulated entry. Every daily cell — bullish
belt-hold +1.55R, bearish belt-hold +1.38R, every other daily pattern between +0.5 and +1.6R — read
between half and one and a half units of risk in excess of its control. Both sides. The fix took a
line; the corrected daily side means are −0.02R and +0.02R. It is in this book as the clearest example of
Chapter 2's fingerprint rule: a signal that pays the bullish and the bearish version of a symmetric test
equally is telling you about your pipeline, not about the market.

## Reading candlesticks after this

A candlestick is a picture of one bar's open, high, low and close. On a market where the next bar's
direction is a coin flip, the shape of the last one carries no information about it, and the shape of the
last three carries a few points in rare configurations that a battery-wide correction does not confirm.
The patterns are real as descriptions — the shapes exist, in the frequencies the books say — and that is
all they are.
