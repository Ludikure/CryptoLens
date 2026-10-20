# Chapter 18 — Volume

"Volume confirms the trend." Dow said it, Wyckoff built a method on it, Murphy's chapter 7 restates it,
and every breakout tutorial says to wait for volume. Volume is also the one input in the canon that is
not a transform of price, so if anything in the books carries independent information it should be this.

## Confirmation

The project's swing-high breakout — a 4H close at least half an ATR above the 20-bar high — split by
whether the breakout bar's volume was at least 1.5 times its 20-bar average, through the trade simulator,
high-volume breaks against low-volume ones:

| swing breakout | with volume ≥ 1.5× | without | difference |
|---|---|---|---|
| upward | +0.14R (n 4,519) | +0.08R (n 1,299) | **+0.06R** [−0.06, +0.18] |
| downward | +0.08R (n 3,662) | +0.08R (n 668) | **0.00R** [−0.17, +0.18] |

Dow's rule leans the right way on upside breaks by six hundredths of a unit of risk with an interval that
spans zero, and does nothing at all on downside breaks. Not nothing, not something.

## Volume as a level property

Two of the level-ranking metrics in Chapter 8 were volume: the volume on the bar that formed a
swing, and the volume traded at the level's price (the volume-profile node). Neither predicted whether
the level would hold, within ±1–2 points, non-monotone, inconsistent in sign across coins and stocks. The
"high-volume node is strong support" thesis has no support. The point of control — the single
highest-volume price of the last 30 four-hour bars — is the one level in the whole family that held +1.4 points above a
random price in every half-year (Chapter 10), and it is a point and a half.

## On-balance volume and the volume-spread school

OBV crossing its 20-bar average: 48.9% and 51.0% right, +0.01 and +0.02R. The volume-spread "effort
without result" bar — volume at least twice its average on a bar whose range is half its average, read as
a sign the move is failing and faded — fell under the battery's minimum of 50 events and 30 weeks on 4H bars and was not judged. The
money-flow index, which weights RSI by volume, was the one indicator in the leftovers battery with a
cell that *loses*: a short on MFI falling back through 80 is −0.08R, not supported.

## Where volume's information actually is

Two results from outside the technical canon explain why the volume rules are flat. Large-trade "whale"
prints (futures trades over $100,000, two years, five coins) were genuinely informative on their own —
AUC 0.57 against a target of a 1.5-ATR move — and added nothing to a model that already had volume ratio,
ATR percentile, ADX and the derivatives features. Daily liquidation totals were the same: real, and
redundant; the model spent 4.6% of its tree splits on them, more than on the entire derivatives group,
and gained nothing. Volume, whale prints, liquidations, volatility and range are five views of one
quantity — activity — and activity predicts the *size* of what comes next, which is Chapter 24, and
nothing about its direction, which is this chapter.

## The honest reading of "volume confirms"

Volume confirms that a move is happening. On a market where the size of moves is predictable and the
direction is not, confirmation that a move is under way is useful for exactly one thing — knowing that the
next few bars will be large — and that information is already in the bar's own range. As a direction
rule, "wait for volume" adds six hundredths of a unit of risk on one side and nothing on the other.
