# Chapter 14 — Chart patterns as objects

Head and shoulders, double tops, triangles, rectangles, broadening formations. Schabacker named them in
1930, Edwards and Magee codified them in 1948, and Thomas Bulkowski's *Encyclopedia of Chart Patterns* —
76 of them in the third edition, each with failure rates, average moves and "busted pattern" statistics on
twenty-eight years of US stocks (1991–2019) — is the most statistical book in the canon. What its statistics do not include is a control group: a comparison with how a same-size breakout
from no pattern behaves. That comparison is what this chapter adds, first on crypto and then on US stocks
over seventeen years, his own market.

Testing patterns requires detecting them objectively. The method here is Lo, Mamaysky and Wang's (2000):
smooth the closes with a kernel regression over a rolling 35-bar window, find the local extrema of the
smoothed curve, and classify every run of five consecutive extrema by their published definitions — a
head-and-shoulders is three maxima with the middle highest and the outer two within 1.5% of each other,
separated by two minima within 1.5%; a rectangle is tops within 0.75%, bottoms within 0.75%; and so on.
Ten patterns, 24 coins, 4-hour and daily bars, plus three trades per pattern: the breakout at completion,
the throwback retest (a resting limit at the pattern's level, Bulkowski's preferred entry), and the busted
pattern (if the breakout closes back through the level within five bars, trade the other way — one
of his three methods).

## The breakout trade

| 4H, breakout at completion | n | right at 72h | vs base | net R | vs matched bar |
|---|---|---|---|---|---|
| head-and-shoulders, short | 1,149 | 52.6% | +2.7pp | +0.13 | +0.15 [−0.02, +0.32] |
| inverse head-and-shoulders, long | 1,109 | 50.1% | 0.0 | +0.03 | +0.06 |
| double top, short / double bottom, long | 938 / 929 | 51.7% / 45.9% | +2.1 / −3.3 | −0.11 / −0.11 | −0.08 / −0.06 |
| broadening top, short / bottom, long | 719 / 793 | 54.5% / 47.4% | +4.8 / −1.4 | +0.05 / −0.07 | +0.07 / −0.03 |
| triangle top, break down / up | 705 / 183 | 50.9% / 47.0% | 0.0 / −2.5 | +0.16 / −0.04 | +0.11 / −0.05 |
| triangle bottom, break up / down | 647 / 244 | 46.7% / 47.5% | −3.4 / −3.8 | +0.01 / +0.11 | 0.00 / +0.05 |
| **rectangle top, break down** | 150 | 60.0% [49.7, 69.8] | +10.8 | +0.46 | **+0.47 [+0.14, +0.80]** |
| **rectangle bottom, break down** | 99 | 61.6% [47.2, 73.8] | +12.5 | +0.47 | **+0.53 [+0.02, +1.06]** |
| rectangle top / bottom, break up | 88 / 152 | 46.6% / 55.9% | −5.0 / +4.8 | −0.03 / +0.19 | 0.00 / +0.19 |
| daily broadening bottom, long | 136 | 38.2% | −10.2 | −0.38 | **−0.33 [−0.51, −0.13]** → not supported |

Head-and-shoulders, the most famous pattern in the canon, leans +0.15R on 1,149 events with the interval
across zero and a 52.6% hit rate. Double tops and bottoms lose a little. Daily broadening bottoms lose
decisively. The only cells clear of zero are the downside breaks of tight 4-hour rectangles, on 150 and 99
events, at a 60–62% hit rate whose intervals reach down to 47–50%.

## The retest and the bust

Bulkowski's preferred entry is to wait for the throwback and buy the retest of the breakout level. 4,045
such opportunities with a resting limit at the level, wait 40 hours, hold 72, scored per opportunity:
**+0.04R [−0.02, +0.11]**, 78% filled; the head-and-shoulders neckline retest +0.09R, the inverse +0.02,
nothing clear of zero.

His favourite trade is the busted pattern — the breakout that fails and reverses. Seventeen cells: sixteen
inconclusive, one not supported (daily broadening top bust, −0.34R). The 4-hour double-bottom bust leaned
+0.16R [−0.00, +0.33]; the triangle-top bust the other way, −0.16R.

## What the battery-wide test said, and what it means

No cell met the pre-declared bar: a 55% hit rate with the interval clear, and a positive excess R with
its interval clear. Thirty-seven cells inconclusive, one not supported, zero supported. The smallest
Holm-adjusted p-value on direction was 0.061, for the *reversal* of three-bar down streaks (Chapter 15).

And yet the Reality Check across the 38 breakout cells rejected "all noise" at **p = 0.014**. Both facts are
true. The universe-wide test says the battery contains real positive excess somewhere; the cell rule says
nothing in it is established at its own bar. The cells that carry the maximum — five-bar streaks and
downside rectangle breaks — have 80 to 150 events in 34 to 82 weeks, and the resolution is not to split
the difference. A cell that carries a battery maximum is, by construction, a selected cell; the holdout
exists for cells that passed on their own, and these did not. They go to the lead list in Chapter 28 for
a forward look on new data, where they may well evaporate. That rule was written into the methodology on
the day this battery ran.

![Figure 8. Chart patterns as objects: net R per trade minus the momentum-matched control, with 95% intervals. Four of 38 intervals clear zero, which is what 38 cells produce by chance; none clears the correction.](figures/f14_patterns_forest.png)

## Bulkowski's method, reconsidered

Bulkowski computed, for each of 76 patterns, the average rise after an upward breakout, on US stocks. On
this book's crypto sample, with mechanically detected patterns, that statistic behaves like the average
rise after a strong bar; the next section asks the same question of US stocks. The matched-bar control — an
equally displaced bar from the same coin in the same half-year, the take-all mean of its momentum cell — removes the
pattern's apparent edge in every case but four: the five-bar up streak, the downside rectangle break, and
two daily cells on a few dozen events each (a broadening top shorted, +0.32R [+0.01, +0.58]; a triangle
top broken down, +0.34R [+0.02, +0.66]). Four intervals clearing zero is what 38 cells produce by chance,
and none clears Holm. The patterns are real as shapes. Their breakouts behave like breakouts.

## On Bulkowski's own market

The same detector, unchanged, was run on daily bars of 63 large US stocks from May 2009 to December 2025, with
68 other stocks from 2019 as a second sample, which overlaps the last decade of his data and runs six years
past it. The trade enters at the next session's open and holds twenty sessions; the cost is 0.05% a round
trip. Two measurements: his kind of number with a control beside it, and the crypto battery's verdict.

His kind of number is the average move from the breakout to the *ultimate high* — the highest point before
price falls 20% from it — and the share of patterns that never move 5%. Here it is for the patterns, for a
day in the same stock and half-year with the same one- and six-day momentum, and for a plain breakout to a
new 20-day high (or low) with no pattern nearby:

| US stocks, 2009–2025 | pattern | same-momentum day | pattern-free 20-day breakout |
|---|---|---|---|
| upward patterns: average move to the ultimate high | 24–29% | 24–29% | 21–26% |
| downward patterns: average move to the ultimate low | 10–12% | 10–13% | 8–12% |
| fails to move 5%, upward patterns | 14–18% | 14–18% | 17–26% |
| pattern ÷ same-momentum day | — | **0.89 to 1.13** | — |

A head-and-shoulders in these stocks is followed by an 11.3% average decline to its ultimate low; any day with
the same momentum is followed by 11.2%. An inverse head-and-shoulders, 25.4% and 25.5%. Without the middle
column, the first column reads as the pattern's power. With it, the numbers are the market's. The patterns do
look better than a plain 20-day breakout, by up to half again, because a breakout is measured from a fresh
high, where the next leg starts from a worse price.

The verdict, on fourteen pattern cells, used the bar the crypto chapters used:

| US stocks, 20 sessions | n | right | vs base | excess R vs matched day |
|---|---|---|---|---|
| **broadening bottom, long** | 773 | **60.9%** [56.3, 65.5] | +8.4pp | **+0.14R** [+0.01, +0.28] |
| double bottom, long | 860 | 56.5% | −0.1pp | +0.09R [−0.03, +0.20] |
| inverse head-and-shoulders, long | 1,054 | 59.1% | +1.3pp | 0.00R |
| head-and-shoulders, short | 1,126 | 39.3% | −2.5pp | +0.03R |
| double top, short | 926 | 45.9% | +2.7pp | +0.12R [+0.01, +0.23] |
| triangles and rectangles, eight cells | 59–639 | — | −9 to +5pp | −0.30 to +0.23R, all across zero |

Thirteen cells inconclusive. **One passed: the broadening bottom bought on stocks**, at 61% right over twenty
sessions against a base of 53%, with an excess return whose interval clears zero. It passed in both halves of
the period (+0.15R in 2009–19, +0.13R in 2020–25) and on the second sample of stocks (+0.16R on 306 events).
It is the only cell in this book to pass its development test on two independent samples. It then went to
the holdout, which in the first months of 2026 held twelve broadening bottoms on the main sample and nine on
the second: too few to confirm or reject anything. Three caveats keep it from being a finding. The battery-wide
correction across the fourteen cells gives p = 0.41, so the best of fourteen could still be the luckiest of
fourteen. Its interval clears zero by 0.006R. And the same pattern on crypto was the battery's one clear loser.
It goes to the lead list (Chapter 28) with a holdout that will take a few years to fill.

So, on his own market: most of Bulkowski's patterns are followed by moves the size of the moves that follow
any day with the same momentum, and one of them may be more than that.

