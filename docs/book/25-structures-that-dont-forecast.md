# Chapter 25 — Structures that don't forecast

If the size of the next move is predictable and its direction is not, the question becomes: is there a
way to be paid for a move whose direction you do not know? There are three, and this chapter measures
them, with the fee as the hinge in every case.

## The convex trade

Enter in either direction when the volatility model says a large move is likely; risk one unit; let the
winner run to five; give up after 72 hours. The arithmetic depends on fat tails: a 5-ATR excursion within
72 hours happens 17% of the time on an ordinary bar, and **29%** of the time on the bars the volatility
model ranks in its top decile, because big moves are more common than a Gaussian says — and the structure
then has to reach the 5R target before the 1R stop, which it does 11.8% of the time. On 20,053 such trades:

| tail-gated convex trade, 1R stop / 5R target / 72h | |
|---|---|
| gross expectancy | **+0.151R per trade** |
| 5R win rate | 11.8% (most trades lose their 1R) |
| break-even round-trip cost | **0.238%** |
| at the 0.25% round trip first assumed | −0.008R |
| at the trader's actual Coinbase tier, 0.161–0.171% | **+0.049 to +0.042R** |
| at Binance regular fees (~0.07–0.13%) | +0.07 to +0.11R |

The edge is real and a fee of a quarter of a percent eats exactly all of it. Any venue below about 0.20%
round trip is positive, and the trader this book was written for turned out, on checking the statement,
to be paying 0.17%: the first draft of this chapter had the sign wrong because it had the fee wrong.

Two refinements that are *not* forecasts beat the single-shot version:

| structure | net R per signal (Binance fees) |
|---|---|
| single trade, 1-ATR stop, 2-ATR trailing stop | +0.060 |
| **pyramiding into confirmed winners** (add every 1.5 ATR, max two adds) | **+0.216** |
| re-entering after a breakout resets | +0.157 |
| re-entering blindly after a stop | −0.03 to −0.06 — hurts |

Pyramiding is capital-efficient, not just leverage: normalized per unit of capital it earns 2.3 times the
single shot at an average of 1.6 units, and it beats a flat triple-size position. The difference between
pyramiding (works) and blind re-entry (fails) is start versus continuation: re-entry re-bets the random
*start* of a move; pyramiding presses an *established* one. A shuffle test confirms the edge lives in the
path and not in the fat tails alone — shuffling the order of each trade's bars, which preserves the
magnitudes and the endpoints, drives both versions negative.

Conditional drift explains which path structure: after a first half-ATR move up, price continues 53% of
the time and the drift fades; after a first half-ATR move down, it continues 57% and the drift *grows*
(+0.27 ATR at 24h, +0.37 ATR at 48h). Up-moves chop and you earn convexity; down-moves cascade and
you earn drift. Most of the expectancy is the short leg pyramiding into downside cascades, which carries
its own unmodelled risks (borrow spikes, squeezes, exchanges actively dampening cascades) and is more
decay-prone than a structural edge.

Two more honest numbers. The trailing-exit version wins 31% of its trades with a median outcome of −1R;
the expectancy comes entirely from the third that trail out at +2.3R on average. It is behaviourally
brutal, and the live paper-trading record (Chapter 27) shows what eight straight stops feel like. And the
widest "take-profit" levels in the sweeps — 8 or 12 ATR, 23% to 34% moves — were reached 7% and 2% of the
time; a wide target is a cap that almost never binds, not a level price goes to.

## The carry

Chapter 22 measured it: 15.2% a year on Binance funding with a 3% drawdown; about 12% net selling a dated
Coinbase future against coins already held, about 9% buying the spot leg at the trader's actual fee tier.
It is in this chapter because it is the purest case of the principle: a long spot position and a short
future *cannot* be hurt by direction, and the return is the price other people pay to be leveraged. It
earns least in bear markets, needs cross-margining or a cash cushion against a rally liquidating the
short leg, and is not worth running below roughly $50,000–100,000 of capital. It is the only strategy in the book with a
positive sign after costs that is not a lead.

## Stop width and the reward-to-risk lever

Two execution results that are structures, not forecasts. A wider stop on long trades — 4 ATR against the
canonical 2 — earned **+0.036R per trade**, positive in **10 of 10** half-year periods including both bear
markets, the single best-validated result in the project. It works because crypto's noise at a 2-ATR
distance stops out trades that would have paid, and it has nothing to do with knowing the direction.

And the reward-to-risk ratio turned out to be the *larger* lever: at a fixed 2-ATR long stop, moving the
target from 0.75R to 5R was worth +0.056R, more than the entire stop-width effect, monotone across every
cell of the grid. The shipped short geometry (2 ATR at 1.5R) sat in the worst region of its own grid;
moving it to 1 ATR at 5R gained +0.034R with the interval clear — and failed the pre-declared period test
at 5 of 10 half-years, so nothing shipped. Real in aggregate, not stable within the window: a regime
finding, not a geometry finding.

## The principle

A trade that needs to know which way price goes has, in this book, zero expectancy before fees. The
three things that made money — the convex trailing trade, pyramiding, the carry — share one property:
they are paid by the *existence* of large moves (or of leverage demand), not by foreseeing them. That is
not technical analysis. It is the arithmetic of fat tails, and it is the only arithmetic in the book that
came out positive.
