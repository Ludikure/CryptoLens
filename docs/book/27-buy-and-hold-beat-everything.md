# Chapter 27 — Buy and hold beat everything

In every head-to-head comparison this project ran, the best-performing strategy was buying and holding.

| strategy, 2020 → 2026 where comparable | result | what killed it |
|---|---|---|
| directional setups (the original design) | direction ~50% | already in the price |
| tail-gated convex perpetuals | +0.151R gross, **−0.008R** at retail fees | the fee |
| buying volatility (straddles) | −0.1 to −1.4% per trade at zero friction | the premium is positive |
| selling volatility, defined risk | +1.37% per trade on BTC, 4 of 6 years | no retail options access |
| the 200-day regime rule, long and short | 325%, −82% max drawdown | gave the bear gains back in the chop |
| defensive flat (long or cash) | 218%, **−60%** max drawdown | missed its return bar by 4 points |
| cross-sectional momentum (buy the strongest alts) | **−28%** net, Sharpe −0.06 | negative even gross |
| 33 trend-following holding rules | most beat B&H on Sharpe on BTC and SOL, fewer than half on ETH and XRP | indistinguishable from the best of 33 by luck |
| cash-and-carry, covered | ~8–12% net | needs ~$50k+ to be worth running |
| **buy and hold** | **561%** | **—** |

## What the live record says

The system's own paper trader — the scanner's signal run mechanically against the real Coinbase order
book, fills walked through the live asks, fees and slippage included — ran from late August 2026. Over
301 signal runs it opened nine positions, all short, none on Bitcoin, which never passed its entry gate.
Eight closed, all by stop, for −5.7% of a $25,000 paper account. One of the eight was a software defect
(a 26-hour-old print from the thin XRP contract triggered a stop six minutes after entry, at a price spot
never approached); the other seven were two bets, not seven — a cluster on 11 September and a cluster
around the 16 September Fed meeting, opened two hours after the statement, inside a window the system has
blocked since. Seven straight stops at that structure's hit rate is a one-in-two to one-in-three outcome
under the backtest's own numbers. The record cannot yet distinguish the claimed +0.22R per trade from
zero, and at ten trades a month it will not be able to in November either: the standard error at that
pace is ±0.35R. What it has already settled is that execution costs are not the problem — fees ran at
0.11R per trade and stops filled 0–21 basis points past the level, matching the model.

## By coin

For a trader who holds Bitcoin, Ether, Solana and XRP:

- **Bitcoin** is the worst of the four to trade actively and the best to hold. Its 4-hour ATR averages 1.8% of
  price against 2.4–3.6% on the others, so a 0.171% round trip costs about 0.047R at a 2-ATR stop — more
  than the system's best per-trade edges, which are a few hundredths of an R pooled across 24 coins. It has
  not had a 30% week in six years (its best was +27%), never a 50% one, and never a 30% three-day move. The right tail that pays a convex structure
  does not exist on it. What has paid on Bitcoin: holding it; the covered carry; and, as a near-miss worth
  re-running, the defensive-flat rule that removed the 2025–26 crash at a 29% cost.
- **Ether** sits between: about one 30% week every eighteen months, never a 50% one.
- **Solana and XRP** are the only two where tail events are frequent enough — two or three 30% weeks a
  year, a 50% week about once a year — for a convex structure to see a dozen chances a year, at double
  Bitcoin's volatility and stop distance. They are also where the trend-following rules were the most
  misleading (the 200-day rule had a negative six-year return on XRP) and where the alt-bleed is worst
  (the universe is up in 43% of 30-day windows).

## What the evidence supports

A summary of what the measurements in this book found, in the order of how firmly. It describes results
on past data; it is not a recommendation to any reader, whose circumstances the book does not know.

1. **Timing.** Every timing rule tested was at chance or under its fee. Over this period, holding the
   asset outperformed every timing rule tested, and the one holding rule that reduced buy-and-hold's
   drawdown gave up 29% of its return to do it.
2. **Carry.** The covered cash-and-carry was the one strategy measured positive after costs that does not
   depend on direction. It required cross-margining or a cash cushion, and above a certain account size
   for the operations to be worthwhile.
3. **Structures without direction.** The convex trailing structure with pyramiding was positive in the
   backtests only on venues under about 0.2% round trip and on coins with fat tails, with a win rate near
   31% and a median trade of −1R. In the project's own test, an AI judge choosing which signals to take
   added nothing: one judge matched taking every signal, the other did worse.
4. **FOMC.** The one macro event with a measured direction effect; the effect was largely over within
   hours and came with 2.8 times the usual volatility.
5. **Stops.** Forced liquidations clustered 20–45 times more densely (about 30 on the median coin) just
   beyond the previous week's high and low, and the most visible levels were touched less often than
   random prices the same distance away.
6. **Everything else on the chart** measured as decoration: no rule tested here predicted direction.

*The results summarized above are hypothetical or simulated; see the notice at the front of the book and
the limitations stated in each chapter.*

## The cheapest thing in this project

The expensive path would have been to trade the hypotheses. At 0.25% per round trip on a $28,000
account, a hundred trades a year is about $7,000 in fees before the coin flip does its work, and months of
it would have taught the same lesson far less clearly, because luck and strategy are indistinguishable
without the measurement that produced this book.
