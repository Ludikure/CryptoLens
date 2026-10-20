# Chapter 26 — Management rules the books argue about

Entry signals are only half of a trading book. The other half is management: where to put the stop, when
to move it to break-even, whether to take partial profits, how to trail. These rules are easier to test
than entries because they can be measured *paired* — the same trades, with and without the rule — and this
chapter is what came back.

## Break-even stops

The most-argued rule in the retail canon. Move the stop to entry once the trade is +1R, so a winner cannot
become a loser. Critics say it creates a "graveyard" of trades stopped at break-even that then hit their
targets. The system this book comes from did exactly this — took half off and moved the stop to entry at
+1R on every trade — and had never measured it. Paired on 81,000 tradable bars at the system's own
geometry:

| | long | short |
|---|---|---|
| break-even stop minus holding the original stop | −0.001R [−0.004, +0.002] | +0.006R [−0.004, +0.015] |
| the live rule (half off + break-even) minus holding | −0.005R | +0.004R |

All 40 cells within ±0.02R. The critics' graveyard — stopped at break-even, then the target prints — is
3% to 13% of break-even exits; being saved from a full stop is two to ten times as common; the two cancel.
What the rule does is raise the win rate by one to seven points and cut the variance of outcomes by
6–20% at unchanged expectancy. It costs about 0.017R only at 3R targets, where half the position is
capped at 1R. The rule stays, and the win count it produces flatters the edge.

## Tight stops

"Risk 0.25 ATR to make 0.75." Tested on 300 cells across hourly, two-hour and four-hour scales, stops
from a quarter to three ATR, reward-to-risk from one to five, momentum and fade rules, on five coins'
five-minute paths. Net R was approximately minus the fee in R in every cell; gross within ±0.04R of
zero; the win rate was the zero-edge rate for the ratio. A quarter-ATR stop on hourly bars is 0.18% of
price, so a 0.18% round trip is 0.78R per trade. A tight stop never changes the odds. It changes what
share of your risk unit is spent before the trade starts.

## Trailing, time stops, close-only stops, the tighten rule

From the management battery, paired against holding the stop at the system's geometry:

| rule | long | short |
|---|---|---|
| trail the stop under swing lows, no target | **+0.030R**, 12 of 13 half-years (Holm 0.060) | +0.033R [−0.014, +0.084], 8 of 13 |
| stop triggered only on a 4H close, not a wick | +0.019R (under the 0.02 bar) | −0.012R |
| time stop | immaterial | |
| take profit at 90% of the target | immaterial | |
| the system's own 6-hour stop-tighten rule | −0.004R | +0.001R |

Zero of twelve material. The trailing stop is the one management idea with a lean, and it is the same
idea that drove Chapter 25's convex trade: let the winner run with no cap.

## Targets snapped to levels

The target-selection system snapped take-profit levels to nearby support and resistance. Measured
against a fixed ATR multiple, snapping *lowered* expectancy — a win-rate illusion, because the nearer
target is hit more often and pays less. Combined with Chapter 25's reward-to-risk result (farther is
monotonically better) and Chapter 8's (levels are not special), the three agree: put the target where the
arithmetic says, not where the chart does.

## Pyramiding and streaks

Pyramiding into established winners (+0.216R per signal against +0.060 single-shot) is Chapter 25's
result and the one management rule from the canon — Murphy's chapter 16, Livermore — that the data
strongly supports. Its cousin, "cut size after a losing streak, raise it after a winning one", was never
tested here; at 72-hour horizons trades are nearly independent and the prior is zero.

## What the chapter settles

Of the management rules the books argue about, one matters (let winners run; pyramid into them), one is
pure arithmetic (a tight stop only changes the fee's share), and the rest — break-even, partials, time
stops, close-only, snapping to levels — move the win rate and the variance without moving the
expectancy. The argument between the books about break-even stops has an answer, and the answer is that
both sides were describing the same zero from different ends.
