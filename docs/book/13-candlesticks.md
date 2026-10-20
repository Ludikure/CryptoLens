# Chapter 13 — Candlesticks

Steve Nison's 1991 book introduced Japanese candlestick patterns to Western traders (second edition 2001). It describes some two dozen one-to-five-bar shapes —
hammers, engulfing patterns, stars, dojis, harami, three white soldiers — each a reversal or continuation
signal, each to be read in context. Nison's own rule is that a candle needs *confirmation*: a prior
trend to reverse, or a Western indicator to agree. This chapter tests the set he describes, raw and
with his context rule, on 4-hour and daily bars for 24 coins over six years, and then on the market he wrote
about: sixty-three US stocks over seventeen years.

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
previous one closed. Those objects cannot exist here; they are tested on stocks at the end of the chapter. (His "windows become
support" is Chapter 11's fair-value gap, and had its answer there.)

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

## On Nison's own market

The same twenty-two definitions, plus the gap patterns a 24-hour market cannot form, were run on daily bars of
63 large US stocks from May 2009 to December 2025, with 68 other stocks from 2019 as a second sample. A real
gap is a session whose low is above the previous session's high, or the mirror; the gap patterns are the
morning and evening star with both bodies gapped away from the star, the abandoned baby, the rising and
falling window, and the upside and downside tasuki gap. The trade enters at the next session's open, so the
overnight gap is part of it, and a session that gaps through the stop fills at the open. The cost is 0.05%
a round trip, the hold five sessions, and the control and verdict rule are the crypto battery's.

| | US stocks, daily, 2009–2025 |
|---|---|
| events | 124,354 |
| cells judged | 64 |
| hit rate, bullish / bearish patterns | 54.7% / 45.5% (the stocks rose; against the base rate +1.3 / +1.0pp) |
| raw vs in-context, hit rate against the base rate | +1.0pp vs +1.8pp |
| excess R over the matched day, bullish / bearish | +0.04R / +0.02R |
| Reality Check across the battery | p = 0.040 |
| verdicts | 63 inconclusive, 1 not supported (falling window in context), **0 supported** |

The gap patterns are no better than the others. The rising window, 12,216 events, is +0.01R over its control;
the falling window −0.02R, and in context −0.09R, the one cell the data rules out. The both-gap stars and the
tasuki gaps have 52 to 173 events and are inconclusive; the abandoned baby occurred fifteen times in
seventeen years of 63 stocks.

On stocks, unlike crypto, the bullish and the bearish patterns *both* beat their control by a little, and
the battery-wide test rejects pure noise. Chapter 2's rule says a symmetric positive result is a pipeline
problem until shown otherwise, so it was checked. The detection uses nothing after the signal close, and the
entry is the next open. What the declared control did not match is the ten-session leg every reversal
pattern follows. Matching that too — a post-hoc diagnostic, labelled as one — takes the bearish side from
+0.017R to +0.006R and the bullish from +0.035R to +0.027R, and the cells with an interval clear of zero from
sixteen to three. US stocks are known to give back part of a week's move over the following week. A candle
drawn at the end of a down week is a marker for that week, and the effect belongs to the week.

## Reading candlesticks after this

A candlestick is a picture of one bar's open, high, low and close. On a market where the next bar's
direction is a coin flip, the shape of the last one carries no information about it, and the shape of the
last three carries a few points in rare configurations that a battery-wide correction does not confirm.
On the stocks Nison wrote about, over seventeen years, the result is the same with one footnote: what is
left is the short-term reversal of the leg the pattern sits on, which no candle is needed to see. The
patterns are real as descriptions — the shapes exist, in the frequencies the books say — and that is all
they are.
